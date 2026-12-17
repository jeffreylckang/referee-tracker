"""
Checks for one loaded EPL season. Prints PASS / WARN / FAIL per check.

Run after pl_site.py and espn.py:
    python3 src/epl/check_season.py --season 2024-25
"""
import argparse

from db import connect

# Thresholds learned from 2024-25 (see .claude/skills/load-epl-season/SKILL.md)
FOUL_MISMATCH_MAX = 0.05     # share of matches whose team fouls differ from the PL site by 2+
PLAYER_FOUL_MIN = 0.99       # share of appearances where parsed fouls == ESPN's own count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", required=True)
    s = ap.parse_args().season
    cur = connect().cursor()

    def one(sql):
        cur.execute(sql, {"s": s})
        return cur.fetchone()

    def rows(sql):
        cur.execute(sql, {"s": s})
        return cur.fetchall()

    worst = "PASS"

    def report(level, name, detail):
        nonlocal worst
        order = ["PASS", "WARN", "FAIL"]
        worst = max(worst, level, key=order.index)
        print(f"{level:4}  {name}: {detail}")

    m = "match_id IN (SELECT match_id FROM epl.matches WHERE season = %(s)s)"

    # --- PL site ---
    total, finished = one("SELECT count(*), count(*) FILTER (WHERE status = 'finished') FROM epl.matches WHERE season = %(s)s")
    report("PASS" if total == 380 else "FAIL", "matches", f"{total} in season, {finished} finished")

    bad_teams = rows("""SELECT t.short_name, count(*) FROM epl.matches x JOIN epl.teams t ON t.team_id IN (x.home_team_id, x.away_team_id)
                        WHERE x.season = %(s)s GROUP BY 1 HAVING count(*) <> 38""")
    report("PASS" if not bad_teams else "FAIL", "38 matches per team", bad_teams or "all 20 teams")

    roles = rows(f"SELECT role, count(*) FROM epl.match_officials WHERE {m} GROUP BY 1 ORDER BY 1")
    no_ref = one(f"SELECT count(*) FROM epl.matches WHERE season = %(s)s AND status = 'finished' AND match_id NOT IN "
                 f"(SELECT match_id FROM epl.match_officials WHERE role = 'Referee')")[0]
    report("PASS" if no_ref == 0 else "FAIL", "referee on every finished match", f"{no_ref} missing; roles: {dict(roles)}")

    goals, ht_null = one("SELECT sum(home_score + away_score), count(*) FILTER (WHERE status = 'finished' AND home_ht_score IS NULL) "
                         "FROM epl.matches WHERE season = %(s)s")
    report("PASS" if ht_null == 0 else "WARN", "scores", f"{goals} goals; {ht_null} finished matches without a half-time score")

    no_squad = one(f"SELECT count(*) FROM epl.matches WHERE season = %(s)s AND status = 'finished' AND match_id NOT IN "
                   f"(SELECT match_id FROM epl.appearances)")[0]
    report("PASS" if no_squad == 0 else "FAIL", "squads loaded", f"{no_squad} finished matches without appearances")

    # --- ESPN ---
    linked = one(f"SELECT count(*) FROM epl.source_ids WHERE entity_type = 'match' AND source = 'espn' AND our_id IN "
                 f"(SELECT match_id FROM epl.matches WHERE season = %(s)s AND status = 'finished')")[0]
    report("PASS" if linked == finished else "FAIL", "ESPN event found", f"{linked} of {finished} finished matches")

    with_inc = one(f"SELECT count(DISTINCT match_id) FROM epl.incidents WHERE {m}")[0]
    report("PASS" if with_inc == finished else "FAIL", "incidents loaded", f"{with_inc} of {finished} matches have incidents")
    print("      by type:", dict(rows(f"SELECT type, count(*) FROM epl.incidents WHERE {m} GROUP BY 1 ORDER BY 2 DESC")))

    missing = rows(f"""SELECT type, count(*) FROM epl.incidents WHERE {m} AND type <> 'var_decision'
                       AND (offender_team_id IS NULL OR offender_player_id IS NULL) GROUP BY 1""")
    report("PASS" if not missing else "WARN", "every decision has a team and player", missing or "all linked")

    # reason reads "home fouls: ESPN commentary 10 vs PL site 11"; off by 1 is accepted (the site notes it)
    diffs = rows(f"""SELECT match_id, max(abs(substring(reason from 'commentary (\\d+)')::int
                                        - substring(reason from 'PL site (\\d+)')::int))
                     FROM epl.needs_review WHERE entity_type = 'incident_counts' AND NOT resolved AND {m} GROUP BY 1""")
    off1 = sum(1 for _, d in diffs if d == 1)
    mism = len(diffs) - off1
    share = mism / with_inc if with_inc else 0  # only matches that have ESPN incidents can be compared
    report("PASS" if share <= FOUL_MISMATCH_MAX else "WARN", "team fouls vs PL site",
           f"{with_inc - len(diffs)} of {with_inc} agree exactly, {off1} off by 1 (accepted), "
           f"{mism} off by 2+ (limit {FOUL_MISMATCH_MAX:.0%})")

    agree, n = one(f"""SELECT count(*) FILTER (WHERE a.fouls_committed = coalesce(x.n, 0)), count(*)
                       FROM epl.appearances a LEFT JOIN (
                           SELECT match_id, offender_player_id pid, count(*) n FROM epl.incidents
                           WHERE type IN ('foul', 'penalty', 'dangerous_play') GROUP BY 1, 2) x
                         ON x.match_id = a.match_id AND x.pid = a.player_id
                       WHERE a.fouls_committed IS NOT NULL AND a.{m}""")
    rate = agree / n if n else 0
    report("PASS" if rate >= PLAYER_FOUL_MIN else "WARN", "player fouls vs ESPN's own count",
           f"{rate:.1%} of {n} appearances agree (limit {PLAYER_FOUL_MIN:.0%})")

    var = dict(rows(f"SELECT var_outcome, count(*) FROM epl.incidents WHERE {m} AND type = 'var_decision' GROUP BY 1"))
    known = {"goal_overturned", "goal_awarded", "goal_confirmed", "no_goal_confirmed",
             "penalty_awarded", "penalty_cancelled", "penalty_confirmed", "no_penalty_confirmed",
             "card_upgraded", "card_confirmed", "red_card_given", "red_card_cancelled", "red_card_confirmed",
             "no_red_card_confirmed", "other_cancelled", "other_confirmed"}
    new = {k: v for k, v in var.items() if k not in known}
    report("PASS" if not new else "WARN", "VAR outcomes", f"new wordings: {new}" if new else f"{sum(var.values())}, all known")

    reviews = rows(f"SELECT entity_type, count(*) FROM epl.needs_review WHERE NOT resolved AND {m} GROUP BY 1")
    print(f"      needs_review (open): {dict(reviews) or 'none'}")
    print(f"\n{s}: {worst}")


if __name__ == "__main__":
    main()
