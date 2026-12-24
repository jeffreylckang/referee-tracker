"""
ESPN loader: referee decisions (incidents) and player foul counts.

Needs pl_site.py to have loaded the season first. For each finished match it:
  1. finds the ESPN event (same UTC kickoff + score; learned team links break ties),
  2. links ESPN players to ours by team + shirt number in that match,
  3. turns commentary into incidents (rebuilt from scratch on each run),
  4. counts each player's fouls from those incidents (ESPN's own player stat only cross-checks them),
  5. cross-checks parsed fouls against the PL site's team foul totals.
Anything it can't match or that doesn't add up goes to needs_review.

Raw responses: data/raw/epl/<season>/espn/ (PL site stats go in .../pl_site/).

Usage:
    python3 src/epl/espn.py --season 2024-25 --limit 3
    python3 src/epl/espn.py --recent          # daily: current season, not yet loaded + last 3 days
"""
import argparse
import json
import os
import re
import time
from collections import Counter, defaultdict
from datetime import timedelta, timezone

import psycopg2
from psycopg2.extras import execute_values

from db import ROOT, connect
from pl_site import RECHECK_DAYS, current_season, fetch as fetch_pl, forget, get, search_key

ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1"
# ESPN VAR labels: 2022+ say whether the on-field call was cancelled or confirmed; older labels name the
# on-field call itself ("VAR - Goal Awarded" + "VAR Decision: No Goal" = goal overturned).
ON_FIELD = {"VAR - Goal Awarded": "goal", "VAR - Goal Not Awarded": "no_goal", "VAR - Penalty Awarded": "penalty",
            "VAR - Penalty Not Awarded": "no_penalty", "VAR - Red Card Given": "red"}
CHANGED = {"goal": "goal_awarded", "no_goal": "goal_overturned", "penalty": "penalty_awarded",
           "no_penalty": "penalty_cancelled", "red": "red_card_given", "no_red": "red_card_cancelled"}
KEPT = {"goal": "goal_confirmed", "no_goal": "no_goal_confirmed", "penalty": "penalty_confirmed",
        "no_penalty": "no_penalty_confirmed", "red": "red_card_confirmed", "no_red": "no_red_card_confirmed"}
NO_LABEL = {"goal": "goal_confirmed", "no_goal": "goal_overturned", "penalty": "penalty_awarded",
            "no_penalty": "penalty_cancelled", "red": "red_card_given", "no_red": "red_card_cancelled"}


def is_var(kind):
    return bool(kind) and (kind.startswith("VAR") or kind == "Deleted After Review")
PEN_OUTCOME = {"Penalty - Scored": "scored", "Penalty - Saved": "saved", "Penalty - Missed": "missed",
               "Penalty - Hit Woodwork": "missed"}  # off the post/bar = not scored
PLAYER_FOULS = ("foul", "penalty", "dangerous_play")
FOUL_LIKE = ("foul", "penalty", "dangerous_play", "handball")  # the PL site's fkFoulLost counts handballs too
INC_COLS = ["match_id", "period", "minute", "added_minute", "type", "offender_player_id", "offender_team_id",
            "fouled_player_id", "fouled_team_id", "pitch_zone", "card_type", "card_reason", "cause",
            "penalty_outcome", "var_outcome", "var_team_id", "raw_text"]


def fetch_espn(url, raw_file):
    """Return JSON for url, using the saved raw copy if there is one."""
    if os.path.exists(raw_file):
        with open(raw_file, encoding="utf-8") as f:
            return json.load(f)
    r = get(url)
    os.makedirs(os.path.dirname(raw_file), exist_ok=True)
    with open(raw_file, "w", encoding="utf-8") as f:
        f.write(r.text)
    time.sleep(0.3)
    return r.json()


def parse_time(display):
    """"45'+2'" -> (45, 2); "67'" -> (67, None); "" -> (None, None)."""
    m = re.match(r"(\d+)'(?:\+(\d+)')?", display or "")
    return (int(m.group(1)), int(m.group(2)) if m.group(2) else None) if m else (None, None)


def var_outcome(text, kind=None):
    """Final VAR decision, and whether it changed the referee's on-field call when the label tells us."""
    if "GOAL OVERTURNED" in text:
        return "goal_overturned"
    if text.startswith("VAR Decision: Card upgraded"):
        return "card_upgraded"
    if text.startswith("VAR Decision: No card change"):
        return "card_confirmed"
    if text.startswith("VAR Decision: Other Decision"):
        return "other_cancelled" if kind == "VAR - Referee decision cancelled" else "other_confirmed"
    for prefix, final in (("No Goal", "no_goal"), ("Goal", "goal"), ("No Penalty", "no_penalty"),
                          ("Penalty", "penalty"), ("No Red Card", "no_red"), ("Red Card", "red")):
        if text.startswith("VAR Decision: " + prefix):
            if kind == "VAR - Referee decision cancelled":
                return CHANGED[final]
            if kind == "VAR - Referee decision confirmed":
                return KEPT[final]
            if kind in ON_FIELD:
                return KEPT[final] if ON_FIELD[kind] == final else CHANGED[final]
            return NO_LABEL[final]
    m = re.match(r"VAR Decision: ([^(]+?)\.?$", text)  # new wording: kept, reported in the run summary
    return m.group(1).lower().replace(" ", "_") if m else "unknown"


class Match:
    """One match: ESPN rosters linked to our appearances, with name -> player/team lookups."""

    def __init__(self, cur, match_id, summary, espn_team_to_ours):
        self.teams = list(espn_team_to_ours.values())
        self.team_by_name = {}
        self.espn_to_ours = {}
        self.by_name = defaultdict(set)  # (our team, plain name) -> our player ids
        self.stats = []                  # (our player, fouls committed, fouls suffered)
        self.unmatched = []
        cur.execute("""SELECT a.team_id, a.shirt_number, a.player_id, p.full_name, p.last_name
                       FROM epl.appearances a JOIN epl.players p USING (player_id) WHERE a.match_id = %s""", (match_id,))
        by_shirt = {}
        for t, shirt, pid, full, last in cur.fetchall():
            by_shirt[(t, shirt)] = pid
            for n in (full, last):  # PL site names too, e.g. "Savinho" (ESPN roster says "Sávio")
                if n:
                    self.by_name[(t, search_key(n))].add(pid)
        for r in summary["rosters"]:
            team = espn_team_to_ours[r["team"]["id"]]
            self.team_by_name[search_key(r["team"]["displayName"])] = team
            for e in r.get("roster", []):
                a = e["athlete"]
                ours = by_shirt.get((team, int(e["jersey"]))) if e.get("jersey") else None
                if not ours:
                    self.unmatched.append((a["id"], f"{a['displayName']} #{e.get('jersey')} ({r['team']['displayName']})"))
                    continue
                self.espn_to_ours[a["id"]] = ours
                for n in (a.get("displayName"), a.get("fullName"), a.get("lastName")):
                    if n:
                        self.by_name[(team, search_key(n))].add(ours)
                s = {x["name"]: x.get("value") for x in e.get("stats", [])}
                self.stats.append((ours, s.get("foulsCommitted"), s.get("foulsSuffered")))

    def team(self, name):
        """Our team id for an ESPN team name. Handles "Bournemouth" vs "AFC Bournemouth" and
        "Brighton and Hove Albion" vs "Brighton & Hove Albion" (only 2 teams per match, so a unique hit is safe)."""
        key = search_key(name or "")
        if key in self.team_by_name:
            return self.team_by_name[key]
        words = lambda s: set(s.replace("&", "and").split())
        want = words(key)
        hits = {t for n, t in self.team_by_name.items() if want and (want <= words(n) or words(n) <= want)}
        return next(iter(hits)) if len(hits) == 1 else None

    def other(self, team):
        return next((t for t in self.teams if t != team), None) if team else None

    def player(self, name, team):
        """Our player id for a name on a team; None if missing or ambiguous."""
        if not name or not team:
            return None
        hits = self.by_name.get((team, search_key(name)), set())
        if len(hits) == 1:
            return next(iter(hits))
        # Variants like "Marcus Harness" vs "Marcus Myers-Harness", "Ali Al Hamadi" vs "Ali Al-Hamadi":
        # every word of the commentary name appears in one roster name (hyphens split). Must be unique.
        words = lambda s: set(search_key(s).replace("-", " ").split())
        want = words(name)
        hits = {p for (t, n), ps in self.by_name.items() if t == team and want <= words(n) for p in ps}
        if len(hits) == 1:
            return next(iter(hits))
        # e.g. commentary "Savinho" vs roster "Sávio": fall back to a unique last-word match
        last = search_key(name).replace("-", " ").split()[-1]
        hits = {p for (t, n), ps in self.by_name.items() if t == team and n.replace("-", " ").split()[-1:] == [last] for p in ps}
        return next(iter(hits)) if len(hits) == 1 else None


def name_team(text, pattern):
    m = re.search(pattern, text)
    return (m.group(1).strip(), m.group(2).strip()) if m else (None, None)


def build_incidents(m, commentary):
    """ESPN commentary -> list of incident dicts. See README sampling notes for the formats."""
    groups, order, period = {}, [], 1
    for x in sorted(commentary, key=lambda c: c.get("sequence", 0)):
        p = x.get("play")
        if p:
            period = p.get("period", {}).get("number") or period
        key = p["id"] if p else f"text{x.get('sequence')}"  # one foul often has 2 entries with the same play id
        if key not in groups:
            groups[key] = {"play": p, "texts": [], "time": x["time"]["displayValue"], "period": period}
            order.append(key)
        groups[key]["texts"].append(x["text"])

    out, outcomes, pending_foul = [], [], None

    def add(kind, g, **kw):
        minute, added = parse_time(g["time"])
        if minute is None:
            return
        out.append(dict(type=kind, minute=minute, added_minute=added,
                        period="first_half" if g["period"] == 1 else "second_half",
                        raw_text=" | ".join(g["texts"]), **kw))

    for key in order:
        g = groups[key]
        p, text = g["play"], " ".join(g["texts"])
        kind = p["type"]["text"] if p else None
        parts = [a["athlete"]["displayName"] for a in p.get("participants", [])] if p else []
        team = m.team(p.get("team", {}).get("displayName")) if p else None

        if kind == "Foul":
            fouled_team = m.other(team)
            zone = re.search(r"wins a free kick (?:in|on) the (.+?)\.", text)
            row = dict(offender_player_id=m.player(parts[0] if parts else None, team), offender_team_id=team,
                       fouled_player_id=m.player(parts[1] if len(parts) > 1 else None, fouled_team),
                       fouled_team_id=fouled_team, pitch_zone=zone.group(1) if zone else None)
            if "Penalty conceded" in text or "in the penalty area" in text:
                add("penalty", g, cause="foul", **row)
            elif "Dangerous play" in text:
                add("dangerous_play", g, **row)
            else:
                add("foul", g, **row)

        elif kind in ("Yellow Card", "Red Card"):
            name, team_name = name_team(text, r"(?:Second yellow card to )?(.+?) \((.+?)\)")
            t = m.team(team_name) or team
            card = "second_yellow" if "Second yellow card" in text else ("red" if kind == "Red Card" else "yellow")
            reason = re.search(r" for (?:a |an )?(.+?)\.$", text)
            add("card", g, card_type=card, card_reason=reason.group(1) if reason else None,
                offender_player_id=m.player(parts[0] if parts else None, t) or m.player(name, t), offender_team_id=t)

        elif kind == "Offside" and "offside" not in text.lower():
            pass  # mistyped: 2021-22 has 2 saved shots typed Offside; checked by hand, no offside given

        elif kind == "Offside":
            # participants are unreliable here (often the passer); the text names the offside player
            # 2023-24 also uses "Offside, Team. X tries a through ball, but Y is caught offside."
            om = re.search(r"Offside, (.+?)\. (?:.+? tries a through ball, but )?(.+?) is caught offside", text)
            t = m.team(om.group(1)) if om else team
            add("offside", g, offender_player_id=m.player(om.group(2) if om else None, t), offender_team_id=t)

        elif kind == "Handball" and "wins a free kick" in text and not re.search(r"Hand ?ball by", text):
            # only the other side's line survived: we know who won the free kick, not who handled it
            name, team_name = name_team(text, r"(.+?) \((.+?)\) wins a free kick")
            won = m.team(team_name)
            add("handball", g, offender_team_id=m.other(won), fouled_player_id=m.player(name, won), fouled_team_id=won)

        elif kind == "Handball":
            name, team_name = name_team(text, r"Hand ?ball by (.+?) \((.+?)\)")
            t = m.team(team_name) or team
            add("handball", g, offender_player_id=m.player(parts[0] if parts else None, t) or m.player(name, t),
                offender_team_id=t)

        elif is_var(kind) and not text.startswith(("VAR Decision", "GOAL OVERTURNED")):
            # ESPN sometimes mistypes ordinary lines as VAR (seen: a foul, an own goal)
            if text.startswith("Foul by"):
                name, team_name = name_team(text, r"Foul by (.+?) \((.+?)\)")
                t = m.team(team_name)
                add("foul", g, offender_player_id=m.player(name, t), offender_team_id=t, fouled_team_id=m.other(t))

        elif is_var(kind) or (not p and text.startswith("VAR Decision")):  # a few decisions come without a play
            name, team_name = name_team(text, r"VAR Decision: (?:Card upgraded|No card change|No Red Card|Red Card) (.+?) \((.+?)\)")
            t = m.team(team_name)
            # var_team_id: whose goal, penalty or card was reviewed. ESPN tags the scorer's team on overturned goals.
            add("var_decision", g, var_outcome=var_outcome(text, kind), var_team_id=team or t,
                offender_player_id=m.player(name, t), offender_team_id=t)

        elif kind in PEN_OUTCOME:
            outcomes.append((parse_time(g["time"])[0], team, PEN_OUTCOME[kind]))

        elif kind and kind.startswith("Penalty"):
            raise ValueError(f"unknown penalty play type {kind!r}")

        elif "Penalty conceded by" in text:  # text-only, or tied to a play like a save (mostly handballs)
            name, team_name = name_team(text, r"Penalty conceded by (.+?) \((.+?)\)")
            t = m.team(team_name)
            pid, minute = m.player(name, t), parse_time(g["time"])[0]
            near = lambda r: r["offender_player_id"] == pid and abs(r["minute"] - (minute or 0)) <= 1
            if any(r["type"] == "penalty" and near(r) for r in out):
                continue  # already recorded from the Foul play
            out[:] = [r for r in out if not (r["type"] == "handball" and near(r))]  # penalty replaces it
            add("penalty", g, cause="handball" if re.search(r"hand ?ball", text) else "foul",
                offender_player_id=pid, offender_team_id=t, fouled_team_id=m.other(t))

        elif not p and text.startswith("Foul by"):  # text-only foul (no structured play behind it)
            name, team_name = name_team(text, r"Foul by (.+?) \((.+?)\)")
            t = m.team(team_name)
            add("foul", g, offender_player_id=m.player(name, t), offender_team_id=t, fouled_team_id=m.other(t))
            pending_foul = out[-1] if out and out[-1]["raw_text"] == text else None
            continue

        elif not p and "wins a free kick" in text and pending_foul is not None:
            name, team_name = name_team(text, r"(.+?) \((.+?)\) wins a free kick")
            zone = re.search(r"wins a free kick (?:in|on) the (.+?)\.", text)
            if m.team(team_name) == pending_foul["fouled_team_id"]:
                pending_foul.update(fouled_player_id=m.player(name, m.team(team_name)),
                                    pitch_zone=zone.group(1) if zone else None,
                                    raw_text=pending_foul["raw_text"] + " | " + text)

        elif not p and ("deems it simulation" in text or "that's a dive" in text):
            name, team_name = name_team(text, r"(.+?) \((.+?)\) has gone down")
            t = m.team(team_name)
            add("dive", g, offender_player_id=m.player(name, t), offender_team_id=t)

        pending_foul = None  # a text-only "wins a free kick" only pairs with the line right before it

    # ESPN sometimes splits one penalty into "Penalty <team>" and "Penalty conceded by" plays: keep one, with both texts.
    for r in [r for r in out if r["type"] == "penalty" and "Penalty conceded" not in r["raw_text"]]:
        twin = next((x for x in out if x["type"] == "penalty" and "Penalty conceded" in x["raw_text"]
                     and x["fouled_team_id"] == r["fouled_team_id"]
                     and x["period"] == r["period"] and abs(x["minute"] - r["minute"]) <= 1), None)
        if twin:
            r.update(offender_player_id=twin["offender_player_id"], offender_team_id=twin["offender_team_id"],
                     raw_text=r["raw_text"] + " | " + twin["raw_text"])
            out[:] = [x for x in out if x is not twin]

    # Penalty outcomes go on the latest earlier penalty awarded to that team.
    for minute, team, result in outcomes:
        pens = [r for r in out if r["type"] == "penalty" and r.get("fouled_team_id") == team
                and r["minute"] <= (minute or 999) and not r.get("penalty_outcome")]
        if pens:
            pens[-1]["penalty_outcome"] = result

    # "Deleted After Review" and "VAR Decision: No Goal" describe the same overturned goal: keep one.
    vars_ = [r for r in out if r["type"] == "var_decision"]
    out[:] = [r for r in out if not (r["type"] == "var_decision" and "GOAL OVERTURNED" in r["raw_text"] and any(
        v is not r and v["var_outcome"] == "goal_overturned" and abs(v["minute"] - r["minute"]) <= 3 for v in vars_))]

    out.sort(key=lambda r: (r["period"], r["minute"], r["added_minute"] or 0))
    return out


def find_event(events, kickoff, home, away, hs, as_, team_link):
    """ESPN event for our match: same UTC kickoff and score; learned team links break ties."""
    want = kickoff.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M")
    cands = []
    for ev in {e["id"]: e for e in events}.values():
        side = {c["homeAway"]: c for c in ev["competitions"][0]["competitors"]}
        if ev["date"][:16] == want and (int(side["home"]["score"]), int(side["away"]["score"])) == (hs, as_):
            cands.append((ev, side["home"]["team"]["id"], side["away"]["team"]["id"]))
    known = [c for c in cands if team_link.get(c[1]) == home and team_link.get(c[2]) == away]
    if known:
        return known[0]
    # otherwise: the one candidate no learned link contradicts (a newly promoted team may not be linked yet)
    fits = [c for c in cands if team_link.get(c[1], home) == home and team_link.get(c[2], away) == away]
    if len(fits) == 1:
        return fits[0]
    if cands:
        return None
    # ESPN's kickoff time is sometimes wrong (late 2015-16: placeholders like 14:00). Same date and score is
    # enough only when both ESPN teams are already linked to ours.
    day = kickoff.astimezone(timezone.utc).strftime("%Y-%m-%d")
    same_day = []
    for ev in {e["id"]: e for e in events}.values():
        side = {c["homeAway"]: c for c in ev["competitions"][0]["competitors"]}
        if (ev["date"][:10] == day and (int(side["home"]["score"]), int(side["away"]["score"])) == (hs, as_)
                and team_link.get(side["home"]["team"]["id"]) == home and team_link.get(side["away"]["team"]["id"]) == away):
            same_day.append((ev, side["home"]["team"]["id"], side["away"]["team"]["id"]))
    return same_day[0] if len(same_day) == 1 else None


def review(cur, entity, match_id, reason, source_id=None, source_name=None):
    cur.execute("SELECT 1 FROM epl.needs_review WHERE match_id IS NOT DISTINCT FROM %s AND reason = %s AND NOT resolved",
                (match_id, reason))
    if not cur.fetchone():
        cur.execute("INSERT INTO epl.needs_review (entity_type, source, source_id, source_name, match_id, reason) "
                    "VALUES (%s, 'espn', %s, %s, %s, %s)", (entity, source_id, source_name, match_id, reason))


def link(cur, entity, our_id, source_id, source_name=None):
    cur.execute("""INSERT INTO epl.source_ids (entity_type, our_id, source, source_id, source_name)
                   VALUES (%s, %s, 'espn', %s, %s)
                   ON CONFLICT (entity_type, source, source_id) WHERE source_id IS NOT NULL DO NOTHING""",
                (entity, str(our_id), source_id, source_name))


def referee_fallback(cur, mid, summary):
    """Use ESPN's referee only when the PL site lists none; exact name match to an existing official."""
    cur.execute("SELECT 1 FROM epl.match_officials WHERE match_id = %s AND role = 'Referee'", (mid,))
    if cur.fetchone():
        return
    refs = [o for o in summary.get("gameInfo", {}).get("officials", []) if o.get("order") == 1]
    name = refs[0]["fullName"].strip() if refs else None
    if not name:
        return
    cur.execute("SELECT official_id FROM epl.officials WHERE search_key = %s", (search_key(name),))
    found = cur.fetchall()
    if len(found) == 1:
        cur.execute("INSERT INTO epl.match_officials (match_id, official_id, role, role_raw, source) "
                    "VALUES (%s, %s, 'Referee', 'Referee', 'espn')", (mid, found[0][0]))
    else:
        review(cur, "official", mid, f"PL site has no referee; ESPN names '{name}', no single exact match",
               source_name=name)


def load_match(cur, row, ev, espn_teams, raw_espn, raw_pl):
    mid, _, home, away = row[:4]
    summary = fetch_espn(f"{ESPN}/summary?event={ev['id']}", os.path.join(raw_espn, f"{ev['id']}_summary.json"))
    link(cur, "match", mid, ev["id"], ev["name"])
    # this run re-creates this match's ESPN review items, so clear the open ones from earlier runs
    cur.execute("DELETE FROM epl.needs_review WHERE match_id = %s AND source = 'espn' AND NOT resolved", (mid,))
    referee_fallback(cur, mid, summary)
    m = Match(cur, mid, summary, espn_teams)
    for espn_id, label in m.unmatched:
        review(cur, "player", mid, f"ESPN player not matched by shirt number: {label}", source_id=espn_id)
    for espn_id, ours in m.espn_to_ours.items():
        link(cur, "player", ours, espn_id)
    play_by_play = any(x.get("play") for x in summary.get("commentary", []))
    incidents = build_incidents(m, summary.get("commentary", []))
    cur.execute("DELETE FROM epl.incidents WHERE match_id = %s", (mid,))
    ids = execute_values(cur, f"INSERT INTO epl.incidents ({', '.join(INC_COLS)}) VALUES %s RETURNING incident_id",
                         [tuple(mid if c == "match_id" else r.get(c) for c in INC_COLS) for r in incidents], fetch=True)
    for r, (iid,) in zip(incidents, ids):
        r["incident_id"] = iid
    for r in incidents:  # VAR "Penalty <team>" -> the penalty it produced
        if r["type"] == "var_decision" and r["var_outcome"] in ("penalty_awarded", "penalty_confirmed"):
            pens = [x for x in incidents if x["type"] == "penalty" and x.get("fouled_team_id") == r.get("var_team_id")
                    and abs(x["minute"] - r["minute"]) <= 5]
            if pens:
                cur.execute("UPDATE epl.incidents SET related_incident_id = %s WHERE incident_id = %s",
                            (pens[-1]["incident_id"], r["incident_id"]))
        if r["type"] != "var_decision" and r.get("offender_team_id") and not r.get("offender_player_id"):
            review(cur, "player", mid, f"incident player not matched: {r['raw_text'][:150]}")

    # Player fouls come from our incidents: one definition for every season. Handballs are separate incidents.
    # (ESPN's player stat counted handballs in 2019-20, not from 2021-22, and switched back and forth in 2020-21.)
    if not play_by_play:
        # no play-by-play (seen in 2015-16: none, or only a journalist's live blog): fall back to ESPN's player
        # stat, marked 'espn_stat' so the website can say so. Players ESPN doesn't list stay null.
        cur.execute("UPDATE epl.appearances SET fouls_committed = NULL, fouls_suffered = NULL, fouls_source = NULL "
                    "WHERE match_id = %s", (mid,))
        execute_values(cur, """UPDATE epl.appearances a SET fouls_committed = v.fc, fouls_suffered = v.fs,
                                      fouls_source = 'espn_stat'
                               FROM (VALUES %s) v(mid, pid, fc, fs) WHERE a.match_id = v.mid AND a.player_id = v.pid""",
                       [(mid, p, int(float(fc)) if fc is not None else None, int(float(fs)) if fs is not None else None)
                        for p, fc, fs in m.stats], template="(%s, %s, %s::smallint, %s::smallint)")
        review(cur, "incident_counts", mid, "no ESPN play-by-play: player fouls from ESPN's player stat, no itemized decisions")
        return incidents, {}, (0, 0)
    cur.execute("""UPDATE epl.appearances a SET fouls_source = 'incidents',
                     fouls_committed = (SELECT count(*) FROM epl.incidents i WHERE i.match_id = a.match_id
                                        AND i.offender_player_id = a.player_id AND i.type IN %(t)s),
                     fouls_suffered  = (SELECT count(*) FROM epl.incidents i WHERE i.match_id = a.match_id
                                        AND i.fouled_player_id = a.player_id AND i.type IN %(t)s)
                   WHERE a.match_id = %(m)s""", {"t": PLAYER_FOULS, "m": mid})
    fc = Counter(r.get("offender_player_id") for r in incidents if r["type"] in PLAYER_FOULS)
    hb = Counter(r.get("offender_player_id") for r in incidents if r["type"] == "handball")
    espn = [(p, int(n)) for p, n, _ in m.stats if n is not None]
    agree = sum(1 for p, n in espn if n in (fc[p], fc[p] + hb[p]))  # ESPN's stat, with or without handballs

    # Cross-check parsed fouls (incl. penalties, dangerous play, handballs) against the PL site's team totals.
    stats = fetch_pl(f"/v3/matches/{mid}/stats", os.path.join(raw_pl, f"{mid}_stats.json"))
    pl = {s["side"].lower(): int(s["stats"].get("fkFoulLost", 0)) for s in stats}
    ours = Counter(r["offender_team_id"] for r in incidents if r["type"] in FOUL_LIKE)
    diffs = {}
    for side, team in (("home", home), ("away", away)):
        if ours[team] != pl.get(side):
            diffs[side] = (ours[team], pl.get(side))
            review(cur, "incident_counts", mid, f"{side} fouls: ESPN commentary {ours[team]} vs PL site {pl.get(side)}")
    return incidents, diffs, (agree, len(espn))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", help="e.g. 2024-25 (default with --recent: the current season)")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--recent", action="store_true",
                    help=f"daily mode: matches not yet loaded from ESPN + the last {RECHECK_DAYS} days, fresh downloads")
    args = ap.parse_args()
    args.season = args.season or (current_season() if args.recent else ap.error("--season is required"))
    raw_espn = os.path.join(ROOT, "data", "raw", "epl", args.season, "espn")
    raw_pl = os.path.join(ROOT, "data", "raw", "epl", args.season, "pl_site")

    # --recent: only finished matches with no ESPN foul counts yet, or played in the last RECHECK_DAYS days
    recent_only = """AND (match_date_uk >= (now() AT TIME ZONE 'Europe/London')::date - %(d)s
                          OR NOT EXISTS (SELECT 1 FROM epl.appearances a
                                         WHERE a.match_id = m.match_id AND a.fouls_source IS NOT NULL))"""
    conn = connect()
    with conn, conn.cursor() as cur:
        cur.execute(f"""SELECT match_id, kickoff_utc, home_team_id, away_team_id, home_score, away_score, match_date_uk
                        FROM epl.matches m WHERE season = %(s)s AND status = 'finished' {recent_only if args.recent else ""}
                        ORDER BY kickoff_utc, match_id""", {"s": args.season, "d": RECHECK_DAYS})
        matches = cur.fetchall()
        cur.execute("SELECT source_id, our_id FROM epl.source_ids WHERE entity_type = 'team' AND source = 'espn'")
        team_link = dict(cur.fetchall())
        cur.execute("SELECT our_id, source_id FROM epl.source_ids WHERE entity_type = 'match' AND source = 'espn'")
        espn_event = dict(cur.fetchall())
    conn.close()
    if args.limit:
        matches = matches[:args.limit]
    if args.recent:  # re-download: scores, commentary and PL stats can still change after the match
        for mid, *_, uk_date in matches:
            forget(*(os.path.join(raw_espn, f"scoreboard_{d:%Y%m%d}.json")
                     for d in (uk_date - timedelta(days=1), uk_date, uk_date + timedelta(days=1))),
                   os.path.join(raw_espn, f"{espn_event.get(mid)}_summary.json"),
                   os.path.join(raw_pl, f"{mid}_stats.json"))
    if not matches:
        print(f"{args.season}: nothing to load from ESPN")
        return

    boards, var_seen, types, mismatched, missing = {}, Counter(), Counter(), [], []
    player_agree = [0, 0]
    for row in matches:
        mid, kickoff, home, away, hs, as_, uk_date = row
        events = []
        for d in (uk_date - timedelta(days=1), uk_date, uk_date + timedelta(days=1)):
            key = d.strftime("%Y%m%d")
            if key not in boards:
                boards[key] = fetch_espn(f"{ESPN}/scoreboard?dates={key}",
                                         os.path.join(raw_espn, f"scoreboard_{key}.json")).get("events", [])
            events += boards[key]
        found = find_event(events, kickoff, home, away, hs, as_, team_link)
        if found:  # download before opening a transaction: a slow download must not hold a DB connection open
            fetch_espn(f"{ESPN}/summary?event={found[0]['id']}", os.path.join(raw_espn, f"{found[0]['id']}_summary.json"))
            fetch_pl(f"/v3/matches/{mid}/stats", os.path.join(raw_pl, f"{mid}_stats.json"))
        if not found:
            conn = connect()  # fresh connection per match: Neon drops long-lived ones after a few hundred transactions
            with conn, conn.cursor() as cur:
                missing.append(mid)
                review(cur, "match", mid, "no ESPN event with the same kickoff and score")
            conn.close()
            continue
        ev, eh, ea = found
        for attempt in (1, 2):  # fresh connection per match; if it still drops mid-write, retry once
            conn = connect()
            try:
                with conn, conn.cursor() as cur:  # one transaction per match
                    for espn_id, ours in ((eh, home), (ea, away)):
                        team_link[espn_id] = ours
                        link(cur, "team", ours, espn_id)  # no-op if already linked
                    incidents, diffs, pa = load_match(cur, row, ev, {eh: home, ea: away}, raw_espn, raw_pl)
                conn.close()
                break
            except (psycopg2.OperationalError, psycopg2.InterfaceError) as e:
                print(f"{mid}: connection dropped (attempt {attempt}): {str(e).splitlines()[0]}", flush=True)
                if attempt == 2:
                    raise
        types.update(r["type"] for r in incidents)
        var_seen.update(r["var_outcome"] for r in incidents if r["type"] == "var_decision")
        if diffs:
            mismatched.append((mid, diffs))
        player_agree[0] += pa[0]
        player_agree[1] += pa[1]
    conn.close()
    print(f"{args.season}: ESPN loaded {len(matches) - len(missing)} matches; no ESPN event for {len(missing)}")
    print("incidents by type:", dict(types))
    print("VAR outcomes seen:", dict(var_seen))
    print(f"foul count mismatches vs PL site: {len(mismatched)} matches", mismatched[:5])
    a, n = player_agree
    rate = a / n if n else 0
    print(f"{'PASS' if rate >= 0.99 else 'WARN'}  player fouls vs ESPN's player stat: {rate:.1%} of {n} agree "
          f"(with or without handballs; limit 99%)")


if __name__ == "__main__":
    main()
