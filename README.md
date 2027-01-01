# Sports Daily — the day's games, filtered

Builds a web app of the games worth watching, a fortnight at a time, across
the 24 competitions in `config.json` (pro, college and soccer), in five fixed
sections with **my teams** in Main Slate at the top. Games come from ESPN's
public scoreboard API, no key and no account; a few gaps are filled elsewhere
(the Big Ten hockey table, FanGraphs' playoff odds).

Everything you would change day to day lives in **`config.json`** in this
folder. A Google Sheet front end exists and is optional; it is off.

```
python site.py                     # builds the 15-day app into output/site/
python sports_daily.py                    # writes output/today.html
python sports_daily.py --text             # print to the console instead
python sports_daily.py --date tomorrow    # or 2026-09-05, 09/05, yesterday
python sports_daily.py --check            # validate the sheet's team names
python sports_daily.py --no-sheet         # ignore the sheet, use config.json only
python sports_daily.py --open             # open the page when done
```

Python is not on PATH. Use the full interpreter path:
`C:\Users\kyleh\AppData\Local\Programs\Python\Python312-arm64\python.exe`

## The app

**Live at https://kyeill.github.io/sports-daily/** — open it on a phone and
Share -> Add to Home Screen for an icon and a full-screen launch.

`site.py` builds an installable web app into `output/site/`: fifteen days in
one page with a sticky day picker, plus a manifest, icons and a service worker.
Every day is inlined, so switching days is instant and works offline — no fetch,
no JSON round trip, ~62KB for the lot. A cold build takes about two minutes.

The page is **dark only**, deliberately: it is read at a glance and should look
the same on every device rather than following each one's system setting.

GitHub Actions rebuilds and publishes it to GitHub Pages once a day, early
morning Eastern, and on every push (`.github/workflows/build.yml`; see
Automation), which is what makes it work when this machine is off. On a phone, open the Pages URL and **Add to Home Screen** for an icon
and a full-screen launch.

Verified from a bare clone: the build needs nothing but Python and `requests`.
Verified live: the service worker registers and caches the page and the ESPN
logos, so a loaded day survives going offline.

**Nothing depends on a machine at home.** The cloud build also records
the games-back history and commits it back to the repo, so it accrues every day
whether or not anything local ever runs. (College basketball projections were
refreshed from Kyle's PC until 2026-12-20; see Automation for why they went.)

`sports_daily.py` still works locally for a single day or an arbitrary date --
useful for checking a rule change before pushing -- but it is optional.

## Editing your teams

Three lists at the top of `config.json`, keyed by league:

| key | meaning |
| --- | --- |
| `favorites` | pinned at the top, and drives that league's playoff race |
| `following` | pinned, but never drives a race (the Cavaliers case) |
| `watchlist` | Other highlights; the `note` becomes the badge on the row |

A `watchlist` entry is `{"team": ..., "note": ..., "expires": ...}` where
`expires` is optional `YYYY-MM-DD` and drops the row once the date passes.

After any edit:

```
python sports_daily.py --check
```

which validates every name against ESPN and flags typos, names that resolve
nowhere, and ambiguous entries — `Michigan` matches eight teams in college
football, including Michigan State, who is a rival rather than a favorite.

A broken edit reports the offending line rather than a traceback. Notepad is
fine: it writes a BOM, and the loader reads `utf-8-sig` for exactly that reason.

The nested `rules`, `tier3_rules` and `postseason_rules` blocks are where the
soccer and March Madness logic lives; a subtle change there alters behaviour
without breaking anything visibly.

## The optional control sheet

Off by default, and not needed. `sports-daily-control.xlsx` (regenerate with
`make_template.py`) is a template you can import into Google Sheets, share as
**"anyone with the link can view"**, and point `control_sheet.sheet_id` at. Its
only advantage is editing from a phone. When set, its two tabs override the
three team lists and the per-league options above.

It is read over the gviz CSV endpoint, which needs no credentials.
Deliberately not gspread — that pulls in `cryptography`, which is what broke on
this win-arm64 box during the dynasty rebuild.

**Teams tab** — `Sport | Team | Tier | Note | Expires`

| column | meaning |
| --- | --- |
| Sport | NFL, NBA, MLB, NHL, EPL, CFB, CBB, CHKY |
| Team | full name; validated against ESPN by `--check` |
| Tier | `favorite` (pinned, drives the race), `follow` (pinned only), or `watch` (Other highlights) |
| Note | shown as the badge explaining why a highlighted team is there |
| Expires | optional `YYYY-MM-DD`; a past date drops the row automatically |

`Expires` is what keeps a manual row from silently outliving its reason. Most
of the time there is nothing to expire: Key opponents is derived from live
standings, not typed in.

**Options tab** — `Scope | Option | Value | Notes`. Scope is `All` or one sport.

| option | effect |
| --- | --- |
| `enabled` | turn a whole league off |
| `show_all_games` | show that league's entire slate |
| `national_tv_only` | keep only national broadcasts |
| `standalone_only` | keep games that are the only one in their kickoff slot |
| `include_postseason` | every playoff game, whatever else is set |
| `playoff_race` | add live race opponents to Key opponents (see below) |
| `race_from_month` | month the race logic starts, e.g. `11` |
| `race_min_odds` | playoff-odds floor as a percent, e.g. `20` |
| `conferences` | either team's conference matches (substring) |
| `power_conferences` + `power_conference_days` | conference list, limited to given days |
| `major_networks` + `major_network_days` | network list, limited to given days |
| `note_matches` | headline contains one of these words |
| `rules` | composite tier-2 rules: every condition in one rule must hold |
| `tier3_rules` | the same shape, but the game lands in Key opponents |
| rule `round` | matches `event.season.slug` (`league-phase`, `round-of-16`, `mls-cup`) |
| rule `clubs_from` | at least one side belongs to that competition |
| rule `table_top` | at least one side is this high in the league table |
| rule `days` / `months` | limit a rule to certain weekdays or months |
| rule `source` | which feed the game came from, e.g. `FBS` |
| `exclude_exhibitions` | global: drop preseason and friendlies (default on) |
| `postseason_rules` | per-round rules that replace the regular ones in a tournament |
| rule `require` | the rule applies only when the headline contains this |
| `race_until_season_end` | end the window at the real end of the regular season |
| `race_last_days` | alternative: run only this many days before it ends |
| `race_only_last_spot` | just the last-spot holder, skipping the division leader |
| `race_until_settled` | stop once your team clinches or is eliminated |
| `hide_finished` | drop games already over |
| `show_odds` | the spread |
| `show_records` | W-L beside team names |
| `timezone` | IANA name, `All` scope only |

Favorites are **always** kept regardless of the options — the rules only ever
add games, never subtract. The **exceptions** are two. `exclude_exhibitions`
(on by default): preseason games and friendlies are dropped everywhere, even
for a favorite, because nothing is at stake. And the blowout rule, which a
watchlist team does *not* escape — see below. A blank cell means "leave it
alone", never "turn it off".

Edits land on the next run; the sheet is re-read every two hours (and always on
a manual run). If it is unreachable the last working copy is used and the page
says so at the top, rather than quietly rendering an empty watchlist.

After editing team names, check them:

```
python sports_daily.py --check
```

```
  ok   MLB              favorite  Philadelphia Phillies
  BAD  MLB              watch     Phillhies -- did you mean Philadelphia Phillies?
```

## How each sport is set up

**NFL** — Lions pinned; for neutral games, `standalone_only` keeps exactly the
standalone windows and nothing else, plus every postseason game.

Preseason is excluded globally, which matters here: the standalone rule cannot
tell August from November on its own, and a preseason week has five nationally
televised games alone in their slots.

`standalone_only` is a time-slot rule, not a network list: a game qualifies when
it is the only one kicking off at its time. Verified against real weeks, that
catches TNF, SNF, MNF, all three Thanksgiving games and the December Saturday
specials, and rejects all eleven regional Sunday-window games. It needs no
maintenance when broadcast deals change, and `national_tv_only` would not work
here at all — ESPN marks the regional CBS and FOX windows as national, so on a
typical Sunday 13 of 13 games qualify.

A December Sunday comes out at 2 games kept from 14.

**MLB** — Tigers pinned, plus the AL Central and wild card races from July.
**Only his own teams escape the blowout rule outright.** It used to spare the
whole watchlist as well, rivals included, and that let a hand-written sheet
entry put Louisville by thirty-four and Ohio State by forty-two on the page.
**His call, and not to be undone:** naming a team in the sheet asks for that
team's games, not for its cupcakes, so a watchlist game answers to the line
like the rest of the card. Michigan and Cornell are untouched by this, and
Cornell is on `never_drop` besides.

**A watchlist team answers to the line in non-conference basketball only**
(`spread_watchlist: "non_conference"`, his call, said twice: first of rivals,
then "preserve conference games (always)" of the rooting-for list). The
conference schedule is the season -- the table moves, and an ugly night at
Rutgers is still the Big Ten -- while November's cupcakes are nobody's idea of
a game. Ohio State hosting Mississippi Valley State goes; Ohio State hosting
Penn State stays at any number, and so does Marquette over Xavier. Football
says nothing, so its watchlist keeps the exemption whole.

**Below the top division is off the page.** `exclude_lower_division` was a
basketball rule and is now a football one too: an FCS visitor on a Power Four
Saturday is a tune-up, and nothing else can see it -- Vegas does not price
these, so there is no line for the blowout rule to read. Over a season it
takes 852 football games off.

**`never_drop` is the end of the argument.** A team named there cannot be
taken off the page by any rule: below the top division, an FCS bracket, an
exhibition, a blowout, a crowded night, or the ledger. It holds **Cornell**,
whose whole schedule is Ivy League and therefore sits underneath rules written
for other people's cupcakes. It is deliberately not every favourite -- the
same exemption would put thirteen Lions, Pistons and Red Wings preseason games
back, and preseason is what `exclude_exhibitions` was written for.

**His own teams are exempt, and have to be.** Cornell's football is an Ivy
League side playing Ivy League sides: every game it has is below the top
division, so without the exemption the rule would take the whole schedule
rather than the cupcakes it is aimed at. A favourite is already spared the
blowout rule for the same reason -- these tests ask whether a game is worth
watching, and that is settled once it is his.

**A missing line is not the test.** Twenty-eight FBS-against-FBS games have no
spread at any one time, and they are not mismatches: they are rivalry weekend,
still too far out for Vegas to have priced. Hiding on the absence of a line
would have taken Michigan-Ohio State with it.

**No tier 2 at all**: a neutral baseball game does not earn a row. On a typical
night that is one or two games, not fifteen.

**NBA** — Pistons pinned, Cavaliers **followed** (their games appear, but they
never drive the race). No tier 2. Race runs **March 1 to the end of the regular
season**, shows only the team holding the last playoff spot (seed 10, the last
play-in place), and stops the moment the Pistons clinch or are eliminated.

**Postseason** — every playoff game in all four American leagues, from the
wild card round to the final. All-star games are *not* postseason in ESPN's
data (they are season type 2 with teams like "AL VS NL"), so they stay out
without needing a rule.

**NHL** — Red Wings pinned, same race rules. No tier 2, no odds gate (no source
exists for hockey), so `race_until_settled` and the short window do the work
that the odds floor does elsewhere.

`favorite` versus `follow` matters when a league has two: the race follows your
favorites **in the order listed**, so it cannot drift to the other team just
because they climbed the standings.

**College football / basketball / hockey** — Michigan and Cornell pinned in all
three. Ohio State, Michigan State and Notre Dame are watchlist rivals in football
and basketball, tagged `Rival`; Syracuse rides along in the same two, tagged
`Other`. Every CFP and college hockey postseason game is included;
March Madness has **its own rules, which replace the regular-season ones**:

* **First weekend** (First Four, 1st and 2nd rounds) — Big Ten teams, Notre Dame
  and Syracuse
* **Sweet 16 onward** — every game, ignoring rankings and networks
* **NIT and the College Basketball Crown** — the same short list throughout:
  Big Ten, Notre Dame, Syracuse (favorites always come through anyway)

That replacement is the point. In March every tournament team is ranked and on a
major network, so leaving the normal rules switched on would pull in the whole
bracket from day one.

Rules are tried in order, and a rule's `require` failing means "not this rule"
rather than "not eligible" — so an NIT game headlined "NIT - 1st Round" falls
past the NCAA rules, which require the championship headline, to the one meant
for it. Getting that wrong would have silently swallowed the NIT.

| date | round | kept |
| --- | --- | --- |
| Mar 17 | First Four (+ NIT) | 0 of 10 |
| Mar 20 | 1st Round | 3 of 16 |
| Mar 22 | 2nd Round | 3 of 14 |
| Mar 26 | Sweet 16 | 4 of 4 |
| Mar 28 | Elite 8 | 2 of 2 |
| Apr 4 | Final Four (+ Crown semis) | 2 of 4 |
| Apr 6 | National Championship | 1 of 1 |
| Mar 19 | 1st Round | 6 of 16 |
| Apr 1-2 | Crown | 2 of 34 NIT/Crown games — Minnesota and Rutgers |

One display quirk: during the tournament ESPN's curated rank **is the seed**, so
a row reads "#9 Iowa at #8 Clemson" rather than showing AP ranks.

**College football tier 2:** any **Big Ten** game; any game with an **AP top-25**
team (ESPN's curated rank switches to the CFP rankings once they exist, which is
what you want); any **Power Four vs Power Four** game **midweek only**; any
**FOX/CBS/NBC/ABC** game **on Saturdays involving an FBS team**; and every bowl
and CFP game.

The FBS requirement is why the two college-football feeds are labelled: FBS is
`groups=80`, FCS is `groups=81`, and a rule can demand the game came from the
FBS one. Without it an FCS season opener on ABC qualifies as a "National Game".

**College basketball tier 2:** any Big Ten game, any ranked team,
FOX/CBS/NBC/ABC games **Friday through Sunday**, and any game with **both
sides** from the ACC, Big Ten, Big 12, SEC or Big East -- that last one
**every day but Saturday**, football's rule for football's reason: Saturday
carries more basketball than the page can hold, so a game needs a rank, a
line or a network to earn its place that day.

**College hockey tier 2:** none — Michigan and Cornell, conference tournaments
and the NCAA tournament.

Measured against real days last season:

| day | kept |
| --- | --- |
| Sat Oct 18 (CFB) | 24 of 102 |
| Fri Oct 24 (CFB) | 1 of 5 — the one midweek Power Four game |
| Sat Dec 27 (bowls) | 8 of 8 |
| Sat Jan 24 (CBB) | 24 of 136 |
| Tue Feb 3 (CBB) | 9 of 31 |
| Fri Mar 20 (hockey) | 5 of 5 — conference tournaments |
| Sat Mar 28 (hockey) | 2 of 2 — NCAA regionals |

Two things make college different from the pro leagues:

* **Full names are mandatory.** Matching is substring, so `Michigan` also means
  Michigan State, Central Michigan and six more — and Michigan State is supposed
  to be a rival, not a favorite. `--check` now flags any entry matching more
  than one team.
* **College football needs two fetches.** FBS is `groups=80` and FCS is
  `groups=81`; Cornell is Ivy League, so an FBS-only call cannot see them.
  `params_variants` fetches both and dedupes by event id.

**Soccer** covers fourteen competitions, because following a club means
following it everywhere. A team is listed **once** under `EPL`, `MLS` or
`USMNT` and inherits into every competition in its group via `team_group`.

*Tottenham* — every match, in the league, both domestic cups and all three
European competitions. Tier 2: any **midweek** Premier League match; any
**Champions League knockout**; any **league-phase** tie with an English club;
Europa and Conference **knockouts** involving an English club. Tier 3: **Arsenal
and Chelsea** in any competition; **Man City, Man United, Liverpool** on
Saturdays and Sundays; anyone in the **top five of the table** on a weekend from
January to May; and **FA/Carabao Cup semi-finals and finals**.

*Atlanta United* — every match including the U.S. Open Cup, Leagues Cup and
Concacaf Champions Cup. Tier 2: **MLS playoffs**, and **Leagues Cup knockouts**
involving at least one MLS club. No rivals.

*USMNT* — competitive matches only. Friendlies are excluded by simply not
fetching `fifa.friendly`; qualifying, the Gold Cup, Nations League and the World
Cup are each their own competition.

Measured on real match days: Wed Dec 3 midweek round 6 of 6; Sat Jan 17 5 of 7;
UCL league phase Jan 28 6 of 18; UCL knockouts Mar 10 4 of 4; MLS playoffs Nov 1
5 of 5; Leagues Cup quarter-finals 4 of 4.

## The line under the matchup

**Nothing is tagged beside the matchup.** A chip on the right of a row only
ever restated something — the section (Ranked, Big Ten, National Game), or the
line below it. **A race is not written on the page at all**: it decides which
games appear and then says nothing. The **round** is not a tag either. It goes
on a single line under the matchup, along with everything else about the state
of the tie:

```
World Series Gm 3 (LAD 2-1)
Stanley Cup Final Gm 4 (Tied 2-2)
Carabao Cup Second Round
Champions League R16 - 2nd Leg (ARS 3-1)
Pop-Tarts Bowl
```

For a club that plays across several competitions the competition leads the
line, unless the round already names it -- "MLS Cup", not "MLS MLS Cup".
Playoff rounds are spelled out -- First Round, Sweet Sixteen, AL Championship
Series -- through `round_spellings`. European rounds abbreviate to R16 and R32, and the aggregate comes from ESPN's
own `series.competitors` figures rather than the prose headline.

A named round suppresses the venue: a bowl game does not also need its stadium.
Neutral-site games with no round still show where they are played.

ESPN writes the series as "LAD lead series 2-1" or "Series tied 1-1"; both are
shortened to fit alongside the round.

Underneath the matchup, a detail line carries the state of a tie: the game
number and series score for American playoffs ("Game 3 · LAD lead series 2-1")
and the aggregate for two-legged European ties ("Arsenal advance 3-1 on
aggregate"). It carried the gap for a standings-derived team ("2 GB") until
2026-11-02; a race now shows nothing anywhere.

Everything else was removed: `Ranked`, `Big Ten`, `Power Four`, `National
Game`, `Standalone`, `Midweek`, `Knockout`, `Rival` and the rest merely
restated the section they were sitting in.

Round names come from two different places. The American leagues put them in
the note headline (`World Series - Game 1`, trimmed to `World Series`); soccer
puts them in `season.slug`. The slug check is a **whitelist** of knockout words,
because league slugs are unpredictable — the Premier League calls its regular
season `2025-26-english-premier-league`, which a blacklist turned into a tag.

## What sits next to a team name

`team_detail` per league: `record` for the three college sports,
`conference_place` for the NFL, MLB, NBA and NHL -- place within the conference
or league **by record** -- `table_place`
for the Premier League and MLS ("3rd"), and `none` for every other soccer
competition, where a cup has no table to place anyone in.

**The UEFA league phases carry a place too.** All three publish a single
36-club table, read the same way the Premier League's is, so a Champions
League row says `Arsenal (7th) vs Real Madrid (1st)`. `table_place_rounds`
holds it to the phase that has a table: ESPN files the league phase as
`league-phase` and the rounds after it by name, so the place stops on its own
in February rather than claiming a club is 24th of a bracket. A league with no
`table_place_rounds` has one phase all season and is untouched by it.

**A place carries the gap to the spot that matters.** `table_cutoff` names
it -- fourth in the Premier League, the last automatic last-16 place in a
European league phase -- and a club shows how many points it is above or below
whoever holds it: `Arsenal 1st (+7)`, `Tottenham 10th (-4)`. A club sitting on
the mark reads `(+0)`, which is noise he accepted rather than a bug. A league
with no cutoff, like MLS, shows the place alone.

The gap is a desktop thing. A phone has room for the place and nothing after
it, so both wordings are written into the page and CSS picks, the same way the
detail line's `phone_detail` does.

**The league phase is written down before it ends.** Once the knockouts start
nobody publishes the table that produced the seeding, so
`output/history/tables.json` keeps it: refreshed every build the phase is
still current, so what survives is the finishing order. A knockout row shows
that place with no gap -- there is nothing left to be behind -- and it holds
for the rest of the competition.

**A table place is shared when clubs are level on points** -- "t-13th" for
both, and the next club down is 15th, not 14th. ESPN's own rank breaks every
tie on goal difference; the points are counted here instead, because being
level is the true thing to say in October. MLS is worked out inside each
conference, so an Eastern club is never tied with a Western one.

**In the postseason a seed is printed instead** ("2 seed"), since a
regular-season standing means nothing once the bracket starts.

Place and seed are genuinely different numbers and are computed separately.
The NFL seeds division winners 1-4 regardless of record: in 2025 Pittsburgh
held the 4 seed at 10-7 while sitting 7th in the AFC by record. Hockey orders
by points rather than win percentage, and equal records fall back to ESPN's own
seed, which already encodes the league's tiebreakers.

Places come from the **current** standings, so a team that has since been
relegated has no place at all when you browse an old date.

## A row that has been played is a row that stays

**Once a game has been on the page while it was being played, it is never
taken off.** The filters answer a question about a fixture -- is this worth
watching -- and that question stops being live at kickoff. What is left
afterwards is a record of the evening, and a record that edits itself is not
one.

The build is otherwise stateless, so this needs a ledger:
`output/history/shown.json`, beside the games-back history because it is the
same kind of thing -- a fact about what was shown, which cannot be worked out
again later. It holds the date of the build that last kept each game, plus the
date of that build.

**For a started game the ledger is the record, both ways.** What it vouches
for is on the page; what it does not is not, whatever the filters would say
today. That second half is what stops a played football blowout walking back
in: ESPN deletes the line when a game ends, so a finished game has nothing
left to be judged on and nothing to judge means keep. (Basketball once had
Torvik's projection to fall back on; that went on 2026-12-20, so both sports
now rely on the ledger alone.) Merrimack 0-77 Wake Forest was the worst of five in a week.

A started game is pinned back onto the page if the ledger says it **survived
the last build before it started**. That qualifier is the whole design. A
fixture that lost its place during the week -- the line moved, which is
allowed and is the point -- was already off the page at that build, so it
stays off. A fixture that was still there when the ball went up was on the
page while it was played, and nothing after the fact can remove it: not a
rank that changed on Monday, not a crowded night, not the final score.

Two exemptions. An **upset revealed tonight** is joining the page for the
first time and the ledger cannot have heard of it, so it is never removed for
being unvouched. And if the ledger vouches for **nothing** on a day that
plainly has started games on it, it has no record of that day -- a lost file,
or the first run -- so it is ignored rather than believed, and the day falls
back to the filters. Entries older than `SHOWN_DAYS` are dropped, being older
than any tab can reach.

**What this does not catch**: a hidden upset row that the live script showed
mid-game and that the favourite then recovered from. It was on the page, but
only in the browser, and the next build cannot know. Left alone deliberately
-- if the upset does not happen, dropping it is right.

**A game can still arrive late.** The upset rules already put back a ranked
team that lost to someone the filters dropped; once that row is on the page it
is in the ledger, and from then on it keeps its place like any other.

## The wash

A highlighted row sits on a tint of **its own colour** -- the same one the
stripe carries, which is already the team the row is worth watching for: one
of his, or whoever can beat the rival. Ten per cent of it, mixed into the card
in `color-mix`, which is all a dark page will take. Maize at a quarter
strength is olive; at a tenth it is a warm cast that says "this row goes with
that one" and leaves the stripe to do the colour.

**Your teams take the same wash**, each row its own colour. The amber card
they used to sit on said the same thing about all of them at once, and said it
in a colour none of them play in.

It replaced one blue for every highlighted row. A row with no colour of its
own, or a page with `show_colors` off, falls back to `--watch` and lands on
`#1d232c`, which is within a shade of the blue it used to be -- so nothing
regresses where there is nothing to say.

The eight it was chosen against, mixed onto the card at ten per cent: maize
`#32301d`, white `#323536`, navy `#1b1f25`, Honolulu blue `#19282f`, red
`#2e1e20`, black `#191c1d`.

## The look

His Deep Winter palette, the Charcoal theme, since 2026-12-29: page `#121414`,
card `#1c1f20`, grey `#a3a9ab`, light blue `#6ab4e3` for ranks. **Yellow
`#f8ee58` is the one accent** -- the selected day, with dark text on it, and
upsets. It was orange until then. Pink was mocked up first and he turned it
down, so do not bring it back. Team colours are untouched. The card is a step
darker than the palette's own `#212425`, which dimmed the dark blue stripes.

Roboto Slab for the date at the top, Google Sans for the rest: the pair he chose
for all his apps. Libre Franklin and Roboto were each live for part of
2026-12-29 first; he did not like Libre Franklin, so do not bring it back. Google
Sans's digits are larger than Source Sans 3's at the same size, so the sizes in
`render.CSS` are smaller than they look, and its default 1 is much narrower than
its 0, so `body` sets `tabular-nums`.

The icon is a solid yellow TV, with antennas and legs and a football cut out of
it, on the page's own `#121414` (his pick, 2027-01-01). Do not bring back the
ones before it: an outlined TV (live for part of that day, "kinda basic"), a
calendar with a star (too big in the phone's circle, still noisy) and a calendar
holding four balls (too cute, too busy). What he likes in his other apps' icons
is one solid, chunky shape; thin outlines read as basic.

It lives in `art/`: `icon.svg` is the drawing and the PNGs beside it are what the
build copies out. `favicon-32` and `icon-192/512` have rounded corners (his
call: circles or rounded corners, no pointy squares). `maskable-192/512` and
`icon-180` stay full squares because Android and iOS crop those themselves.
Changing the drawing means exporting all six PNGs again, because the build has
no image library. The TV stays within 33% of
the centre. Android keeps 40% when it crops to a circle, but the calendar used
nearly all of that and looked too big. The files Android does not crop are zoomed
in to match: 1.15x for `icon-*` and the Pushover badge, 1.35x for `favicon-32`.

The page asks for the tab icon as `favicon-32.png?v=<tag>`, the tag being made
from the picture itself (`_icon_url` in `site.py`). Chrome files tab icons by
address and kept showing him the old one (2027-01-01) when a new picture arrived
under the same name.

`art/pushover-icon-72.png` and `-192.png` are the same drawing with rounded
corners, for the badge on Pushover alerts. The build does not use them. Pushover
keeps its own copy, so a new drawing means uploading the 72px one by hand at
<https://pushover.net/apps>.

## The score's colour

Three, not two. **Yellow** is a result worth sitting up for: a rival beaten by
somebody who should have lost to them, or one of his winning as an underdog.
**Blue** (`--rank`, the same one Games History uses) is the result everybody
saw coming and he still wanted: a rival beaten by the side that was meant to
beat them, or one of his winning as a favourite. **Grey** is the one that went
the wrong way, and the plain ink is everything else.

One colour had been doing both jobs, so the page shouted equally about Ohio State
losing to a 20-point underdog and Ohio State losing to the best team in the
country.

**Which meant knowing who was favoured, after the game.** ESPN deletes the
odds the moment one ends, so a finished row had nothing to measure against --
on three weeks of results only seven could be judged, all of them college
basketball, where Torvik's projection survived (retired 2026-12-20). The
ledger now remembers the
favoured side as well as the build: written while the game is still to come,
never written over afterwards. `_favoured_side` prefers a live line and falls
back to that memory, which is all a finished game has.

It knows nothing about games played before it started remembering, so blue
fills in from here rather than appearing on the archive.

### Flipping a stripe by hand

**Press and hold a row for two seconds and the stripe goes to the other team.
Hold it again to put it back.** For the nights the rules have him on the wrong
side for a reason too particular to write a rule around.

The new colour climbs the left edge over the hold, so the press shows it is
working, and the thing that moves is the thing about to change. Letting go
early leaves no trace. A phone buzzes once when it takes.

Three seconds was the first try and his call was that it felt long with a
thumb held still. `HOLD_MS` is the only number: the fill is told how long it
has through `--hold-for`, so the bar cannot finish early or late if it is ever
retimed again.

A row the build already colours offers the other side, then automatic. A row
the build left grey -- two rivals meeting, or nothing worth colouring -- has no
side yet, so it offers the top team, then the bottom, then automatic.

**The yellow follows**, which is the point of it. `data-fav` is the side whose
defeat would be an upset and `data-backs` is the side the page is backing; the
build compares the two to decide `data-upset`, and so does the live script. A
flipped row can never show a stripe on one team and call the other an upset
victim -- the disagreement this whole pairing exists to prevent.

Kept in `localStorage` under `tints`, keyed by ESPN's game id, which does not
change -- so a flip outlives every rebuild. Pruned at ninety days.

### The same flips on every device

A flip used to live on the one device that made it. It now goes to a `Flips`
tab on the same Sheet the rooting list comes from, and every device reads it
back.

**The page can read a Sheet by itself.** Google's CSV endpoint answers any
origin and needs no credentials -- `fetch` from `kyeill.github.io` to
`docs.google.com/.../gviz/tq?tqx=out:csv` returns the rows, checked in a real
browser. That half costs nothing and needs no secret.

**It cannot write one**, so `apps-script/Code.js` does that half. It is a web
app bound to the Sheet with one action, `flip`, guarded by a token. There is
no read action and no listing: the page already reads the tab the public way,
so the script never has to hand anything out.

**The token is not in the page, the repo, or any file here.** It is pasted
into each device once, as `#key=...` on the end of the address, and lives in
that device's own storage from then on. A fragment is never sent to a server,
so unlike a `?query` it cannot turn up in a log, and the page takes it out of
the address bar immediately. The stamp under the date says `Sync on` for two
and a half seconds, which is the only acknowledgement in the whole feature.

**A device with no key is not broken.** It reads every flip made elsewhere and
can still flip for itself; those flips are marked `dirty` and go up the moment
a key is pasted.

Both halves are last-write-wins on a millisecond stamp, and the script refuses
a write older than the row it would replace -- so two devices out of step
settle instead of taking turns overwriting each other. The cost of that guard
is that a device whose clock is badly behind cannot overwrite a newer row.

Taking a flip back off is **written down**, as `Side: auto`, rather than
deleted. A device that still remembers the flip needs something NEWER than it
to learn the flip is gone, and an absent row says nothing at all.

`flips_sheet` in `config.json` holds the sheet id, the tab and the endpoint.
Leave `endpoint` empty and the page still *reads* every flip; only writing
waits on it. Empty the sheet id too and the whole thing is dormant -- the page
behaves exactly as it did when a flip lived on one device.

**The service worker leaves both calls alone.** The read carries a
cache-buster, so caching it would grow the store by a row every sync, and a
cached `ok` replayed for a write that never left the device would be a lie the
page tells itself.

#### Setting it up (Kyle)

Once, and only ever once. **Where:** the Google Sheet the rooting list lives
in -- the one with the `Teams` tab.

1. Open that Sheet, then **Extensions -> Apps Script**.
2. Delete whatever is in the editor and paste the whole of
   `apps-script/Code.js` from this repo. Save.
3. In `storeMyToken` near the top, replace `PUT-YOUR-SECRET-HERE` with the
   token (32 random characters, already generated and kept in the gitignored
   `secrets.json` as `flips_token` -- it is never in this repo). Save, pick
   `storeMyToken` in the function box, Run. It answers `stored (32 chars)`.
   Then put `PUT-YOUR-SECRET-HERE` back and save: the token is stored, and
   blanking the line does not undo it.
4. **Deploy -> New deployment -> Web app**, Execute as **Me**, Who has access
   **Anyone**. Copy the `/exec` URL it gives you and send it over -- it goes
   in `config.json` and is safe in the public repo, because it can do one
   thing and refuses without the token.
5. On each device, open the page once at
   `https://kyeill.github.io/sports-daily/#key=<the token>`. It says
   `Sync on` and forgets the address.

The token is a secret like any other: it can write that one tab, and nothing
else. If it ever leaks, run `storeMyToken` again with a new one and re-open
the keyed address on each device.

The `Flips` tab makes itself on the first write. `selftest()` in the editor
writes a row, proves an older write is refused, reverts it and tidies up.

Four things the row carries so none of this needs a rebuild or a request:
`data-tint-home` / `data-tint-away` (both colours), `data-backs`, and
`data-built-tint` -- the stripe exactly as the build drew it, because a grey
belonging to neither side cannot be recovered from the other three.

Two traps, both found by testing rather than by reading:

* **Every row contains a link to ESPN** (the kick-off time). Letting go after
  a hold still counts as a click, so without a capture-phase `click` handler
  the flip worked and then walked off the page to espn.com.
* **`primeFromMemory` replays the last state each row was seen in**, and the
  colour in it was worked out under the OLD backing. The flips are therefore
  painted after it, not before, and a finished row has its score colour
  recomputed -- a final is never polled again, so otherwise a flip made
  yesterday would have kept the wrong colour for good.

### Yellow follows the stripe

An upset is only yellow when it is an upset he was hoping for, and the test
for that is the stripe: **if the row is backing the favourite, its defeat
earns no colour.** His words -- the upset colour follows the same logic as why
the game is on the page at all.

The two had been answering separately and could disagree in the same row.
Indiana at #15, in a non-conference game, had the stripe because he roots for
a non-rival Big Ten side; the colour called it an upset victim anyway. Same
for Louisville, which is on the rooting-for sheet and was favoured against
Kentucky. Both now read in plain ink, as Michigan losing as a favourite
already did.

It cuts the other way untouched. A rival or one of his own doing the upsetting
keeps the yellow, because there the stripe is on the underdog -- Michigan
State at #4 against Merrimack still lights up, and so does Tennessee at #17
losing at Purdue, where the Big Ten side has the stripe.

`_tint` therefore returns the side it backs as well as the colour, stamped on
the game as `_backed`, and `upset_side` reads it. **Do not reimplement "who is
he rooting for" anywhere else** -- the whole point is that there is one answer
to it. `upset_watch.never_the_underdog` and `never_the_favourite` are older
hand-written instances of this same rule and are now redundant; they are kept
because they say it out loud, and both still agree with it.

Four games over four December days changed, all of them the same shape: a Big
Ten side he backs (Indiana, Nebraska, USC) or one off the sheet (Louisville),
ranked and favoured. The other 25 kept their colour.

## Where a Big Ten side stands

`conference_standing` shows a side's place in its conference instead of its
record, but **only in a game the standings will move**. A non-conference game
does not touch the Big Ten table, so both sides show the overall record
there -- which is most of November and December in basketball.

    Michigan        14th (3-6, 4.0 GB)      a conference game
    Indiana        t-1st (7-2, 0.0 GB)      the leader, and it says so
    Wisconsin       6-3                     non-conference

**Always one decimal, and the leader shows 0.0** (his call, 2026-12-08). Half
games are the whole point of the figure, so `4 GB` sitting beside `0.5 GB`
reads as two different kinds of number when it is one; and a blank leader made
the column mean something different in that one row.

The place and the gap are worked out here, not read. **ESPN publishes a
`gamesBehind` and it is not games behind the leader**: Indiana led the Big Ten
at 7-2 and the field read 0.5, while Michigan at 3-6 read 1.5 against a true
four. So the conference records are ordered and the gap counted from the
leader, half the sum of the two differences, as everyone else counts it.

**No minimum number of games played.** Asked directly -- hold the standing
back until a side has a few conference games under it? -- his answer was no:
*"always show for all conference CBB games"*. So a December side at 0-0 in the
conference reads `t-9th (0-0, 0.5 GB)`, and before a conference's first game
the whole field reads `t-1st (0-0, 0.0 GB)`. Thin, but true, and it does not
change what the column means from one week to the next. There was a guard
suppressing an all-0-0 conference; it is gone. **Do not put it back without
asking him.**

The gap is a desktop thing, like the soccer one -- a phone shows `14th` and no
more.

### Hockey's table is read, not computed

ESPN cannot supply it and cannot be made to. It carries no conference record
and no conference points for college hockey -- 0 of its 62 standings rows have
either -- and **its fixture list is short of the games needed to derive one**:
of the 28 Big Ten conference games played by 8 December 2026 it held 23,
missing games for Wisconsin (8 of 10), Notre Dame (7 of 10), Penn State (5 of
8) and Minnesota (4 of 6), with no fetch failures. A table computed from it
would have been wrong for four of the seven teams, quietly.

So `collegehockey.py` reads the table from College Hockey Inc, which prints
the conference record, the points and the columns that produce them, and
states its rule: 3 for a regulation win, 2 for an overtime or shootout win, 1
for an overtime or shootout loss, 0 for a regulation loss. Its figures agree
exactly with bigten.org and College Hockey News. Nothing is computed from
them, so there is no arithmetic here to be wrong.

Hockey counts the gap in **points** back, not games:

    Michigan        3rd (4-4-0, 13 PB)      a conference game
    Wisconsin       1st (8-1-1, 0 PB)       the leader, and it says so
    Cornell         6-5-0                   non-conference

Points are whole, so there is no decimal here -- the decimal belongs to games
back, which comes in halves.

Three ways to fail, in order, and none of them guesses. A scrape that does not
parse returns nothing; the build then reads the table it wrote into
`output/history/tables.json` (refreshed every build the scrape works, and
committed, so a runner that cannot reach the site still has one); and a build
with neither shows the overall record, which is what the page showed before
any of this existed.

The lookup is on the **exact** short name, never a substring. ESPN's `short`
matches the scraped name for all seven sides, and substring matching would
hand Michigan's row to Michigan Tech, Western Michigan and Northern Michigan,
and Minnesota's to Duluth and Minnesota State -- all of whom play in this same
sport, on this same page.

## Bowls and brackets

**A bracket game is never a blowout.** `is_blowout` returns early on anything
flagged postseason: Texas were twenty and a half over Boise State in the first
round of the College Football Playoff, which is a fact about the season rather
than a reason to leave it off the page. It was the only postseason game the
rule had ever taken.

**Sponsors come off a bowl's name.** `bowl_sponsors` is a list rather than a
rule, because the sponsor is sometimes the whole name -- the Pop-Tarts Bowl,
the Duke's Mayo Bowl and the ReliaQuest Bowl are not on it, and neither is
68 Ventures, which would leave the Mobile game called "Bowl". It strips
wherever the name sits, so `CFP Quarterfinal at the Chick-fil-A Peach Bowl`
reads `at the Peach Bowl`, and a trailing "Presented by" (or ESPN's "Pres. by") goes with it. 29 of
the 37 titles on this season's football postseason are trimmed.

Naming rights change hands, so the list goes stale a season at a time and has
to be read against the slate each December. Five were added for 2026: AWM
(New Orleans), Ethos (Citrus, from Capital One), Old El Paso (Sun, from Tony
the Tiger), Sanders Grossman Law (Puerto Rico) and The Onion (Holiday). The
old names are kept rather than deleted -- they cost nothing and the archive
still has games under them.

The playoff rounds are reshaped with it: a bowl hosting one becomes an aside
rather than a sentence -- `CFP Semifinal (Sugar Bowl)`, `CFP Quarterfinal
(Peach Bowl)` -- and a round does not need the word Game after it, so the
first round is `CFP First Round`. The Cotton Bowl Classic is the Cotton Bowl
once it is inside brackets.

**A final says where it is**: `CFP National Championship (Las Vegas)`. Only on
neutral ground, only where the title carries no bracket already -- a
semi-final names its bowl instead -- and only where the result stays inside
`ROUND_WIDTH`. The NCAA hockey championship runs to 39 characters before
anything is added, so it keeps its title and loses the town.

**A bowl with a Big Ten team in it has its network in blue** (`--rank`, the
same blue as a marquee window; asked 2027-01-01). The bowl's name stays grey:
it was the blue part for an afternoon, and he moved it. `bowl_in_blue` wants
the word Bowl in the title. A College Football Playoff game is never blue,
name or network, whoever is in it. The conferences are `bowl_blue_conferences`
in config.json.

## The colour stripe

**Black is never printed.** A colour with no hue left in it -- black, or a
dark grey -- is swapped for `#45454e`, a grey that can be seen on a dark page.
`near_black()` is the test and `black_substitute` the override. This used to
be done by hand, one club at a time: Newcastle, Fulham, Sunderland and
Bournemouth are all still written into `team_colors` from when it was. A dark
*navy* keeps its colour, because navy is still telling you something; only the
achromatic ones are traded.

**A league can override the shared list.** `team_colors` on a league is read
before the one in `config.json`, which is how Michigan is maize in football
and basketball and navy on the ice under the same name.

**White is a last resort, never a preference.** A team with any colour at all
shows it: a white stripe says nothing about who is playing, and a page of them
says less. So the order is a colour that shows, then any colour, then a washed
-out one because there is nothing else. Exactly one team ends up white --
Tottenham, and only because that is chosen.

**Silver counts as white.** The Yankees' #c4ced4 and the Cowboys' #b0b7bc read
as white on this page whatever the swatch calls them, so `washed_out()` rejects
anything light with no colour left in it. Saturation is what separates those
from a pale but real colour: Leeds' #ffcd00 is brighter than the Yankees'
silver and obviously yellow.

The cost is accepted deliberately. Stripes for the Nets, the White Sox, the
Raiders, the Spurs, the Yankees and the Cowboys now read as near-black. Their
own colour, dim, beats a stripe that could belong to anyone.

**A stripe that would read as black is otherwise swapped for the alternate.** The
Steelers become gold, the Raiders silver, the Broncos orange, the Seahawks
green -- 254 teams in all, against 615 whose primary is kept.

The test is not brightness, and it took two passes to get right. Indiana's
crimson and Michigan State's green sit at the same luminance as a navy that
vanishes, so a colour is only rejected when it is **near-neutral** (channel
spread under 40) or a **genuine navy** (r < g < b). And a **vivid** colour is
always kept, whatever its luminance: blue contributes almost nothing to that
figure, so Brighton's #0606fa scores 24 -- darker than a navy -- while being a
bright blue anyone can see. What separates them is the strongest channel, 64
for a navy against 250 for that blue, so anything peaking at 140 or above is
left alone. That exemption puts 53 teams back on their own colour, the royal
blues: the Bills, the Rams, Florida, Kentucky, Inter and four Premier League
clubs. A purple of the same darkness runs g < r < b and reads perfectly
well, which is why the Jazz keep theirs. An explicit `team_colors` override
still wins outright -- Tottenham stays navy because that was chosen.

**College hockey borrows its colours from basketball** (`colour_from`). ESPN
publishes no colour at all for any of the 115 hockey teams, so a stripe there
was simply blank. The same universities have one in basketball, which covers
16 of the 18-team NCAA tournament field; Minnesota Duluth and Bentley are the
two that stay blank.


The stripe down the left of each row is:

1. **your team's colour** when you are involved
2. against a **rival** (a watchlist entry noted `Rival`), the **opponent's**
   colour -- you are watching for the rival to lose
3. in English football, the colour of the club you are watching for --
   Liverpool and the two Manchester clubs at home and abroad
   (`tint_prefer_teams`), and any English club in Europe
   (`tint_prefer_clubs_from`). Two of them in one game has no answer, so it
   falls to the home side; the domestic cups name nobody, since both clubs are
   English by definition
4. otherwise the colour of whichever team makes the game interesting
   (Syracuse, the last-spot holder), or the home side when two qualify
5. **black** when both sides are rivals

When none of that applies, two rooting rules decide (`tint_rules`), conference
first: back the **Big Ten** side against an outsider -- never Ohio State or
Michigan State -- and only when both or neither are Big Ten does the
**unranked** side win. So a ranked Big Ten team against an unranked outsider
takes the Big Ten colour, while two Big Ten teams fall through to the underdog.
Failing all of it, the home team.

`team_names` does the same for names ESPN writes differently from how people
say them -- Tottenham comes back as "Spurs".

`team_colors` in `config.json` overrides ESPN where its idea of a team's colour
is not the one people picture -- Syracuse comes back navy rather than orange,
and Michigan blue rather than maize.

## How a row is built

Two team lines stacked, sharing a four-column grid -- crest, rank, name,
record -- with the time and networks in a column of their own behind a rule.
Both teams use the same grid, so names start at the same place whether or not
a team is ranked, and records finish at the same place whatever the names do.
A competition line ("Carabao Cup Second Round") is a third row of that grid
rather than an indent, so it stays aligned with the names by construction.

Stacking replaced a single flowing line, where the second team started
wherever the first one happened to end. It also removes the "at" / "vs", so
the order carries that meaning: away team first, except in soccer, which is
written home side first. A neutral site says so on the detail line, but only
when nothing else would -- bowls and tournament rounds already name themselves.

**A college neutral site names its event only where there is a bracket, and
shows the town otherwise.** A bracket is a draw, and a draw means somebody
plays twice: Duke opens the Maui Invitational on the Monday and is in the
final on the Wednesday. That is the whole test, in `bracket_events` -- not the
title, not the venue, and not ESPN's own round tag, which for college
basketball is the string "regular-season" on every game of the season.

It has to be read across days, because inside any one day every team in a
tournament plays once -- which is exactly what makes a bracket look like the
things it is not. But "plays twice" on its own is not enough either. The Bad
Boy Mowers Series is twelve games from November to December and Indiana is in
three of them, in Indianapolis, New York and Bloomington; counted flat, a
television series reads as a draw, and *how* wrong it reads depends on how
many days you happen to look at. So the repeat has to be in one sitting: same
town, and no more than `MTE_GAP` days between games there. That is what an MTE
is and what a season-long series never is, and it makes the answer independent
of the window -- which a flat count was not.

**A round robin is not a bracket**, whatever it calls itself. The Lafayette
Classic is four teams playing three games each, every pairing fixed in
advance, and it takes its town like any other sponsored afternoon. An event
has to show one of two things: **its shape** -- `DRAW_SHAPES`, a field of 4, 8
or 16 with every team playing exactly log2 of that many games -- or **a round
named in it**, because an event with a Championship has a draw behind it even
when the rest is untidy. That is how the Players Era 16 keeps its name across
twenty-three games of no tidy shape, and how the Big 5 Classic takes
Philadelphia for its campus games and its own name for the placement night
that ends them.

**And the answer is per game, not per name**, because one name covers both
shapes. The Greenbrier Tip-Off is a six-team draw on 20 and 22 November -- and
also Xavier at Mississippi State on the 13th, in the same hall, by itself.
That Friday is a game at a resort rather than a round, so it says White
Sulphur Springs while the following week says Greenbrier Tip-Off.

`bracket_games_for` reads a window either side of the day being built
(`BRACKET_SPAN`, four days); the site build reads its whole range once, so
every tab agrees.

**The round is counted here, not read from ESPN.** Over six weeks of this
season ESPN puts anything at all after the dash on 27% of the games inside a
bracket, only 16% of those are a round rather than a half of the draw, and the
word "semifinal" appears **nowhere**: it goes from silence straight to
"Championship". So `bracket_rounds` counts instead. Every game of an event is
already in hand, which gives the field, each team's place in the order and who
is still unbeaten -- and from the end backwards that is Final, Semis, Qtrs,
with `Cons` for a side already beaten rather than a guess at which placing it
is playing for.

**The winners' path is what gets named.** `DRAW_SHAPES` says how long it is
by the size of the field -- four teams is a semi and a final, sixteen is four
rounds -- and a game is labelled by how many rounds are left after it: First,
Qtrs, Semis, Final. A team that has already lost is in the other half and gets
`Con`. Qtrs and Semis only mean anything to a side still winning, and nobody
wants to read "Eleventh Place".

`_draw_depth` is the test and it is strict in one direction: the field must
halve cleanly, and nobody may play more games than the path is long -- the
Lafayette Classic is four teams playing three each, one more than a four-team
draw can hold, so it gets no round rather than an invented one. Beyond that it
needs one sign of a real bracket, because a fixture list can halve cleanly by
accident: somebody has reached the final, or the draw is the right size for
the field, or ESPN names a round in it. The Texas Legends Classic is eight
teams playing twice, fits the field, fits the limit, has no final and names no
round, and is eight teams playing twice.

**The two sources are complements.** ESPN names the closing day, where every
team is still TBD and nothing can be counted; the count covers the earlier
days, where the teams are known and ESPN is silent. So a Wednesday reads
`Players Era 8 - Semis` and the Thursday final reads `Players Era 8 - Final`.

**Both halves are shortened for a phone**, which has about 172px for the
detail line -- roughly 33 characters at 12px. `round_names` does ESPN's
wording ("Seventh Place Game" is most of that budget, `7th` is a tenth of it)
and the division names with it; `event_names` does the rest, which is mostly
geography nobody needs twice -- "U.S. Virgin Islands Paradise Jam" is the
Paradise Jam. A division in front of a round is dropped outright. There were
25 strings over the line and the longest ran to 53 characters; that brought it
to none, with the longest at 29. It matters because the fallback for a line that
will not fit is to swap the event for the town, so on a phone the Paradise Jam
final would have read "Charlotte Amalie".

**The Great Lakes Invitational is always spelled out** (his call, 2026-12-30),
so it is deliberately not in `event_names`: do not add it back to save width.
"Great Lakes Invitational | Semis" needs 161px. That fits a screen 390px wide;
at 375px and under the town rule above still applies and it reads
"Grand Rapids | Semis".

**A professional neutral site names its town too**, not the building: Munich
rather than FC Bayern Munich Stadium, Mexico City rather than Estadio Banorte.
`stadium_cities` is the exception, and holds **London** alone -- the NFL plays
Tottenham Hotspur Stadium and Wembley in the same autumn, and which one it is
in is the only thing that row has left to say. Tennis has no town in the
payload at all and falls through to the venue, which is where it keeps "New
York, USA".

**A town that says nothing is traded for one that does.** `city_names` in
`config.json` swaps about twenty of them, in three kinds. A suburb becomes the
place it is a suburb of: Southaven is Memphis, Highland Heights is Cincinnati,
Elmont and Stony Brook are Long Island, Rock Hill is Charlotte. A town whose
own name misleads becomes its state or country: Canton is in Illinois, not
Ohio; Rome is the one in Italy; Biloxi is Mississippi, Stateline is Nevada and
White Sulphur Springs is West Virginia.
And twice the building wins outright, because Mohegan Sun is how anyone would
say where that game is. East Rutherford, Foxborough and Arlington are left
alone -- they carry their stadiums well enough, and so is Glens Falls, since
New York is the one state whose name is already a city on this page. Measured
over a season it turns 90 distinct places into 72.

**And a short list never print theirs.** `never_name_events` holds the
**Acrisure Series**: twenty-eight teams at one arena over six days, with a
championship bolted on the end. That championship is enough to pass the
bracket test, and the twenty-three games of pool play in front of it are a
fixture list with a sponsor on it. Palm Springs says more about any of them.

**A short list of events print their name anyway.** `always_name_events` in
`config.json` is the exception to the bracket test, for the two cases it
cannot see. The Beanpot is a genuine four-team draw whose semi-finals and
final are a week apart, so the one-sitting rule splits it in two and neither
half has a repeat in it. ESPN also files it as "Beanpot Tournament" on
semi-final night and "Beanpot - Championship" a week later, which `event_names`
settles: that map is read first, so a renamed event is listed once, under the
name you want to see. The Lake Tahoe Classic has nobody playing twice at
all, but "Lake Tahoe Classic" beats the town it would otherwise print, which
is Stateline, Nevada. Keep the list short: most named events really are better
as a town, and the rule that would catch these two automatically also catches
the US Hockey Hall of Fame Game, which wants Austin.

What this leaves as a town: the ACC/SEC Men's Challenge, eleven games on
eleven campuses under one title; the CBS Sports Classic and the Hall of Fame
Series, doubleheaders where nobody plays twice; and a one-off with a name,
like the Dick Vitale Invitational or college hockey's Frozen Apple. Measured
over Thanksgiving week and the December window, 35 named events are brackets
and 13 are not.

Both columns take their line height from one custom property, `--line-h`, and
the time and network are laid out identically -- blocks whose line box is one
team line tall. That is what keeps them level with the records beside them:
measured, 0.3px out on a phone and exact at desktop width. A time with nothing
under it centres against the pair instead of sitting on the first.

## Names

**`team-names.json` is the source of truth where it names a team.** ESPN's name
on the left, the name to print on the right, keyed by league so two sports can
disagree about the same school. It is a separate file rather than a corner of
`config.json` precisely so other tools can read it -- the standings page uses
the same table, either from this folder or from the repo's raw URL. It must
live inside the repo: the daily build runs on GitHub Actions and cannot see
anything else on the machine.

What it covers:

* **NFL, MLB, NBA, NHL** -- full city and nickname ("Detroit Tigers", not
  "Tigers"). These are identity mappings; they exist to be edited. The one
  that is not: ESPN's "LA Clippers" prints as "Los Angeles Clippers". Cities
  are always spelled out (his call, 2026-12-31).
* **MLS** -- the full club name, with FC/SC/CF dropped only where the club is
  still two words without it. Austin FC, Charlotte FC, Nashville SC, Toronto
  FC, FC Dallas and CF Montreal keep theirs because dropping it leaves one
  word. LAFC is "Los Angeles", Red Bull New York is "New York Red Bulls".
  LA Galaxy stays "LA Galaxy": that is the club's name.
* **College** -- acronyms spelled out (Louisiana State, Southern Methodist,
  Southern California) except UCLA, UAB, UNLV, UTEP, UTSA, NJIT and RIT.
* **EPL and Europe** -- United/City/Town/Albion kept, club-type words dropped
  (AFC Bournemouth is Bournemouth, VfB Stuttgart is Stuttgart, AS Roma is
  Roma). `Sporting CP` keeps its, by choice. A few are named outright:
  Copenhagen, Inter Milan, Athletic Bilbao, Union Saint-Gilloise.

**Accents are always stripped** -- Atletico Madrid, Malmo, Bodo/Glimt, Leon.
`filters._plain()` decomposes and drops the combining marks, which handles
most of Europe, and names by hand the letters that carry their sound in the
glyph rather than in a mark (o-slash, ae, eth, thorn, l-stroke, eszett), since
those decompose to nothing. It runs on every label, so a club that is not in
the table is covered too.

Anything the table does not name falls back to the rules below.

College and club teams are named by `location` ("Boise State", "Crystal
Palace"), because ESPN's `shortDisplayName` abbreviates exactly the part that
identifies them -- "Boise St", "C Palace", "Nottm Forest". Pro teams are the
other way round: `short` is the nickname ("Tigers") and `location` is the
city, so the preference only flips for college and soccer. A trailing FC, CF
or SC is dropped, since every club on the page is a football club.

`team_names` overrides the label outright -- Ajax Amsterdam is just Ajax,
Tottenham Hotspur is Tottenham.

**Names are never shortened.** Two schemes were built and both removed.
Abbreviations went first: CRY, BHA and NFO are unreadable, and a threshold low
enough to catch the real offenders turned a quarter of the page into
three-letter codes. Swapping in ESPN's short name lasted longer, and measured
widths beat counting characters ("Crystal Palace" is fourteen characters and
81px, "Michigan State" is fourteen and 86px) -- but the whole approach was
wrong in principle, because the decision happens at build time and cannot know
the reader's screen. The budget was worked out for a 375px phone, so on any
wider one it condensed names that had room to spare. A name that genuinely
does not fit now **wraps**, which costs a line only where it is really needed
and never has to guess.

## Scores

Once a game starts, the score takes the record's place beside each team --
where a scoreboard puts it, and the thing worth reading by then. The status
column carries only the state: ESPN's own line while it is on ("Bot 1st",
"9:45 - 2nd"), then "Final".

The score is read **per team**, never built as one string. Soccer prints the
home side first and every other sport away at home, so a combined "1-4" has to
know the print order -- and when it did not, every soccer result was reported
backwards for months. A score attached to its own team cannot be flipped.

**The losing team is struck through**, dimmed as well since a line alone is
easy to miss at this size. A draw has no losing side, so the word **Final** is
italicised instead.

Putting the score beside the status was tried and rejected: it reads well for
baseball ("Bot 1st 0-0") but the NFL's status is already "12:10 - 2nd", and
with a score that needs 82px in a column that holds 74.

## Betting lines

The line sits against the team it is about -- "Indiana (-40.5)" -- never
trailing the networks. Which team that is comes from ESPN rather than from
parsing the provider's abbreviation: point-spread sports flag the favourite
per side, and `spread` is signed from the home team, so the favourite always
reads as minus its magnitude.

**A point spread always carries a decimal place**: "-7.0", not "-7". Beside
"-7.5" the two read as different kinds of number otherwise, and `%g` was
quietly dropping the trailing zero. Moneylines are whole by nature and keep
none.

**Soccer has neither field.** Its `details` string holds either a three-way
moneyline ("LIV -205") or an Asian handicap ("TOT -0.5"), and names the team
by an abbreviation -- which does match ESPN's own, verified across 33 priced
fixtures. Only the moneylines are shown, labelled **ML** so they cannot be
read as points; a moneyline is 100 or more in magnitude, a handicap always
less. Where the scoreboard offers only a handicap, the core API carries every
provider and the full market, and that fallback fires about twice a fortnight.
A provider is trusted only when it prices **both** sides -- one price alone
cannot tell a favourite from an underdog.

## Live scores

The build sets the slate; the page keeps the numbers current. ESPN's API sends
`Access-Control-Allow-Origin: *` and `cache-control: max-age=6`, so the browser
can ask it directly and the data is fresh to within seconds. **No Actions run,
no deploy, no server cost** -- which also means it keeps working on a morning
when the scheduled build does not.

Every row carries `data-game`, `data-path` and `data-state`, and each side's
name and score cell carry `data-side`, so the script can find the two halves of
a row without depending on their order in the grid.

**A game on now is bold.** That is keyed off the row's `data-state` rather
than a class of its own, so the live script bolds and unbolds it simply by
updating that attribute as a game starts and finishes.

What it does: while the tab is **visible**, every **60s**, for the rows in
**today's panel that are not already final**, one request per league (not per
game), patching the status, the two scores, the strikethrough and the
italicised draw.

**It can never change which games are listed.** The filters run at build time
against standings and odds, so a game that becomes interesting at 3pm still
will not appear until the next build. Porting those to JavaScript is a far
bigger job and was judged not worth it.

**Failure is silent by design.** The fetch is wrapped, and on any error the
page simply keeps the build's numbers -- exactly what it showed before any of
this existed. Worth knowing which risk is which: the API changing breaks the
morning build too, so that is not new; CORS being withdrawn would break only
this, and only back to today's behaviour.

## The shared colour list

`team_colors` overrides ESPN where its value is not the one people picture --
Syracuse comes back navy rather than orange. Those overrides are the **master
list**, read from the `Colors` tab of the sheet (`Team | Color`) and shared
with **standings** and **k-money**, so a colour is decided once.

**standings deliberately does NOT share this list**, and that is not an
oversight. It draws a WASH across a whole table row where this draws a 3px
STRIPE, and the two want different answers: a navy that reads as a crisp edge
disappears once it is lightened and spread out. Sharing it made the Tigers navy
instead of orange there. So this tab is the master for **stripe** colours --
sports-daily and k-money -- and standings keeps its own.

`team_colors` in `config.json` stays as the **committed fallback**, because
three builds now read that tab and one outage must not be able to break all
three. The header is checked: asking Google for a tab that does not exist hands
back the *first* tab, so an unchecked read would parse someone else's tab as
team colours.

The Sheet itself is **private** since 2026-12-23. Its Apps Script (k-money's
`apps-script/Code.js`) hands out this one tab as CSV to anyone who asks, so
`colors_sheet.sheet_id` holds the script's address rather than a sheet id.

This is `colors_sheet`, separate from the abandoned `control_sheet` on purpose
-- enabling one must not enable the other.

## Networks

ESPN labels every broadcast as **national**, **home** or **away**, so the NFL,
NBA and MLB show the national feed only. That split is read in
`espn._broadcasts`, which keeps the national names apart from the rest; there
is no config key for it. A game carried solely on regional networks shows no
network at all, which is the honest answer — the regional feed is only useful
if you happen to get it. Watch for MLB.TV, which ESPN flags national despite
being streaming, so `hide_networks` still matters.

**Streaming is listed only when it is the only way to watch.** Anything in
`streaming_networks` -- Peacock, Paramount+, ESPN+, Apple TV and the rest -- is
dropped when the game is also on real television, and kept when it is not. So
a Premier League match on USA and Peacock shows USA; an MLS game on Apple TV
shows Apple TV.

Only **one** network is listed -- the March Madness TBS/truTV simulcast does
not need both. `network_names` settles the spellings ESPN alternates between:
it returns "SECN+" on some games and "SEC Network+" on others, and the short
forms are what fit the phone's 84px column. MLB.TV is flagged *national* despite being a streaming service,
so `hide_networks` still does real work, as does hiding `Universo` and `TUDN`.

## The five sections

Fixed order, and a section with no games is not drawn:

**Main Slate** — your teams. **Highlights** — directly under it, holding three
things:

* the rivals -- Ohio State, Michigan State, Notre Dame, Arsenal, Chelsea
* your own teams whose games are not, in themselves, an event: the Tigers,
  Pistons, Cavaliers, Red Wings, Atlanta United and Cornell (`highlight_teams`),
  who move up to Main Slate once they reach a postseason
* every European club fixture -- the Premier League, both domestic cups and all
  three UEFA competitions (`highlight_all`)

**Football**

* ranked college football in the regular season
* the CFP in full, under **College Football Playoff** rather than Football
* every other bowl, ranked or not, under its own heading, Football | Various
* the NFL's standalone windows, and its playoffs

**Basketball**

* ranked college basketball in the regular season
* the NCAA tournament, the NIT and the Crown. No ranked test is needed: in the
  bracket ESPN puts the **seed** in the rank field, so every tournament game
  reads as ranked anyway

**In the bracket the heading is the bracket's name** (asked 2027-01-01):
College Football Playoff, and NCAA Tournament, with a March Saturday keeping
its windows (`NCAA Tournament | Afternoon`). `bracket_heading` renames a
heading only when every game under it is in the bracket, and last of all,
because the splitting and `section_order` go by the sport's name. An NIT or
Crown game on a tournament day goes to Basketball | Various, as a minor bowl
beside the playoff goes to Football | Various. Alone, it is plain Basketball.

**National** runs in **two halves**, with a gap between them the same height as
the one between a heading and its card. The lead half holds the games that are
an event in themselves; the second holds the ordinary nightly slate:

| half | what is in it |
| --- | --- |
| lead | college football, college basketball, college hockey, the NFL, and the MLB/NBA/NHL/MLS **postseasons** |
| second | MLB, NBA, NHL, MLS and the Leagues Cup otherwise |

Each half is in start-time order; that listed order only breaks a tie between
two games starting the same minute. The second card is drawn only when it has
something in it, and takes the gap only when something sits above it.

**Christmas is cut by league instead**: the NFL card, the gap, then the NBA card,
under the one National heading and each in start order. The dates and leagues are `by_league` under
`national_windows` in config.json. It needs both leagues playing; anything from
another league gets a card below them.

**Soccer has no postseason flag** -- ESPN files the MLS bracket as regular
season -- so MLS Cup would otherwise sort beside a Wednesday night. Rounds that
count are named per competition and tested by `is_event_round()`, shared with
the rule that promotes a demoted favourite to the Main Slate. The Leagues Cup
is checked before it: its knockouts are named rounds, but the competition
belongs in the second half.

It mixes sports, so every
row here names its competition — except the four he knows on sight, which say
nothing at all (`QUIET_LEAGUES` in `filters.py`). MLS keeps its name, because
it shares the section with the rest of the soccer. A row whose round already
names itself (`CFP Semifinal`, `NCAA Hockey - Regional Final`) is left alone.

It holds the playoff races, the MLB/NBA/NHL/MLS postseasons, unranked college
football and basketball, the minor bowls, the NCAA hockey tournament, the
non-European cups -- and **national broadcasts**, which is the one rule that
puts games on the page that nothing else would: about 1.3 a night in MLB, 2.3
in the NBA, 1.1 in the NHL.

**A national broadcast cannot be read from ESPN's `national` flag.** It marks
every NHL game, because ESPN+ carries all the out-of-market ones, and MLB.TV
likewise. `NATIONAL_TV` in `filters.py` is an explicit list instead, written
the way `_flat()` leaves a name -- lowercase, no spaces -- because that is what
it is compared against. "apple tv" in that set would never match anything.

**Postseason promotes the demoted teams back to Main Slate.** A Tigers game in
June is a highlight; a Tigers playoff game is the main slate.

**`highlight_all` never demotes your own team.** Tottenham is on the Main Slate
wherever they are playing -- league, cup or Europe -- and it is the *rest* of
European football that sits in Highlights.

| team | where |
| --- | --- |
| Lions, Michigan, Tottenham, USMNT | Main Slate, always |
| Tigers, Pistons, Cavaliers, Red Wings, Atlanta United, Cornell | Highlights, Main Slate in the postseason |

Soccer has no postseason flag, so a competition names the rounds that count
(`promote_rounds`): the MLS bracket and MLS Cup, the Leagues Cup knockouts, and
every Concacaf Champions Cup round, since that is a straight knockout. The U.S.
Open Cup stays in Highlights throughout, deliberately.

In **Main Slate** the league is not named, since the team implies it -- except in
soccer, where Tottenham and Atlanta United appear across half a dozen
competitions and the badge is the only way to tell the Carabao Cup from the
league. **College hockey always names itself**, wherever it lands.

**TGL says nothing and names itself.** Its rows used to carry a `TGL` badge
and ESPN's short names, which read as "Motor City" against "Boston" -- two
place names with nothing to say they are golf. His call: drop the badge
(`QUIET_LEAGUES`) and print the full names instead (`team_label: "full"` on
the league), so the row reads Boston Common Golf at Motor City Golf Club and
carries the sport in the names.

**Lopsided games are dropped**, wherever they would otherwise land: college
football over **21** points between two Power Four sides and **14** against a
visitor from outside them, college basketball over **15** and **10** on the
same split (`max_spread`). Three things survive it -- his own teams, college
football's four Saturday marquee windows, FOX at noon, CBS at 3:30, NBC and
ABC at 7:30 (`spread_exempt_windows`), and any team named in
`spread_exempt_teams`, which is empty today. On the 2026 opening Saturday the
rule took college football from 26 games to 14.

Window times allow an hour either side (`spread_window_minutes`): the slots
drift a quarter-hour week to week, ABC's primetime moves between 7:30 and 8,
and a weather delay can push a start further still. Each network has one game
in its window, so the tolerance costs nothing.

**Odds only exist for upcoming games.** ESPN strips them from completed ones,
so the rule shapes the fortnight the app actually shows and quietly does
nothing when you browse a past date. A game with no spread is always kept.

## College hockey is three teams and a bracket

Michigan on the Main Slate, Cornell in Highlights, and the NCAA tournament.
Nothing else -- `only_my_teams_outside_postseason`.

**Its conference tournaments cannot be told from the regular season.** ESPN
files them as season type 2 with no round and no headline, so they are treated
as regular season and only Michigan and Cornell appear. Only the NCAA
tournament carries the postseason flag: 15 games, regionals and the Frozen
Four, all at neutral sites.

**The FCS bracket is excluded** (`postseason_top_division_only`). College
football's blanket postseason rule would otherwise admit it alongside the
bowls -- Montana against Montana State on a December Saturday. Membership of
the top division comes from the core API, since the teams endpoint ignores
`?groups=`. Each list that arrives is saved to `output/history/division-*.json`
(committed with the history); a build whose fetch fails uses that. With no
list at all, a college football game only the FCS feed carried stays off.

## The playoff race (derived highlights)

With `playoff_race` on, up to two teams are added to Other highlights each day
from live standings, so tier 3 maintains itself:

* **your division's leader** — or, when you lead it, your nearest chaser
* **whoever holds the last playoff spot** — or, when that is you, the first team
  on the outside

Both sides of one game can qualify: when the division leader plays the wild card
holder, the row carries both gaps.

**A race team is rooted AGAINST, never for.** Every team this derives is one
standing between his and a place -- the leader he is chasing, the chaser
behind him, whoever holds the last spot -- so the stripe goes to whoever is
playing them, the way it does for a rival. Until 2026-12-16 it went to the
race team itself, which coloured the Bears on Christmas: the one team in that
game he wanted beaten. **His call, and not to be undone.** The entry carries
`against: True` rather than being matched on its note, because the note is the
badge the row prints and a league can rename it (`race_spot_label`).

When both sides want beating -- Green Bay at Chicago, the Bears leading the
division while Green Bay sits on the list that hands its own stripe away --
the row goes grey. There is no side of that to take, which is the same answer
two rivals meeting have always had.

### The odds floor

`race_min_odds` keeps a dead season quiet. ESPN's elimination flag is
mathematical and arrives far too late — a team can be alive on paper and
finished in practice for weeks — so the race also checks a playoff-odds floor:

| league | source | field |
| --- | --- | --- |
| NFL | ESPN FPI | `probmakeplayoffs` (0-100) |
| NBA | ESPN BPI | `probmakeplayoffs` (0-100) |
| College football | ESPN FPI | `probmakeplayoffs` — CFP odds |
| MLB | FanGraphs | `endData.poffTitle` (0-1, scaled) |
| NHL | none | floor ignored, standings position used |
| College basketball | none directly | BPI has `projectedtournamentseed`, a seed not a probability |
| Soccer | n/a | no playoff concept; would need a top-four or title model |

**Why the NHL has nothing.** ESPN's futures endpoint does carry NHL markets
(`.../seasons/<year>/futures`) but only Stanley Cup, conference and division
winners — implied *championship* odds, a different quantity from qualifying.
Nobody is 20% to win the Cup, so feeding those into a playoff-odds floor would
silence every race. Verified, not assumed.

MoneyPuck is the obvious NHL source and **explicitly asks not to be scraped**,
so it is not used. Odds are cached for 12 hours — they move once a day at most,
and FanGraphs is somebody else's bandwidth.

**The page never shows the odds.** It used to carry a line under the date —
"Detroit Lions 66% to make the playoffs" — every day of a live race, which is
months of a number nothing is done with. The floor is the only consumer now, so
the odds are fetched only for a league that sets one: the NBA and NHL set none
and no longer pay for the request.

`race_until_season_end` ends the window at the **real end of the regular
season**, read from ESPN (NBA 2027-04-12, NHL 2027-04-18) rather than guessed at
a month boundary. Paired with `race_from_month: 3` that gives March 1 through
the last day of the season.

The start is anchored to **March of the year that season ends**, not simply
"month >= 3". Testing the month alone would switch the race back on in October,
when the next season starts and its April end date is still in the future.

`race_only_last_spot` drops the division-leader pick, and `race_until_settled`
ends the race on any clinch marker — clinched or eliminated, the question is
answered either way. Verified across five scenarios per league: mid-season,
final month still fighting, clinched, eliminated, and after the season ends.

`race_from_month` / `race_until_month` bound the window — NFL 11→2, MLB 7→10.
The football window **wraps the year end** and the baseball one does not, so the
check tests for a wrap rather than assuming one. Assuming a wrap made the
non-wrapping window always true, which would have left the baseball race running
in March.

It switches off before `race_from_month` (a September race is meaningless — everyone is
one game out of everything) and once ESPN marks your team eliminated. Worked
through the real final 2025 NFC standings, with the Lions moved around the
bracket:

| Lions at | Key opponents shows |
| --- | --- |
| leading the NFC North | Packers (chasing you in the NFC North) |
| a wild card spot | Bears (NFC North leader) + Packers (last playoff spot) |
| the last spot | Bears (NFC North leader) + Vikings (first team out) |
| just outside | Bears (NFC North leader) + Packers (last playoff spot) |
| eliminated | nothing |

**None of this is written on the page.** The race decides which games appear
and stops there — no chip, no caption, no gap, no odds line. Those rows used to
carry "Lions 2 GB" or "Red Wings 6 pts back"; `gap()` survives only because the
history file below still records it. Hockey is measured in points rather than
games back, chosen from the league's sport rather than from whether a `points`
field happens to exist.

### Games back history

Every run on the current day appends one row per favorite to
`output/history/<league>.csv`: seed, record, whether you lead the division, the
gap to the division leader and the gap to the last playoff spot. One row per
team per day, so re-running is harmless, and **only ever for today** — browsing
to another date must not stamp it with standings that are current rather than
historical.

It records regardless of the race window or the odds floor, because a history
whose whole value is the shape of a season cannot be backfilled later.

**Standings are always current.** Running `--date` for a past day still uses
today's standings, so a backdated run shows a race that reflects now, not then.

## Notifications

`notify.py`, on the **Notify** workflow, sends a Pushover alert when a game
is worth turning on. cron-job.org starts it every 5 minutes (GitHub's own
schedule is hours late for this account). Rules are in `config.json` under
`notify`:

* **College football / basketball** -- a ranked favourite in trouble by the
  page's own yellow (`upset_watch.live`), from the end of the third quarter
  (CFB) or 10:00 of the second half (CBB) on. Hidden upset-watch games count,
  marked "not on your page". The CFP and the NCAA tournament are skipped.
* **Soccer, from 70'** -- a Big Six side level with or behind anyone else in
  the Premier League, FA Cup or Carabao Cup; Arsenal or Chelsea level or
  behind against anyone; an English side level or behind in a Champions
  League knockout.
* Never a game with one of his own teams (everything under `favorites`).
* Two lines: the matchup as the title ("Georgia Tech at No. 1 Georgia",
  "Liverpool vs Leeds United"), then "Close Game - 4Q 15:00" or "- 72'".
* Each game alerts once. The sent list lives in `state/notify.json`, carried
  between runs by the Actions cache, not committed.

Credentials are GitHub secrets, `PUSHOVER_TOKEN` (the Pushover application)
and `PUSHOVER_USER` (his user key). `python notify.py --dry-run` prints what
would be sent now.

## Files

| file | role |
| --- | --- |
| `site.py` | builds the published app, a fortnight in one page, into `output/site/` (`--days`) |
| `sports_daily.py` | one day: date parsing, collection, `output/today.html` or `--text`, `--check` |
| `sheets.py` | the control sheet (switched off) and the shared Colors tab: fetch, parse, merge, cache, fallback |
| `espn.py` | fetch + disk cache + normalize one league-day into game dicts |
| `filters.py` | tier assignment, keep/drop rules, network display |
| `race.py` | derives the playoff-race half of the watchlist from standings |
| `odds.py` | playoff odds for the race's qualification floor (ESPN FPI/BPI, FanGraphs) |
| `collegehockey.py` | the Big Ten hockey table, scraped -- ESPN has not got it |
| `render.py` | the HTML for a day's games |
| `art/` | the app icon: `icon.svg` and the PNGs the build copies out |
| `config.json` | league list, rules, network names, `team_colors` fallback, `logo_overrides` |
| `team-names.json` | display names, shared with the standings page |
| `logos.py` | picks a readable crest per team and writes `logo_overrides` (`--write`) |
| `set_color.py` | sets a team's stripe colour in the shared Colors tab and in `config.json` |
| `showcase.py` | one real game from every competition on one page, for review |
| `styles.py` | side-by-side colour and font options, to `output/style-options.html` |
| `make_template.py` | regenerates `sports-daily-control.xlsx` |
| `apps-script/Code.js` | the only thing that can WRITE the Flips tab; lives in the Sheet's own editor |
| `cache/` | raw ESPN JSON (30 min), sheet CSVs, team lists (a week); gitignored |
| `output/history/` | the games-back history and `_last_build.txt`; the only committed output |

## Traps — each one cost a debugging pass

- **A patch script that writes Python must use raw strings.** Writing a
  regex through an ordinary string in a generator script turns `\b` into a
  literal 0x08 byte and `\1` into 0x01 before the file is even saved. The
  result looks right in an editor and silently matches nothing -- four
  separate passes went to this in one day, the last one a table selector
  that read `"\bPTS\b"` on screen and `0x08 PTS 0x08` on disk. `cat -v`
  exposes it; a substring test avoids needing the escape at all.
- **Do not set a browser-style `User-Agent`.** ESPN returns **403** for
  `Mozilla/5.0 ...` from a non-browser client, but serves the `requests`
  default fine. `espn.py` sends only `Accept: application/json`.
- **`ESPN+` is flagged `market: "national"`.** Trusting ESPN's own national
  flag kept 115 of 132 college basketball games on a test day. The
  `national_tv` rule matches an explicit network list instead — and the match
  keeps the `+`, because flattening `ESPN+` to `espn` collapses it onto the
  ESPN entry and reopens the same hole.
- **A private Google Sheet answers 200 with a sign-in page**, not an error.
  `sheets.py` sniffs for HTML and treats it as a failure.
- **An unreachable sheet must not read as an empty sheet** — an empty watchlist
  looks exactly like a working one with nothing in it. Last-good copy wins, and
  the page carries a banner.
- **ESPN buckets by UTC date**, so a 10pm ET game shows up under the next day.
  `collect()` re-filters on the local date, which is why a request for one day
  can legitimately show fewer games than ESPN returned.
- **`odds` can contain nulls** (seen on college football), not just be empty.
- **Baseball lists MLB.TV plus both regional feeds** on every game. Networks
  are sorted national-first, `hide_networks` entries dropped, capped at two.
- **Soccer has no 1/2/3 season type.** The phase lives in `event.season.slug`
  (`league-phase`, `knockout-round-playoffs`, `round-of-16`, `mls-cup`), which is
  what the `round` condition matches.
- **Round patterns are exact, with explicit wildcards** — `fnmatch`, not
  substring. `final` as a substring also matches `quarterfinals` and
  `semifinals`, which would silently turn "semis and finals only" into the whole
  knockout stage.
- **A cup's `/teams` list holds only this season's entrants**, so Tottenham is
  absent from the Europa League roster while playing in the Champions League.
  `--check` is group-aware and only calls a name wrong if it resolves nowhere in
  its group.
- **The scoreboard never says what country a club is from.** "Is either side
  English?" is answered by membership of `eng.1`, and "is either side an MLS
  club?" by `usa.1`, both cached for a week.
- **College hockey conference tournaments are season type 2**, not 3 — only the
  note headline ("ECAC - Semifinal") distinguishes them, and plain regular-season
  games have no headline at all. The NCAA regionals and Frozen Four *are* type 3.
- **A football season keeps the year it started.** In January ESPN's conference
  list for the new year is empty, so `conference_names` falls back to the year
  before. Until 2027-01-01 it asked for the calendar year alone, and every
  football conference went blank at midnight, taking the Big Ten stripe rules
  with it.
- **Bowls are season type 3** with the bowl name in the headline, so
  `include_postseason` covers bowls and the CFP together.
- **`clincher` is absent until late in a season**, so a missing value must read
  as "not eliminated" rather than the reverse.
- **Playoff games are `season.type == 3`** (`slug: post-season`), with the round
  name in `notes[0].headline` -- do not try to infer them from the date.
- **Team-name matching is substring** (so `Michigan` catches `Michigan
  Wolverines`), which means short entries over-match. `--check` is the guard.
- **Config is read `utf-8-sig`** — Notepad and PowerShell write a BOM that
  plain `json.loads` rejects. (Same as dynasty.)
- **Two things that must line up need the same layout mechanism.** The time
  was a flex box with its text centred; the network, after a clip guard was
  added, was a block with a line height. They therefore sat on different
  baselines -- one 2.4px above the record beside it, the other 1.3px below --
  and no single nudge could fix both. Laying both out identically (a block
  whose line box is one team line tall) puts them within 0.3px of the record
  on a phone and exactly on it at desktop width, with no nudge at all. A `top`
  offset that "fixes" an alignment is usually covering for something like this.
- **Compare against the neighbour, not the thing you happened to pick.** The
  time sits beside the *record*, not the team name, and those are different
  sizes on different baselines. Aligning to the name left it visibly off
  against the record, which is what a reader actually sees.
- **Measure glyphs only after `document.fonts.ready`.** A reading taken before
  the webfont arrived described the fallback font and was out by 1.4px, which
  shipped as a correction that pushed the time visibly low.
- **The score has to follow the order the teams are printed in.** It was built
  away-home for every sport while soccer rows are written home side first, so
  every soccer result read backwards -- Inter Miami's 5-1 showed as 1-5. It
  went unnoticed because odds and scores only coexist on past dates.
- **A page that is left open never refetches.** An installed app resumed from
  the home screen shows its last render for as long as the phone keeps it
  alive; a desktop tab restored from the back/forward cache does the same. The
  service worker is network-first, so a real load always got fresh content --
  there just was not one. The page now carries the day it was built for and
  reloads on `visibilitychange` or `pageshow` if the date has moved on or it
  has been hidden half an hour. Two hooks, because a bfcache restore fires no
  `visibilitychange` at all.
- **Scheduled runs can stop without any error.** No run of any kind was
  created in any of the three repos on 2026-08-27 -- not scheduled, not from a
  push -- while the workflows stayed `active`, Actions stayed enabled, the
  crons were untouched and `workflow_dispatch` worked every time. Nothing
  reports this: the last green run just sits there. Compare `gh run list`
  against `git rev-parse HEAD`, and re-fire with
  `gh workflow run "Build and publish" --ref main`.
- **A build-time decision cannot know the reader's screen.** Anything sized
  against a viewport -- shortening a name to fit, say -- is a guess that is
  wrong for every phone that is not the one you picked. Let CSS handle it.
- **Measure baselines, not box centres.** Centres matched exactly while the
  text still read as misaligned; a zero-size inline-block appended to an
  element sits on its baseline and gives the number that matters.
- **A flex `gap` disappears when the container stops being flex.** The narrow
  stylesheet makes the name cell a block, so the gap between a name and its
  betting line vanished on phones while looking right on desktop. It is a
  margin now, which works in both.
- **A nested "phone" panel cannot honour a viewport media query.** A 375px box
  inside a desktop page still gets the desktop rules, so a mock built that way
  shows truncation that a real phone would not. Duplicate the rules scoped to
  the panel, or open the page at a real width.
- **Team crests need the dark variant.** ESPN's default logo is drawn for a
  light background: measured on canvas, the Tottenham badge averages luminance
  35 and Ohio State's 52, both invisible on a page this dark. Swapping `/500/`
  for `/500-dark/` gives 255 and 165. Every league tested returns 200 for the
  variant, and an `onerror` swap covers any team that does not.
- **...but the dark variant is not always right either.** For some clubs it is
  a flat white silhouette -- Liverpool and Tottenham both measure saturation 0,
  luminance 255, so at 20px they are the same shape twice. `python logos.py`
  decodes both 500px variants in pure Python and writes `logo_overrides` into
  `config.json`: 77 teams whose default variant reads better (the Dodgers,
  Tigers, Phillies, Raptors, Steelers, plus Liverpool, Alabama and Michigan
  State via the hue rule below). Measurements are cached in
  `output/logo-measurements.json`, so a re-run after adding a league is quick.
- **Brightness alone is the wrong test; hue decides.** A crimson A or a purple
  note reads perfectly on the page, while a navy crest of the same luminance
  vanishes. So when neither variant clears the brightness bar, the mean colour
  of the default one decides: near-neutral (black or grey) and navy keep the
  white silhouette, anything else takes the coloured variant. Navy runs
  r < g < b (0c2340, 132448) and purple runs g < r < b, so the two are told
  apart by that ordering rather than by hue angle.
- **Only FBS, FCS and Division I are measured.** ESPN returns 759 college
  football teams, mostly Division II and III schools no rule here could
  surface. The teams endpoint ignores `?groups=`, so the ids come from the core
  API instead: `.../seasons/{y}/types/2/groups/{80,81}/teams` for football and
  group 50 for basketball. That takes 759 down to 277.
- **A few crests are palette PNGs** (colour type 3) -- Rochdale, Strasbourg --
  and one is a GIF served with a `.png` name (Newport County). The decoder
  handles 8-bit palettes by expanding them through PLTE and tRNS; 4-bit ones
  and the GIF return None and the team keeps its dark variant. Failed
  measurements must not be cached as a result, or fixing the decoder changes
  nothing on the next run.
- **22 teams read badly in both variants, and are left alone deliberately.**
  A pale disc behind them works, and was built and rejected: only ~3% of teams
  would carry one, so it reads as a mistake rather than a style, and the row
  shows one crest on a disc beside one without. Making it uniform is not
  possible either. ESPN's pre-composited files (`primary_logo_white`,
  `primary_logo_on_primary_color`) are 4096px and 150-270KB each -- 80 to 160
  crests a page, so 16-32MB for images drawn at 20px -- and the CDN ignores
  resize parameters. Compositing the `dark` variant onto the team colour
  instead fails because that variant already carries colour for 1,594 of the
  1,752: it puts the Red Wings' red wheel on a red disc. So these 81 stay as
  they are, which is no worse than before.
- **Neutral-site games read "vs", never "at"** — `neutralSite` in the payload.
- **Soccer is written home side first** ("Fulham vs Chelsea"); every other
  sport is away at home. ESPN's `homeAway` field is the source either way.
- **A live "Final" is not final.** The live script once trusted the first
  poll that said so, stopped asking, and remembered it across reloads; a
  scoreboard a beat behind its own status kept the wrong winner all night.
  Rows that go final on the page are re-checked for half an hour.
- **ESPN's home/away can change after the build.** The live script read it
  again each poll, so a re-designated neutral-site game wrote Gonzaga's
  78-72 against Purdue's name. Live scores are placed by team id
  (`data-home-id` / `data-away-id` on the row).
- **ESPN's `winner` flag only outranks the score in soccer**, where
  penalties and aggregates need it. Elsewhere the score decides.
- **The live scoreboard is asked twice when it has to be.** Without the
  build's `groups` ESPN may leave a game out; with them, college is every
  Division I game. So `groups` is added only when a watched row is missing.
- **`%-I` is not portable on Windows**; times strip the leading zero by hand.

Two more leagues' worth of plumbing is still in the code (`ranked_within`,
`conferences`) from the college version. Harmless, and there if college ever
comes back — add a league entry with a `path` and those rules work again.

A league can reword its own rounds with `round_overrides`: MLS turns
`eastern-conference-playoffs---round-one` into "MLS Playoffs Round One" and
`mls-cup` into "MLS Cup Final".

## Choosing a colour or a font

```
python styles.py     -> output/style-options.html
```

The same real rows rendered once per detail-line colour and once per font, so
the choice is made by looking. It also writes `output/font-options.html` with
seven Google Fonts, which are fetched over the network on first load and then
cached by the service worker.

The detail line uses the same muted grey as the kickoff times, so the matchup
leads and the context recedes.

## Reviewing every competition at once

```
python showcase.py     -> output/showcase.html
```

No real date contains an FA Cup final, a World Series game, the Frozen Four and
a Sweet 16 tie, so `showcase.py` pulls a genuine example of each from its own
date and lays all 36 onto one page: rounds, series scores, aggregates, tints
and networks, exactly as they render on the day. It is the fastest way to
check a display change against every scenario at once.

## Automation

GitHub Actions runs `site.py` **once a day, early morning Eastern**, publishes
the app to GitHub Pages, and commits any new `output/history/` row back to the
repo.

**cron-job.org starts the build at 5:40am Eastern** (Kyle's own job, "Sports
Daily"). GitHub's schedule is the backup.

**The schedule fires every hour** (`41 * * * *`) and a gate job makes it once a
day: the first run that lands between 5am and noon Eastern builds, and every
later one sees today in `output/history/_last_build.txt` -- committed by the
build itself -- and skips. The gate reads the Eastern hour, so daylight saving
takes care of itself.

Hourly because GitHub's scheduled runs are late by an amount that will not stay
put. On the first real morning the 6am cron was 64 minutes late; by October
this account's runs were 4-5 hours late; by late November 8 to 10.5 hours, so
the eight hand-tuned slots of the time were all landing between 10am and 8pm
and the page was not built until about ten. A slot every hour cannot be tuned
wrong: whatever the delay, one of them lands in the early morning.

If the page is ever late anyway, compare the newest run in the Actions tab
against the time, and fire `Build and publish` by hand (`workflow_dispatch`).

If a league or the odds feed cannot be reached, the page says so in a quiet
line at the top of today rather than looking like a quiet day.

The history commit carries **`[skip ci]`**: without it, the push retriggers the
workflow, which commits again, forever.

Trigger a build by hand from the Actions tab, or by pushing anything.

**Nothing runs on Kyle's PC any more.** Until 2026-12-20 a Windows scheduled
task fetched Bart Torvik's projected college basketball lines (`torvik.py`,
`projections.json`, `refresh-projections.ps1`), because barttorvik.com refused
GitHub's runners. On 2026-11-10 the site put a JavaScript "Verifying your
browser" page in front of this PC too, every fetch came back empty, and the
task kept pushing a file whose only change was its date stamp. Kyle chose Vegas
alone over finding another source, so all three files and the task are gone.
**The cost:** Vegas prices a college game about a day ahead, so a mismatch two
or more days out stays on the page, with a grey stripe, until its line
appears. Do not build a way past the browser check.

## Environment

Python 3.12.10 win-arm64, stdlib + `requests` + `openpyxl` (template only).
**No pandas or numpy** — Smart App Control blocks numpy's ARM64 binaries on
this machine and that is not worth relitigating; see the dynasty README.
