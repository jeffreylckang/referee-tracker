---
name: load-epl-season
description: Load one Premier League season into the Neon database (PL site, then ESPN), run the season checks, and handle failures. Use when backfilling a past EPL season, reloading one after a parser fix, or checking a season's data quality.
---

# Load an EPL season

Loads one season (e.g. `2019-20`) into the `epl` tables in Neon, then verifies it. It is safe to re-run: rows are updated, not duplicated, and incidents are rebuilt per match.

Before changing any table, read `.claude/schemas/epl/` and `.claude/schemas/README.md` (sources, matching rules, sampling rule).

## Steps

1. **Confirm the season with the user.** Data starts at `2014-15`. 2013-14 was dropped by decision: about 29% of ESPN's commentary labels sit on the wrong line that season (0.1% in later seasons). Earlier seasons are out of scope.
2. **Load the PL site (anchor)**, testing on 3 matches first:
   ```bash
   python3 src/epl/pl_site.py --season <season> --limit 3
   python3 src/epl/pl_site.py --season <season>
   ```
   Fills teams, matches, officials, match_officials, players and appearances. Run the full season in the background (it takes about 15+ minutes).
3. **Load ESPN**, again testing on 3 matches first:
   ```bash
   python3 src/epl/espn.py --season <season> --limit 3
   python3 src/epl/espn.py --season <season>
   ```
   Fills incidents and the foul counts in appearances, and cross-checks team fouls against the PL site. Its summary prints incident types, VAR outcomes and foul mismatches.
4. **Run the checks:**
   ```bash
   python3 src/epl/check_season.py --season <season>
   ```
   The last line reads PASS, WARN or FAIL.
5. **Report to the user** in a few lines: counts, the check result, and anything new. Commit nothing without showing the message first.

Raw responses are saved in `data/raw/epl/<season>/` (gitignored). After a parser fix, re-run a step and it re-parses from disk with no re-download. To force a fresh download, delete that season's raw folder.

## Daily mode (current season)

```bash
python3 src/epl/pl_site.py --recent
python3 src/epl/espn.py --recent
python3 src/epl/check_season.py --season <current season>
```

`--recent` defaults to the current season (July–June). It re-downloads the fixture lists and refreshes unplayed matches (status, kickoff time). It loads only finished matches not yet loaded, plus anything played in the last 3 days (`RECHECK_DAYS`), with fresh downloads, since sources sometimes correct a match a day or two later. On a day with no matches it refreshes the fixtures and exits. Unplayed matches count as scheduled, so the season checks pass mid-season; they only look at finished matches for everything else.

## What the checks mean (baseline: 2024-25, all PASS)

| Check | Expect | If it fails |
|---|---|---|
| matches | 380 | PL site matchweek listing changed. Inspect `data/raw/.../pl_site/matchweek_*.json` |
| 38 per team | all 20 | Postponed or abandoned match, or a team ID changed |
| referee on every match | 0 missing | If the PL site omits the referee, `espn.py` uses ESPN's (`source = 'espn'`, exact name match, else `needs_review`). Still missing after ESPN = FAIL |
| roles | 6 per match from 2019-20 | Before 2019-20 there is no VAR or Assistant VAR, and early seasons may lack assistants. Expected, not a bug |
| ESPN event found | all finished | Kickoff or score differs between sources. See `needs_review` (entity `match`) |
| every decision has team + player | all linked | A new name or team variant. Check the `needs_review` player rows and extend `Match.player` / `Match.team` in `espn.py` |
| team fouls vs PL site | ≥95% within ±1 | The PL total is official. ±1 is accepted, stays in `needs_review`, and gets a note on the site. Many 2+ differences means a commentary format changed, so sample it |
| player fouls | all filled; `espn.py` summary ≥99% vs ESPN's player stat | Player fouls are counted from incidents. ESPN's stat counted handballs in 2019-20, not from 2021-22, and mixed in 2020-21, so the cross-check accepts either. Below 99% means commentary lines are being missed, so sample them |
| VAR outcomes | all known | A new wording. Add it to `var_outcome()` in `espn.py` and to the known list in `check_season.py` |

## Known formats and quirks (keep this list updated)

- One foul usually appears as 2 commentary entries with the same `play.id`. They're merged.
- Penalty fouls and dangerous play are typed `Foul`; the text decides. A penalty for a foul is stored once, as a penalty.
- Penalty outcome play types: `Penalty - Scored`, `- Saved`, `- Missed`, `- Hit Woodwork` (stored as missed; first seen in 2023-24). An unknown `Penalty - …` type stops the run on purpose.
- A second yellow is typed `Red Card`, with the text "Second yellow card to…".
- Offside `participants` name the wrong player (often the passer). Use the text. 2023-24 also has "X tries a through ball, but Y is caught offside" (445 lines).
- Up to 2016-17 the PL site calls assistants `Lineman#1` / `Lineman#2`. They map to Assistant Referee 1/2; `role_raw` keeps the original label.
- A few 2015-16 matches have no ESPN play-by-play (no commentary, or only a journalist's live blog). They get no itemized decisions; player fouls come from ESPN's player stat with `appearances.fouls_source = 'espn_stat'`, and the website notes it (by decision). The check shows these as WARN.
- The PL site rarely gives a placeholder position ("Starter", or "Substitute" as a bench player's position). It's stored as unknown; the player keeps his position from other matches.
- The PL site occasionally gives no formation (seen once, 2015-16). Starters are then the players whose position isn't "Substitute".
- ESPN's kickoff time can be wrong (17 late-season 2015-16 matches, placeholders like 14:00). If no event has the same kickoff, the same date + score is accepted only when both ESPN teams are already linked to ours.
- The PL site can list a role twice when an injured official is replaced by the fourth official (West Ham v Arsenal, Jan 2019). The person who isn't also listed in another role is kept, i.e. the one originally appointed (by decision).
- Two matches can kick off at the same time with the same score. Team links learned from other seasons break the tie; a newly promoted team may be unlinked, which is fine as long as no link contradicts the candidate.
- ESPN occasionally types a saved shot as `Offside` (2 in 2021-22, checked by hand: no offside). Lines typed Offside without the word "offside" are skipped.
- VAR lines come under about 10 labels, all starting "VAR -" (plus "Deleted After Review"). The text ("VAR Decision: …") is the final decision. From 2022-23 the label says whether the on-field call was *cancelled* or *confirmed*. Older labels name the on-field call itself ("VAR - Goal Awarded" + "No Goal" = goal overturned). Outcomes are `goal_overturned` / `goal_awarded` / `penalty_awarded` / `penalty_cancelled` / `red_card_given` / `red_card_cancelled` / `card_upgraded` when VAR changed the call, and `*_confirmed` when it didn't. "VAR Checking:" lines are not decisions and are skipped. A few "VAR Decision" lines have no play; they are kept.
- ESPN occasionally types an ordinary line as VAR (a "Foul by…", an own goal). Only "VAR Decision…" / "GOAL OVERTURNED…" text counts as VAR.
- A `Handball` play can carry only "Y wins a free kick" (2022-23, once): stored with the other team as offender, no offending player, so it stays in needs_review.
- Neon drops connections after a few hundred transactions: loaders open a fresh connection per match, download before writing, and retry a match once (2022-23 run: 4 retries, all recovered).
- Downloads from both sites sometimes time out or get reset: each download is tried 3 times, 5–10 s apart. If a run still stops, re-run it; saved downloads are reused.
- The PL site sometimes omits the referee (8 matches in 2022-23) while listing the rest of the crew.
- Re-runs clear a match's open ESPN review items first, so `needs_review` reflects the latest run only.
- Text-only lines (no `play`): handball penalties ("Penalty conceded… hand ball"), dives ("deems it simulation"), and some "Foul by" + "wins a free kick" pairs.
- The PL site's `fkFoulLost` counts handballs as fouls. ESPN's per-player `foulsCommitted` does not.
- "Penalty conceded by" lines can be tied to a save or blocked-pass play instead of a foul (mostly handballs). One penalty can also be split into "Penalty <team>" and "Penalty conceded by" plays, in either order; they're merged.
- "VAR Decision: No Goal" names no team in the text, but ESPN's play tag is the scoring team (matched the scorer in all 307 checkable cases). Stored as `var_team_id`. A few old "Goal" confirmations have no tag.
- Name variants: "Savinho" vs "Sávio", "Marcus Harness" vs "Marcus Myers-Harness", "Bournemouth" vs "AFC Bournemouth", "&" vs "and".
- The PL site has about 54 cards per season with no player (likely staff). Ignored by decision.
- Pitch x/y coordinates exist in ESPN but are not stored, by decision.

## When something unexpected shows up

1. **Sample before changing code** (README sampling rule): find the raw lines, check whether they're new, and count them.
2. **Show the user what you found** and propose a fix. Schema changes need their approval.
3. Fix it, re-run from raw copies, and re-run the checks.
4. **Add the new quirk to the list above,** so the next season knows about it.

If a source stops responding or changes shape, follow "When a source breaks" in `.claude/schemas/README.md`.
