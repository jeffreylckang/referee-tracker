# Site Design Decisions

Every decision here was made or approved by the user, who is the UX designer. Anything not listed is undecided: ask, don't assume.

**Process:** site map → each page's purpose and layout → general theme → element details.

## Visitors

- A fan after a match: who refereed, and are they always like this?
- A fan before a match, looking at stats
- A fan who thinks a referee treats their club unfairly
- A stats person or journalist
- A fantasy or betting player

## Site structure

```
LOGO   [EPL] NBA NFL            About  Methodology  Contact
  Matchday | Referees | Teams | Players
```

- **Top banner on every page:** league tabs, with About, Methodology and Contact on the right.
- **Second bar under it:** the league's four sections. Clicking a league opens Matchday.
- **Home page:** sits above all leagues.
- **Donate:** a button or banner at the bottom of every page (Buy Me a Coffee).
- **Referees section:** has the referee list and search. Comparing referees side by side is possible but not the main focus.
- **Referee, team and player pages:** one shared layout per type, filled with data.
- **No match pages.**

## Home page

Search-led layout, top to bottom:
1. Title and a two-sentence description
2. Search box (referees, teams, players)
3. League cards (EPL; NBA and NFL "coming soon")
4. Season leaderboard snapshot: top 3 strictest and top 3 most lenient referees

Not included: upcoming referee appointments, stat of the week.

## Matchday page

- Shows the current matchday. Heading is centered with arrows on either side: `‹ Matchday 17 · 19–21 Dec 2026 ›`
- Boxes in kickoff order, 5 per row on a laptop (flexible, to revisit in the real theme), stacked vertically on mobile
- Icon key in one row above the grid
- No live data. The site updates once a day.

**Match box**
- Short team names, stacked rows (home on top), score on the right, no crests
- Stats per team, as icons: fouls, yellows, reds, penalties, VAR (for and against)
- Bottom line: `Ref: Michael Oliver`
- Summary only. The referee and team names link to their pages.
- Unplayed: kickoff time and referee, no stats
- No status marker such as "FT"

## Referee, team and player pages

| Page | Sections |
|---|---|
| Referee | Season stats, by team, by player |
| Team | By referee, season stats, by player |
| Player | By referee, season stats, foul types, opponents |

All seasons by default, with a from–to season range to narrow it.

## Theme

| Part | Decision |
|---|---|
| Primary colors | Navy `#1A3A6B`, red `#B3261E` (accent anywhere) |
| Secondary color | Green `#23955A` |
| Background | Cooler cream `#F1ECE0`, cards `#F9F7F1` |
| Red cards | A different, brighter red (shade to be picked) |
| Fonts | Oswald for headings, Barlow for text |
| Heading case | Normal case |
| Corners | Rounded |
| Box edges | Thin outline |
| Spacing | Balanced |
| Mode | Light only |
| Icons | Solid shapes (trying it; confirm in a real match box) |

## Data notes the site must show

- Referee taken from ESPN when the Premier League site lists none
- Foul totals: the Premier League site is official, and ESPN's itemized count can be off by 1
- Matches with no ESPN play-by-play use ESPN's player foul stat

## Still open

- Site name, logo and description wording
- Footer contents; what goes on About, Methodology and Contact
- Layouts of the Referees, Teams and Players sections and of each referee, team and player page
- Leaderboard measure for "strictest" and "most lenient"
- Actual icons, exact font sizes, spacing values and corner radius
- Mobile details
- Hosting, to be picked after the pages are designed
- Data gap: referees aren't stored for unplayed matches. Check whether the Premier League site publishes them before kickoff.
