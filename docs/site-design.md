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
2. Short instructions: "Search for a referee, or pick seasons to change the table. Click a column to sort."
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
    - The word is "All", not "Total", because Total is already in the averages switch
    - All = Home + Away. The % compares with the league average for the same choice
  - **Switch:** joined buttons, the selected one navy
- **Seasons only change the table on this page.** Opening a referee, by search or by clicking a name, always shows every season.
  - Name only, or name + seasons: opens that referee's page. The seasons are ignored.
  - Seasons only: stays on this page and filters the table.
- **Search button:** the name and seasons can be filled in any order; nothing happens until Search is clicked. This includes the two preset buttons, which only set the seasons. The button is a magnifying glass icon at the end of the row, after the seasons.
- **Name suggestions** appear while typing. Clicking one only fills in the box; the magnifying glass still does the search.
- **No match:** a short message under the search box, and the visitor stays on the page: "No referee found. Check the spelling, or pick one from the table below."
- **Default sort:** most matches first.
- **Sorted column:** the heading is bold with an arrow and a red underline, like the selected tab.
- **On phones:** the referee's name stays in place while the other columns scroll sideways.
- **First 20 referees show,** then "Show more ↓" under the table (plain text with an arrow, no button box) shows the rest. Sorting always uses everyone. A new search goes back to 20. The "Faded rows…" line only appears when a faded row is showing.
- **Rows:** thin lines between them; a row turns white on hover. No alternating shades.
- **All number columns are centered** under their headings, with the "?" and any small gray number to the right. Referee names stay on the left.
- **No SD (±) on the Referees table or one referee's page.** It was removed because the % under each number already fills the cell
- **Same 5-match rule as the other tables:** referees with fewer than 5 matches are faded and stay below the others when sorting.
- **Line under the table** (approved wording): "Faded rows have fewer than 5 matches, so their averages are less reliable."
- **Columns, in order (10):** Referee, Matches, Fouls, Fouls per yellow, Yellow Cards, xY, Red Cards, Penalties, VAR (on-field), VAR (official). "Yellows vs average" and "Reds vs average" were removed, because the % under each number now shows it.
- **% vs league average under the number, colored like one referee's page:** ▲ or ▼, red higher, green lower, gray when not significant. Same t-test, 5% level and 10-match minimum. On Fouls, Yellow Cards, Red Cards, Penalties and both VAR columns; not on Fouls per yellow or xY (draft). It follows the chosen seasons and home/away, and shows in the Average view only
- **Color key above the table,** same as the summary box: "▲▼ % vs league average", "Significantly different" with a "?"
- **Fouls per yellow** is also a column: fouls called for each yellow card shown. Lower means they reach for a card sooner.
- **xY covers all yellows** and shows as a plain number, so it compares directly with the Yellows column (Oliver: 3.39 yellows, 3.65 xY). It adds two parts: the nine-factor chance for each foul, plus the league average of other yellows per match that season (dissent, time-wasting and so on).
- **A second yellow counts as both a yellow and a red,** everywhere on the site and in xY.
- **Home/away is a filter,** so every stat can be split by calls against the home team and calls against the away team. It appears on both the main referee table and each referee's page.
- **Two VAR columns, one per role, each sortable:** calls changed in matches they refereed on the field, and calls changed in matches they worked as the VAR official.
- **VAR (official) shows its own match count** in small, light text next to the number, e.g. `0.31 (122)`, because the Matches column only counts on-field matches.
- **"?" beside the column names:** hover or tap to see the definition. The definitions are not repeated under the table. "Average" changes to "Total" or "Median" with the switch:
  > **Fouls per yellow:** Average number of fouls called for each yellow card shown. A lower number means a higher rate of booking.
  > **Fouls:** Average number of fouls this referee called per match.
  > **Yellow Cards:** Average number of yellow cards this referee showed per match.
  > **xY:** Expected yellow cards: how many yellow cards this referee was expected to show per match, based on the fouls in their matches. If their Yellow Cards number is higher than xY, they are stricter than expected. If it is lower, they are more lenient.
  > **Red Cards:** Average number of red cards this referee showed per match.
  > **Penalties:** Average number of penalties this referee gave per match.
  > **VAR (on-field):** Average number of decisions VAR changed per match when this person was the referee.
  > **VAR (official):** Average number of decisions VAR changed per match when this person was the video assistant referee. The number in brackets is the number of matches they served as the VAR off-field referee.
- **Second line under the table:** "Both VAR columns cover matches since 2019-20, when VAR began, and include goals ruled out for offside."
- The second-yellow rule goes on Methodology, not on this page.

## Referee, team and player pages

| Page | Sections |
|---|---|
| Referee | By team, by player (two tabs) |
| Team | By referee, season stats, by player |
| Player | By referee, season stats, foul types, opponents |

**Referee page: no season filter,** it always covers every season since 2014-15. Team and player pages: a from–to range was planned; check with the user whether it stays.

- By-team, by-player and by-referee tables include a **Matches** column, so visitors can see the sample size. No list of individual matches.
- The same pairing shows the same numbers on both pages (Oliver's Arsenal row = Arsenal's Oliver row).
- **Numbers:** tables open on per-match averages, with a switch for totals and median. Standard deviation (SD) was planned next to the average, but it's been dropped from the referee pages; check with the user before using it on the team and player pages. The median view shows real medians everywhere, including the zeros for red cards and penalties.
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
- [ ] What "fouls for and against" a team or player means, and how it's labeled
- [ ] Default sort for the other tables; how the sorted column is shown
- [ ] How many rows show at once (all, pages, or "show more")
- [ ] Row look: lines, alternating shades, hover, row height
- [ ] Whether to show a league average to compare against

**Referees page**
- [ ] HTML draft: `docs/drafts/referees.html` (real numbers since 2014-15). Review and iterate
- [ ] Placeholders in the draft to decide: selected button look (navy), decimals
- [ ] Total and Median views: "Fouls per yellow" stays the same in all three views in the draft
- [ ] VAR columns: final column names
- [ ] "?" definitions: confirm the Yellow Cards and xY wording; look of the "?" and its pop-up (draft: small circle, navy pop-up)
- [ ] More statistics for the Referees and Teams pages (the user wants more; this is a stats site)
  - Chosen: penalties for and against (also split home/away), win % with that referee
  - Dropped: matches with 5+ yellows (5 is arbitrary). Wanted instead: a fair measure of how card-happy a referee is
  - Chosen: penalty balance = penalties for minus against (not a ratio, which breaks at 0)
  - Chosen: yellow card rating and red card rating, compared with the league average from the same seasons
  - Suggested, not confirmed: second-yellow rate (second yellows per 100 fouls by players already on a yellow)
  - Chosen: penalties by time band for each referee, in three bands (first half, 46–80, 81+). Shows the difference from the league average in each band, not the raw counts
  - Changed: "Goal difference with referee" is now compared with the expected goal difference, not with other referees (see "One referee's page")
  - Chosen: expected yellows (xY) = the chance of a yellow for each foul, added up, plus the league average of other yellows. Calculated with a logistic regression. Factors are listed on Methodology
    - **Nine factors:** time (5-minute bands), location (pitch zone), already on a yellow, fouling player's history, fouled player's history, fouling player's position, fouled player's position, score, season
    - **History** = how often that player's fouls (or fouls on them) got a yellow in other seasons. Needs 50+ fouls, otherwise the league average is used
    - **Left out on purpose:** the referee (that's who we measure) and home/away (it would hide home bias)
    - **Tested and dropped (little or no gain):** fouls so far, times fouled, team's booking rate, evening, midweek, late season, Big Six match, rivalry, just conceded, starter or substitute
    - **Not usable:** ESPN's exact foul coordinates look unreliable before 2026-27. How bad the tackle was isn't in our data
    - **Needs:** goal times in the database (for score), and yellows matched to their foul (about 94% match by player and time)

**One referee's page**

Chosen:
- **Order, top to bottom:** name, facts, overall numbers, tabs, search and table
- **Facts:** matches as referee, matches as VAR official, then "data since 2014-15" for every referee (our data doesn't show whole careers). No photos and no age
- **No season filter.** Home/away appears once, right above the table (between the search box and the Average/Total/Median switch), and changes only the table. The summary box always shows all matches
- **Overall numbers:** this referee compared with other referees. Fouls, yellows, reds, penalties and one more (draft: VAR changes). No fouls per yellow here, to keep it simple
- **No section titles** ("Referee Stats" and "Team and Player Stats" were both dropped). Above the tabs, one sentence works as the subheading, a bit bigger than the text (20px): "How Michael Oliver calls games for each team. Click a team to see more." It changes with the tab
- **Summary box:** small (760px in the draft) and centered. No bullet points above it; the explanation is inside the box
- **Each number in the box says "average per match"** under its name, instead of a bullet point
- **League average isn't written out in the box.** Green and red shading shows lower or higher than average
- **Team and player tables show the actual value and the % difference,** shaded green and red. The difference is against the same team or player with every other referee
- **Two tabs, Teams and Players.** Each is a table to sort and search. No seasons tab: visitors care about teams and players, not season-to-season change
- **Teams tab:** discipline (fouls, yellows, reds), big decisions (penalties and VAR, for/against), results (win %, goal difference)
- **Players tab:** discipline (fouls, yellows, reds, fouls per yellow), being fouled (fouls won, penalties won)
- **Table numbers:** medium weight, 16px, on both the Referees table and one referee's page. Bold was too heavy
- **Color keys instead of bullet points,** in the same style: at the bottom of the summary box and right above the table. The table key reads "In the team's favor" / "Against the team" ("player" on the Players tab), with a "?" that lists what counts as each
- **Comparison:** the same team or player with every other referee
- **Shading rule:** a % is colored only when the difference is statistically significant (5% level), with at least 10 matches on both sides. The rest stay gray. Same rule in the summary box
  - **Test: a two-sample t-test (Student's).** The user chose it because people know it. For Oliver it colors 8 team numbers
  - Why not the others: Welch's version of the t-test breaks when a referee's matches are all 0 (it calls 0 red cards in 5 matches significant). A permutation test is more exact for rare events, but few visitors know it. SD between referees ignores the number of matches. MAD is 0 for 156 of the 240 numbers
  - Why 10 matches: a t-test is unreliable for rare events over few matches (Huddersfield: 3 red cards in 8 matches). Rows with fewer than 5 matches are still faded; rows with 5 to 9 look normal but never get color
  - With hundreds of numbers, some pass by luck alone (up to about 1 in 20), so color is a hint, not proof of bias. Say so on Methodology
- **Players tab shows Yellow Cards, not "Matches booked"** (tried and dropped: two percentages were confusing). No % under any value of 0, because "−100%" was misleading
- **Players with the same name:** their latest Premier League team follows the name, like "Danny Ward (Leicester City)". Only for names that appear twice in the table (for Oliver: Danilo, Danny Ward, Aaron Ramsey)
- **More stats chosen:** matches since last penalty; which players the fouls go to; spread of fouls per match (small chart)

Approved on 2026-12-25, exactly as in the draft `docs/drafts/referee.html` (user):
- Comparison look (click a row, and "With other referees" opens under it; searching down to one name opens it too)
- Color key wording: "Significantly different" in the summary box (the arrow already shows lower or higher; "clearly" was rejected). "?" text: "Color means statistically significant: a gap this big would happen by luck only about 1 time in 20. Gray means it could just be luck."
- Exact spot of the table key (between the search row and the table)
- % difference look (a gap under the value, then a small light gray tag with ▲ or ▼ instead of + and −; goal difference in goals; Average view only).
- Player columns: which direction counts as better (fewer fouls and cards, more fouls and penalties won)
- Opened team row: "With other referees", then matches since last penalty won, the three players in the current squad with the most fouls, and a bar chart of fouls per match (0–6, 7–9, 10–12, 13–15, 16–18, 19+) with this referee and with others. Navy and darker tan `#9C8A62` bars
  - **Decided: current squad only.** Current = in a matchday squad for the team this season and not at another club since. For teams no longer in the league, the page uses the squad from their last season and says so, like "(2017-18 squad)"
  - Tested and not used: when in the match fouls are called, fouls before the first yellow, share of the match's fouls
- Look of the overall row, the tabs, and the group headings over the columns; where the filter sits
- "?" wording on this page, and which columns have one. No "?" on Matches (user)
- Goal difference vs expected, because top referees get the bigger matches:
  - **Expected goal difference** = the team's average goal difference that season − the opponent's (both without the match itself), + 0.29 at home or − 0.29 away (average home advantage since 2014-15)
  - Under the value it says "expected +0.51" instead of an arrow. Colored green or red when the gap (actual minus expected) is significant: t-test, this referee's matches vs the same team's other matches, 10+ on both sides. Average view only
  - Win % has no tag or color, so an unadjusted gap isn't read as bias
  - Example, Arsenal with Oliver: +0.14 actual, +0.51 expected, a gap of −0.37 (not significant). With others: +0.88 actual, +0.86 expected
  - Tested on 4,720 matches. A little too strong for one-sided matches (predicted 2.0 goals, actual 1.7). Say so on Methodology
  - Not used: xWin % from the same idea (extra column and term), Elo ratings (our own calculation, slightly worse)
  - Tried and dropped: an arrow with the gap (▼ 0.37), and an "Expected" line in the opened row (blank for every other column)
- **Top 6 clashes** in the summary box: share of this referee's matches where both teams were in the top six of the table before that day. Shown sixth: "16%", "share of matches", gray ▲▼ % vs league average
  - Until both teams have played 5 matches, last season's final top six is used. Matches this early in 2014-15 are left out (no earlier season in our data)
  - The table is built from results only: points, goal difference, goals scored. Points deductions aren't included
  - Oliver: 55 of 349 matches (15.8%), league average 7.7% in the same seasons, so ▲ 106%
  - Never colored, because getting big games isn't good or bad. Decided: no color and no line explaining it
  - The user chose this over the fixed Big Six (Oliver 19%, league 8%)
  - Not in the facts line: a count alone isn't helpful (user). Goes in the summary box as a % of his matches vs the league average
  - The summary box is 760px wide to fit six numbers

**Teams page and one team's page**
- **Teams landing page: a table like the Referees page** (user's choice), with the same search and season buttons
- **Lists every team since 2014-15** (36 now), following the season buttons
- **Columns, in order (13):** Team, Matches, Fouls, Fouls per yellow, Opponents' fouls per yellow, Yellow Cards, xY, Red Cards, Penalties for, Penalties against, Matches since last penalty, VAR for, VAR against. No Win % or Goal difference: here they would only repeat the league table
- **Matches since last penalty** is always up to today, so the season buttons don't change it. Teams no longer in the league show "–"
- **Colors by what's good for the team** ("In the team's favor" / "Against the team"), not by higher or lower like the Referees table (user's choice)
- **Teams page approved on 2026-12-26,** exactly as in the draft `docs/drafts/teams.html` (user)
- Details approved with it:
  - Title "EPL Team Statistics" and the line under it; group headings Discipline, Penalties, VAR
  - ▲▼ % vs league average (same seasons), same t-test and 10-match rule. No % on the two fouls per yellow columns, xY or Matches since last penalty
  - Home/Away = the team's home or away matches. It also changes Matches since last penalty (Spurs: 54 overall, 66 away)
  - "46+" when a team hasn't won one in all our data (only Hull, away)
  - First 20 rows, then Show more; "?" texts
- **Referees who no longer referee in the league** (user): kept in every table, but their name gets a gray highlight, with a note under the table: "Names highlighted in gray no longer referee in the Premier League." They are never named in a summary box
  - Rule (draft): no match this season as referee, VAR, assistant VAR or fourth official. 20 of 48 today, including Anthony Taylor (retired July 2026)
  - Not called "retired" on the site, because some left for other reasons or moved to lower leagues
  - **Filter on every table that lists referees** (user): a "Current referees only" button hides them. Off when the page opens. It sits right after the search box, before "Show:". On the Referees page, where the search box is higher up, it starts the row above the table
  - **When it's on, everything is compared with current referees only** (user): the ▲▼ %, the colors (t-test) and "With other current referees" in the opened row. The key says "% vs current referees' average" or "% vs Arsenal with other current referees". The referee's own averages, xY, "expected" goal difference and the summary box don't change
  - Early seasons have few matches by today's referees (63 of 380 in 2014-15, 349 of 380 in 2025-26), so that comparison leans on recent seasons. Searching a name on a team's page still finds everyone
  - [ ] What to do in the first weeks of a season, when few referees have worked yet
- **One team's page, top to bottom** (user): name and facts, summary box with the toughest and kindest referee inside it, then the referee table
- **One team's page approved on 2026-12-26,** exactly as in the draft `docs/drafts/team.html` (Arsenal) (user)
- Details approved with it:
  - Summary box: Fouls, Yellow Cards, Red Cards (▲▼ % vs league average), Penalty balance (total won minus given away), matches since last penalty. Colors by what's good for the team
  - **Toughest / kindest referee** = most / fewest yellow cards per match for this team (decided: plain yellow cards, not vs xY), with at least 10 matches together (same minimum as the color rule). Arsenal: Chris Kavanagh 2.00 (30 matches; Paul Tierney has 2.00 in 21), Peter Bankes 1.20 (10)
  - Referee table: same columns, colors and "expected" as the Teams tab on Oliver's page. Compared with the same team and every other referee. Click a row for "With other referees"
  - **Fewest / most penalties** (user's idea), also in the summary box: penalties won per match with each referee, 10+ matches. A tie goes to the referee with more matches
  - **These four sit in one row** in the summary box (user), two by two on a phone. Label on top in navy with a thin tan underline, then the referee's name bigger in the same dark gray as the table names (#444), then "2.04 yellow cards per match" and "24 matches". Penalties use the same per match wording
  - **No "?"** on toughest, kindest, fewest, most, Penalty balance, or the Matches column of this page's table (user)
  - No note about luck or bias under the table (user). The Methodology page explains it
  - No Players tab yet
- **One team's page is where possible referee bias is shown** (user): toughest and kindest referees for the team, penalty balance (won minus given away), which referees seem to help or hurt the team, and who rarely gives it penalties
  - **What the data says (tested on every referee and team pair with 10+ matches, about 370):** no more significant pairs than luck gives. Referees were shuffled between matches of the same season 300 times to see what luck looks like. Significant pairs, real vs luck: yellows vs xY 6.2% vs 5.2%, penalties won 5.7% vs 4.5%, penalties given away 4.9% vs 4.2%, penalty balance 4.6% vs 5.4%, VAR balance 5.3% vs 5.2%, goal difference vs expected 3.2% vs 4.9%. All within luck's normal range, and so were the biggest single gaps
  - So the page can show the gaps, but mustn't say a referee is biased
  - Skipped: VAR balance as a team stat (1 of 22 teams differs)
- Penalty drought: in the Teams table and the team page's summary box. Counted in matches, not days (user's idea). Spurs: 66 away league matches since their last away penalty, 13 May 2023 (to 21 Dec 2026)

**Players page and one player's page**
- **Players page approved on 2026-12-26,** exactly as in the draft `docs/drafts/players.html` (user)
- **Opens on this season's numbers only** (user): 469 players. "All seasons" shows all 2,302 since 2014-15, so no extra filter for past players
- **No Team or Position column** (user). The positions the player has started in, for the seasons picked, show in small gray text under the name, most often first (user wants the positions; placing them under the name is a draft choice). "No starts" when they only came on as a substitute. The **current team's abbreviation** comes first (user), like "TOT · Defender". It's the club from the player's latest matchday squad this season, bench included. Players in no squad this season show no team (draft choice), because an old club would look current The team follows the name only when two players share it
- **Columns, in order (10):** Player, Matches, Fouls, Fouls per yellow, Yellow Cards, xY (user), Booking bias, Red Cards, Fouls won, Penalties won. Matches = matches the player came on in
- **"Current players only" button** (user), on the Players page and a referee's Players tab. Off when the page opens. Current = in a matchday squad this season, bench included (506 players)
  - Players page: first in the row above the table. When it's on, the ▲▼ % and all colors compare current players only with each other, and the key says "% vs current starters in the same position". Their own averages, xY and the Booking bias number don't change
  - A referee's Players tab: right after the search box, hidden on the Teams tab. It only hides rows, because the % there compares a player with themself under other referees. Searching a name still finds everyone
  - Former players aren't highlighted in gray (draft choice): they're most of the list since 2014-15
- **Sorted by most fouls per match** when it opens (user)
- **▲▼ % and colors compare with starters in the same position,** same seasons (user). Only the matches the player started count, each against the average for the position they started in that day. Same t-test, with 10 starts instead of 10 matches. The number above the % still covers every match, substitute appearances included
- **No % or color on Red Cards and Penalties won,** here and on a referee's Players tab (user): too rare for one player. On Oliver's page, 21 of the 22 players colored on reds had just one from Oliver
- **Booking bias** (user's name and idea: is Cristian Romero carded for a reputation?) = yellow cards ÷ xY − 1, over all matches, colored by the same t-test. "–" when the player has no yellows or fewer than 10 matches (user), the same minimum as the colors
  - For players, xY leaves out the player's own booking record. With it, a reputation would be built into the expectation and hidden. xY for referees and teams still uses it
  - Romero since 2021-22: 40 yellows against 28.4 expected, +41%, significant. 1.20 fouls per match, 53% above starting defenders. No matches in 2026-27
  - Real, not just luck: 211 of 1,719 players are flagged since 2014-15; luck alone gives about 79
  - "?" text (user): "How many more (+) or fewer (−) yellow cards this player got than expected (xY)." No caveat there; it goes on Methodology
  - It can't prove a reputation: how hard a foul was isn't in our data. Same for fouls: we only see the ones that were called. Say so on Methodology
- **xY per player** = the chance of a yellow for each of their fouls, added up, plus the season's rate of other yellows (dissent, time-wasting) for the minutes they played. All players together: 17,080 xY against 17,078 real yellows
- Details approved with it:
  - Dropped (user): how many different referees book a player more than expected. Most referees only get a few of a player's matches, so it isn't consistent
  - Booking bias sits right after xY
  - Title, groups (Discipline, Being fouled), "?" texts, 20 rows then 50 more per click, faded under 5 matches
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
