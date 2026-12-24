"""
Premier League site loader (anchor source).

Fills: teams, matches, officials, match_officials, players, appearances
(everything except ESPN's foul counts). Safe to re-run: rows are updated, not duplicated.
Raw responses are saved under data/raw/epl/<season>/pl_site/ and reused on re-runs.

Usage:
    python3 src/epl/pl_site.py --season 2024-25 --limit 3
    python3 src/epl/pl_site.py --recent          # daily: current season, new + last 3 days, fresh downloads
"""
import argparse
import json
import os
import time
import unicodedata
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import psycopg2
import requests
from psycopg2.extras import execute_values

from db import ROOT, connect

API = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api"
HEADERS = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}

ROLES = {
    "Referee": "Referee",
    "Assistant Referee#1": "Assistant Referee 1",
    "Assistant Referee#2": "Assistant Referee 2",
    "Lineman#1": "Assistant Referee 1",  # older label (2016-17 and before)
    "Lineman#2": "Assistant Referee 2",
    "Fourth official": "Fourth Official",
    "Video Assistant Referee": "VAR",
    "Assistant VAR Official": "Assistant VAR",
}
STATUS = {"FullTime": "finished", "PreMatch": "scheduled"}
POSITIONS = {"Goalkeeper", "Defender", "Midfielder", "Forward"}


def search_key(name):
    # letters NFKD can't split into base + accent (ø, ł, æ, ß, đ) are mapped by hand
    name = name.translate(str.maketrans({"ø": "o", "Ø": "O", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D",
                                         "æ": "ae", "Æ": "Ae", "ß": "ss", "ı": "i"}))
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return " ".join(plain.lower().split())


def get(url, **kw):
    """requests.get that tries 3 times on a timeout or dropped connection (both sites do this now and then)."""
    for attempt in (1, 2, 3):
        try:
            r = requests.get(url, timeout=30, **kw)
            r.raise_for_status()
            return r
        except (requests.ConnectionError, requests.Timeout) as e:
            if attempt == 3:
                raise
            print(f"download failed (attempt {attempt}), retrying: {url} ({type(e).__name__})", flush=True)
            time.sleep(5 * attempt)


RECHECK_DAYS = 3  # sources sometimes correct a match a day or two later


def current_season(today=None):
    """'2026-27' from July 2026 to June 2027."""
    today = today or datetime.now(ZoneInfo("Europe/London")).date()
    y = today.year if today.month >= 7 else today.year - 1
    return f"{y}-{(y + 1) % 100:02d}"


def forget(*raw_files):
    """Delete saved raw copies so the next fetch downloads fresh data."""
    for f in raw_files:
        if os.path.exists(f):
            os.remove(f)


def fetch(path, raw_file):
    """Return JSON for path, using the saved raw copy if there is one."""
    if os.path.exists(raw_file):
        with open(raw_file, encoding="utf-8") as f:
            return json.load(f)
    r = get(API + path, headers=HEADERS)
    os.makedirs(os.path.dirname(raw_file), exist_ok=True)
    with open(raw_file, "w", encoding="utf-8") as f:
        f.write(r.text)
    time.sleep(0.3)  # be polite
    return r.json()


def season_matches(season, raw_dir):
    start_year = season[:4]
    out = []
    for mw in range(1, 39):
        data = fetch(f"/v2/matches?competition=8&season={start_year}&matchweek={mw}&_limit=20",
                     os.path.join(raw_dir, f"matchweek_{mw:02d}.json"))
        out.extend(data["data"])
    return out


def load_match(cur, season, m, raw_dir):
    mid = m["matchId"]
    home, away = m["homeTeam"], m["awayTeam"]

    for t in (home, away):
        cur.execute("""
            INSERT INTO epl.teams (team_id, name, short_name, abbreviation, search_key)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (team_id) DO UPDATE SET name = EXCLUDED.name, short_name = EXCLUDED.short_name,
                abbreviation = EXCLUDED.abbreviation, search_key = EXCLUDED.search_key""",
            (t["id"], t["name"], t["shortName"], t["abbr"], search_key(t["name"])))

    if m["period"] not in STATUS:
        raise ValueError(f"match {mid}: unknown period {m['period']!r}")
    status = STATUS[m["period"]]
    local = datetime.strptime(m["kickoff"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=ZoneInfo(m["kickoffTimezoneString"]))
    finished = status == "finished"
    cur.execute("""
        INSERT INTO epl.matches (match_id, season, matchweek, kickoff_utc, match_date_uk, home_team_id, away_team_id,
                                 home_score, away_score, home_ht_score, away_ht_score, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (match_id) DO UPDATE SET season = EXCLUDED.season, matchweek = EXCLUDED.matchweek,
            kickoff_utc = EXCLUDED.kickoff_utc, match_date_uk = EXCLUDED.match_date_uk,
            home_team_id = EXCLUDED.home_team_id, away_team_id = EXCLUDED.away_team_id,
            home_score = EXCLUDED.home_score, away_score = EXCLUDED.away_score,
            home_ht_score = EXCLUDED.home_ht_score, away_ht_score = EXCLUDED.away_ht_score, status = EXCLUDED.status""",
        (mid, season, m["matchWeek"], local.astimezone(ZoneInfo("UTC")), local.astimezone(ZoneInfo("Europe/London")).date(),
         home["id"], away["id"],
         home["score"] if finished else None, away["score"] if finished else None,
         home["halfTimeScore"] if finished else None, away["halfTimeScore"] if finished else None, status))

    if not finished:
        return

    # Officials: no source has IDs, so the PL site's name is linked to our own ID via source_ids.
    officials = fetch(f"/v1/matches/{mid}/officials", os.path.join(raw_dir, f"{mid}_officials.json"))
    cur.execute("DELETE FROM epl.match_officials WHERE match_id = %s", (mid,))
    # A role listed twice (an injured official replaced mid-match by the fourth official): keep the person who
    # isn't also listed in another role, i.e. the one originally appointed. Seen in Jan 2019 and Sep 2013.
    listed = officials["matchOfficials"]
    keep = []
    for o in listed:
        same_role = [x for x in listed if x["type"] == o["type"]]
        if len(same_role) > 1:
            other_roles = lambda x: any(y["official"]["name"] == x["official"]["name"] and y["type"] != x["type"] for y in listed)
            original = [x for x in same_role if not other_roles(x)] or same_role
            if o is not original[0]:
                continue
        keep.append(o)
    for o in keep:
        p = o["official"]
        cur.execute("SELECT our_id FROM epl.source_ids WHERE entity_type = 'official' AND source = 'pl_site' "
                    "AND source_id IS NULL AND source_name = %s", (p["name"],))
        row = cur.fetchone()
        if row:
            oid = int(row[0])
        else:
            cur.execute("INSERT INTO epl.officials (first_name, last_name, full_name, search_key) "
                        "VALUES (%s, %s, %s, %s) RETURNING official_id",
                        (p["firstName"], p["lastName"], p["name"], search_key(p["name"])))
            oid = cur.fetchone()[0]
            cur.execute("INSERT INTO epl.source_ids (entity_type, our_id, source, source_name) "
                        "VALUES ('official', %s, 'pl_site', %s)", (str(oid), p["name"]))
        cur.execute("INSERT INTO epl.match_officials (match_id, official_id, role, role_raw) VALUES (%s, %s, %s, %s)",
                    (mid, oid, ROLES[o["type"]], o["type"]))

    # Players and appearances: the whole matchday squad, including unused substitutes.
    lineups = fetch(f"/v3/matches/{mid}/lineups", os.path.join(raw_dir, f"{mid}_lineups.json"))
    events = fetch(f"/v1/matches/{mid}/events", os.path.join(raw_dir, f"{mid}_events.json"))
    match_end = int(m["clock"])  # match length in minutes, incl. second-half added time
    players, apps = [], []
    for side, ev_side in (("home_team", "homeTeam"), ("away_team", "awayTeam")):
        team_id = lineups[side]["teamId"]
        lineup = lineups[side]["formation"].get("lineup")
        # rarely no formation (seen once, 2015-16): non-"Substitute" players are the starters (agrees in 7356/7360)
        starters = ({pid for line in lineup for pid in line} if lineup else
                    {p["id"] for p in lineups[side]["players"] if p["position"] != "Substitute"})
        on = {s["playerOnId"]: int(s["time"]) for s in events[ev_side]["subs"]}
        off = {s["playerOffId"]: int(s["time"]) for s in events[ev_side]["subs"]}
        yellows, reds = {}, {}
        for c in events[ev_side]["cards"]:
            pid = c["playerId"]
            if c["type"] in ("Yellow", "SecondYellow"):
                yellows[pid] = yellows.get(pid, 0) + 1
            if c["type"] in ("StraightRed", "SecondYellow"):
                reds[pid] = 1
                off.setdefault(pid, int(c["time"]))  # sent off = leaves the pitch
            if c["type"] not in ("Yellow", "SecondYellow", "StraightRed"):
                raise ValueError(f"match {mid}: unknown card type {c['type']!r}")

        for p in lineups[side]["players"]:
            pid = p["id"]
            started = pid in starters
            full = p.get("knownName") or f"{p['firstName']} {p['lastName']}".strip()
            pos = p.get("subPosition") if p["position"] == "Substitute" else p["position"]
            pos = pos if pos in POSITIONS else None  # rare placeholders ("Starter", "Substitute") = unknown
            players.append((pid, p.get("firstName") or None, p.get("lastName") or None, full, search_key(full), pos))
            if started:
                minutes = off.get(pid, match_end)
            elif pid in on:
                minutes = off.get(pid, match_end) - on[pid]
            else:
                minutes = 0  # unused substitute (kept: bench players can still be carded)
            apps.append((mid, pid, team_id, pos, int(p["shirtNum"]) if p.get("shirtNum") else None, started,
                         max(minutes, 0), yellows.get(pid, 0), reds.get(pid, 0)))

    # One batched write each for players and appearances (was one round trip per row).
    execute_values(cur, """
        INSERT INTO epl.players (player_id, first_name, last_name, full_name, search_key, main_position) VALUES %s
        ON CONFLICT (player_id) DO UPDATE SET first_name = EXCLUDED.first_name, last_name = EXCLUDED.last_name,
            full_name = EXCLUDED.full_name, search_key = EXCLUDED.search_key,
            main_position = COALESCE(EXCLUDED.main_position, epl.players.main_position)""", players)
    # ESPN foul columns are left alone here; espn.py fills them.
    execute_values(cur, """
        INSERT INTO epl.appearances (match_id, player_id, team_id, position, shirt_number, started,
                                     minutes_played, yellow_cards, red_cards) VALUES %s
        ON CONFLICT (match_id, player_id) DO UPDATE SET team_id = EXCLUDED.team_id,
            position = EXCLUDED.position, shirt_number = EXCLUDED.shirt_number, started = EXCLUDED.started,
            minutes_played = EXCLUDED.minutes_played, yellow_cards = EXCLUDED.yellow_cards,
            red_cards = EXCLUDED.red_cards""", apps)


def load(season, m, raw_dir):
    if m["period"] == "FullTime":  # download first: a slow download must not hold a DB transaction open
        for kind, path in (("officials", "v1/matches/{}/officials"), ("lineups", "v3/matches/{}/lineups"),
                           ("events", "v1/matches/{}/events")):
            fetch("/" + path.format(m["matchId"]), os.path.join(raw_dir, f"{m['matchId']}_{kind}.json"))
    for attempt in (1, 2):  # fresh connection per match; if it still drops mid-write, retry once
        conn = connect()  # Neon drops long-lived connections after a few hundred transactions
        try:
            with conn, conn.cursor() as cur:  # one transaction per match
                load_match(cur, season, m, raw_dir)
            conn.close()
            return
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as e:
            print(f"{m['matchId']}: connection dropped (attempt {attempt}): {str(e).splitlines()[0]}", flush=True)
            if attempt == 2:
                raise


def recent_targets(season, matches, raw_dir):
    """Finished matches not yet loaded as finished, or played in the last RECHECK_DAYS days (re-downloaded)."""
    conn = connect()
    with conn, conn.cursor() as cur:
        cur.execute("SELECT match_id FROM epl.matches WHERE season = %s AND status = 'finished'", (season,))
        loaded = {r[0] for r in cur.fetchall()}
    conn.close()
    cutoff = (datetime.now(ZoneInfo("Europe/London")) - timedelta(days=RECHECK_DAYS)).strftime("%Y-%m-%d")
    out = []
    for m in matches:
        if m["period"] == "FullTime" and (m["matchId"] not in loaded or m["kickoff"][:10] >= cutoff):
            forget(*(os.path.join(raw_dir, f"{m['matchId']}_{k}.json") for k in ("officials", "lineups", "events")))
            out.append(m)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", help="e.g. 2024-25 (default with --recent: the current season)")
    ap.add_argument("--limit", type=int, help="only the first N matches (for testing)")
    ap.add_argument("--recent", action="store_true",
                    help=f"daily mode: fresh fixture lists; load new finished matches + the last {RECHECK_DAYS} days")
    args = ap.parse_args()
    season = args.season or (current_season() if args.recent else ap.error("--season is required"))

    raw_dir = os.path.join(ROOT, "data", "raw", "epl", season, "pl_site")
    if args.recent:  # fixture lists change during a season (results, rescheduled kickoffs)
        forget(*(os.path.join(raw_dir, f"matchweek_{mw:02d}.json") for mw in range(1, 39)))
    matches = season_matches(season, raw_dir)
    for m in matches:
        if m["period"] not in STATUS:  # being played, postponed...: a later run picks it up
            print(f"SKIPPED {m['matchId']} {m['homeTeam']['name']} v {m['awayTeam']['name']}: status {m['period']!r}")
    matches = [m for m in matches if m["period"] in STATUS]
    matches.sort(key=lambda m: (m["kickoff"], m["matchId"]))

    if args.recent:
        # unplayed matches: refresh kickoff times and status, all in one quick transaction
        conn = connect()
        with conn, conn.cursor() as cur:
            for m in matches:
                if m["period"] != "FullTime":
                    load_match(cur, season, m, raw_dir)
        conn.close()
        matches = recent_targets(season, matches, raw_dir)
    if args.limit:
        matches = matches[:args.limit]

    for m in matches:
        load(season, m, raw_dir)
    print(f"{season}: loaded {len(matches)} {'new or recent finished ' if args.recent else ''}matches from the PL site")


if __name__ == "__main__":
    main()
