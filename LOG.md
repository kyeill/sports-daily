## 2027-01-01 (evening) — The blue moves to the network, and off the playoff

He saw the blue bowl names on the live page, took them off the playoff games,
then moved the blue altogether: a Big Ten team in an ordinary bowl now turns
the network on the right blue, and every bowl name is grey again. A playoff
game has no blue at all, whoever is in it.

## 2027-01-01 (afternoon) — The brackets get their own names, and Big Ten bowls go blue

Two asks. The heading over the playoff reads College Football Playoff, and in
March the basketball reads NCAA Tournament. And a bowl's name is blue when a
Big Ten team is in it, playoff quarterfinals and semifinals included.

Found on the way: no bowl turned blue at first, because the football conference
list is empty for 2027. ESPN files this season under 2026 and the code asked
for the calendar year, so the Big Ten rules had been off since midnight. It now
falls back a year. Two stripes on the 12/31 page went back to the Big Ten side:
UCLA over SMU, and USC over Ole Miss.

Checked on eleven real days from March 2026 to 2 January 2027, and on made-up
days mixing the tournament with the NIT and the Crown.

## 2027-01-01 (later still) — The browser tab lets go of the old icon

His Chrome tab stayed on the old icon after the new one went live. The site was
serving the right file; Chrome keeps tab icons by address, and the name had not
changed. The address now carries a tag made from the picture, so a new drawing
always has a new address.

## 2027-01-01 (later) — The TV is solid, with a football

He saw the outlined TV live and found it "kinda basic", naming Lift Log, Reading
Plan, Games History, RSS Feeds and the league crown as icons he likes. Those are
all solid shapes, so the TV was redrawn solid with a football cut out of it. He
picked it from seven bolder drawings on red, blue and purple, then asked for it
on black.

## 2027-01-01 — The icon is a TV

He found the calendar with a star too big for the circle, and still noisy. Shown
six calmer marks (a plainer calendar with the star, a plain calendar, a star, a
sunrise, a trophy, a whistle), he suggested a TV instead, and picked the antenna
TV with an open screen from six drawings of one. It reaches 28% of the way out
from the centre, where the calendar reached 38%. Both Pushover files were redrawn
too; the 72px one is uploaded by hand.

## 2026-12-31 — day tabs all one width on a phone

On a phone each tab was as wide as its own text, 46px to 63px. They are all
58px now. Measured over every date in 2026 in the real font: "Today" is the
widest label at 39.2px. The desktop bar is unchanged.

## 2026-12-31 — the Clippers are Los Angeles, not LA

His call: cities are always spelled out. ESPN writes "LA Clippers" and the
names table had copied it, the only pro team it did that to. It now prints
"Los Angeles Clippers", and the phone's short form beside a line is
"Los Angeles (-1.5)" rather than "LA (-1.5)". Against the Lakers it is still
"Clippers". LA Galaxy stays, also his call. Games History and Standings still
say "LA Clippers"; he left those alone for now.

## 2026-12-30 — the Great Lakes Invitational is spelled out

His call: always the full name, never "Great Lakes". Its line came out of
`event_names` in `config.json`. Measured on the 2026-12-29 and 12-30 pages, it
fits at 390px and wider; at 375px and under the row still falls back to
"Grand Rapids", as any event name too long for the screen does.

## 2026-12-30 — The icon is a calendar with a star

He found the calendar with four balls too cute beside his other apps' icons.
Flattening the balls to one colour still left it too busy, so they are gone: a
solid yellow calendar with one star, on the page's black. He chose it from eight
directions (ticket, pennant, scoreboard and so on), then kept this colouring over
eleven others. All six PNGs were exported again.

Also saved for Pushover, as `art/pushover-icon-72.png` and `-192.png`. Those are
uploaded by hand.

## 2026-12-29 (night) — The desktop day bar fills its width

His call: the date tabs are equal widths and run edge to edge across the bar,
where they used to be sized to their text and stop about 130px short. Being a
grid, the bar can no longer wrap to a second row. The phone bar still scrolls.

## 2026-12-29 (evening) — Google Sans instead of Roboto

His call, for every app. Roboto Slab stays on the date. Scores and times came
down a touch and phone names are set slightly tighter, so the same names fit.
Figures are fixed-width everywhere, because Google Sans's 1 is narrow.

## 2026-12-29 (later) — Roboto instead of Libre Franklin

He saw Libre Franklin live and did not like it. Roboto was his pick of six,
shown on this page and on standings. Sizes went up about 4% so the text stays
as big as it was.

The icon also has rounded corners wherever it is shown uncropped (browser tab,
`any` entries): he does not want pointy squares. Android still gets a full
square to shape, now as separate `maskable-*` files.

## 2026-12-29 — Deep Winter colours, new fonts, a sports calendar for an icon

Part of moving all his apps to one palette and one font pair. Charcoal theme;
yellow does the work orange did (he turned pink down); Roboto Slab and Libre
Franklin replace Source Sans 3. At the old sizes the scores and times "looked
funny" to him: Libre Franklin's digits are 17% taller and 38% wider, so every
size came down to match what the page looked like before.

The icon was a ring drawn in code, which read as a Q. It is now a dark calendar
with four balls for days, kept as finished PNGs in `art/` that the build copies.

Caught before it shipped: with 16 two-digit dates the desktop day bar wrapped
to a second row, as it had on 2026-11-08. Side padding is 5px now, not 7.

## 2026-12-28 — the Rose Bowl loses its sponsor

`CFP Quarterfinal (Rose Bowl Game Pres. by Prudential)` was on the page: the
sponsor rule only knew "Presented by" spelled out. It takes "Pres. by" now, and
"Bowl Game" inside brackets drops the Game, so it is **CFP Quarterfinal (Rose
Bowl)** like the other three.

## 2026-12-25 — Christmas National is NFL and NBA

Asked for on the day. On 25 December National is two cards, the NFL then the
NBA, instead of one list cut at six o'clock. One National heading and the usual
gap: the first version labelled them `National | NFL` and `National | NBA`, and
he had the labels taken off the same afternoon. Dates and
leagues live in `national_windows.by_league`; `split_national` does it, called
from `sections_for`, so the page and `--text` agree. Finals sink within their
own league's card. Checked on stand-ins for the day's eight games, then on
the live build.

## 2026-12-20 — Torvik retired; basketball's blowout rule reads Vegas only

Found while looking into a crash of the PC projections task. The crash was
nothing (the laptop slept mid-run); the log around it was the story. Every
run since 2026-11-10 said `wrote projections.json: 123 dates, 0 games` and
then `pushed`. barttorvik.com now answers this PC with a JavaScript
"Verifying your browser" page, not the `js_test_submitted` form `torvik.py`
could answer, so each fetch came back empty, `refresh()` still rewrote the
`_built` stamp, and the script committed and pushed that alone. Commit by
commit, the games in `projections.json` had not changed since 2026-11-09.

Kyle chose Vegas alone over a new source. Removed: the `spread_proxy` config
key, the `mark_projected` call, the `spread_proxy` fallbacks in `filters.py`
(blowout rule, underdog stripe, `line_favoured`), `torvik.py`,
`projections.json`, `refresh-projections.ps1`, and the Windows task.

Checked with `--text` on five days before and after. Today and tomorrow are
unchanged on the page. 22 December, two days out and not yet priced, went
from 4 kept to 15: Oakland at #4 Michigan State, Mississippi Valley State at
Ohio State and the like, which will drop off the day before, when Vegas
prices them. That is the trade he accepted.

## 2026-12-19 — Pushover alerts

`notify.py` and the Notify workflow, started by cron-job.org every 3
minutes. Alerts, each game once, never his own teams:

* CFB: ranked favourite on orange (within 7, level or behind) from the end of
  the third quarter. CBB: the same (within 6) from 10:00 of the second half.
  From the checkpoint ON, so a late comeback still alerts. Hidden upset-watch
  games included. CFP and NCAA tournament skipped (by note text).
* Soccer from 70': Big Six v the rest with the rest level or ahead (EPL, FA
  Cup, Carabao); Arsenal/Chelsea level or behind v anyone (those plus the
  three European cups); English side level or behind in a UCL knockout.
* Two lines, as he asked: the matchup in the bold title ("Georgia Tech at
  No. 1 Georgia", soccer "Liverpool vs Leeds United", home first), then
  "Close Game - 4Q 15:00" / "2H 9:30" / "OT" / "72'". No score.
* No quiet hours: Saturday's early EPL reaches 70' around 8:45am Eastern.

The college test reuses `upset_side` and `upset_happening`, so an alert
means exactly "this score is orange on the page". Checked on 20 altered real
games (each threshold either side, before/after checkpoint, comeback, NCAA
tournament, Michigan, Spurs v Arsenal, UCL league phase v knockout) and the
once-only state across two runs.

## 2026-12-16 — Bournemouth, not AFC Bournemouth

ESPN's `location` for the club is "AFC Bournemouth", and the suffix rule in
`_label` only takes FC/CF/SC off the END of a name (so "FC Dallas" keeps its
FC). A one-line `team_names` entry instead of a rule: "AFC Wimbledon" and
the like are what those clubs are actually called.

## 2026-12-16 — a lone Various is just the sport; TBD no longer hides a playoff game

**Various needs something beside it.** "Football | Various" or "Basketball |
Various" with no other visible heading of that sport now reads plain
"Football" / "Basketball", any day of the week -- a weekday of nothing but
minor bowls, say. Hidden upset-watch rows of the same sport fold into that one
section, so revealing one never brings a second "Football" heading with it.

**A TBD side dropped the CFP quarterfinals.** `both_top_division` wanted both
sides on the FBS list, and the placeholder ESPN uses for a side still to be
decided (id -2, "TBD") is on no list -- so the Fiesta, Cotton, Peach and Rose
quarterfinals were filtered out until the first round filled them in, and the
Fiesta one sat in a hidden section of its own. An undecided side now passes.

Checked on the full 16-day build: one heading per sport except where there is
a real split (12/18 CFP + bowls; 12/19 Saturday windows), and all four
quarterfinals kept.

## 2026-12-16 — a weekday basketball split counts only the rows you can see

Off a Saturday the basketball splits into "Basketball | Ranked" and
"Basketball | Various" when there are five games and two on each side. The
count included the hidden upset-watch rows -- ranked favourites the filters
dropped -- so a day like 12/22 could split into a Ranked half of nothing but
hidden rows. That half hides with its rows, and "Basketball | Various" stood
alone over the whole card. Now only shown rows count; with too few, the card
is one "Basketball" heading, and a revealed upset appears inside it.

## 2026-12-16 — FA Cup and Carabao Cup from the quarterfinals

Both domestic cups showed Spurs, Arsenal and Chelsea in every round, and
everyone else from the semifinals. The quarterfinals now count too: ESPN's
slug is `quarterfinals` in both (checked on the 2025-26 Carabao and FA Cup
rounds). The Carabao quarterfinals on 12/16-17 -- Palace v Sunderland,
Liverpool v Bournemouth, Fleetwood v Everton -- appear under Soccer.

All of them land in Soccer. A lopsided price (`highlight_demote_odds`,
-200) only takes the Highlights wash off; it no longer moves a match to
National. (This entry first said otherwise -- corrected.)

## 2026-12-16 — FCS stays off when the FBS list will not load

The FBS team list comes from ESPN's core API. When that fetch failed the
division rules switched off and let everything through, so the FCS bracket
and the Celebration Bowl could reach the page. Now:

* every list that arrives is saved to `output/history/division-<league>-<group>.json`,
  committed with the history, and a failed fetch reads that instead;
* with no saved list either, a college football game that only the FCS feed
  (groups=81) carried is left off. FBS against FCS passes, as before.

Basketball's Division I list gets the same saved copy; with nothing at all
it still lets everything through, as its config comment intends.

Checked with the core API blocked: the FCS semifinals (12/19) and the FCS
final (1/11) are off, the playoff and bowls unchanged. And with a faked
fetch: saved on success, read back on failure.

## 2026-12-16 — a rival's bowl goes under Various too, at the top

A rival's bowl (Ohio State, Michigan State, Notre Dame) was still taking
the main Football heading, because the Highlights branch of `section_of`
answers before the bowl rule. It now sends a non-playoff college postseason
game to Various like any other bowl. The Highlights wash it keeps is what
puts it first in that list, whatever its kickoff: Ohio State at 8pm reads
above the noon and 3pm bowls. A rival in the playoff stays in the main
Football heading.

## 2026-12-16 — every non-playoff bowl goes under Football | Various

The main Football heading took a bowl with a ranked team, a Big Ten team or
Power Four on both sides -- the Alamo, Citrus, Music City, Gator, Sun, Las
Vegas, ReliaQuest, Holiday, Independence and Gasparilla this year -- and the
rest went to Various. Now only the College Football Playoff keeps the main
heading; every other bowl is Various. `bowl_in_football` is gone with it.

The FCS bracket was Various already and stays there. A rival's bowl still
follows the Highlights rules, as before.

Checked on the 30 days from 12/15: the only college postseason games outside
Various are the eight CFP games.

## 2026-12-08 — where a Big Ten side stands, in two sports of the three

    Michigan        14th (3-6, 4 GB)
    Oregon         t-4th (6-3, 1 GB)
    Indiana        t-1st (7-2)
    Wisconsin       6-3                 — non-conference, so the record

His rule, built: a conference place where the game moves the table, the
overall record where it does not, because a non-conference game does not touch
the Big Ten standings. The gap rides on desktop only; a phone gets `14th`.

**The place and the gap are ours, not ESPN's.** Its `gamesBehind` field is not
games behind the leader — Indiana led the Big Ten at 7-2 and the field read
0.5, Michigan at 3-6 read 1.5 against a true four. I had told him earlier that
GB was "a read, not a calculation", which was wrong, and the table proved it
within a minute of being printed. Conference records are ordered here and the
gap counted the way everyone counts it: half the sum of the two differences.

Twenty-eight football rows and twenty basketball rows carry a place; the
nineteen non-conference games I checked all carry records.

**Hockey is not built, and the reason is not effort.** ESPN publishes **no
conference record and no conference points for college hockey at all** — 0 of
62 rows have either, every team reading `-` and `0.0` in December with half a
season played. The Big Ten hockey table would have to be derived from results,
match by match, which is a different piece of work from reading a field. Said
rather than guessed at: the probe is in the log here so nobody re-checks it.

One thin edge, inside the rules rather than against them. Basketball
conference play has only just started, so a side can read `t-9th (0-0, 0.5
GB)` — true, and not worth much until January.

## 2026-12-08 — the gap to the spot that matters, and the table written down

A place on its own says where a club is; it does not say whether that is any
good. `table_cutoff` names the spot that decides the season — fourth in the
Premier League, the last automatic last-16 place in Europe — and the row now
carries the distance to it.

    Arsenal        1st (+7)        Real Madrid      1st (+5)
    Liverpool      3rd (+1)        Arsenal          7th (+1)
    Tottenham     10th (-4)        Inter Milan   t-11th (-1)
    Fulham        16th (-11)       Porto         t-21st (-4)

He had it as `(+7 vs. 4th)` and cut it to `(+7)` himself, which is the right
call: the peg never changes within a competition, so saying it on every row is
paying for it twice.

**The gap is a desktop thing.** A phone has room for the place and nothing
after it, so both wordings go into the page and CSS picks — the same
`wide`/`phone` pair the detail line has used for a year. 36 record cells on
today's build carry one; records and scores stay plain.

**And the league phase is now written down before it ends.** Once the
knockouts start nobody publishes the table that produced the seeding, so
`output/history/tables.json` keeps it, refreshed every build the phase is
still current. What survives is the finishing order. Tested by telling a
December fixture it was a round of 16 tie: `t-3rd (+2)` became `t-3rd`, read
from the snapshot, with the gap gone — there is nothing left to be behind.

Doing it this way rather than hoping was deliberate. ESPN will probably keep
serving the final league-phase table in February; if it swaps that endpoint
for a bracket view instead, the places would vanish mid-competition with no
warning and no way to get them back. The snapshot costs one small file in a
directory the build already commits.

Known and accepted: `(+0)` for a club sitting exactly on the mark, and the
European tables bunching so hard that `t-4th (+0)` is a thing a club can read
in the Conference League. He saw both and took them.

## 2026-12-08 — the European league phases get their table place

He asked for this and I answered the feasibility rather than building it, so
he went looking for places that were never there. Built now.

All three competitions publish exactly what the Premier League does: one
table, 36 clubs, points apiece. `soccer_groups` reads them with no change, so
tomorrow's Champions League says **Arsenal (7th) vs Real Madrid (1st)** and
**Liverpool (t-3rd) vs Porto (t-21st)**, ties shared the same way.

**`table_place_rounds` is the new part.** A league phase has a table and a
bracket does not, and a club that finished 24th is not 24th of anything once
it is in the last sixteen. ESPN files the first as `league-phase` and the
rounds after it by name, so naming the one phase that counts makes the place
stop by itself in February. A league without the key — the Premier League,
MLS — has one phase all season and is untouched, which is why the key exists
rather than reusing `promote_rounds`: that would have taken the places off
MLS's playoff rows as a side effect of a question about Europe.

Matching is all but complete: 252 of 252 sides in the Champions League, 252 of
252 in the Europa League, 213 of 216 in the Conference League. The three are
one club, **CSU Craiova**, which the standings file under another name. A
blank is the right failure there — better than a confident wrong number.

## 2026-12-07 — Frozen Four, then National Championship

The two longest titles on the page were the NCAA hockey ones: 44 characters
for `NCAA Men's Hockey Championship - Frozen Four` and 39 for `NCAA Men's
Hockey National Championship`, against a line that holds about 33. His
wording, two entries in `round_spellings`:

    Frozen Four                            (11)
    National Championship (Washington)     (34)

The final picks the town up on its own, now that it fits inside
`ROUND_WIDTH`. Nothing else in the hockey changed.

Worth noting what the shortening costs: `National Championship` does not say
which sport, and these rows sit in National, which mixes all of them. `Frozen
Four` says it by itself; the final leans on the two team names beside it.

## 2026-12-07 — the Cotton Bowl, and a final that says where it is

`CFP Quarterfinal (Cotton Bowl Classic)` was 38 characters against a line that
holds about 33. Inside brackets after a round name the Classic earns nothing,
so it is the **Cotton Bowl**, and the four quarter-finals now sit at 28 to 30.

**A final says where it is.** `CFP National Championship (Las Vegas)`. Only on
neutral ground — a home team's own stadium is not news — only where the title
carries no bracket already, since a semi-final names its bowl instead, and
only where it fits.

That last clause earned itself immediately. The NCAA hockey championship is
**39 characters before anything is added**, and "(Washington)" took it to 52
on a line with room for a third of that. `ROUND_WIDTH` caps it at 40, so the
hockey keeps its title and loses the town, and the one title a year that
wanted this gets it.

Third time today for the escape trap, and the last: `\b` through a patch
script arrived as 0x08 again, so the test for "championship or final" matched
nothing and the location never appeared. Raw strings end to end from here.

## 2026-12-07 — the playoff rounds, said shorter

`CFP First Round Game` is `CFP First Round` — a round does not need the word
Game after it. And a bowl hosting a playoff round is an aside rather than a
sentence: `CFP Semifinal at the Allstate Sugar Bowl` reads **CFP Semifinal
(Sugar Bowl)**, with the sponsor already gone from the step before.

The quarter-finals come out as `CFP Quarterfinal (Peach Bowl)`, `(Cotton Bowl
Classic)`, `(Rose Bowl)` and `(Fiesta Bowl)`.

The same byte trap as this morning, twice more. A `\b` and then a `\1`
written through a patch script arrived in the file as the control characters
they name — 0x08 and 0x01 — so the first regex matched nothing and the second
replaced the bowl's name with an empty string, printing `CFP Semifinal ()`.
Both look like escapes in a traceback and neither is one. Patch scripts that
carry regexes should use raw strings end to end, which is what the file holds
now.

## 2026-12-07 — a playoff game, the bowls' sponsors, and MLS off by a round

Three of his, all small, one of them a real hole.

**Texas against Boise State was missing from 19 December.** The College
Football Playoff first round, and the blowout rule had taken it: Texas by
twenty and a half against a limit of fourteen, Boise State being outside the
Power Four. `is_blowout` now returns early on anything postseason — a bracket
game is on the page because it is the bracket. It was the only postseason game
the rule had ever dropped, so nothing else moved.

**Sponsors come off the bowls.** `bowl_sponsors` strips them wherever they
sit: the Union Home Mortgage Gasparilla Bowl is the Gasparilla Bowl, the CURE
Auto Insurance Boca Raton Bowl is the Boca Raton Bowl, and `CFP Quarterfinal
at the Chick-fil-A Peach Bowl` is at the Peach Bowl. A trailing "Presented by"
goes too. **32 of 46 titles trimmed.**

A list rather than a rule, because the sponsor is sometimes the whole name.
Pop-Tarts, Duke's Mayo and ReliaQuest are not on it — and neither is 68
Ventures, which the first pass did strip and left the Mobile game called
"Bowl".

**MLS was reading a conference final as the final.** ESPN files New England
against Charlotte as `eastern-conference-playoffs---final`, and the override
turned that into "MLS Playoffs Final", which is the Cup. `round_overrides`
matches the first pattern that fits, so two narrower ones go in front of the
catch-all: a conference final is the **MLS Conference Final** and the round
before it the **MLS Conference Semifinals**. Wild Card and Round One still
fall through to the general pattern, and the Cup keeps its own.

Lost an hour to a backspace. The patch that wrote `_unsponsored` put a literal
0x08 where `\b` was meant, so every pattern demanded a backspace character
before the sponsor's name and nothing ever matched — while the same regex
typed at a prompt worked perfectly. `inspect.getsource` prints it as `\b`,
which reads exactly like the escape it is not. Worth knowing the shape of it:
a regex that cannot possibly fail, failing silently.

## 2026-12-05 — college upsets go by the poll, not the line

Notre Dame trailing TCU at the half lit orange. Neither team is ranked, so
it is no upset, and he wants that blue. Two things made it orange: the live
"rival in trouble" rule coloured any rival trailing orange whatever the
ranks, and the finished colours asked the line who was favoured.

College now asks the poll for both. A rival losing is **orange** only when
it is ranked and the side beating it is unranked or ranked lower; otherwise
**blue**, including when neither is ranked. A college team of his own goes
blue for a win only when it was the better-ranked side. The live rule carries
the colour as a fifth field (`side:LD:period:clock:good|due`), and a page
built before this, with four fields, still reads as orange.

Pro and soccer unchanged: the line decides finished colours, and a rival
trailing live stays orange. The ledger still records the line's favourite
(`line_favoured`), so nothing it remembers changes meaning.

Checked: nine built cases (ND unranked / #10 / #20 vs #5, live and final,
priced and unpriced; Arsenal both ways, live and final) and the live script
in a browser with ESPN faked: ND 32-38 at the half reads blue, 40-30 plain.

## 2026-12-05 — soccer clubs shorten too when the line would wrap

"Brighton & Hove Albion (+130 ML)" and "New England Revolution (+150 ML)"
took two lines on a phone, with the line itself split as "(+130" / "ML)".
Clubs carrying a line now fall back to ESPN's short name -- Brighton, New
England, Man City, Spurs, Dortmund -- by the same measured-on-screen rule as
the pro nickname drop: only when the full name would wrap, never on desktop.

Two fixes along the way. The line is now `nowrap`, so it moves below whole
rather than breaking inside the brackets. And a `<wbr>` sits between the name
and the line: the two spans met with no break point between them, so a
one-word name like "Brighton" could not wrap and ran 16px into the record at
320px. On that narrowest width the short name is kept only when it takes
fewer lines than the full one did.

Checked at 320, 360, 393, 412 and 1000px on today's build: one line at 360
and up, no overflow anywhere.

## 2026-12-03 — blue for the result everybody saw coming

Orange was doing two jobs. A rival beaten is worth seeing, but a rival beaten
by a twenty-point underdog is a different piece of news from a rival beaten by
the best team in the country, and the page was shouting equally about both.

So there are three colours now. **Orange** for the upset: a rival beaten by a
side that should have lost, or one of his winning as an underdog. **Blue**
(`--rank`, `#8fb0d8`, which is the one Games History uses) for the expected
result he still wanted: a rival beaten by the favourite, or one of his winning
as a favourite. Grey unchanged, plain ink unchanged. The live script ranks
them orange over blue over grey, so a row that is both reads as the upset.

**The hard part was knowing who was favoured after the whistle.** ESPN deletes
the odds the moment a game ends. Measured over three weeks of results, only
**seven of a hundred** coloured rows could be judged at all, every one of them
college basketball — the one sport where Torvik's projection outlives the
game. Football, hockey and the pro leagues had nothing, which is to say Ohio
State and Notre Dame losing a football game, the cases he most wants the
distinction for.

So the ledger remembers it. It already holds a row per game to keep played
rows on the page; that row now carries the favoured side too, written while
the game is still to come and never written over once it starts, because by
then the odds are gone and the live game knows nothing. 101 of the 151 rows in
it carry one already.

Checked all four ways by hand: rival beaten by the underdog stays orange,
rival beaten by the favourite turns blue, his own winning as a favourite turns
blue, his own winning as an underdog keeps the orange it reaches earlier.

It cannot know about games played before it started remembering, so blue fills
in from here rather than appearing across the archive. Two rows on today's
build, fourteen more armed for the live script.

## 2026-12-03 — what "my hardcoded list" meant, and what it did not

He pointed at a low-major visiting a team on one of his lists and said those
can be ignored when the line says so. I read "hardcoded list" as the
watchlist, extended the blowout rule to cover tier `watch`, and took sixteen
rivalry games off the page — Long Island at Notre Dame, Colgate at Syracuse,
Stony Brook at Ohio State. He meant the conference and ranking lists, not the
rivals. **Reverted: the rule is tier `interest` only, as it was.**

A rival's game is on the page for the rivalry, and a bad visitor does not take
that away. Written into `is_blowout`'s docstring so the next reading of it
does not make the same leap.

**The case he actually raised needed no change at all.** Wagner at St. John's
— he remembered it as Marquette on the 1st — is kept by `ranked`, which is
tier `interest`, which the blowout rule has always covered. A fresh build
drops it on a projection of 36 against a limit of 10. It was on the live page
because **Torvik had not published a number for that date when the morning
build ran**: the projections arrive closer to the day, so a mismatch a week
out can sit there with nothing able to judge it, and go once there is. The
page and a rebuild disagreeing about the same game is that gap, not a rule.

## 2026-11-27 (later) — a pro team with a line drops its nickname to fit

On a phone, "Columbus Blue Jackets (-1.5)" wrapped onto two lines. A pro
side (NFL, NBA, NHL, MLB) that carries the line now carries its city too
(`data-short`), and the page measures the name on the reader's screen --
in `fitNotes`, so after the webfont, on a tab change, on resize and after
each live update -- and shows "Columbus (-1.5)" when the full name would
take two lines. When the game ends the line goes and the name comes back.

- Two teams from one city keep the NICKNAME instead: "Rangers (-1.5)"
  against the Islanders. ESPN's "LA" (Clippers) and "NY" count as Los
  Angeles and New York for this.
- On a 320px phone even "Minnesota (-7.5)" is too wide, and with no space
  left to break at it ran into the record beside it; there the full name
  stays and wraps. From 375px up every case tested fits.
- Soccer and college are left alone. `short_name_with_spread` (Washington)
  still applies as before.

## 2026-11-27 — an hourly schedule, so the page is up by six

The page was landing between 7:42 and 10:55am Eastern. Every scheduled slot
was still firing, but 8 to 10.5 hours late (05:13 UTC ran at 15:07), so the
first run of any day arrived around ten. The slots had been set hours early
for the 4-5 hour delay of October, and the delay moved.

The schedule is now every hour at :41, and the gate builds on the first run
between 5am and noon Eastern that finds nothing built for today. Whatever
GitHub's delay is, one run lands in the early morning. Gate decisions tested
by running the gate's own script for each case: 04 skips, 05 and 06 build,
06 after a build skips, 13 skips, push and manual always build.

## 2026-11-23 — pipes, not hyphens, in the footers

A detail line's spaced hyphens are pipes now: "Quarterfinals | 1st Leg",
"NCAA Hockey | Regional Final", "Fort Myers Tip-Off | Beach Division".
Converted once, as the line is written (`render._pipes`), so legs, draws,
hockey regionals, ESPN's own headlines and the phone and town fallbacks all
follow; a hyphen inside a name ("Tip-Off") has no spaces and is untouched.
The " · " between a competition and its round is left as it was, as is the
console output.

## 2026-11-18 — First / Qtrs / Semis / Final, counted off the winners' path

He laid out the Players Era 16 by hand — Tuesday the first round, Thursday the
quarters for whoever won, Friday the semis — and asked whether that was too
complicated. It was not; it was what the derivation should have been doing all
along.

It had been naming rounds by counting **backwards from a total game count**,
which only works for a draw of exactly the expected size. Now it counts the
**winners' path**: `DRAW_SHAPES` gives its length from the field (four teams
is two rounds, sixteen is four), and a game takes the name of how many rounds
are left after it. A side that has already lost is in the other half and gets
`Con`, because, in his words, Qtrs and Semis only matter for teams that keep
winning — and nobody wants to read "Eleventh Place".

Tuesday now reads **Players Era 16 - First** across all eight openers,
including Creighton against Michigan at 5:30 in Highlights. Friday is two
Semis, Saturday the Final.

The rewrite broke three events on its first pass and the fix is worth
recording. `Great Lakes`, `Kwik Trip` and the Battle 4 Atlantis championship
half all went quiet, because the new test asked whether anybody had reached
the final — and in a tournament that has not started yet, the later rounds are
TBD and nobody has reached anything. A draw now qualifies three ways: somebody
has walked the path, **or the draw is the right size for the field** even with
the later rounds blank, or ESPN names a round in it. The middle one is what
every one of these looks like before it starts.

Gained on the way through: the ESPN Events Invitational's Magic Bracket, four
teams and three games, which is a clean single-elimination without a
third-place game and had been failing an arithmetic that assumed one.

## 2026-11-18 — the Players Era 16 is two draws, not one

Asked what next week holds, and found a row reading "Players Era 16 - Final"
three times on the same page.

It is **two eight-team brackets in two Las Vegas arenas**, T-Mobile and
Michelob ULTRA, running side by side: sixteen teams, twenty-five games, every
placement game played twice, once in each building. ESPN names the two
deciders "Bracket Final" and then the Saturday night meeting of their winners
"Championship" — so `round_names` turned all three into "Final".

"Bracket Final" now reads **Semis**, which is what they are for the event as a
whole: win your bracket, play on Saturday for the thing. Friday is two Semis
and Saturday is the Final, which is one of each instead of three of one.

The duplicated Third, Fifth and Seventh survive, two apiece, because there
genuinely are two of each — one per bracket. That is the tournament's shape
rather than a labelling fault.

**No round is derived for the earlier days**, and that is this format's doing.
`DRAW_SHAPES` wants the field and the game count to agree, and sixteen teams
playing twenty-five games agree with nothing; grouped by arena each half is a
clean eight-team draw of twelve, except the Championship sits in one of the
two buildings and makes it thirteen. So Tuesday's eight openers and Thursday's
eight second-round games read "Players Era 16" with nothing after it. Honest,
but the Players Era 8 next door gets Qtrs and Semis, which will look uneven.

## 2026-11-18 — the Acrisure Series is a showcase, not a tournament

`never_name_events`, the other side of `always_name_events`, and the Acrisure
Series is on it. Twenty-nine rows that read "Acrisure Series" now read **Palm
Springs**.

It passed the bracket test on a technicality: a Championship Game and a Third
Place Game sit at the end of six days, and an event with a final has a draw
behind it. But twenty-three of its twenty-seven games are pool play between
twenty-eight teams with every opponent fixed in advance, which is a fixture
list with a sponsor on it — his words, and he is right.

Nothing else moved and nothing is over the width budget.

The pair of lists is now the honest shape of this. The tests get it right most
of the time; `always_name_events` covers a draw the tests cannot see (the
Beanpot, split across two Mondays) and `never_name_events` covers a showcase
that reads as one. Both are names in config.json rather than rules, because
whether an event is worth naming is taste and he is the one with it.

## 2026-11-18 — round robins take the town, and the words fit after all

Two of his, and the first was a width question with a happy answer.

**Con / Third / Fifth / Seventh fit.** The words cost four characters over
"3rd" and the longest string is now `Battle 4 Atlantis - Main Draw` at 29,
against a budget of about 33. Nothing is over the line.

**A round robin is not a bracket.** His rule, and the one the code was
missing: opponents fixed in advance is a sponsored afternoon, not a draw. An
event now has to show one of two things — **its shape** (`DRAW_SHAPES`: 4, 8
or 16 teams each playing exactly log2 of that many games) or **a round named
in it**, since an event with a Championship has a draw behind it however
untidy the rest is.

Named, and right to be: Players Era 8 and 16, Maui, Paradise Jam, Battle 4
Atlantis, Cancun, Baha Mar, Friendship Four, Adirondack, Great Lakes, Kwik
Trip, Pensacola, Rady, Sun Bowl.

Now taking their town, and right to be: Greenbrier Tip-Off, Lafayette Classic,
Texas Legends, Jacksonville Classic, Charleston Classic, Snake River, Queen
City, Island Invitational, Resorts World, Capital Classic, Cathedral,
Mahoney, Second Line, ESPN Events Invitational, Hall of Fame Series, ACC/SEC
Men's Challenge — every one of them a fixture list with a sponsor on it.

**The Big 5 Classic is the case that proves the second test.** Its campus
games run from 20 November to 1 December and read Philadelphia; the
tripleheader that closes it on the 5th is a Championship, a Third Place and a
Fifth Place at one arena, and reads `Big 5 Classic - Final`, `- Third`,
`- Fifth`. The same event, split correctly down the middle.

Two left deliberately alone, and he should see them. **Fort Myers Tip-Off**
runs two halves of different shapes: Beach is four teams and gets Semis and
Final, Palms is six and gets the town. **Acrisure Series** is twenty-eight
teams at one arena over six days, and because a Championship Game sits at the
end of it all twenty-seven games take the name — twenty-three of which are
pool play with fixed opponents, which by his own rule is a town.

(A rewrite of `bracket_games` ate the helper block above it at one point and
it had to go back in. No behaviour lost, but worth the note.)

## 2026-11-18 — the round, counted rather than read

He asked whether the round was actually knowable. It is not, from ESPN: over
six weeks it labels 27% of the games inside a bracket, only 16% of those are a
round rather than a half of the draw, and **"semifinal" appears nowhere at
all** — it goes from silence straight to "Championship". His own example,
"Players Era 8 - Semis", was not in the data.

**So it is counted.** Every game of an event is already in hand for the
bracket test, which means the field, each team's place in the order and who is
still unbeaten are all there. From the end backwards: Final, Semis, Qtrs, and
"Cons" for a side already beaten rather than a guess at which placing it is
playing for.

Only where the shape is certain. `DRAW_SHAPES` wants 4, 8 or 16 teams with
everyone playing exactly log2 of that many games. The Lafayette Classic is
four teams playing three each — everybody plays everybody — and gets nothing
rather than an invented semi-final. Fifty games get a derived round; the round
robins get none, correctly.

**The two sources turn out to be complements, which was luck.** ESPN names the
closing day, where every team is still TBD and nothing can be counted. The
count covers the earlier days, where the teams are known and ESPN is silent.
Tonight reads `Players Era 8 - Semis` twice and `Players Era 8 - Cons` once;
Thursday's final will read `Players Era 8 - Final` off ESPN's own word.

**And the width problem was real.** Measured on a phone the detail line gets
172px — about 33 characters — and 25 of the strings were over it, the longest
"U.S. Virgin Islands Paradise Jam - Seventh Place Game" at 53. Three levers,
in order: `round_names` shortens ESPN's wording and the division names,
`event_names` takes the geography out of the event ("Paradise Jam",
"Charleston Classic", "Maui Invitational"), and a division in front of a round
is dropped outright. **None are over the line now and the longest is 29.**

That matters more than it sounds: the old fallback for a line that did not fit
was to swap the whole event name for the town, so on a phone the Paradise Jam
final would have read "Charlotte Amalie".

## 2026-11-18 — never_drop, and Cornell on it

"Keep all Cornell games for everything no matter what." Nothing of Cornell's
was actually being dropped once yesterday's favourite exemption went in — all
48 games across football, basketball and hockey were already surviving — but
that was incidental rather than promised, and two rules would have bitten
eventually.

**`postseason_top_division_only`** would take an FCS bracket run, which is the
only postseason Cornell's football can have. **`exclude_exhibitions`** would
take a preseason game. Neither was guarded, and the next rule written would
not have been either.

So `never_drop` in config.json says it once, at the end, after every other
rule has had its say: a team named there is kept. The ledger honours it too,
so an unvouched row of theirs is never swept off a tab it arrived on late.

**Deliberately not every favourite.** The same exemption applied to `fav_hit`
would have put thirteen preseason games back — two Lions, seven Pistons, four
Red Wings — and preseason is the thing `exclude_exhibitions` exists to remove.
A named list keeps the promise exactly as wide as he asked for it.

Checked: 48 Cornell games, none dropped. Pro exhibitions kept: zero, as
before.

## 2026-11-18 — FCS off the football, and why "no spread" was the wrong test

He noticed Saturday's card had football games with no line on them and guessed
FCS. He was right about the cause and the fix is a division rule rather than a
spread one, because **a missing line does not mean a mismatch**. Twenty-eight
FBS-against-FBS games have no spread right now and every one of them is on
27 or 28 November — rivalry weekend, nine days out, which Vegas has not priced
yet. Hiding on the absence of a line would have taken Michigan-Ohio State off
the page along with Wofford at Ole Miss.

So `exclude_lower_division`, which basketball has had all along, is on for
football. Saturday goes from 26 rows to 24: Wofford at Ole Miss and
Chattanooga at Alabama. Over the season it takes **852** games off.

**The trap was Cornell.** Its football is an Ivy League side playing Ivy
League sides, so every game it has is below the top division and the rule
would have deleted the entire schedule — four days after he asked for it to be
moved into National. A favourite is now exempt, which is the same exemption it
already has from the blowout rule: both tests ask whether a game is worth
watching, and that is settled once it is his. Ten Cornell games survive; the
other 852 go.

That exemption reaches basketball too, where the rule already lived, and adds
back **two** rows: Keuka Storm and St. Lawrence at Cornell. Worth him knowing,
since those are the cupcakes the rule was written for — but they are his
cupcakes.

## 2026-11-12 — Cornell's football finds its section, and the NFL finds its towns

**Cornell's football was in the Football section and should not have been.**
`national_teams` on the league names it, and has for a season: "still yours,
still kept, but it belongs with the ordinary sections rather than up in
Highlights". The flag was being set and then ignored. `section_of` answered
the soccer with it and then fell through to rules shaped by sport, which send
College Football to the football — so an Ivy League Saturday sat among the
Power Four, which is the smallest thing on the page in the largest company it
could find. The check now sits before the sport rules and applies to every
sport. It goes to National, where Cornell's hockey already was, which is what
he suggested and what the config had been asking for all along.

Nothing in the soccer moved: Atlanta and the USMNT were already reaching
National or Highlights by the right path, and both still do.

**A professional neutral site names its town.** Nine NFL games this season are
at one: Melbourne, Rio De Janeiro, Madrid, Munich, Mexico City and three in
London. They were printing the stadium, so a row said "FC Bayern Munich
Stadium" where "Munich" is the whole of what a reader wants.

London is the exception he asked for and it earns it: **Tottenham Hotspur
Stadium twice and Wembley once in the same autumn**, so the building is the
only thing that row has left to say. `stadium_cities` holds it, and holds
nothing else.

Two more fell out of it. **Saint-Denis is Paris** — the Stade de France game
was naming a suburb nobody outside France places. And tennis, which has no
town in the payload at all, falls through to the venue exactly as before and
keeps "New York, USA".

## 2026-11-11 — the ledger is the record now, both ways

It used to only add rows back. Now it also takes them away: for a game that
has started, what the ledger vouches for is on the page and what it does not
is off it, whatever the filters would say today.

That second half is what closes football. ESPN deletes the line when a game
ends. Basketball has Torvik, whose projection survives a played game, so the
pre-game judgement can still be made afterwards. **Torvik is a basketball
site**, so a finished football game has nothing left to be judged on — and
nothing to judge means keep. That was five games in a week, Merrimack 0-77
Wake Forest the worst of them. With the ledger as the record they are gone:
22 rows on 7 November become 20, and both of the ones that should not have
been there are the two that went.

Proven the other way too: a basketball row the ledger does not vouch for is
dropped even though the filters still want it.

Two exemptions, both necessary. An **upset revealed tonight** is joining the
page for the first time and the ledger cannot have heard of it yet, so it is
exempt. And the safety net: if the ledger vouches for nothing at all on a day
that plainly has started games on it, it has no record of that day — a lost
file, or a first run — and it is ignored rather than believed. Verified by
deleting the file: yesterday's tab is the same seven rows cold as warm.

**Q1 was answered by not doing it.** A hidden upset row that the live script
showed in the second half, where the favourite then recovered and won, is on
the page in the browser and nowhere the build can see. His call: if the upset
does not happen, dropping it is right. So the one hole in "a row that has been
played is a row that stays" is deliberate, and the reconstruction from
half-by-half scores was not built.

His other point is worth recording, because it is the reason none of this is
frightening: **the page only ever shows one day of history.** Whatever the
ledger gets wrong, it gets wrong about yesterday, and is right again tomorrow.

## 2026-11-11 — a forecast, not a result, and not nothing either

He asked whether all of yesterday's basketball rows were really inside the
spread threshold. They were not. **Six of the twelve were blowouts before tip
-- Bucknell at Virginia was projected by 40.4 against a limit of 10** -- and
they were on the page only because this morning's change had `is_blowout`
return False for anything that had started. That fixed Kansas-Kentucky by
breaking the rule in the other direction: six games that were correctly off
the page on the day appeared on it after they had been played.

So the test is not skipped. It is answered on **what was known before the
game**, always: the line while there is one, and Torvik's projection after
ESPN deletes it. The final margin never answers it again. A result is not a
forecast and this rule is about forecasts.

Yesterday's tab is seven rows instead of thirteen. Kansas-Kentucky keeps its
place at 7.4, and the six blowouts are gone.

**What is left, measured over the seven days to 10 November: nine.** Four in
basketball, and all four are right -- Wake Forest-Vanderbilt at 10.9, Arkansas
-Virginia at 4.1, California-Houston at 12.0, Kansas-Kentucky at 7.4. Games
that were a real proposition and turned into a thrashing are exactly what he
asked to keep.

The other five are football, and they are not right: Merrimack 0-77 Wake
Forest is the worst of them. **Torvik is a basketball site**, so once ESPN
takes the line away a played football game has nothing left to be judged on,
and nothing to judge means it is kept. The ledger does not close this, because
it only ever adds a row back; it never takes one away. Closing it means making
the ledger authoritative for a started game -- keep what it vouches for, drop
what it does not -- which is a real change and not one to make in passing.

The ledger was regenerated after the fix. The version committed this morning
had the six blowouts written into it as rows that had been shown, which would
have pinned them permanently.

## 2026-11-11 — a row that has been played is a row that stays

His rule, and it is a better one than anything the filters had: if a game is
ever on the page for more than zero seconds of its own playing time, it lives
there forever. The only way a fixture may vanish is by losing its
qualification **before** it starts — the line moving during the week, which is
the whole point of having a line.

The build is stateless, so this needed a ledger. `output/history/shown.json`
sits beside the games-back history because it is the same kind of thing: a
fact about what was shown, which cannot be reconstructed afterwards. It holds
the build that last kept each game, and the date of that build. The workflow
already commits everything under `output/history`, so it survives between
runs with no change to the pipeline.

**The qualifier is the whole design.** A started game is pinned back only if
the ledger says it survived the LAST build before it started. Recording "this
was on the page once" would have been wrong in the other direction: a fixture
dropped on the Tuesday would have come back the moment it kicked off on the
Saturday. Checking it against the previous build separates the two cases
exactly, and it is robust to a missed build, because a skipped day just leaves
the previous stamp two days old and still matching.

Proven both ways on 10 November. Delaware State 78-83 Georgetown is not on the
page; with the ledger saying it survived the last build it comes back pinned,
and with a stale entry from 1 November it stays off. An unstarted game is
never pinned at all — the loop skips `pre` before it looks at anything else.

`drop_crowded_national` now skips a pinned row too; it was the one pass that
could still take a game off after `evaluate` had kept it.

This also subsumes yesterday's blowout question. A finished game cannot be
dropped for its score because a finished game cannot be dropped at all.

## 2026-11-11 — a line is only a forecast until the ball is thrown up

Kansas beat Kentucky by twenty and the row vanished off yesterday's tab. The
blowout rule had been reading the **final margin** where the line used to be,
because ESPN deletes the odds the moment a game ends. His call: thresholds are
for unstarted games. `is_blowout` now returns False for anything that has
tipped off, and `_final_margin` is gone with its only caller.

Kansas-Kentucky was never a blowout by any pre-game measure — Torvik had it at
7.4 against a limit of 15. It only failed the test after the fact.

**The cost, measured, and he should see it before deciding he likes it.** Over
the seven days to 10 November, 45 finished games that used to drop now stay:
40 in college basketball, 5 in football. Yesterday's tab went from seven rows
to thirteen, and the six are Bucknell 61-95 Virginia, Northern Arizona 59-90
Arizona, NJIT 64-101 Rutgers, **Fairfield 42-89 Wisconsin**, Queens 82-98 BYU
and Memphis 81-105 Vanderbilt. The comment that has just been deleted was put
there for exactly this: three games finishing by forty or more coming back
onto a tab they had been correctly filtered off.

There is a one-line middle that was not chosen, and is worth writing down in
case it is wanted later: prefer the **pre-game projection** over the final
margin rather than dropping the test outright. Torvik still has a number for a
played game, so Kansas-Kentucky keeps its place at 7.4 and Coastal Carolina
52-113 Duke stays out at 31.5. It would not help football, which Torvik does
not cover, so the five there would return either way.

## 2026-11-11 — the last of the category stripes

`tint_pairs` is gone: two of Liverpool, Manchester City and Manchester United
meeting took a light blue `#38b2ff`, in any competition. It was the same idea
as the Big Ten stripe and the Thursday/Sunday/Monday night ones, and the last
of them still standing — a colour that said what *kind* of game it was rather
than who was playing. Those rows now fall through to the ordinary rules and
take a club's colour like everything else.

One row on the current build used it.

For the record, what is left is not the same thing. `RIVAL_GREY` is what two
rivals get because there is no honest answer between them, and
`tint_grey_unless` greys a row with nothing to say for itself. Both are about
how much a game is worth, not what category it belongs to, and neither invents
a colour to label a matchup with.

## 2026-11-10 — no more black stripes, and Highlights loses its amber

Two of his, and the first explains seven old entries in `team_colors`.

**Black is never printed now.** A colour with no hue left — black or a dark
grey — is swapped for `#45454e`, the grey that can be seen on a dark page.
`near_black()` is the test; `black_substitute` overrides it. Newcastle, Fulham,
Sunderland, Bournemouth, Iowa, Lindenwood and Los Angeles Golf Club were all
written into `team_colors` by hand as this came up one club at a time. Over a
fortnight of fixtures **61 teams were still coming back black**, and none is
now. A dark navy keeps its colour — the Cowboys' #002a5c is invisible too, but
it is still navy, and grey would throw away the one thing it says.

The ordering was the subtle part. The old third pass took any colour that was
not white, which handed back the black before the substitution could see it;
it is gone, and the pass above it now rejects near-black while still keeping a
navy.

**A league can override the shared colour list.** Michigan is maize in
football and basketball and navy on the ice, under the same name in all three,
so `team_colors` on a league is read before the one in `config.json`.

**Highlights loses its amber card.** `.pinned .card` painted every one of his
teams the same brown, in a colour none of them play in; the rows now take the
same ten-per-cent wash as everywhere else, each its own. `--pin` survives for
the warning box, which is the only thing that was ever really amber.

Added while in there: a blue for the USMNT, which had no colour anywhere and
no fixture on the board to read one from.

## 2026-11-10 — the wash takes the row's own colour

The blue behind a highlighted row is gone. It takes the colour the stripe
already carries — his team's, or the rival's opponent's — at ten per cent,
mixed into the card.

The pick was never the hard part: `tint_for` has worked out which team a row
is worth watching for since last season, and every row on the page already
carries the answer as `--tint`. The question was only what a dark card does to
a hue, and the answer is: ruins it long before it brightens it. Maize at 22%
is olive, white is plain grey, and black goes darker than the card it sits on.
He looked at eight teams across five strengths and picked **10%**, where the
cast is a grouping signal rather than an attempt at the colour itself.

Measured on the build: 51 washed rows, 25 distinct colours where there was one
blue. An untinted row falls back to `--watch` and lands on `#202229`, a shade
off the `#1b2029` it used to be, so nothing regresses where there is nothing
to say.

Two things went with it. `.watching .card` matched **no element on the page**
— left over from when Highlights was a single blue card rather than a card of
rows — and `--watch-line` had no reader once it went. `--watch` survives as
the fallback hue, which is the only job it has left.

## 2026-11-10 — the Beanpot by one name

ESPN files it as "Beanpot Tournament" on semi-final night and "Beanpot -
Championship" a week later, so the page said both. `event_names` in
`config.json` is a rename map for events, read before `always_name_events`, so
a renamed event is listed once under the name that gets printed.

The Beanpot now reads Beanpot on the first Monday and Beanpot - Championship
or Beanpot - Consolation on the second — the same name throughout, with the
round still carried where there is one.

## 2026-11-10 — a short list that overrides the bracket test

`always_name_events` in `config.json`: events that print their own name
without a bracket to earn it. Three entries to start — "Beanpot", "Beanpot
Tournament" (ESPN files it both ways) and "Lake Tahoe Classic".

Two different reasons, and both are things the test cannot see.

**The Beanpot is a real draw the calendar hides.** Four Boston teams, everyone
playing twice — but the semi-finals are the first Monday in February and the
final is the second, and the one-sitting rule splits anything more than two
days apart. The rule that stopped a season-long television series reading as a
draw is the same rule that loses the Beanpot, and widening it would give the
series back. A named exception is cheaper than a worse rule.

**The Lake Tahoe Classic has no bracket at all**, three games in an evening
with nobody playing twice. It is on the list because the town it falls back to
is Stateline, which is already renamed to Nevada, and a whole state is a poor
answer to where a game is.

The tempting general rule — prefer the event name wherever the town was weak
enough to need renaming — was put to him and he rejected it on its own best
counter-example: the **US Hockey Hall of Fame Game** at Cedar Park would have
printed its name, and he wants Austin. So the list is hand-picked and stays
short; most named events genuinely do read better as a town, and 43 of them
sit at a single arena waiting to be let in.

Verified: Lake Tahoe Classic and all three Beanpot rows now name themselves,
while Austin, Italy, Mohegan Sun and the Jimmy V Classic's New York are all
untouched.

## 2026-11-09 — the blue rows lead their section

The washed rows -- highlights that moved out of Highlights into their own
sport, Atlanta in National, the soccer he watches for -- now come first in
every section whatever time they start, in start order among themselves;
the plain rows follow. Finished games still sink, but only within their own
half, so a blue final stays above a plain game still to come. Saturday's
windows are each their own heading, so the blue rows lead each window
rather than being pulled across them.

National put them at the FOOT until now ("the rows he goes looking for
rather than scans past"); they are a card of their own at the top instead
(`national_bucket` 0). College hockey keeps bucket 3. The live script's
`resort` keeps the same two halves when a game ends with the page open.

## 2026-11-09 — twenty towns nobody could place

A neutral college row names its town, and for about twenty of them the town
was the least useful true thing available. `city_names` in `config.json` now
trades them, and `_where` takes `config` so it can.

Three kinds of swap, all his calls:

**A suburb becomes the place it is a suburb of.** Southaven is Memphis,
Highland Heights is Cincinnati, Oceanside is San Diego, Everett is Seattle,
Sunrise is Fort Lauderdale, Cedar Park is Austin, Frisco is Dallas, North
Little Rock is Little Rock, San Juan Capistrano is Orange County, Elmont and
Stony Brook are both Long Island, and Rock Hill is Charlotte.

**A town whose own name misleads becomes its state or country.** Canton is in
Illinois, not Ohio — it is Spoon River College. Rome is the one in Italy,
which the row had been reading as Georgia. Ruston is Louisiana, Rapid City is
South Dakota, Biloxi is Mississippi, Stateline is Nevada.

**Twice the building wins.** Uncasville is Mohegan Sun, which is how anyone
would say where that game is.

Left alone on his instruction: East Rutherford, Foxborough and Arlington carry
their stadiums well enough.

Over the season it turns 90 distinct places into 72, and 176 games keep their
footer. Verified by sweeping 26 September to 27 April: none of the twenty old
names survives anywhere.

**Glens Falls stays Glens Falls.** "State name" would have made it New York,
which is the one state whose name is already a city on this page -- an upstate
game would have sat in the same bucket as eight in Manhattan. His call, made
the moment it was put to him. **White Sulphur Springs is West Virginia**,
which follows the same pattern as Biloxi and Stateline.

## 2026-11-09 — TBD is not a team, but it is a tell

Auditing the surviving event names turned up a false positive and, chasing it,
a hole that would have been much worse.

The **Big 5 Classic** was being named. Its 5 December tripleheader at the
Wells Fargo Center is filed with both sides `TBD`, and "tbd" lowercased is a
team playing six times — a draw all by itself. Six other events carried the
same placeholder.

The obvious fix, not counting TBD as a team, would have broken the real ones.
**Maui is four genuine ties on the Monday and then eight TBDs**: nobody has
played twice, so with TBD discarded it would have shown "Maui" until the
tournament was half over. Players Era 16 and 8, the Paradise Jam, the Cancun
Challenge and the Baha Mar Championship are all the same shape.

So TBD is read as what it actually means. **You only get a TBD when the
fixture depends on a result**, which is the definition of a draw — so an
undecided slot makes the run a bracket on its own, provided the run spans more
than one day. One evening of TBD is an unannounced line-up, not a bracket,
which is exactly the Big 5 and now exactly what it gets: nine games, all
towns.

After it: 270 named games from 9 November to the end of the year, 241 of them
neutral and so able to reach a footer at all. Maui 12/12, Players Era 25/25
and 12/12, Battle 4 Atlantis 8/8, Paradise Jam 12/12; Big 5 Classic 0/9, Bad
Boy Mowers 0/14, ACC/SEC Men's Challenge 0/16, Greenbrier Tip-Off 6/7.

Known and left alone: college hockey's **Governor's Cup** is Alaska Anchorage
and Alaska Fairbanks twice in each city, which is a home-and-home and not a
tournament, and the rule calls it a bracket. Every one of those four games is
a home game, so none of them reaches a footer and none of them can be seen.

## 2026-11-09 — one name, two different things

He pointed at Mississippi State–Xavier on the Friday, which was reading
**Greenbrier Tip-Off**. It should say White Sulphur Springs, and the week
after it should not.

The Greenbrier Tip-Off is two events under one name at one address. On 20 and
22 November it is a six-team draw in Colonial Hall — three games a day, every
team playing twice. On the 13th it is Xavier at Mississippi State, in the same
hall, by itself. The first is a bracket; the second is a game at a resort.

Yesterday's test answered **per event name**, so the draw a week later pulled
the Friday game in with it. The test now answers **per game**: `bracket_games`
returns the ids of the games that sit inside a run with a repeat in it, and
`mark_shared_events` flags by id. The Friday says White Sulphur Springs, the
following Friday and Sunday say Greenbrier Tip-Off, and both are right.

Swept over 45 days: 259 of 384 named-event games are inside a bracket. Maui
12/12, Battle 4 Atlantis 8/8, Players Era 25/25, Friendship Four 4/4; Bad Boy
Mowers Series 0/12, ACC/SEC Men's Challenge 0/16.

Third pass on this rule in two days. Each test was right about the case in
front of it and wrong about the next one along: a shared name, then a shared
name in one town, then a team playing twice, then a team playing twice in one
sitting — and now, the games that sitting actually contains.

## 2026-11-08 — a repeat only counts in one sitting

He pointed at Syracuse/Indiana on the Monday and the page was calling it the
**Bad Boy Mowers Series** instead of Indianapolis. This morning's test — a
team playing twice in a named event — was right about tournaments and wrong
about television.

The Bad Boy Mowers Series is twelve games from 2 November to 12 December.
Indiana is in three of them: Indianapolis on the 9th, New York on the 17th,
Bloomington on 12 December. BYU and Nebraska repeat too. Counted flat that is
a draw, so the series got named like Maui does.

Worse, **the answer depended on how many days you looked at.** A single-day
run reads four days either side and saw one Indiana game, so it said
Indianapolis. The site build reads its whole range and caught two, so it said
Bad Boy Mowers Series. The same code, the same fixture, two different rows —
and the README had claimed this design made every tab agree.

So a repeat now has to happen **in one sitting**: the same town, and no more
than `MTE_GAP` (two) days between consecutive games there. An MTE is played
off Monday to Wednesday in one building; a sponsored series is the same name
in a different city a fortnight later. Swept over 45 days — far wider than any
build window — 39 events are brackets and the series is not one of them, and
the width no longer changes a single answer.

One more trap handled while in there: a late game comes back on two UTC dates,
and counted twice it looks like a team playing itself into the second round.
Games are now deduplicated by id before any of this.

## 2026-11-08 — a bracket is somebody playing twice

Supersedes this morning's entry below, which had the right target and the
wrong test. His rule: locations, unless there is actually a bracket — and a
bracket means multiple games per team. Plus the round, always.

**So the test is appearances, not titles.** `bracket_events` counts how often
each team turns up in each named event; one team twice makes it a draw. Duke
opens the Maui Invitational on Monday and plays the final on Wednesday, so
Maui is a bracket. The CBS Sports Classic is two games and four teams, so it
is a doubleheader with a sponsor, and its rows say New York.

**It has to be read across days.** Inside any one day every team in a
tournament plays once, which is precisely what made a bracket indistinguishable
from the things it is not. `bracket_events_for` reads four days either side;
the site build reads its whole range once and hands the same set to every tab,
so no two days can disagree about an event.

Measured over Thanksgiving week and the December window: **35 named events are
brackets, 13 are not.** The thirteen are the ones you would name yourself —
ACC/SEC Men's Challenge, CBS Sports Classic, Hall of Fame Series, Indy
Classic, NABC Hall of Fame Classic, Bad Boy Mowers Series, A10/American
Showcase, Jacksonville Hoops Showdown. Every one is a game, or a set of games,
where nobody plays twice.

**The round is now always printed with the name**: "Battle 4 Atlantis -
Championship Bracket", "Fort Myers Tip-Off - Beach Division". Three days of
"Fort Myers Tip-Off" said nothing about which half of the draw or how far in.
The narrow-screen fallback swaps the event for the town and keeps the round:
"Nassau - Championship Bracket".

Gone with the old test: the one-town rule and `BRACKET_WORDS`, both of which
were this morning's approximations of a signal ESPN does not reliably give.
Worth recording that ESPN's `round` field is "regular-season" on every college
basketball game all season, and that only an MTE's closing day carries a round
in its note — openers carry a division, or nothing.

## 2026-11-08 — an event is a tournament, not a title

A college neutral-site row names the event when it is really an event, and the
town otherwise. Two tests now, where there was one.

The old test was "more than one game shares this name today". That let the
ACC/SEC Men's Challenge put its title on a row in Chapel Hill — eleven games
on eleven campuses, which is a scheduling agreement, not a place anyone is
going. So a multi-team event now has to be in **one town** as well as in more
than one game. That also drops the Hall of Fame Series, which plays Boston and
Phoenix on the same night.

The other half is the one he actually asked for, and ESPN hands it over: when
a game sits in a bracket, the note says so after the dash — "Magic Bracket",
"Palms Division", "Fifth Place", "3rd Place Game". **A named bracket counts on
its own**, without a second game to back it up, which is what rescues a day
the ESPN Events Invitational has thinned to a single tie. "Kissimmee" was a
poor answer to what that game was.

Two tails look like brackets and are not. "Campus Game" is ESPN saying this
one is *not* at the event's site, and "Hall of Fame Series - Orlando" is a
town. Neither contains a bracket word, so neither matches — which is why the
test is a word list rather than "has a suffix".

**Counted on the whole day's fixtures now, not on the games kept.** The page
keeping one game of a tournament does not make it less of a tournament, and
that game is usually the best one in it. The function's own docstring had said
this all along; the call site had been passing `kept` and quietly winning.

Measured across Thanksgiving week and the December window, five neutral games
change: the Magic Bracket tie and the Players Era championship gain their
event's name, and three Hall of Fame Series rows give theirs up.

## 2026-11-08 — the day strip was sized for the wrong week

Sixteen tabs spilled onto a second row. The strip had been measured once, on a
day whose dates happened to be short, and the note in the CSS recorded that
measurement as if it were the answer.

Tabs are not all the same width: "Nov 7" is 43.2px and "Nov 10" is 48.6px, so
the bar grows through the month as the single-digit days fall off the front of
it. The worst case is every tab two-digit, which is every day from the 10th
onward — 876px against an 860px column at the old 8px padding. It had been
over the line since 2026-11-02 and nobody was looking at the right week.

Now sized for that worst case and not for today: 7px padding, 5px gap, 829px,
31px in hand. Measured in the browser rather than estimated, on the real page
with the real font. `flex-wrap` stays as the net if `--days` ever grows.

## 2026-11-06 — a detail line is one line

Northwestern-Virginia Tech on 11/20 wrapped its event name onto a second
line on his phone. Now:

- A leading "The" is dropped from event names ("Greenbrier Tip-Off").
- A row naming a multi-game event also carries the town (`data-alts`), and
  the page measures the line on the reader's own screen -- after the webfont,
  on a tab change, on resize, after each live update -- and falls back to the
  town when the name does not fit. Built for `_where`; any other line can
  offer shorter forms the same way.
- Anything still too long is cut with an ellipsis rather than wrapped
  (`.s-note` is `nowrap` with `min-width: 0`, without which a grid item will
  not shrink to cut at all).

The real 11/20 event name was not visible from here; tested with stand-ins
at 320, 375, 430 and 1000px.

## 2026-11-05 — the upsets the filters threw away

A ranked team's November cupcake is dropped by `max_spread` -- and that is
exactly the game that becomes news when the cupcake wins. Three parts, for
CFB and CBB, and only where the favourite is RANKED (`upset_side`, so his own
rules about rivals and too-close rankings still hold); a betting favourite
alone never counts.

1. **Hidden rows.** `collect(..., lurkers=True)` -- the app build only; the
   console and `--text` never see them -- adds every dropped game with a
   ranked favourite, flagged `_lurk`. It renders in its usual section as
   `.row.lurk`, hidden, with `data-reveal`. A heading or card holding nothing
   else is wrapped `.lurk-sect` and hides with it. The game count ignores them.
2. **The live script reveals one** when the favourite loses, or earlier at a
   point from `upset_watch.reveal`: CBB, underdog leading or tied at the half
   (and so at any point after), or within 3 from the 10:00 mark of the second
   half; CFB, underdog leading or tied at the half (and after), or within 8 in
   the fourth.
   Once shown it stays shown, through a reload, even if the favourite pulls
   away -- a row that came and went would read as a fault.
3. **The next morning's build** puts back any dropped game whose ranked
   favourite lost, so it is on yesterday's tab as an ordinary result. A
   comeback that was revealed live but ended in a favourite's win is not.

**The live scoreboard request now falls back to the build's `groups`.** The
script asked ESPN with no `groups`, and a dropped game is the likeliest kind
to be missing from what ESPN features by default. It still asks that way
first, and repeats the request with `groups` only when a row it is watching
is missing -- with them a college scoreboard is every Division I game, so
asking that way every minute would cost a phone real data. Never checked
against ESPN from here: it may be that the default already includes every
ranked team's game, in which case the second request simply never fires.

Tested by faking ESPN in a browser: a Kentucky-Lipscomb row stayed hidden
with Lipscomb up 10 in the first half and with Kentucky up 1 at the break,
appeared at 35-35 at the half, stayed when Kentucky went up 15, and survived
a reload; on a day with no other basketball, the heading appeared with it
and the "No games match" line went.

## 2026-11-04 (later) — the Nations League third-place match is Soccer

The US in the third-place match is still his team, but not an event: it now
sits in Soccer, rather than up in Highlights with the semis and the final or
down in National with the group games. `3rd-place-match` came out of the
league's `promote_rounds` and a new `soccer_section_rounds` names it, under
both spellings since this competition's slug has not been seen --
`third-place` is now a knockout word too, or the round would go unlabelled.
On a phone it reads `Nations Lg Third`; the final was already `Nations Lg
Final`.

## 2026-11-04 — Nations League in phone shorthand

On a phone the detail line now reads `Nations Lg Qtrs - 1st Leg` and
`Nations Lg Semis`; desktop keeps `Concacaf Nations League Quarterfinals`.
A league can carry `phone_detail`, phrase -> shorter phrase, and the row
writes both wordings with CSS choosing by width -- the build cannot know the
screen. Only the Nations League uses it so far.

## 2026-11-03 (later still) — halftime is the end of a half

UCLA led Arizona at the break and the score stayed white. The live upset
rule waits for `after_period` to be done, and at halftime ESPN still reports
`period: 1` with `STATUS_HALFTIME` -- so the first half read as unfinished
until the second tipped off. A break (`HALFTIME`, `END_PERIOD`) now counts as
the next period, in the build (`period_over`, `_period_now`) and the live
script alike. Rival rules use the same count, which matters most for soccer,
where they can only wait on a period.

The Gonzaga score still lit orange after the rebuild for a separate reason:
PR #1 carried the id fix but not the retired saved states, so the browser
painted back its pre-fix copy -- mood and all -- over a build that had it
right.

## 2026-11-03 (later) — the scores were right, the names were swapped

What the page actually showed was **Purdue 78, Gonzaga 72, Gonzaga struck
through, the score orange for an upset** -- Gonzaga's real 78-72 win with the
two sides exchanged. Neither fix below explains that; they were guesses made
before the detail came in.

The build and the live script both place a team by ESPN's `homeAway`, and
they read it at different times: 6am and the evening. If ESPN changes which
side it calls home in between -- the plausible case being a neutral-site
game re-designated during the day; the feed itself could not be checked from
here -- every number the live script writes lands on the other name, and the
strikethrough and the upset colour follow it. Faked that way (Purdue home at
the build, Gonzaga home in the evening feed), the old script reproduced the
report exactly.

Rows now carry `data-home-id` / `data-away-id`, and the live script places
each competitor by team id, falling back to `homeAway` only when neither id
matches.

## 2026-11-03 — Gonzaga beat Purdue, and the page said otherwise

Reported from the live page that evening. ESPN was not reachable from where
this was fixed, so the feed for that game was never seen; both ways the live
script could have named the wrong winner are closed, and each was reproduced
in a browser against a faked scoreboard before and after.

**The first poll to say Final was the last one.** A finished row dropped out
of `rowsToWatch`, and its state was remembered and painted back on every
reload, so a scoreboard that went final a beat before its score did -- or
corrected the score afterwards -- held that result for the rest of the night.
Faked as Purdue 70-68 Final then Gonzaga 71-70 Final, the old script struck
Gonzaga and kept doing so through a reload. A game the page sees go final is
now re-checked for 30 minutes (`SETTLE_MS`, its start remembered as
`finalAt`); finals the build printed, and remembered ones from before this,
carry no `finalAt` and are left alone as before.

**The `winner` flag outranked the score in every sport.** It was added on
10-27 for penalties and aggregates, where the scoreline names the wrong side.
Outside soccer the scoreline cannot, so the flag adds nothing there and has
one way to hurt: a flag set on Purdue with Gonzaga ahead 71-70 struck the
side that scored more. `result_of` and the live script both read it for
soccer only now; the Atletico aggregate case still lands the same way.

## 2026-11-02 — a race decides, and then says nothing

Third pass. The gap is gone too, so a race is no longer written on the page in
any form. Yesterday's Lions game now reads `Minnesota Vikings 15 · Detroit
Lions 19 · Final · FOX` and that is the whole row.

He kept the games. That is the part worth being clear about: `race.py` still
derives the Vikings and the Packers from live standings every morning, their
games are still pulled onto the page, and the note on the watchlist entry is
still what keeps them — `watch_note` drives `keep`. What went is every attempt
to explain it: the chip, the caption, the odds line, and now the gap.

So `watch_context` is gone — the list, the stamp, the join, and the branch in
`detail_of` that appended it. `_context()` in `race.py` went with it, and the
`points_league` local that was computed for nothing else in `derive`. `gap()`
itself survives, because `snapshot()` still writes the gap into
`output/history/<league>.csv` for the standings app; the history is deliberately
untouched, being a data file for something else rather than page furniture.

The detail line is now round, series, aggregate and neutral-site venue — the
state of a tie, which is all it was ever meant to be.

## 2026-11-02 — a race says one thing now: the gap

Second pass, same afternoon, and it finishes what the entry below started. The
`Playoff Race` caption is gone from the detail line, and the odds line is gone
from under the date. A race row now reads `Lions 19 · Vikings 15 · 1 GB` and
nothing else.

**The caption.** `label_for` printed plain `Playoff Race` for the four quiet
leagues and `MLS - Playoff Race` for MLS. Both branches went, which left
`CHASE_NOTES` with no reader at all and `REASON_LEAGUES` used by nothing — MLS
was the only league that ever reached it, and it now just gets its own name.

**The odds line.** `race.status()` put `Detroit Lions 66% to make the
playoffs` under the date for every day of a live race: November through
February for the NFL, March to April for the NBA and NHL. Months of a number
with nothing to do. With it gone the `league["_race"]` bookkeeping inside
`derive` was dead too.

That turned out to be worth a request a day. `odds.odds_for` was called for
every league with a live race so that the line would have a number; the only
other consumer is the `race_min_odds` floor, which the NBA and NHL do not set.
It is now fetched only where a floor exists — NFL and MLB — so two leagues
stopped paying ESPN and FanGraphs for a figure nobody reads.

**Two dead stamps went with them.** `game["watch_notes"]` lost its last reader
when the captions went, and `game["watch_note"]` had not had one for longer:
the singular drives `keep` as a local, but the copy on the game was read by
nothing. `watch_context` stays — it is the `1 GB`.

Documentation: the README's own description of the odds line was half
invented. It promised **"MLB race hidden - Detroit Tigers at 5% to make the
playoffs (floor 20%)"** for a suppressed race; `status()` returned an empty
string in that case and always had.

## 2026-11-02 — the race chips go, the race stays

The `Division Race` / `Wild Card Race` chips beside a matchup are gone. The
race itself is untouched: the Vikings and the Packers are still on the
watchlist this month, their games still show, and the gap is still on the
detail line.

The chip only ever repeated something. In National an NFL row already read
`Playoff Race · 2 GB` under the matchup; the chip on the right said
`Division Race` a second time. Outside National the caption is suppressed for
the four he knows on sight, so the chip was the only mention — but "2 GB" on a
Vikings row was written to stand alone, and does.

Chases were the only thing `tags_for` could return; everything else had been
pruned as noise years ago. So removing them emptied the whole tag channel, and
it went with them: `tags_for`, `MAX_TAGS`, `game["tags"]`, the `.tags` and
`.chip.why` rules, the `--watch-ink` colour, the slot in the row template and
the `[...]` entry in the text digest. `solo` now turns on networks alone,
which is all it was ever really asking.

Three more documentation errors fell out of it. README's own Tags section
named them `Division Chase`, `Wild Card Chase` and `Playoff Spot Chase` — none
of which the code has ever produced. It gave the National caption as `NBA -
National TV` and `NFL - Playoff Race`, when the four quiet leagues print no
league name at all: plain `Playoff Race`, or nothing. And the playoff-race
section still said a doubly-qualified row "carries both tags", which is now
both gaps.

## 2026-10-29 — a sweep for dead weight, which mostly found none

Audited every file for bloat and for documentation that had drifted. The
honest headline is that there was very little: **no unreferenced function in
any module, no unused import in any file**, and the `.gitignore` already
covers every generated thing. What did turn up:

**`sort_rank` was read by nothing.** Twenty leagues carried it; no line of
code has ever looked at it. Order comes from `soccer_order`,
`highlight_order`, `national_windows` and start time. A knob that looks live
and is not costs more than it saves, so it is gone, along with
`section_teams`, the same story in one league.

**The Week 0 branch went.** `power_conference_extra_days`/`_dates` let the
Power Four rule fire on the last Saturday of August; 2026 was the last Week 0
and no config has set them since. Its own comment said a rule left behind
would misfire every August. Removing it also retired `_in_dates`, which had
exactly that one caller.

Kept deliberately: `spread_exempt_teams` and `spread_exempt_windows` are
unused but they *work* — an unused capability is not the same thing as a lie.
`_ordinal` stays duplicated in `filters.py` and `render.py`, four lines each;
sharing it would mean importing a private name across modules to save
nothing.

**Three documentation fixes, all of them things the README asserted that were
not true.** It still described Week 0. It credited the national-feed rule to
a config key `national_only_display` that has never existed — the split is
read in `espn._broadcasts`. And the college basketball rules listed Big Ten,
ranked and the networks but never mentioned the power-conference rule at all,
let alone yesterday's Saturday limit on it.

Verified behaviour-neutral rather than assumed: 14 November rebuilt on the
old code and the new, 33 of 238 kept both times, identical per league.

## 2026-10-29 — level on points is level in the table

The place beside a club came off ESPN's `rank`, which breaks every tie on
goal difference. Bournemouth and Tottenham both on nine read as 13th and
14th, as though a goal swing somewhere had settled something between them.

Counted from the points now: the place is the number of clubs clear of you
plus one, and `t-` says it is shared. Both are **t-13th**, Fulham alone on
eight is 15th, and Palace and United on seven are **t-16th**. A club alone on
its total keeps the plain ordinal. ESPN's rank is still read for
`table_top`, which wants a single number.

MLS gets it too, and the grouping had to survive for it: ESPN files the two
conferences as separate tables, and an Eastern club on 40 is not level with a
Western one on 40. `espn.soccer_groups` returns one list per table for that
reason.

## 2026-10-28 — basketball keeps football's Saturday

Two high majors with nothing else to say for themselves was reason enough to
keep a game on any day of the week, which is how Creighton at Kansas State
turned up on a Tuesday in November — grey, unranked, no line. Fine midweek.
On a Saturday in February it meant thirteen of them at once: Georgetown at
Marquette, Georgia Tech at North Carolina, Ole Miss at LSU, none of them
ranked, none on a network, none of his.

So basketball now carries the same `power_conference_days` football has —
every day but Saturday — and for the same reason. Saturday still earns its
place the other ways: a poll place, a line inside `max_spread`, one of the
big four networks, or being a Big Ten game. 6 February goes from 34 cards to
21; the November Tuesday is untouched, Creighton included.

## 2026-10-28 — Los Angeles Golf Club in the visible black

Their colour is true black, and an explicit entry in `team_colors` returns
straight out of `_colour()` with no contrast check, so the stripe was simply
not there. `#45454e` instead, the same charcoal Newcastle and Fulham wear.

## 2026-10-27 — the loser is the side that went out, not the side that lost

A cup tie level after extra time is settled on penalties, and the second leg
of a European tie on aggregate, and the page was reading neither. Tottenham
beat Atletico 3-2 in March and went out 7-5, so **Atletico were struck
through for winning the tie**; Paris drew the final 1-1 and lifted it 4-3 on
penalties, which read as two italics on a match that produced a champion.

**ESPN answers this itself.** Each competitor carries `winner`, and it is set
on the side that ADVANCED -- true for Atletico on a night they lost. That is
now the first thing read, with the scoreline as the fallback for a feed that
does not carry it; both sides unmarked is also how ESPN writes a genuine
draw, which the scores then agree with. No arithmetic, and nothing to get
wrong about away goals or the order of the legs.

It also carries `shootoutScore` per side, `aggregateScore` on the second leg
only, `leg: {value: 2}` and a prose note. The shootout is now printed, as
`(PSG 4-3 pens)`, because otherwise the strikethrough on a 1-1 final has
nothing explaining it. The field that used to hold the aggregate is named
`decider` for that reason, and penalties come before aggregate in it.

One function, `filters.result_of`, answers it for the strikethrough, the
italics and the good/bad colours alike, and the live script mirrors it so a
tie that ends while the page is open lands the same way. The live script does
not rewrite the caption, so the pens line waits for the next build.

## 2026-10-27 — TGL, for the two clubs he follows

Simulator golf is two teams a match, so ESPN files it like an ordinary
league -- home, away, colours, a national broadcast -- and it needed no new
reader. One trap: each event carries **two competitions**, the triples
session and the singles, and the existing code already takes `competitions[0]`,
which is what keeps a match to one row.

Only **Motor City Golf Club** and **Los Angeles Golf Club**, through
`favorites` plus `national_teams`, so they reach National rather than the
Highlights shelf. 14 matches are on the schedule between 27 December and 24
February; seven involve one of the two, and more weeks are still
unpublished.

TGL is deliberately absent from `quiet_night.blocked_by`, as college hockey
is: a match here is not a reason to hide the night's NBA.

## 2026-10-27 — the series score says who before it says what

`(2-2 Tied)` is back to `(Tied 2-2)`, and `(3-0 MIL)` to `(MIL 3-0)`, undoing
the flip of 2026-09-30. Score-first lined the numbers up down a card, but a
score on its own says nothing until you know whose it is, and it is not how
anyone says it out loud. The two-legged soccer aggregate follows:
`(3-1 ARS)` is now `(ARS 3-1)`. Its level case keeps its shape, because
`agg` is a unit, not a team and nothing is being named there.

Both the build and the live script format it, so both were changed --
`filters._series_short` and `seriesShort` in `site.py`.

## 2026-10-02 — ESPN+ stops speaking for every NHL game

ESPN+ carries every out-of-market game, so printing it said nothing: across a
month of fixtures it was the only national feed on **132 of 169** games, while
the ones actually worth knowing about were on NHL Network, ESPN or TNT.

It is dropped for the NHL unless **Disney+** sits beside it, which is how the
streaming exclusives are marked -- 9 games in that month, all carrying
`Disney+ / ESPN+ / Hulu`, and those read **"ESPN+"**: Disney+ is how the
exclusive is recognised, not what he would open. Disney+ and Hulu are hidden
for the league through a `hide_networks` of its own, and the test is made
against what ESPN reported rather than what survived that hiding -- otherwise
burying Disney+ would take ESPN+ down with it.

A new per-league `hide_networks_unless`, because ESPN+ means something quite
different elsewhere: on a college Saturday it is the only way to watch, and 52
college football games and 9 college hockey games still name it. Checked both.

The 132 now show no network at all, which is the honest answer -- there is no
channel to tell him about.

## 2026-10-01 — the series score follows the final whistle

A playoff caption used to carry the series as it stood at 6am. It now updates
when the game ends, and **no arithmetic was needed**: ESPN moves its own
summary the moment the result is in. Measured over the wild card round --
after the second games the summaries read "Series tied 1-1", "CHW win series
2-0", "NYY win series 2-0".

The series sits in a slot of its own, `<span class="series">`, which the live
poll rewrites. The slot is emitted **empty** for a postseason game whose series
has not started, because ESPN says "Series starts 10/3" there -- no score, so
nothing to print, and without an empty slot a Game 1 could never gain
"(1-0 ATL)" without a reload.

`seriesShort` in the browser mirrors `_series_short` on the server. Checked by
pulling the shipped function out of the built page and running every wording
ESPN actually produced -- "ATL leads", "CHW lead", "SD wins", "Series tied",
"Series starts 10/3", empty and null -- all eleven agree with the Python.

**A trap worth remembering:** `APP_JS` is a plain Python string, so a `\b` in a
regex inside it becomes a backspace character, not a word boundary. It was
written into the page invisibly and silently broke the match. The lookahead
`(?![A-Za-z])` says the same thing with nothing for Python to eat.

## 2026-09-30 — the series score comes first

`(ATL 1-0)` is now `(1-0 ATL)`, and `(Tied 2-2)` is `(2-2 Tied)`. The score is
the thing being read, and it lines up down a card of playoff games where a
three-letter code and a four-letter one do not.

Checked against real series summaries in three sports -- ESPN writes "ATL
leads series 1-0", "CHW lead series 1-0" and "Series tied 1-1", and all three
wordings come out right.

## 2026-09-29 (later) — the four leagues stop naming themselves

"MLB · NL Wild Card Game 1" is now "NL Wild Card Game 1", and an ordinary
national-TV night in the NFL, NBA, NHL or MLB carries no caption at all. He
knows which sport he is looking at; in the playoffs the round already says
what the game is, and on a Tuesday there was nothing to add.

What survives is the chase -- "Playoff Race" -- without the league in front of
it, because that one says why the game matters rather than restating the
badge.

MLS is deliberately left naming itself: it shares the section with the rest of
the soccer, where the competition is the thing worth knowing. College Football
and College Hockey are untouched for the same reason. Checked across all six.

## 2026-09-29 — prices for baseball and hockey, and two words

**MLB and NHL show the moneyline, not the handicap.** The run line and the
puck line are -1.5 on nearly every game, so they said almost nothing. No extra
request was needed: both sports already carry the price in the odds `details`
("ATL -205", "WSH -170") alongside that -1.5, and the parser that reads it for
soccer now serves them too, behind an `odds_moneyline` flag on the two
leagues. Football and basketball are untouched and still show spreads.

Checked that nothing else leaned on the old value: `_spread_points` reads the
raw `details` string, which has not changed, and the blowout rule only applies
where `max_spread` is set, which is the college leagues alone.

**"National TV" is gone from the caption.** It named the reason a game was
picked up rather than anything about the game, and in a section where every
row is on national TV it said the same thing on all of them. The playoff-race
note stays.

**"Gm" is now "Game"** -- `ALCS Game 5*`.

## 2026-09-28 (later) — the split threshold was a day early

`split_within_days` was 12 and should be 11. The kickoffs are settled two
Mondays before a Saturday and reach ESPN the Tuesday after -- and that Tuesday
is **eleven** days before the game, not twelve. At twelve the card is still
sitting on the Monday with nothing announced, which is exactly what he saw:
10 October showing Afternoon, Primetime and Time TBD on the Monday twelve days
out.

Now one "Football" heading today, splitting tomorrow morning. Boundary
re-checked: 11 days out splits, 12 does not.

## 2026-09-28 — asking hours early, because GitHub answers hours late

The morning build has been missing or very late all week, and it is not ESPN
and not git. A push or a manual run publishes in about a minute, every time.
Scheduled runs are the only thing failing, and they fail in **both** repos:

| repo | asked (UTC) | actually ran, 27 Sept (UTC) |
|------|-------------|------------------------------|
| sports-daily  | 10:00, 11:00, 12:00, 14:00 | 15:10, 15:40, 16:57, 18:37 |
| games-history | 10:00, 11:00, 13:00        | 14:53, 15:32, 22:52 |

Four to five hours late, consistently, and on the 28th neither had fired at
all by 7:41am Eastern. Moving the minutes off :00 the night before changed
nothing.

So the slots are now asked for early: **05:13, 06:11 and 07:07 UTC**, on top of
the honest ones. Delayed four or five hours, at least one of those lands in
the 6am Eastern slot or an early catch-up, in either season. Run **on time**
they arrive at 1, 2 and 3am Eastern, and the gate throws them out for being
the wrong hour -- so if the delay ever disappears this costs nothing and the
honest 10:17/11:23 slots take over again. Every combination was worked through
before committing.

This is gaming an undocumented delay and it deserves watching. The robust fix
is a trigger from outside GitHub, which is still on the table.

## 2026-09-28 (later) — no windows until the kickoffs are actually known

College football kickoffs are set about two Mondays out, so the times only
reach ESPN around twelve days before. Sorting a day further off than that into
Early, Afternoon and Primetime splits a card that is almost entirely TBD
across windows nobody has chosen yet -- three headings, and everything under
the fourth.

`split_within_days: 12`. Beyond it, one "Football" heading; the ordinary sort
already puts the known times first and the TBDs behind them, so nothing else
was needed.

Boundary checked to the day, with every weekday temporarily allowed so only
the count was under test: 11 and 12 days out split, 13 and beyond do not. On
the real build, 3 October at six days out carries the three windows and has no
TBDs at all, while 10 October at thirteen shows one heading with 3:30 and
10:30 at the top and every TBD below them.

## 2026-09-28 — NFL/NHL Network spelled out, windows that sink, and the clipped day tab

**"NFL Net" and "NHL Net" read in full.** Measured first, because the right-hand
column is tight: NFL Network is 67px and NHL Network 69px against a 74px
budget, the same as USA Network which has always fitted. MLB Net and NBA TV
were left alone -- he named these two.

**A finished football window sinks.** On a Saturday, once every game in Early
Window is over it drops below the windows still to come, and the afternoon
follows it down, so what is left to watch stays at the top. Finished windows
keep their own order among themselves.

This had to be live, not build-time: the page is built once at 6am, when
nothing has finished. Each window is wrapped as `.fwin` with its position in
`data-window`, and `resortWindows` re-orders them after every poll and on
load. Tested by pulling the shipped function out of the built page and running
it over five states: nothing finished leaves the order alone, Early finished
gives Afternoon > Primetime > Early, Early and Afternoon give Primetime >
Early > Afternoon, all finished leaves it alone again, and the section after
the block stays put in every case.

**The last day tab was cut off on desktop.** Sixteen tabs come to 908px against
the 860px column, so the bar scrolled -- fine on a phone, where a swipe is the
obvious move, but on a desktop it just looks broken. Above 769px the tabs are
a little tighter and may wrap, which fits all sixteen on one row with nothing
clipped; below that it is the same scroller as before. Checked at 1280px and
at 375px.

A `sports-daily` entry was added to the shared `.claude/launch.json`: the
preview pane turns a local file into a data: URL and had been serving a stale
snapshot, which cost an hour of chasing a bug that was not there. Serving
`output/site` over HTTP makes what is on screen match what is on disk.

## 2026-09-27 — an asterisk, four abbreviations, and the 4:05 leak he spotted

**"If Necessary" is an asterisk.** ESPN writes "Game 7 If Necessary"; the page
now says `ALCS Gm 7*`. The words cost more width than they carry, and on a
phone the round already fills the line.

**ALDS, NLDS, ALCS and NLCS keep their abbreviations.** They were being spelled
out by `round_spellings`, which is where that expansion lived. The Wild Card
and the World Series still read in full, which is how he wrote the example.

**He was right about the 4:05 games.** `mark_standalone` marks any game that is
the only one in its kickoff minute -- which is how Thursday, Saturday, Monday
and Thanksgiving night are found with no network list to maintain. On a Sunday
it is wrong: the 1:00, 4:05 and 4:25 slates are regional, and a week where a
single game happens to sit alone at 4:05 was pulling it in as though it were
Sunday night. Measured over the season: **twelve** such games, ten at 4:05 and
two at 4:25.

`standalone_windows` now names the hours that count on a named day -- Sunday
before 1pm or from 8pm, which keeps the London morning games and Sunday night
and drops the rest. A day the config does not name is unrestricted, so nothing
else moved: re-scanned, no Sunday afternoon game survives, and Thanksgiving's
1:00 and 4:30, the Christmas games and the December Saturdays are all still
there.

## 2026-09-26 — a missed build was taking the live scores down with it

Two complaints, one cause. `todayPanel()` returned the panel for **BUILT**, the
day the page was built for, while `refresh()` asked ESPN about the **real**
date. On any normal morning those agree. When a build runs late or not at all
they do not, and the poller then held yesterday's rows while reading today's
scoreboard: no id ever matched, so nothing updated -- and it kept polling every
minute to achieve it. A stale page was not merely stale, it was dead.

It now prefers the panel for the real day and falls back to the build's. The
page carries a fortnight of days, so the real one is almost always in there.
The app opens on it too, and moves the word "Today" onto that tab, giving the
build's own day its weekday back -- opening on the stale day is what "it is not
synced" looks like from the sofa.

Verified both ways: a page doctored to claim it was built yesterday now opens
on the real day, labels the tabs "Fri / Today", and watches 23 rows where it
watched none; an ordinary current build is unchanged.

**Why the builds are missing.** Every cron sat exactly on the hour, which is
the most contended minute on Actions and the first to be dropped. On the 25th
neither morning slot fired at all; on the 26th nothing had fired by 9am
Eastern, and the previous day's runs had landed at 15:07, 15:40 and 16:22 UTC
-- three hours late. All five are now at odd minutes. The gate is untouched, so
this is only about when GitHub is asked.

ESPN was ruled out first, from the page's own origin: the app's exact request
returns 200 with 65 events, so the API and CORS are fine.

## 2026-09-25 — the morning build did not run, and Iowa had gone gold again

Kyle noticed the app was a day behind. It was: the page said 24 September at
half past seven on the 25th. **Neither morning cron fired** -- not late, not
gated, simply absent, the last scheduled run being the previous morning.
GitHub drops scheduled runs under load rather than only delaying them, which
the existing catch-up slots were built for; they just were not late enough.

Two more crons, 14:00 and 16:00 UTC, and the gate now takes any Eastern hour
from 7 to noon as a catch-up rather than only 7 and 8. That covers the rest of
the morning in both seasons -- 14:00 UTC is 10am Eastern in summer, 9am in
winter; 16:00 is noon and 11am. A catch-up still builds only when the day has
not been built, so the day-per-build rule is unchanged.

The hour test is `10#$hour`, forcing base ten: 08 and 09 are not valid octal
and would abort the arithmetic. Checked across hours 05 to 23.

Separately, **the Iowa override had reverted to the gold alternate in BOTH
config.json and the shared Colors sheet**, which is why it was yellow again --
the sheet is merged over config at build time, so fixing one alone would not
have held. Now `#45454e` in both, the visible black chosen for the Premier
League clubs rather than the near-black `#231f20` it carried before, which
measures 1.27:1 against the row and reads as no stripe at all.

## 2026-09-24 — division rivals hand the stripe to their opponent

`tint_backs_opponent`: one of these playing anyone not on the same list gives
the stripe to the other side.

- The rest of the Lions' division: Packers, Vikings, Bears
- The rest of the Tigers' division: White Sox, Guardians, Royals, Twins
- Beaten by anyone: Avalanche, Blackhawks

Only when ONE of them is playing. Two meeting is a division game with nothing
to choose between them, so it falls through to the ordinary rules and ends up
grey. His own teams are deliberately not on the lists: `mine` answers first, so
a Lions or Tigers game never reaches this and would be coloured wrongly if it
did — checked both ways round.

Colour only. These are not watchlist entries and pull nothing onto the page,
unlike the Rooting tab, because the ask was about the bar rather than about
which games show.

Placed after your own teams, the rival rule and the Liverpool/Manchester
pairing, and before the leagues' preferred clubs. Twelve pairings by hand, all
nine names resolved against ESPN, then real fixtures: Avalanche v Dallas moves
from grey to Dallas green, while Vikings v Lions and Bears v Lions keep the
Lions' blue.

## 2026-09-21 — the one name that cannot fit beside a spread

"Washington Commanders (-1.5)" wrapped to two lines on a phone. Measured: the
name cell is 145px, the name alone is 151px, and with the line it needs 177px.

It really is the only one. Every display name in the four American leagues,
measured in the page's own font: Washington Commanders 151px, then Minnesota
Timberwolves 146, Oklahoma City Thunder 139, Columbus Blue Jackets 136. Only
the first cannot fit with a spread beside it.

**There is no room on the right to take.** That column is 84px, a 74px budget
after the rule and the padding, and the widest thing in it across 131 rows is
"ESPN Unlmtd" at 70px with "USA Network" just behind at 68.5 — 4px of slack,
and both are names he asked to spell out. The rank column is the real spare
space, 18px plus a 6px gap reserved on every row including the NFL and NHL
games that never have a rank, but even reclaiming it leaves 169px against the
177 this row needs.

So: the name, and only when that side carries the line —
`short_name_with_spread`, an exact-match table of one. Without a spread the
full name still shows, which is most weeks: two of the five Commanders
fixtures checked had no line posted, and in a third Seattle was favoured, so
all three kept "Washington Commanders".

**"Wash. Commanders" was asked for and does not fit** — tested in the real row
rather than estimated, and the full stop is worth about 2px more than there is.
"Wash Commanders" fits on one line, as do "WSH Commanders" and "Washington".
Went with the closest one that works.

## 2026-09-20 (last) — the football section splits by kickoff window

On Saturdays from August to November, the Football section carries three
headings instead of one:
Early Window before 3pm, Afternoon from 3pm to 7pm, Primetime from 7pm,
written "Football | Early Window" and so on. Which
games are in the section, and the order they sit in, are decided elsewhere and
untouched -- this only says where the headings fall.

`day_body` already renders whatever headings `sections_for` emits, and the
console reads the same function, so neither needed changing. Outside those
months, on any other day, and with the config block absent, it is one
"Football" exactly as before -- a lone Thursday night game under a "Primetime"
heading of its own says less than a plain one does.

A kickoff ESPN has not set belongs in no window, so it gets a fourth heading of
its own rather than being filed under a time nobody chose. On a Saturday a week
out that is most of the card: 26 September splits 2/5/4 across the three
windows, while 3 October has two primetime games and twelve under TBD. The TBD
group shrinks as the week closes in.

Boundaries checked at the minute: 14:59 is Early, 15:00 Afternoon, 18:59
Afternoon, 19:00 Primetime. December falls back to a single heading.

## 2026-09-20 (later still) — Cornell football, playoff captions, TBD kickoffs

Three unrelated things.

**Cornell football moved to National.** `highlight_teams` demotes a pinned team
as far as Highlights and no further, so a new `national_teams` goes one step
on: still yours, still kept, but filed with the ordinary sections. Only the
football: Cornell basketball and hockey stay in Highlights, which is what the
per-sport lists now say. Its Highlights tiebreak rule went with it — Cornell
football can no longer land there, so the rule could never fire again.

**A playoff game no longer says "National TV".** It says what it is instead —
`NBA · East Semifinals Gm 4 (NY 4-0)`. The round, game number and series score
were already being built by `detail_of`; the reason suffix was simply crowding
them out. Suppressed on an event round only, so an ordinary Tuesday on TNT
still explains itself.

**A kickoff ESPN has not been told yet says TBD.** It files one as 05:00Z with
`timeValid` false, which renders as a real midnight — 37 of 51 college football
games on one November Saturday. The flag is the only way to tell that apart
from a genuine midnight start, so it is carried through as `time_tbd`.

Those games also sink within their section, below every game with a real time,
which needed the flag adding to all four sort keys. The console had its own
time formatter and kept printing 12:00 AM after the page was fixed — the same
split that hid the Highlights ordering a fortnight ago.

## 2026-09-20 (later) — one place apart is no upset, except at the top

A fourth rule in `upset_watch.too_close`: a gap of one anywhere in the poll is
not an upset, unless both sides are top five. #1 against #2 still is; #5
against #6 is not, since #6 is outside the five.

This needed the rule shape widened. `between` and `within` are both optional
now -- a rule may set either or both -- and `unless_both_top` lets a rule stand
down at the sharp end of the poll. A rule setting neither `between` nor
`within` would swallow the whole poll, so it is ignored rather than trusted.

It also settles the straddle cases left open by the bands: #10 against #11 and
#19 against #20 fall inside no single band, but they are one place apart, so
they are out now too.

Sixteen cases by hand, including every top-five pairing one place apart and
the first pair outside it. On real fixtures one more game joins the three from
earlier: #24 Oklahoma against #20 Missouri, which is the 20-25 band rather than
this rule.

## 2026-09-20 — two ranked sides can be too close to be an upset

When BOTH teams are ranked, a result near enough to the form book no longer
turns the score orange. Three bands, in `upset_watch.too_close`:

| both ranked | gap that still counts as close |
|-------------|-------------------------------|
| 6-10        | 2 or fewer |
| 11-19       | 4 or fewer |
| 20-25       | any gap |

A band needs BOTH ranks inside it, so a pair straddling two bands -- #19
against #20, #10 against #11 -- is still an upset. That is the literal reading
of the rule and worth knowing, since those pairs look close to the eye.

Applied in `upset_side`, which is where eligibility is decided, so it removes
the orange from the live game and the final alike. Nothing else changes: a
game with an unranked side is untouched, and #1 against #5 still counts.

Fifteen boundary cases checked by hand -- each band's edges, each band's gap
limit one either side, and both straddles. Then against real fixtures: exactly
three games change, #12 USC v #13 Penn State, #9 Texas A&M v #10 Alabama, and
#11 BYU v #15 Texas Tech in the basketball.

## 2026-09-13 (later) — the Rooting sheet is live

Pointed at his new sheet, tab `Teams` (not `Rooting` -- the tab name is config,
so it matches what he actually built). First read needed link-sharing turned
on: `?usp=sharing` opens for a signed-in owner, but the gviz endpoint has no
credentials and got a 401 on the whole document until General access became
"Anyone with the link".

Two rows in it, and they behave: Western Michigan as Against hands the stripe
to Rice, Buffalo and Toledo in turn; Oklahoma as For takes crimson.

**`Oklahoma` is ambiguous and it shows.** `_matches` is substring, so it also
catches Oklahoma State -- and because a watchlist hit is reason enough to keep
a game, three Oklahoma State games that were being dropped are now on the page
marked "Rooting For", in Oklahoma State's orange. Measured with the list on and
off, side by side. `sports_daily.py --check` already names the problem
("matches 7 teams"), and it runs after the rooting rows are merged, so the tool
for this existed; the fix is one cell -- `Oklahoma Sooners`.

Worth noting for the next list he writes: a rooting row does not merely colour
a game that was already showing, it pulls the game in. That is the same power
a watchlist entry has always had, but it is more surprising here.

## 2026-09-13 — a Rooting tab he can edit himself

A second Google Sheet, read like the Colors one: **Team | Side | Sport |
Expires**, where Side is For or Against, a blank Sport means every competition,
and Expires is what lets a list that changes by season retire itself.

Built to sit where the playoff-race teams sit rather than where the rivals do.
Rooting against deliberately does NOT reuse the `rival` note: that note promotes
a game into Highlights, and these are meant to stay in the bottom section and
change nothing but the stripe. So there are two new notes of their own, and
`_tint` reads them behind every other category — rooting for takes its own
colour, rooting against hands the stripe to whoever might beat them.

Superseded by anything closer to home, which is the point: the loader skips a
team the watchlist already names, and `_tint` reaches the rooting block only
after your own teams, the rivals, the Liverpool/Manchester pairing and the
leagues' preferred clubs have all passed. Verified: the Chiefs against Buffalo
gives Buffalo the stripe, the Chiefs against the Lions gives it to the Lions.

Only the stripe. The orange and grey final-score rules name their teams
directly in `outcome_colours` and are untouched, which is what he asked for.

A missing or unreadable Side is skipped with a warning rather than defaulting
to For: rooting for a team you meant to root against is the one mistake this
tab must not make quietly.

Dormant until `rooting_sheet.sheet_id` is filled in; with it blank the build
says so and changes nothing.

## 2026-09-11 — a stripe of its own for Liverpool and the Manchester pair

Two of Liverpool, Manchester City and Manchester United meeting now takes
`#38b2ff`, in every competition. Before, the domestic competitions greyed the
game as a standoff, and Europe — which names none of them in
`tint_prefer_teams` — fell through to the home side's colour.

A top-level `tint_pairs` list, checked in `_tint` straight after your own team
and the rival rule, so it cannot be reached by a game involving Tottenham,
Arsenal or Chelsea. Verified: City–United and Liverpool–City in the league,
United–Liverpool in the FA Cup and Liverpool–City in the Champions League all
take the new colour; Liverpool–Everton still backs Everton, Arsenal–City still
gives City the stripe, Tottenham–Liverpool stays Tottenham's.

## 2026-09-09 (Highlights, final) — Cornell split by sport

Cornell no longer sits in one place. Hockey leads the list, basketball follows
the playoffs, and football goes last of all — behind even the soccer group.

Two keys were needed, and the second only after the first went wrong:

- **`except_teams`** — a rule stands aside so a later one can have the game.
  Without it the college football group, which takes any football game, caught
  Cornell on the way past and the rule at the foot of the list was unreachable.
- **`named_only`** — the league or sport becomes a filter rather than a net.
  Written without it, "Cornell, in basketball" behaved as "any college
  basketball game", so every one of them ranked third and the rivals' own
  basketball group never fired at all. Caught in testing: Notre Dame–Duke and
  Michigan State–Purdue both came back ranked `(2, 1)`, which is Cornell's slot.

Final order, verified with sixteen games on one minute:

    College Hockey > Playoffs > Cornell basketball > USMNT > Tigers > Pistons
      > Red Wings > Atlanta > Cavs > College Football (OSU > MSU > ND)
      > College Basketball (MSU > OSU > ND) > soccer (Arsenal > Chelsea > rest)
      > Cornell football

## 2026-09-09 (later, Highlights again) — hockey to the front, Cornell with his teams

College Hockey now leads `highlight_order`, ahead of the playoffs.

Two things came out of checking which of his teams actually reach Highlights,
over nine dates spanning the year:

- **The Lions, Tottenham and Michigan never do** — 2, 5 and 6 games in the
  sample, all Main Slate. Only the leagues carrying a `highlight_teams` entry
  demote a pinned team, and none of those three is on one.
- **The USMNT never does either.** Its four competitions carry no
  `highlight_teams`, so a pinned United States game stays on the Main Slate.
  Its rule is kept, since it was asked for and would start working the day that
  changes, but it cannot fire today. (Worth knowing for the next probe: without
  the Sheet, those competitions have no favourites at all — `team_group` is
  what lends them the USMNT, and it is applied when the Sheet is read. A local
  run makes those games look dropped when the cloud build pins them.)
- **Cornell always does** — 8 of 8. It sits with his own teams rather than
  behind the rivals in the college groups, which is what "my teams first, then
  rivals" means; without that a Cornell football game ranked behind Ohio State.

Verified with fourteen games on one minute: hockey, playoff game, Tigers,
Pistons, Red Wings, Atlanta, Cavs, Cornell football, Ohio State football, then
the basketball and soccer groups in their own orders.

## 2026-09-09 (last) — Highlights gets a cross-sport order

The tiebreakers added earlier ordered Highlights only within a sport, so an
Arsenal match and an Ohio State game kicking off together tied. `highlight_order`
is now one list read top to bottom, his own teams first and the rivals after:

    Playoffs > USMNT > Tigers > Pistons > Red Wings > Atlanta > Cavs
             > College Football > College Basketball > soccer

The rank is a pair — which rule, then where inside it — so "College Football
before College Basketball" and "Ohio State before Michigan State" are one
mechanism at two depths, and the sport orders written earlier are unchanged
underneath.

A rule naming only teams needs one of them present. A rule naming a league, a
sport or the postseason takes any game that fits, behind whichever teams it
also names: that is what keeps "Arsenal, then Chelsea, then any other soccer"
working now that soccer sits at the foot of a longer list.

"Playoffs" is `is_event_round`, not the `postseason` flag — soccer does not
carry one, and a competition names its own knockouts instead. Same test
National already uses for its leading card.

Verified with fourteen games forced to the same minute: they came out in
exactly that order. Start time still decides everything before the tie, and
finished games still sink; both re-checked.

**Not in the list, so last against a same-minute game:** Cornell, Michigan, the
Lions and Tottenham — they were not named, and all four do reach Highlights
sometimes, Cornell most often. College Hockey has no group of its own either.

## 2026-09-09 (later still) — tiebreakers for games starting together

Every section sorted on start time alone, so two games kicking off the same
minute fell in whatever order the leagues happened to be read. Each section now
says how to separate them, through `sort_key_for`:

- **Highlights** — Arsenal, then Chelsea, then any other soccer; College
  Football Ohio State, Michigan State, Notre Dame; College Basketball Michigan
  State, Ohio State, Notre Dame. Config, in `highlight_order`.
- **Football and Basketball** — the best rank in the game, lowest number first;
  a game with neither side ranked goes last.
- **National** — Soccer, College Football, College Basketball, NFL, MLB, MLS,
  NBA, NHL. MLS is named in its own slot rather than counting as soccer.

Only the tie is affected: the start time still decides everything before it,
and finished games still sink to the foot of their section. Both checked.
National's two cards still come first of all, which is not a tiebreak but the
card split itself.

**The console had drifted from the page.** `sections_for` exists so the two
cannot, and its docstring says as much — but `sports_daily.py` was building
Main Slate and Highlights by hand from a plain start-time sort and handing only
the remaining three sections over. So the page ordered Highlights correctly
while the console showed Chelsea last of five 10:00 kickoffs, which is how this
was noticed at all. It now passes every game through the splitter.

Unlisted competitions sort last against a game starting the same minute:
College Hockey in National, and anything in Highlights that is neither soccer
nor college football or basketball. Nothing was said about how the sports
compare inside Highlights, so those ranks can tie and the sort is left stable.

Still true in the console only: National's two cards print as one flat list, so
a leading-card game can appear above an earlier-starting ordinary one. The page
draws them as two cards with a gap. Pre-existing, untouched.

## 2026-09-09 (later) — a neutral stripe for all-Big Ten games

Two unranked Big Ten sides had nothing to separate them, and the stripe fell
through to the home team's colour — which says nothing about a game whose
interest is the conference rather than either side. They now take **`#0085ca`**,
the Big Ten's own blue.

The colour is sampled, not guessed: the conference logo
(`ncaa_conf/500/5.png`, id 5) is exactly two colours, `#0085ca` over 59% of the
opaque pixels and the wordmark over the rest. It reads well as a stripe at
4.12:1 against the row, and its hue keeps it clear of the `#9a9a95` that means
"nothing worth rooting for".

`_conference_neutral` sits on the fallback path, which is the whole reason
"not Main Slate or Highlights" needed no section test: a game claimed by one of
your teams or by a rival has already taken its colour and never reaches it.
Confirmed on real fixtures — Michigan v Rutgers and Michigan State v Michigan,
both all-unranked-Big Ten, stay in Main Slate in Michigan's yellow, and
Michigan State v UCLA stays in Highlights with UCLA's blue, because the rival
rule hands the stripe to the opponent.

Checked over three football Saturdays and three basketball dates: every
all-Big Ten game with two unranked sides turned blue, every game with a ranked
side kept the colour it had, and the controls — a Mountain West side against
UCLA, Cornell against Princeton — were untouched. Basketball needed no work of
its own; the rule keys on the conference, so leagues without one answer "" and
fall through.

## 2026-09-09 — Telemundo pushed Peacock off the derby

Manchester United v City on the 14th showed **Tele** rather than Peacock. ESPN
sends `["Peacock", "Tele"]`, and `Tele` is how it abbreviates Telemundo. The
streaming rule then did the rest: Peacock is on `streaming_networks`, which
exists so a game on NBC does not also say Peacock, so the moment any
non-streaming name is present it wins — and `Tele` counted as one.

`hide_networks` already carried Universo, Telemundo Deportes, TUDN and ESPN
Deportes. It never carried the bare `Tele`, which is the only spelling ESPN
actually sends.

Surveyed every national network name across all 21 competitions and seven
months first, rather than patching the one fixture. `Tele` appears 24 times and
`Univision` once; `Telemundo Deportes`, `TUDN` and `TUDN USA` never appear at
all. All three of `Tele`, `Telemundo` and `Univision` are now hidden.

Checked that hiding them can never blank a row: of the games carrying a
Spanish-language feed, **none** has it as the only national entry — 61 carry an
English one alongside. Re-run over the season, the 46 affected games now print
USA Network (26), Peacock (9), NBC (4), ESPN+ (3), NBCSN (2), Apple TV and
ESPN2. None is left without a network.

## 2026-09-08 — Porto in the other two European tables

`team-names.json` is keyed by competition, and `FC Porto -> Porto` was listed
only under the Europa League. Added to the Champions and Conference tables so
the club reads the same wherever it turns up.

Nothing on the page changes today: Porto plays in the Europa League this
season, where the short name was already being printed. What prompted this was
a fixture list in the conversation showing ESPN's raw names, not the app's.

Checked the rest of the tables for the same per-competition gap, a month at a
time because the scoreboard endpoint caps a long range at 100 events — 540
fixtures over the full European season, 36 clubs in each competition. No other
club is shortened in one table and left long in another.

## 2026-09-07 (night) — club membership by id, and Eintracht into National

Two things, both asked for after the last change.

**`clubs_from` matches ids now, like `both_clubs_from`.** It was matching
names, and the pool includes abbreviations, which collide across countries.
Measured against the competitions this app carries:

| code | on the continent | in England |
|------|------------------|------------|
| BRE  | Brest            | Brentford  |
| BAR  | Barcelona        | Barnet, Barnsley (FA Cup) |
| BOL  | Bologna          | Bolton Wanderers (FA Cup) |
| MIL  | AC Milan         | Millwall (FA Cup) |

So "a tie with an English club in it" would have counted Brest, and the FA Cup
pool makes it worse. Nothing had gone wrong yet — none of those clubs has been
in the European draw this season — which is exactly why it was worth fixing
while it was cheap.

Behaviour is unchanged where it currently matters: 67 European fixtures across
six matchdays, and names and ids agree on every one of them, both for the
`clubs_from` rule and for which side `tint_prefer_clubs_from` picks. Bremen was
checked directly too, and no longer counts as English (it never did — see the
correction below; the club that would have was Brest).

`clubs_in` is gone, having no callers left. `_club_names` stays for the league
table, which is keyed by name and has nothing else to match on.

**Eintracht moved from the tier rules to `national_rules`.** It lands in
National, and a rule that claims the game first still takes it higher, which is
what National rules do by construction. Checked over all six of its Champions
League fixtures: five in National, and Liverpool away in Highlights on the
English-side rule. A knockout tie goes to Highlights too, since the knockout
rule keeps every Champions League game at that stage.

## 2026-09-07 (evening) — the big-four ties, and Eintracht

National gains European ties played between Spain, Germany, Italy and France:
the Champions League at any stage, the Europa and Conference Leagues once the
knockouts start. In the 2026 league phase that is Juventus–Monaco,
Villarreal–Leverkusen, Inter–Dortmund and Inter–Atlético — matches that were
being dropped outright, since the league-phase rule only kept ties with an
English club in them.

`national_rules` now runs through `rule_matches` rather than testing the day
by itself, so a National rule can say "knockouts only" in the same words the
tier rules already use. `standalone` and `from_hour` stay its own, ahead of
that call. The Premier League's two rules are unaffected: verified across
standalone and non-standalone kickoffs on Saturday, Sunday before and after
the 11am floor, and a Monday.

`both_clubs_from` is the new condition — every side from one of the named
competitions, where `clubs_from` asks only that one side is. **It matches team
ids, not names.** The union of four countries collides with English clubs on
abbreviations. Names would have put Brentford ties on the National shelf.
(`clubs_from` still matches on names and carries that same weakness —
untouched here, but worth knowing.)

*Correction, made the same evening:* this entry and its commit message named
Werder Bremen as the club sharing BRE with Brentford. Bremen is SVW. The clash
is **Brest**, and the full list is in the entry above.

Eintracht Frankfurt is kept in all three competitions whatever the round, and
takes its own red through a new `tint_backup_teams`: a club whose colour wins
only when none of the league's preferred clubs is in the game. So it is red
against Bayern or Madrid, while a non-rival English opponent still takes the
stripe — and against Arsenal or Chelsea the rival rule has already handed the
colour back to Eintracht, which is the wanted answer by a different route.
Seven pairings checked, including Tottenham (Kyle's own club wins) and a tie
with neither Eintracht nor an English side (still grey).

## 2026-09-07 (later still) — the link moves to the time and network

Tapping a game used to mean tapping the team names. The link is now the whole
right-hand cell — time, network and chips, everything behind the rule — and
the names are plain text again. Hovering underlines the time rather than a
team name.

`.right` became the anchor itself rather than gaining one inside it, so every
rule already written for that cell — the flex column, the rule down its left,
the `solo` centring — keeps working untouched. It only needed `color: inherit`
and `text-decoration: none` to undo being a link.

One real regression came out of this and was caught before it shipped. The
four-column team grid used to live on the anchor *inside* `.teams`, which took
its height from its contents. Moved onto `.teams` itself, it inherited the
cell's stretch to the row's full height, and its two auto tracks stretched
with it: on any row whose right-hand cell is the taller of the two — a row
with chips — the team names sprang **41px apart instead of 3**. `align-content:
start` pins the pair to the top however tall the row grows. Verified by
forcing chips onto every row and re-measuring: 4px with them and without.

The delicate part — the time sitting level with the first team's record and
the network with the second — is unchanged. The same measurement on the live
page carrying the old markup gives identical figures (-2.38px on a two-line
row, 10.13px on a `solo` one), so the move cost nothing there. Checked on the
phone width too: the tap target is 84x47, and the names hold their spacing.

## 2026-09-07 (later) — the red Premier League stripes

Only Arsenal, Liverpool and Manchester United should carry a red stripe. Five
other clubs did: Bournemouth, Brentford, Fulham, Nottingham Forest and
Sunderland. Nobody else — Palace, Everton, Brighton and Ipswich already had
blue overrides, and Hull's orange and Leeds' gold merely look close in a list
of hex values.

Black is what four of them actually own, and black does not work here: against
the row's `#1e1e23` a pure black stripe measures **1.27:1**, which reads as no
stripe at all rather than as black. Newcastle had been sitting like that all
along. So the four go to `#45454e`, a cool charcoal at 1.75:1 — visible, still
reading as black, and deliberately kept clear of the `#9a9a95` that already
means "nothing worth rooting for" (3.36:1 from it, so it cannot be mistaken
for the grey either). Newcastle is included, since it had the same problem.

`#5a5a64` (2.44:1) went out first and read as dark grey rather than black. One
step down the scale is not perceptible — half these shades sit within 1.2:1 of
their neighbour — so it moved three, to 1.39:1 darker than the first attempt
while still holding a 38% wider margin over the row than pure black managed.

Brentford takes the gold of the bee on its crest, `#a87b0a` at 4.35:1. A
brighter gold twins Leeds (`#FFCD00`) or Hull's orange (`#f28800`); this one
keeps 2.54:1 from Leeds and 1.51:1 from Hull, so three warm stripes in one
league stay tellable apart.

Nottingham Forest stays red. Red shirts, white shorts, no third colour: there
is nothing to move it to, and white is not available.

Checked every configured competition for a substring collision before writing
— `Sunderland`, `Fulham`, `Brentford`, `AFC Bournemouth` and `Newcastle
United` each match one club and nothing else. Written to the shared Colors tab
as well as config.json.

## 2026-09-07 — the ESPN links were 404s

Tapping a game opened an ESPN error page. The URL was built from the SPORT
rather than the league — `league["path"].split("/")[0]` — so the NFL and
college football both pointed at `espn.com/football/game/_/gameId/...`, which
does not exist. Soccer was the only sport that worked, and only by accident:
its sport and league segments are the same word, and ESPN redirects the
`/game/` it produced to the `/match/` it wants.

ESPN ships the right URL on the event, under the link whose `rel` includes
`summary`, so it is taken rather than guessed. The constructed form is kept as
a fallback for an event carrying no links, now using the league segment and
saying `/match/` for soccer.

Checked both forms against every competition with a game on the board —
17 leagues, the winter ones on an in-season date — and all 26 URLs returned
200, fallbacks included. The trailing team slug ESPN appends
(`.../401872656/patriots-seahawks`) is decoration: the id alone resolves.

## 2026-09-06 (later) — rivals against each other end grey

Two rivals meeting used to cancel the score colouring outright, so the final
read in the ordinary colour — indistinguishable from a game no rule cared
about. It now goes **grey**, whoever won: a rival won either way, so the
result is the good one and the bad one at once and neither reading is honest.

The pairing is taken from the `skip_when_both` rules already in
`outcome_colours`, so no new team lists: both sides on one rule's own list is
a derby. `rival_derby()` decides it from who is playing, which means the row
can simply carry `data-derby="1"` and the live script needs no score
comparison — it greys at the final whistle and skips the orange rules on the
way, so a derby that somehow also qualified as an upset still ends grey.

Only finals. A derby in progress stays uncoloured exactly as before, and that
already held without help: `upset_side()` refuses these games because Ohio
State, Michigan State and Notre Dame are all on `never_the_underdog`, and
`rival_live_watch()` refuses any game naming two of its own teams. Verified
over both lists in each direction, plus the pairings that are *not* derbies —
Michigan beating Ohio State is still orange, losing to them still grey, and
Tottenham drawing Arsenal still orange.

Arsenal 2–1 Chelsea was on the board the day this went in, and both scores
came out grey.


## 2026-08-29 — regional networks, yesterday tab, live-state memory

- **No regional networks anywhere.** The national-only rule was a per-league
  flag that only the NFL, NBA and MLB carried, which is why Red Wings games
  printed `FanDuel SN DET` and Pistons games (feed: `FanDuel SN DET Ext`)
  printed nothing. Now global; the flag is gone from config.json. Verified
  over seven dates and every league that it strips only regional feeds —
  SECN+, ACCN, ACCNX and the national channels are untouched, and no
  genuinely national channel is mislabelled by ESPN.
- **MLS Season Pass renders as Apple TV**, which is the actual service.
- **Yesterday is now a tab**, added in front of today rather than replacing a
  day at the end: `--days 15` builds 16 tabs. The app still opens on today,
  found by id — and so does the live-score poller, which would otherwise
  have been polling yesterday.
- **Reload no longer flashes the build's numbers.** The last live state per
  game is kept in `localStorage` under `live:<build-date>` and painted on
  load, so a reload shows what the page last knew instead of a 6am start
  time and two records. Older keys are pruned on write.

## 2026-08-29 (later) — weekday label, spread at final

- Yesterday's tab reads **"Fri"** like every other day; only today is named.
- **ESPN drops the odds node the moment a game is final** — measured over 315
  finished games across seven leagues and four dates, not one kept a spread.
  So a build never prints a line on a finished game, and the spread survives
  through the whole of live play, which is the wanted behaviour. A page left
  open through the final whistle was the exception: the live script rewrote
  the status and struck the loser but left the spread. It now removes it on
  the same pass.

## 2026-08-29 (later still) — reload on the day rolling over

A page left on screen across midnight kept showing the finished day's slate:
the reload that fires on returning to the app never ran, because you never
left. The 60-second tick now checks the date too.

It cannot simply reload until the date matches — the new build does not
publish until 6am, so from midnight the reload would fetch the same page and
go round again every minute. The time of the last reload is kept in
`sessionStorage` (it survives a reload, where a variable would not) and holds
the next off for half an hour, which also picks the morning's build up
shortly after it lands. With no storage available it does nothing at all: a
stale page is far better than a reload loop.

Verified in a browser with a stale build date and a 2-second tick: eleven
ticks produced exactly one reload, and backdating the throttle past the
window produced exactly one more.

## 2026-08-29 (later still) — "Updated" stamp, and a favicon

- **`Updated 9:10 am` under the date on today's panel only** — no other day
  has numbers that can go stale while you look at them. It is the time the
  numbers were last confirmed against ESPN, not the build time: the build
  writes its own clock into the page, every successful poll replaces it, and
  the value is stored so a reload shows the real last update instead of
  jumping back to 6am. Formatted in the page's own timezone via `Intl`, so a
  PC set to another zone still reads ET.
- Styled with the section headings' font, size and colour but **not** their
  uppercase tracking — directly under the date, that reads as a heading for
  the day rather than a note about it.
- **Added `<link rel="icon">`.** The page declared only an
  `apple-touch-icon`, so desktop browsers asked for `/favicon.ico`, took a
  404 and showed a blank tab icon. The icons were already being shipped.

## 2026-08-29 (later still) — finished games sink

A game that is over now falls to the bottom of its section, with several
finals ordered among themselves by original start time. Games still to come,
and games in progress, keep the order the build gave them.

Done in **both** places, by the same rule, so a reload changes nothing: the
build sorts on `(finished, start)`, and the live script re-sorts a card when
a row reaches `post`. For National the flag sits *after* the bucket in the
sort key — the two halves are separate cards, so a final sinks within its own
half rather than crossing the gap into the other one.

Rows carry `data-start` so the client can reproduce the build's order. The
`.row:last-child` border rule reapplies by itself when rows move.

Verified: 15 section/bucket groups across three dates sort correctly with
mixed states, and in the browser a first-row game moved to the bottom on
going final, with two finals landing in start order rather than the order
they ended.

## 2026-08-29 (later still) — draws mark the teams, not the word

A drawn game used to italicise "Final". Both team names now lean instead, so
the outcome sits where you are already reading -- and among rows whose losers
are struck through, "both leaning" reads as a different result at a glance in
a way that one italic word did not. Done in the build and in the live script
by the same rule, so a game drawn while the page is open looks like one that
was drawn before it loaded.

Checked against three real draws (Brentford 1-1 Liverpool, Everton 2-2
Brentford, Burnley 1-1 Chelsea): both names carry the class, neither carries
the loser's, and no `<em>` is emitted anywhere.

## 2026-08-30 — Premier League matches in National

A standalone Saturday match, or a standalone Sunday match kicking off at
11am ET or later, now appears in National when no other rule has claimed it.
Roughly two a month: 17 across the whole 2025-26 season, out of 114
standalone matches, the other 91 being ones the existing rules already show.

**Nothing already shown moved.** Swept the full season before and after:
266 matches kept before (38 Main Slate, 228 Highlights), 283 after (38, 228,
plus 17 National) -- zero changed section, zero disappeared.

The mechanism is a new `national_rules` block on a league's `include`, kept
deliberately separate from the ordinary `rules`. Those feed the tier, and EPL
carries `highlight_all`, which sweeps everything they match into Highlights --
precisely the catch-all these have to sidestep. A match qualifies only when
nothing else claimed it, stays tier "interest", and so files under National.

`from_hour` is a floor on the local kickoff rather than a named slot: Britain
and the States change their clocks on different dates, so the early Sunday
match drifts between 9:00, 9:30 and 10:00 Eastern across a season. The floor
turns away six matches a season, all of them that early kickoff.

EPL falls in National's **lead half**, which is what `national_bucket`
returns for any competition it does not name.

## 2026-08-31 — USA Network spelled out

`USA Net` is ESPN's own short name; the page now prints `USA Network`.
Measured at the phone's 12.5px after the webfont loaded: 68.5px against the
74px the column allows, so it fits with 5.5px to spare -- but it is now the
widest thing in that column, where the time used to set the width. Anything
longer would need a short form in `network_names`, as ACC Network and CBS
Sports Network already have.

## 2026-08-31 (later) — ACC Network and SEC Network spelled out too

Their `ACCN` / `SECN` renames are gone, so ESPN's own names print in full.
Measured at 12.5px with the webfont loaded, against the 74px the column
allows: ACC Network 67.7px, SEC Network 67.5px, both clear.

The rest stay short because they do not fit: CBS Sports Network 104.7px,
ACC Network Extra 96.3px, Big Ten Network 85.3px (never renamed -- ESPN calls
it BTN already), and SEC Network+ at 73.7px, inside the budget by 0.3px and
so not worth trusting to a different font stack.

## 2026-08-31 (later) — UConn reads as Connecticut

Added `"UConn Huskies": "Connecticut"` to `team-names.json` for all three
college sports UConn plays -- football, basketball and hockey -- following
the same pattern as BYU, LSU, SMU and the rest. The hockey section had been
empty until now.

Checked against a real fixture: Maryland at UConn on 2026-09-12 renders as
"Maryland" and "Connecticut".

## 2026-08-31 (later still) — grey standoffs, orange marquee windows

**Two of the named clubs against each other now takes the rival grey.** A
Manchester derby, or either against Liverpool, had been falling to the home
side's colour -- the same "no honest pick" the two-rivals case already
answers with `RIVAL_GREY`. Only clubs named in `tint_prefer_teams` count: an
all-English tie in Europe is a weaker coincidence and still takes the home
side, as before. Verified on all three head-to-heads in the season.

**The showcase windows print their network in the rank blue.** New
`marquee_windows` on a league, matched on network AND kickoff together:
college football's FOX noon, CBS 3:30 and NBC 7:30 on Saturdays, and the
Saturday Premier League match on NBC. Bounds are ranges, not times, because a
window can shift and because the two countries change their clocks on
different dates.

Measured over the 2025 season before choosing them. It lights 61 games and
correctly leaves alone FOX's own Saturday 3:30 window (11 games), NBC's 3:30
(3), CBS's 7:30 (3), every Friday game, and the Premier League's Sunday NBC
matches. The one judgement call is a 7:00 PM NBC kickoff, caught by the
wiggle room on the 7:30 window.

## 2026-08-31 (later still) — marquee networks are blue, not orange

Switched `.nets.marquee` from `--accent` to `--rank`, the same #8fb0d8 the
rank numbers use. Verified in the page that the two computed colours are
identical, so a marquee network and a team's rank read as one signal rather
than two.

## 2026-09-01 — grey as the default, and the trio back their opponent

**Grey is now what a game gets when nothing in it is worth rooting for**,
rather than the home side's colour by default. A league declares what saves
it, via `tint_grey_unless`:

| League | Saved by |
|---|---|
| Premier League, the English cups, UCL/UEL/UECL | nothing beyond the big six (or an English club in Europe) |
| NFL, MLB, NBA, NHL, MLS | my team or a playoff race -- a playoff *game* does not save it |
| College football, basketball | ranked, Big Ten, a rival, or Syracuse |
| College hockey | Michigan or Cornell |

Absent means the league never greys out; an **empty list** means nothing
beyond the names already checked can save it. The two are different, so the
test is for absence, not emptiness -- an empty dict would have read as
"never grey" and quietly disabled the whole rule.

Bowls deliberately do **not** get the postseason exemption: the rule is that
unranked and not-Big-Ten goes grey, and most bowls are exactly that. The CFP
is unaffected because those teams carry a rank.

**Liverpool, Manchester City and Manchester United now back their opponent**
in the Premier League and the English cups -- watched the way a rival is,
where the interest is in who can beat them. In Europe they keep their own
colour, which they reach through `tint_prefer_clubs_from` rather than the
named list, so the two cases stay separate. Verified: Forest v Liverpool
takes Forest's red, Ipswich v United takes Ipswich's blue, while in the
Champions League Leverkusen v City stays City's blue and PSV v Liverpool
stays Liverpool's red.

## 2026-09-01 (later) — playoff games grey out too

Dropped the postseason exemption from the five pro leagues and college
hockey. A playoff run you are not in is still someone else's, so an NFL
playoff game, a World Series game or an NCAA hockey tournament game without
Detroit, Michigan or Cornell now greys out like any other. Verified on real
brackets across all six competitions.

`tint_grey_unless` still understands `"postseason"`; nothing asks for it.

Kyle noted he may revisit this later -- possibly colouring by sport rather
than defaulting to grey.

## 2026-09-01 (later still) — Tigers in navy

`Detroit Tigers` overridden to **#0a2240**, which is ESPN's own primary; the
orange it replaces was the override put in because the navy trips
`invisible_colour`. An explicit `team_colors` entry outranks that test, so it
applies as written.

It is faint by design of the palette, not by accident: 1.04:1 against the
card. The Penn State override already in use (#061440) sits at 1.07:1, so
this is no worse than something already accepted. A lighter navy (#1c3f6e)
would read at 1.57:1 if it ever wants raising.

Ipswich has no usable alternate: ESPN offers only #F5F2DC, a cream that
`washed_out` rejects, so it would be swapped straight back to the blue.

## 2026-09-01 (later still) — Ipswich to a truer blue

`Ipswich Town` overridden to **#3a64a3**. ESPN gives #0000fa, a pure
electric blue; there was no alternate to take instead, since the only one on
offer (#F5F2DC, cream) is rejected by `washed_out` and would have been
swapped straight back. The override reads at 2.79:1 against the card, against
1.88:1 for the ESPN blue, and passes both the invisible and washed-out tests.

## 2026-09-01 (later still) — three club colours, and a way to write to the Sheet

ESPN gives Everton, Brighton and Crystal Palace virtually the same colour
(#0606fa, #0606fa, #0202fb), so on the page they were indistinguishable, and
the alternates were no help: Everton's is white and Palace's black, which the
washed-out and invisible rules reject, and Brighton's teal is not a club
colour. All three now carry overrides -- Everton #003399, Brighton #0057b8,
Crystal Palace #1b458f.

**The Colors tab can now be written to.** It is the master list -- three sites
read it and it is merged OVER config.json -- but Google's CSV endpoint only
reads, so every colour had to be pasted in by hand. `doGet` in
`k-money/apps-script/reminders.gs` (the script bound to that Sheet) gained a
`color` action, guarded by a token kept in Script Properties rather than in
the repo, and `set_color.py` here calls it:

    python set_color.py "Everton" 003399

It writes config.json either way, so a missing or broken endpoint cannot lose
the colour -- it prints the row to paste instead. The script forces the cell
to plain text before writing, which stops Sheets eating the leading zero of an
all-digit value: that is exactly how Penn State's 061440 became 61440.

Needs `secrets.json` (gitignored) with `colors_endpoint` and `colors_token`,
and the script redeployed as a web app.

## 2026-09-01 — soccer shows a chosen team's price, not the favourite's

Which number a soccer row carries is now decided by WHO is playing rather
than by who is favoured: the favourite's line says nothing about your own
team when they are the underdog.

| Situation | Shows |
|---|---|
| Tottenham, Atlanta or the USMNT playing | their own price, always |
| Tottenham vs a Top Six club | Tottenham's double chance |
| Atlanta / USMNT | double chance only when it is >= +100, else moneyline |
| Arsenal or Chelsea vs anyone else | the OPPONENT's double chance |
| Arsenal vs Chelsea | left alone -- no opponent to back, and neither is mine |

Top Six is Arsenal, Chelsea, Liverpool, Manchester City, Manchester United:
five clubs, because Tottenham is the sixth and never its own opponent.

Double chance is win-or-draw, two outcomes of three, so the implied
probabilities add: `1/((1/a)+(1/b))`, which reduces to `ab/(a+b)` in decimal
odds. Both derivations are cross-checked in `espn.double_chance`. The book's
margin rides along in both legs, so it sits slightly shorter than a quoted
double chance -- it is derived from the three-way market, not published.

**The draw price is not in the scoreboard.** `espn.three_way()` reads the core
API and takes the first provider pricing all three; a provider missing the
draw is skipped rather than topped up from another, which would blend two
books' margins into one number. In practice that is DraftKings; Bet 365 often
omits the draw. Called only for games already being kept, so it costs a
handful of requests per build, cached three hours.

ESPN prices about two weeks out, so more distant fixtures have no three-way
market and keep whatever the scoreboard gave. Labels are `+289 x2` and
`+185 ML`.

## 2026-09-01 (later) — the favourite for Arsenal v Chelsea, and rounder x2

Arsenal against Chelsea backs neither side, so the row now shows the plain
favourite's moneyline. It is read from the same three-way market as
everything else rather than from whichever single leg the scoreboard happened
to carry, so it is right whichever of them is at home.

Double chance is rounded to the nearest five. The last digit of a price
worked out from three others is arithmetic, not something anyone is
offering: +174 became +175, +112 became +110, -102 became -100. Quoted
moneylines are the book's own numbers and are printed exactly as given.

## 2026-09-01 (later still) — every price to the nearest five

Moneylines are rounded like the double chances now, in all three places one
can come from: the scoreboard's own `details`, the core-API fallback, and the
soccer rules here. Books quote moneylines in fives anyway, so it rarely moves
a number -- the ones it does move are those converted from a provider's
decimal or fractional price, where +383 and -141 were arithmetic artefacts
rather than anything on offer.

Point spreads are untouched: a half-point line is a real half point.

## 2026-09-03 — Week 0 retired, and expiry dates that actually expire

**The Week 0 rule is gone.** `power_conference_extra_days`/`_dates` admitted
unranked Power-Four-vs-Power-Four on the Saturday of 08-23..08-29, when Week 0
was the only thing on. 2026 was the last Week 0, and those dates are MM-DD, so
left in place the rule would have fired every August afterwards against a
normal week's card. The mechanism stays in `filters.py`; nothing sets it.

**`expires` now works from config.json.** It had only ever been honoured on
the Sheet path, so an entry written straight into `config.json` carried its
expiry as decoration and stayed for good. `filters.watchlist_for` now drops
expired entries, which is what makes a season-long interest safe to write
down: it stops following the team on its own instead of waiting to be noticed
a season late. Read against today, not the day on screen, so browsing back to
November does not resurrect somebody since dropped. An unreadable date keeps
the row and says so.

## 2026-09-04 — delayed games say how far they got, and postponed ones stop lying

**A delay now reads `Delay - 1st`.** ESPN keeps a delayed game at state "in"
and buries the period in its own prose -- `STATUS_RAIN_DELAY`, shortDetail
"Rain Delay, Top 1st". The reason does not matter; how far in it got does.
Matched on `"DELAY" in type.name`, which covers `STATUS_RAIN_DELAY` and
`STATUS_DELAYED` alike, with the period taken from `status.period`.

Each sport names that period its own way -- innings and hockey periods as
ordinals, football and the NBA in quarters, soccer and college basketball in
halves, overtime beyond regulation and extra time in soccer. The live script
carries the same table, keyed off the row's league path, so a game that goes
into delay while the page is open reads the same as one built that way.

Verified against a real Tigers-Guardians rain delay caught live: ESPN's
"Rain Delay, Top 1st" renders as "Delay - 1st".

**Postponed games no longer read as "Final".** ESPN files them as state
"post", so they were showing as finished -- and carrying 0-0, which the draw
rule then italicised as a draw on a game nobody played. They now show ESPN's
own word ("Postponed") and carry no score, no loser and no draw. Cancelled
and suspended games are treated the same way. Rare -- three across a season's
sweep -- but wrong every time it happened.

## 2026-09-04 — gviz guesses the header depth, so pin it

`gviz/tq?tqx=out:csv` decides for itself how many leading rows are header, and
when it decides more than one it does not skip them — it **merges them into a
single space-joined row** and returns that as the header. Those rows are then
missing from the read while sitting untouched in the Sheet.

The guess is driven by column type, so it changes as the DATA changes. A tab
that has read correctly for weeks starts dropping rows the moment a column
gains a value of a different kind. It cost k-money six of eight tasks the day
two were ticked and dates landed in a previously empty Done column.

`&headers=1` pins it, and is now on `GVIZ` in `sheets.py`. The Teams and
Options tabs each have exactly one header row, so there was never a reason to
let it guess. Nothing here had gone wrong yet — this is the same latent bug,
fixed before it fired.

## 2026-09-04 (later) — the blowout filter was dead on every past day

ESPN deletes the odds the moment a game goes final, so `_spread_points`
returned None for everything already played and `is_blowout` never fired
again. Games filtered out on the day quietly came back once they were over --
on yesterday's tab that was Idaho 14-66 Utah, Arkansas-Pine Bluff 14-54
Missouri and Eastern Illinois 7-59 Minnesota, three of the eight games kept.

The final margin now stands in when the line has gone. It answers the same
question with better evidence: before the game the spread is a forecast,
after it the score is the fact. Measured across nine days, it changes exactly
one of them -- dropping exactly those three -- and adds nothing anywhere.

Note the rule still only bites at build time, so a game kept this morning
stays on today's tab all day however it ends; it is tomorrow's build, seeing
it finished, that leaves it out.

## 2026-09-04 (later still) — Arsenal and Chelsea only hand the number over when beatable

Their opponent's double chance is now shown only while Arsenal or Chelsea are
the underdog of the two. Favoured, they take their own moneyline back: the
point of backing the other side is that somebody might beat them, and against
a 6.00 outsider nobody is about to.

The comparison is between the two teams, not against the draw, so a short
draw price cannot make both of them underdogs at once.

In practice this hands the number back most weeks -- all five priced fixtures
in the current window have them favoured, including at Napoli in the
Champions League. The opponent's double chance now appears only when it means
something.

## 2026-09-05 — the italic lean was being shaved off

A drawn game's names are italic, and the d of "Newcastle United" was losing
its tail on tablet. A flex item is sized to the text's ADVANCE width, which
for an italic excludes the part of the last glyph hanging past it, and
`overflow: hidden` on the name cell then clips exactly that overhang. It only
ever showed above 640px because the phone layout sets the cell to
`overflow: visible`.

`.t.drew` now carries `padding-right: 0.16em` with an equal negative margin:
the padding widens the clip box, the margin gives the space straight back to
the layout. Measured: the box goes from 106px to 108px around a 106px name,
so the lean has 1.9px to land in where it had 0.08px -- and across 113
positioned elements on the page, nothing moved.

Note the DOM cannot see this: `getBoundingClientRect` reports the advance
width, not the inked extent, so the overflow measures as zero either way. The
screenshot was the evidence.

## 2026-09-05 (later) — orange for the marquee windows, blue for what is on now

The two colours swapped jobs. The showcase network windows go back to the
accent orange (#e0834f -- the same colour K Money's Church tab gives its
headings), and a game actually in progress takes the blue the ranks use, so
"on now" reads at a glance instead of merely being bold.

**And an upset watch.** When a ranked college side is losing to, or level
with, one nobody fancied, BOTH scores turn orange -- an upset is a fact about
the game, not about one team. The underdog is whoever is unranked, or ranked
further down; two exceptions, both his: Michigan State or Ohio State doing the
upsetting is not a result to celebrate, and neither is Michigan being on the
wrong end of one. Michigan doing the upsetting still counts.

Eligibility is settled at build time and written onto the row as
`data-upset`, because ranks and team names do not change mid-match. Only the
comparison of the two numbers is left to the live script, which is the only
part that changes while you watch.

### The rankings were already right

Checked rather than assumed, because the upset rule leans entirely on them.
`curatedRank` is not one fixed poll: for college basketball it is the AP poll
(matched 13 of 13 in a January week, against 7 of 13 for the Coaches Poll),
and for college football it follows the **CFP rankings** as soon as they are
published (12 of 12 in week 14, where AP managed only 8 -- Texas Tech 5th on
the committee's list and 7th on AP's, Oregon 6th and 5th).

So no work: the app already shows AP for basketball and switches to the CFP
list partway through the football season. Note ESPN's public `rankings`
endpoint never returns the CFP poll at all -- it is core-API only, id 21,
type `cfp` -- so anyone looking there would wrongly conclude it does not exist.

## 2026-09-05 (later still) — the 0-0 bug, and results that read at a glance

**The upset highlight was firing at kickoff.** Every game is level at 0-0
before anyone has done anything, and "level" counted, so each armed row went
orange the moment it kicked off -- which is where the orange on the Ohio
State, Indiana and Houston rows came from. It was never the build: all three
were correctly quiet there. A tie now needs somebody to have scored.

**Finished games say how they went.** Orange for a result worth seeing, grey
-- the same grey as a record -- for one that went the wrong way:

* orange: an upset; Ohio State or Michigan State beaten; Arsenal or Chelsea
  beaten or held. Cancelled when both sides are on the same list, since one
  of them losing is not news either way.
* grey: a loss by Michigan, any Detroit side, the Cavaliers or Cornell;
  Atlanta United losing or drawing; Tottenham losing, or drawing with anyone
  outside the top six -- a draw with one of those is a fair result.

Good beats bad where both apply, so **Michigan beating Ohio State reads
orange** rather than staying quiet.

Who is playing is fixed and only the result is not, so the rules resolve at
build time onto the row as `data-mood="good:home:L|bad:away:LD"`, leaving the
live script a comparison of two numbers and keeping one copy of the team
lists rather than shipping them to the browser. Twenty cases checked.

## 2026-09-05 (final pass) — rival wins, live closeness, marquee back to blue

* **A rival winning greys the score**, the mirror of one losing turning it
  orange -- and cancelled when two of them play each other, where the result
  is both at once and so neither. Finals only, like the rest of that group.
* **A live college game shows orange while it is still close**, rather than
  only when the ranked side is behind: within a touchdown in football, two
  possessions in basketball, and nothing at all until the opening period is
  over, where every game is close and none of it means anything yet. The
  numbers live in `upset_watch.live` per league and ride on the row as
  `data-close="7:1"`, so the sport's own thresholds stay in config rather than
  in the browser.
* At **full time** the test goes back to the strict one: the favoured side
  actually lost. A three-point win stops being orange the moment it is over.
* Marquee networks are **blue again**.

## 2026-09-05 (last pass) — Notre Dame, and rivals in trouble while it is on

**Notre Dame joins Ohio State and Michigan State everywhere**: never the
underdog in the upset test, orange when beaten, grey when winning.

**A new live rule, running after the existing ones rather than instead of
them.** The upset test only speaks about ranked sides; this one does not care
about rankings at all, so a rival struggling against nobody in particular
still shows:

* Arsenal or Chelsea level or losing, at any point.
* Ohio State, Michigan State or Notre Dame level or losing in football, once
  the first quarter is over.
* The same three in basketball, once ten minutes of the first half have gone.

That last one needed the **clock**, not just the period: basketball counts
halves, so "ten minutes in" cannot be said in periods. `after_clock` lets a
rule accept its own period once the clock is down to that many seconds, and
`espn.py` now carries `status.clock` for it. Verified at the boundary: 12:00
left in the half stays quiet, 8:00 left lights up.

Two rivals playing each other cancels the rule, as everywhere else.

### The grey was being stripped on load

The build painted Tottenham's 0-0 at Forest grey correctly -- the class was in
the served HTML -- and the live script then removed it. `applyState` toggled
both colour classes from the state it was given, and a state remembered from
before these colours existed carries no `mood` at all, so the toggle cleared
what the build had put there. On a finished game, which is never polled again,
nothing ever put it back.

Two changes: the toggle now only fires when the state has an opinion
(`mood !== undefined`), so a state that predates the feature leaves the
build's own answer alone; and the memory key is versioned, so widening what
gets remembered retires the old entries rather than trying to interpret them.

Reproduced the original failure with a hand-seeded legacy state, then
confirmed the row keeps its grey through it.

### Arsenal and Chelsea wait for the second half

A goalless first half is the ordinary state of a football match and says
nothing yet; by the second it is a result taking shape. Soccer numbers its
halves as periods 1 and 2, so `after_period: 1` is exactly that.

Worth noting for anyone extending this: `after_clock` assumes a clock that
counts DOWN, as the American sports do. Soccer's counts UP -- a finished match
reads 5400 -- so a soccer rule must use `after_period` alone.

### A finished match was still quoting a price

Tottenham's row read "Final" and "+165 ML" together. My own doing: every other
sport goes quiet at the whistle because the SCOREBOARD drops its odds there,
which is the property the rest of the code leans on -- but the soccer rules
read the three-way market from the CORE API instead, and that keeps serving a
price for a match that is over. The bypass took the safeguard with it.

`soccer_line` now declines a finished or called-off game outright, which is
also one fewer request per such row.

## 2026-09-06 — the adaptive icon, and what took it away

Adding a tab favicon on 2026-09-05 pointed `<link rel="icon">` at
`icon-192.png` -- the same file the manifest declares `maskable`. One asset
was then both the plain favicon and the adaptive app icon, and Android stopped
applying the mask.

Checked first that nothing else had moved: the manifest has not changed since
the app was built, and the icon art is safe-zone compliant either way -- the
ring's outer radius is 0.34 of the square, inside the 0.4 a maskable icon
allows, on a ground that fills the corners. So the art was never the problem.

Two changes. The favicon gets **its own file** (`favicon-32.png`, 172 bytes),
so nothing in the HTML names a file the manifest claims. And the manifest now
declares **`any` and `maskable` as separate entries** rather than one
`"any maskable"`: a combined purpose leaves the browser to choose, and one of
the two always ends up wrong. The same file can serve both -- it just has to
say so twice.

## 2026-09-06 — Iowa keeps its black

Iowa's ESPN primary is #231f20, a warm near-black. `invisible_colour()` rejects
it and the alternate stands in, which is why the stripe was gold. Kyle asked
for the black, knowing it reads darker than the rule normally allows — the
Chicago White Sox have been #000000 by override since well before this.

An override wins outright in `_colour()`, ahead of both visibility checks, so
the Sheet row is the whole fix. Written with `set_color.py`, which puts it in
the shared Colors tab AND config.json.

The key is **"Iowa Hawkeyes"**, not "Iowa". Overrides match by substring
(`label.lower() in name`), so "Iowa" would also have repainted Iowa State,
Northern Iowa and Upper Iowa. Checked all four after the write.

## 2026-09-07 — Iowa back to gold, in both apps

Yesterday's black `#231f20` measured **1.02 contrast** against the card. It was
invisible here and on k-money, which is exactly why `invisible_colour()`
rejected it before the override went in. Kyle asked for it back on ESPN's gold
`#fcd116` (11.28) once that was pointed out.

Written with `set_color.py`, so the shared Colors tab and `config.json` both
moved and k-money picks it up on its next build.

Worth remembering how this was framed: the ask was "flip Iowa back to yellow,
to be consistent with Sports Daily". The two were never inconsistent — the
black lived in the tab BOTH read, so both showed black. The real fault was
visibility, not agreement. Check what the pages actually render before
accepting the reason given for a change.
