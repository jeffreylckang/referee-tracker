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
- **Banner color:** navy with white text. The second bar stays light.
- **Selected tab:** bold with an underline, white on the navy banner and red on the light bar.
- **Second bar under it:** the league's four sections. Clicking a league opens Matchday.
- **Home page:** sits above all leagues.
- **Donate:** a short line with a button under it, at the bottom of every page (Buy Me a Coffee). The button is white with a `#B8A985` outline and navy text; the whole button is clickable and reacts on hover, with no text underline. The line is Barlow light in soft grey-blue `#4F6080`: "This site is free to use. Please consider supporting to help keep it running!"
- **Referees section:** has the referee search and a sortable table (see below).
- **Referee, team and player pages:** one shared layout per type, filled with data.
- **Page titles:**
  - Matchday: "EPL Matchday Foul Statistics"
  - Referees: "EPL Referee Statistics"
  - Teams: "EPL Team Foul Statistics"
  - Players: "EPL Player Foul Statistics"
- **No match pages.**

## Home page

Search-led layout, top to bottom:
1. Title and a two-sentence description
2. Search box (referees, teams, players)
3. League cards (EPL; NBA and NFL "coming soon")
4. Season leaderboard snapshot: top 3 strictest and top 3 most lenient referees

Not included: upcoming referee appointments, stat of the week.

## Matchday page

- **Role:** a summary hub for who is playing and who is refereeing. The deeper stats, such as how a referee calls one team, live on the Referees and Teams pages.
- Shows the current matchday. Heading is centered with arrows on either side: `‹ Matchday 17 · 19–21 Dec 2026 ›`
- **Reads top to bottom:** big title first (Oswald, 46px; 32px on phones), then the matchday line (Barlow, 20px), the icon key, the boxes
- **Arrows:** chevron icons inside light circles, not text
- Boxes in kickoff order, 5 per row on a laptop (flexible, to revisit in the real theme), stacked vertically on mobile
- Icon key in one row above the grid, 14px: Fouls, Yellow cards, Red cards, "Penalties won/given away", "VAR decisions, for/against"
- No live data. The site updates once a day.

**Match box**
- Short team names, stacked rows (home on top), score on the right, no crests
- Stats per team, as icons: fouls, yellows, reds, penalties, VAR (for and against)
- **Fouls** include the ones that gave away a penalty, and dangerous play. Handballs are not counted. Same on every page
- **Team names and scores:** Barlow, bold, 16px, dark gray `#444444`, so they look different from the navy page title. Stats and referee stay navy
- **Spacing:** smaller boxes after the first draft (14px padding, 13px between the two teams), replacing "roomy"
- **VAR for/against:** "for" = VAR changed a call in that team's favor, "against" = changed against them. Checks that didn't change the call aren't counted. Shown as `1/0`
- **Penalties:** awarded to the team / given away by the team, shown as `1/0`, like VAR
- **Icons, solid pictures:** whistle = fouls, card shapes = yellows and reds, goal with a ball = penalties, screen = VAR
- **Outline:** thin soft tan (`#CFC8B8`), with a lighter tan line (`#DDD6C6`) above the referee
- Zeros look the same as other numbers, not faded
- Bottom line: `Ref: Michael Oliver`
- Summary only. The referee and team names link to their pages.
- Unplayed: kickoff time and referee, no stats
- No status marker such as "FT"
- **Postponed:** stays in its original matchday, with a small tan label "Postponed" (`#E4D9C0`, navy text) above the team names. The bottom line reads "New date to come", then "Now Tue 2 Feb" once a date is set. No stats until it's played

## Referees page (the section's landing page)

Top to bottom:
1. Title
2. Short instructions: "Search by referee, season, or both. Click a column to sort the table."
3. Search box, which opens that referee's page
4. Table of all referees

- Sorting the table is how visitors compare referees, without leaving the page. No side-by-side compare tool for now.
- Clicking a name in the table also opens that referee's page.
- **The table lists everyone who refereed in the selected seasons,** with their numbers from those seasons only. Search finds everyone.
- **Season filter:** the same from–to range as the other pages.
- **"This season" and "All seasons" are preset buttons for the season filter:** the first sets it to this season, the second sets it to every season since 2014-15. They save picking the seasons by hand. **The page opens on All seasons.**
- **Search row, left to right:** search box, from–to seasons, the word "OR", This season, All seasons, magnifying glass.
- **Right above the table:** the home/away filter on the left and the averages/totals/median switch on the right. They must look clearly different, because they are different kinds of control.
  - **Filter:** "Show:" then plain words (All, Home, Away). The selected word is bold on a soft tan highlight (`#E4D9C0`), the others gray. It changes the table right away
    - A "?" after "Away": "Home shows only calls against the home team. Away shows only calls against the away team. For VAR, this means changes that went against that team."
    - All = Home + Away. "vs average" compares with the league average for the same choice
  - **Switch:** joined buttons, the selected one navy
- **Search and seasons work alone or together:**
  - Referee only: opens that referee's page with all seasons.
  - Referee + seasons: opens that referee's page with those seasons already selected.
  - Seasons only: stays on this page and filters the table.
- **Search button:** the name and seasons can be filled in any order; nothing happens until Search is clicked. This includes the two preset buttons, which only set the seasons. The button is a magnifying glass icon at the end of the row, after the seasons.
- **Name suggestions** appear while typing. Clicking one only fills in the box; the magnifying glass still does the search.
- **No match:** a short message under the search box, and the visitor stays on the page: "No referee found. Check the spelling, or pick one from the table below."
- **Selected seasons carry over** to the referee's page, whether the visitor searches for the referee or clicks their name in the table.
- **Default sort:** most matches first.
- **First 20 referees show,** then "Show more ↓" under the table (plain text with an arrow, no button box) shows the rest. Sorting always uses everyone. A new search goes back to 20. The "Faded rows…" line only appears when a faded row is showing.
- **Rows:** thin lines between them; a row turns white on hover. No alternating shades.
- **All number columns are centered** under their headings, with the "?" and any small gray number to the right. Referee names stay on the left.
- **SD on the Fouls column only,** in small gray text next to the average: `20.4 ±5.0`. Not shown on Total or Median, or for referees with 1 match. The average is centered under the word "Fouls", with the ± to its right.
- **Same 5-match rule as the other tables:** referees with fewer than 5 matches are faded and stay below the others when sorting.
- **Line under the table** (approved wording): "Faded rows have fewer than 5 matches, so their averages are less reliable."
- **Columns, in order (12):** Referee, Matches, Fouls, Fouls per yellow, Yellow Cards, xY, Yellows vs average, Red Cards, Reds vs average, Penalties, VAR (on-field), VAR (official).
- **Fouls per yellow** is also a column: fouls called for each yellow card shown. Lower means they reach for a card sooner.
- **xY covers all yellows** and shows as a plain number, so it compares directly with the Yellows column (Oliver: 3.39 yellows, 3.65 xY). It adds two parts: the nine-factor chance for each foul, plus the league average of other yellows per match that season (dissent, time-wasting and so on).
- **A second yellow counts as both a yellow and a red,** everywhere on the site and in xY.
- **Home/away is a filter,** so every stat can be split by calls against the home team and calls against the away team. It appears on both the main referee table and each referee's page.
- **Two VAR columns, one per role, each sortable:** calls changed in matches they refereed on the field, and calls changed in matches they worked as the VAR official.
- **VAR (official) shows its own match count** in small, light text next to the number, e.g. `0.31 (122)`, because the Matches column only counts on-field matches.
- **"?" beside the column names:** hover or tap to see the definition. The definitions are not repeated under the table. "Average" changes to "Total" or "Median" with the switch:
  > **Fouls per yellow:** Average number of fouls called for each yellow card shown. A lower number means a higher rate of booking.
  > **Fouls:** Average number of fouls this referee called per match. The ± number is the standard deviation: how much it changes from match to match. A lower ± means more consistent.
  > **Yellow Cards:** Average number of yellow cards this referee showed per match.
  > **xY:** Expected yellow cards: how many yellow cards this referee was expected to show per match, based on the fouls in their matches. If their Yellow Cards number is higher than xY, they are stricter than expected. If it is lower, they are more lenient.
  > **Yellows vs average, Reds vs average:** Compared with the league average in the same seasons. +10% means 10% more cards than average.
  > **Red Cards:** Average number of red cards this referee showed per match.
  > **Penalties:** Average number of penalties this referee gave per match.
  > **VAR (on-field):** Average number of decisions VAR changed per match when this person was the referee.
  > **VAR (official):** Average number of decisions VAR changed per match when this person was the video assistant referee. The number in brackets is the number of matches they served as the VAR off-field referee.
- **Second line under the table:** "Both VAR columns cover matches since 2019-20, when VAR began, and include goals ruled out for offside."
- The second-yellow rule goes on Methodology, not on this page.

## Referee, team and player pages

| Page | Sections |
|---|---|
| Referee | Season stats, by team, by player |
| Team | By referee, season stats, by player |
| Player | By referee, season stats, foul types, opponents |

All seasons by default, with a from–to season range to narrow it.

- By-team, by-player and by-referee tables include a **Matches** column, so visitors can see the sample size. No list of individual matches.
- The same pairing shows the same numbers on both pages (Oliver's Arsenal row = Arsenal's Oliver row).
- **Numbers:** tables open on per-match averages, with a switch for totals and median. Standard deviation (SD) sits next to the average in smaller, lighter text: `22.0 ±5.7`. The median view shows real medians everywhere, including the zeros for red cards and penalties.
- **Small samples:** rows with fewer than 5 matches are faded and stay below the others when sorting.

## Theme

| Part | Decision |
|---|---|
| Primary colors | Navy `#1A3A6B`, red `#B3261E` (accent anywhere) |
| Secondary color | Green `#23955A` |
| Background | Cooler cream `#F1ECE0`, cards `#F9F7F1` |
| Yellow cards | Bright yellow `#FFD60A` |
| Red cards | Bright red `#E5252A` |
| Fonts | Oswald for headings, Barlow for text |
| Heading case | Normal case |
| Corners | Rounded |
| Box edges | Thin outline |
| Spacing | Balanced |
| Mode | Light only |
| Icons | Solid shapes (pictures, see the match box) |

## Data notes the site must show

- Referee taken from ESPN when the Premier League site lists none
- Foul totals: the Premier League site is official, and ESPN's itemized count can be off by 1
- Matches with no ESPN play-by-play use ESPN's player foul stat

## Still to discuss

Nothing here is decided. Work through it one item at a time.

**Tables (all pages)**
- [ ] Whether the "Faded rows…" line also goes under the other tables
- [ ] Columns in the other tables (by team, by player, by referee, season stats), and their order
- [ ] What SD shows for rows with only 1 match (it can't be calculated)
- [ ] What "fouls for and against" a team or player means, and how it's labeled
- [ ] Default sort for the other tables; how the sorted column is shown
- [ ] How many rows show at once (all, pages, or "show more")
- [ ] Row look: lines, alternating shades, hover, row height
- [ ] Whether to show a league average to compare against

**Referees page**
- [ ] HTML draft: `docs/drafts/referees.html` (real numbers since 2014-15). Review and iterate
- [ ] Placeholders in the draft to decide: selected button look (navy), sorted column (bold, arrow, red underline), switch on the right, decimals, name column stays put on phones while the rest scrolls sideways
- [ ] Total and Median views: "Fouls per yellow" and the two "vs average" columns stay the same in all three views in the draft
- [ ] VAR columns: final column names
- [ ] "?" definitions: confirm the Yellow Cards and xY wording; look of the "?" and its pop-up (draft: small circle, navy pop-up)
- [ ] Home/away filter: "All" in the draft instead of "Total", because "Total" is already in the averages switch (not confirmed)
- [ ] More statistics for the Referees and Teams pages (the user wants more; this is a stats site)
  - Chosen: penalties for and against (also split home/away), win % with that referee
  - Dropped: matches with 5+ yellows (5 is arbitrary). Wanted instead: a fair measure of how card-happy a referee is
  - Chosen: penalty balance = penalties for minus against (not a ratio, which breaks at 0)
  - Chosen: yellow card rating and red card rating, compared with the league average from the same seasons
  - Suggested, not confirmed: second-yellow rate (second yellows per 100 fouls by players already on a yellow)
  - Chosen: penalties by time band for each referee, in three bands (first half, 46–80, 81+). Shows the difference from the league average in each band, not the raw counts
  - Chosen: "Goal difference with referee" = a team's average goal difference with this referee, next to their average with all other referees. No opponent or home adjustment; the home/away filter covers home advantage. Short note that top referees often get the bigger matches (wording to approve)
  - Chosen: expected yellows (xY) = the chance of a yellow for each foul, added up, plus the league average of other yellows. Calculated with a logistic regression. Factors are listed on Methodology
    - **Nine factors:** time (5-minute bands), location (pitch zone), already on a yellow, fouling player's history, fouled player's history, fouling player's position, fouled player's position, score, season
    - **History** = how often that player's fouls (or fouls on them) got a yellow in other seasons. Needs 50+ fouls, otherwise the league average is used
    - **Left out on purpose:** the referee (that's who we measure) and home/away (it would hide home bias)
    - **Tested and dropped (little or no gain):** fouls so far, times fouled, team's booking rate, evening, midweek, late season, Big Six match, rivalry, just conceded, starter or substitute
    - **Not usable:** ESPN's exact foul coordinates look unreliable before 2026-27. How bad the tackle was isn't in our data
    - **Needs:** goal times in the database (for score), and yellows matched to their foul (about 94% match by player and time)

**One referee's page**
- [ ] What's at the top (name, matches, seasons active, headline numbers)
- [ ] Order of the sections, and whether they're stacked or in tabs
- [ ] Tables only, or charts too
- [ ] Where the season range filter sits

**Teams page and one team's page**
- [ ] Teams landing page: table, cards, or list; current clubs only or all since 2014-15
- [ ] Top of a team's page, section order

**Players page and one player's page**
- [ ] Players landing page: search only, or a table too
- [ ] Top of a player's page, section order
- [ ] How foul types and opponents are shown

**Home page**
- [ ] Site name, logo, description wording
- [ ] League card contents; what a "coming soon" card does when clicked
- [ ] Leaderboard: what "strictest" and "most lenient" are measured by
- [ ] Search box wording and behavior

**Matchday page**
- [ ] HTML draft: `docs/drafts/matchday.html` (real Matchday 16 numbers). Review and iterate
- [ ] Boxes per row; box hover
- [ ] What shows for the referee when none is announced

**Banner, footer and other pages**
- [ ] Banner: logo position, whether it stays visible when scrolling
- [ ] How NBA and NFL tabs look before they exist
- [ ] Footer contents besides the Donate line and button
- [ ] About and Methodology contents
- [ ] Contact: email link or form
- [ ] Where the data notes appear: beside the numbers, on Methodology, or both
- [ ] "Page not found" page

**Theme details**
- [ ] Exact font sizes, spacing values, corner radius, outline color
- [ ] Body text color, link look, button look, hover and keyboard-focus look

**Mobile**
- [ ] Banner and tabs on a small screen
- [ ] How wide tables work on a phone

**Data and hosting**
- [ ] Referees aren't stored for unplayed matches. Check whether the Premier League site publishes them before kickoff.
- [ ] Hosting, once the pages are designed
