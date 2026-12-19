# Referee Tracker — Claude Instructions

## 1. Project Overview

A public website that shows how individual referees call games, built on a cloud database that updates itself daily. No laptop cron jobs.

| League | Status |
|---|---|
| **EPL** | **Active.** 2014-15 onward is loaded in Neon (schema `epl`), and a GitHub Actions workflow adds new matches every day. |
| NBA | On hold. Since 2026-06-16 the NBA CDN blocks cloud servers, so collecting from the cloud doesn't work. To be decided after the site is live. |
| NFL | Future. |

**Current focus:** building the website on EPL data. The old 3D/node graph view is being removed.

## 2. Working Style

- Plan first, present the plan, and wait for explicit confirmation before executing.
- Work one step at a time, at most 2–3 steps ahead. Keep replies short, like a colleague.
- When there is a choice, give 2–3 options with plain pros and cons, and let the user decide.
- **UI/UX belongs to the user:** ask about every layout, color, font and placement decision, one at a time. Never design on your own.
- Check prices, limits and quotas against a current source before recommending them.
- Explain any threshold or limit you introduce.
- Prefer editing existing files. Keep solutions simple, with no extra error handling, abstractions or features.
- **Sample before confirming:** check real source data before finalizing any schema or parser rule (see `.claude/schemas/README.md`).

**Commits**
- Show the commit message and get approval before committing.
- No `Co-Authored-By` line.
- One change per commit.
- Never commit `.DS_Store` or `data/`.

**Secrets**
- The Neon connection string lives only in `.env` (gitignored) and in the `DATABASE_URL` GitHub secret.
- Never print it, and never ask the user to paste it.

## 3. EPL Pipeline

| Piece | What it does |
|---|---|
| `src/epl/pl_site.py` | **Anchor source** (Premier League site API, undocumented): matches, teams, players, lineups, officials, team foul totals |
| `src/epl/espn.py` | ESPN commentary → `incidents` (each referee decision), player foul counts, VAR outcomes |
| `src/epl/check_season.py` | Season checks: PASS / WARN / FAIL |
| `db/epl/*.sql` | Migrations, applied in order |
| `.github/workflows/epl-daily.yml` | Runs daily at 06:00 UTC: both loaders with `--recent`, then the season checks. It also re-enables itself so GitHub doesn't switch the schedule off after 60 days of inactivity. |
| `/load-epl-season` skill | How to backfill or reload one season, plus the list of known source quirks |

- Raw responses are cached in `data/raw/epl/<season>/`, so a parser fix can re-parse without re-downloading.
- Anything that can't be matched goes to `epl.needs_review`, not to an error.

## 4. Key References

| What | Where |
|---|---|
| Schema contracts (source of truth for all data shapes), sources, "when a source breaks" | `.claude/schemas/` |
| Backfill/reload steps and known source quirks | `.claude/skills/load-epl-season/SKILL.md` |
| Project setup template (reusable for future projects) | `Setup_Structure.md` |

> Before writing any code that reads or writes data, check the relevant schema in `.claude/schemas/` first.

**Legacy (NBA, not maintained):**
- `src/agents/`, `src/api/` and `scripts/` hold the old NBA pipeline and API.
- `frontend/` is the old React site, including `GraphView`.
- `docs/architecture.md`, `HOW_IT_WORKS.md` and `.claude/prompts/` describe that old setup.
- Don't treat any of these as the current design.
