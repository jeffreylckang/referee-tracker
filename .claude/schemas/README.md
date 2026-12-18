# Schema Contracts

These files are the **primary source of truth** for all data shapes in this project.

## Rule
Before writing any code that reads or writes data, check the relevant schema here first. If a field is not in the schema, it does not exist as far as the system is concerned.

Each league has its own folder and its own tables (in the database, its own Postgres schema, e.g. `epl.matches`). Leagues don't share tables.

## EPL (`epl/`) — active

Premier League matches only (no cups), 2014-15 season onward. 2013-14 was dropped (Dec 2026): about 29% of ESPN's commentary labels sit on the wrong line that season.

| Schema | Description |
|---|---|
| `matches` | One row per match: season, matchweek, kickoff (UTC + UK date), teams, full-time and half-time score, status |
| `teams` | One row per club |
| `players` | One row per player; team lives on appearances |
| `officials` | One row per official; IDs are ours (no source has official IDs) |
| `match_officials` | Who worked each match, by role (Referee, AR1, AR2, Fourth, VAR, Assistant VAR) |
| `appearances` | One row per player per match: team, position, shirt, minutes, fouls committed/suffered, cards |
| `incidents` | One row per referee decision: foul, handball, card, penalty, VAR decision, offside, dive, dangerous play — the central entity |
| `source_ids` | Each source's IDs and spellings mapped to ours |
| `merges` | Duplicate IDs merged into one canonical record |
| `needs_review` | Anything that couldn't be matched or verified |

```
Match ──worked by──> Official (via match_officials, with role)
Player ──appeared in──> Match (via appearances, with team)
Incident ──occurred in──> Match; offender ──> Player/Team; fouled ──> Player/Team
Referee of an incident = the match's official with role 'Referee'
```

**Sources** (both reachable from the cloud; no home collector needed). football-data.co.uk was considered and dropped (Dec 2026): the PL site already gives team foul totals for cross-checks.

| Source | Provides | Coverage |
|---|---|---|
| Premier League site (`sdp-prem-prod.premier-league-prod.pulselive.com/api`, undocumented) | **Anchor.** Matches, teams, players, lineups, subs, cards, full officiating crew, team foul totals | 2008-09+ (assistants ~2015+, VAR 2019-20+) |
| ESPN (`site.api.espn.com/.../soccer/eng.1`, unofficial) | Commentary → incidents (fouler + fouled per foul, penalties, VAR, etc.); per-player fouls committed/suffered | Full commentary 2014-15+ (a few matches have none) |

**When a source breaks** (both are undocumented and can change without notice; the PL site has already moved once, from `footballapi.pulselive.com` to `sdp-prem-prod...`):
1. Look at the saved raw response and the error (status code, changed field names).
2. Open premierleague.com (or espn.com) in a browser and watch its network requests to find the new endpoint or shape. That is how at least one project below found the current one.
3. Check the watch list for recent commits or issues that already fixed it: `Durvishsing16/pl-predictor`, `DSPRO1/epl-match-outcome-predictor`, `Paradox-A/premier-league-tracker`, `HarshP132/PL-game-stat` (falls back to ESPN). Older libraries (`ghurone/premier-league-data`, `premier_league_api`) still use the retired domain, so they're useful for history only.
4. Fix, then re-parse from raw copies where possible; record what changed here.

## NBA (`nba/`) — on hold

Original 2025-26 schemas, kept for when NBA work resumes. They will need the same review as EPL (separate tables, matching rules, sampling). Since 2026-06-16 the NBA CDN blocks cloud servers, so NBA collection needs a home collector.

| Schema | Description |
|---|---|
| `foul_event` | One record per foul call, with `official_id` (calling referee) and fouled player |
| `referee` | One record per referee |
| `player` | One record per player |
| `game` | One record per game |

Source: NBA CDN (`cdn.nba.com/static/json/liveData/playbyplay/...` and `.../boxscore/...`), which needs a Firefox User-Agent + nba.com Referer (`src/agents/cdn.py`). `stats.nba.com` PlayByPlayV3 names the calling ref only in text (e.g. "(T.Brothers)") and has no fouled player.

## Verify Sources by Sampling Before Finalizing a Schema

Applies to every league and every new source. Don't finalize a table from docs or a single example; confirm against real data first.

1. **Sample real records before writing schema files.** Pull actual responses and list every distinct kind of record or line. Normalize names and numbers away so patterns group together.
2. **Spread samples out:** different seasons, plus unusual dates (openers, holidays, midweek, final days), plus a random sample. Format and coverage change over the years.
3. **Repeat until a round finds nothing new.** Each round should be larger or different from the last. Finalize only after a round adds no new types.
4. **Record what each round found**, including quirks (unpaired lines, truncated text, wording variants), and design a fix for each: nullable fields, cross-checks, or needs-review.
5. **Cross-check totals between sources** whenever two sources count the same thing (e.g. fouls parsed from ESPN commentary vs the PL site's team foul totals). A mismatch means something was missed.

Example (EPL, Dec 2026): 1 match → 50 recent matches (found penalties, VAR, handballs) → 42 matches across 2013-2025 (found dives, dangerous play, card reasons) → 90 matches on 15 unusual dates (only a wording variant and data quirks) → random sample.

## Identity Matching Across Sources

Each league pulls from several sources, and each source names and numbers people differently ("S Hooper" vs "Simon Hooper"). These rules keep one real person or team as one record.

1. **One anchor source per league.** Our own IDs come from the anchor; every other source is mapped to it. EPL anchor: the Premier League site.
2. **Match through the game, not the name.** Link a record from another source only by shared context:
   - Officials: same match + same role (e.g. the referee of Palace v Man Utd on 2026-12-13 in both sources).
   - Players: same match + same team + same shirt number.
   - Teams: same match date + same opponent.
3. **Store each link once** in `source_ids` (league, entity type, source, source ID → our ID). Look up existing links before trying to match again.
4. **Never guess.** Anything that can't be matched confidently goes to a needs-review list, which the Health Agent reports. A person fixes it by hand.
5. **Never group by name.** Names vary across sources and seasons; group by our ID only. (The NBA data once had one referee under 4 different IDs.)

### Known issues and fixes (all leagues)

| Issue | Example | Fix |
|---|---|---|
| Anchor source has duplicate IDs | NBA CDN gave one referee 4 IDs | A `merges` table maps a duplicate ID → the canonical ID, and every query resolves through it. Health Agent flags suspects (same cleaned name, different IDs, never in the same game together). A person approves each merge. |
| Official named only in text | stats.nba.com: "(T.Brothers)" | Candidates = that game's officials only. Match last name + first initial. Zero or multiple candidates → needs review. |
| Same teams on consecutive days | NBA back-to-backs | Use source game IDs whenever available. Otherwise match on date ±1 day + home team + away team; more than one candidate → needs review. |
| Time zones differ | PL site = UK local time, ESPN = UTC, NBA = US Eastern | Store start time in UTC. Derive each league's local date (EPL: UK, NBA/NFL: US Eastern) for display and matching. |
| Role names differ or change | NFL "Head Linesman" became "Down Judge" in 2017 | A standard role list per league. Map each source label to it and keep the original label in a raw column. |
| Officials change roles/crews | NFL crews reshuffle yearly | Role lives on the match (`match_officials`), never on the person. |
| Players change teams | Trades, loans, transfers | Team lives on each appearance/incident, never on the player. "Current team" = team of the latest appearance. |
| Shirt/jersey numbers change | Mid-season or between seasons | Match on numbers per game only, never per season. |
| Name spellings differ | "Diabaté" vs "Diabate", "L.Doncic" vs "Doncic", "Man United" vs "Manchester United" | Names never decide identity. Display name = the anchor source's full spelling (accents kept). Every source's spelling is stored as an alias in `source_ids`. A search key (lowercase, accents removed) lets "diabate" find "Diabaté". |

## Nullable Fields

Fields whose type includes `null` (e.g. `["string", "null"]`) may be empty, and downstream code must handle that. Examples: EPL `incidents.fouled_player_id` is null when a foul line is unpaired, and NBA `fouled_player_id` is null for technical fouls.
