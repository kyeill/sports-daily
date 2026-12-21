# Sports Daily — to-do

Last refreshed 2026-12-20. The design itself lives in `README.md`; this file is
only what is *not done*. If something here is unclear, the "Traps" section of
the README explains why most of it is the way it is.

## Open

### Torvik's projections stopped updating on 2026-11-10

Found 2026-12-20. barttorvik.com now answers this PC too with a "Verifying
your browser" JavaScript page (status 200, Apache), not the old
`js_test_submitted` form `torvik.py` knows how to answer. So every run since
2026-11-10 has fetched 0 games. Its log says "pushed" anyway, because
`refresh()` rewrites the `_built` stamp and the script commits any change, so
those pushes changed nothing but the stamp, and each one rebuilt the page.
`projections.json` still holds the projections fetched up to 2026-11-09 for
every date to March. Basketball's blowout rule is running on lines that are
six weeks old.

Do not build a way past the browser check. Options are a different source for
projected lines, or retiring the Torvik read and leaning on Vegas alone, which
prices a game about a day ahead. Kyle's call; not decided yet. Either way,
`refresh-projections.ps1` should not push when the fetch found 0 games.

Separately, the log's occasional `FAILED: ... RequestsDependencyWarning` lines
are a warning, not a fault: Windows PowerShell turns any stderr line from
Python into a terminating error under `$ErrorActionPreference = "Stop"`.

### Playoff odds for three sports have no usable source

The 20% qualification floor (`race_min_odds`) is real for four sports only:

* **NFL / NBA** — ESPN power index, `probmakeplayoffs`
* **MLB** — FanGraphs playoff odds
* **College football** — ESPN FPI, where `probmakeplayoffs` means the CFP

The gaps, each investigated on 2026-08-24 and each a dead end for now:

* **NHL** — MoneyPuck serves a "get a license" page and must not be scraped.
  ESPN's `/futures` carries only Stanley Cup / conference / division *winner*
  markets — implied championship odds, a different quantity, useless as a
  qualification floor.
* **College basketball** — no probability anywhere, only BPI
  `projectedtournamentseed`.
* **Soccer** — no playoff concept to have odds about.

Where no source exists the floor is skipped and the race falls back to
standings position, which is verified working. Options if this is ever picked
up: find another feed, or run a simple season simulator off the standings.
Doing nothing is a legitimate answer — the fallback is not broken.

## Recently closed — do not reopen

Settled by December 2026.

* **Both blowout rules run on live data now**, and were reworked on it.
  `max_spread` is two numbers per sport: between two power sides, and when one
  side is from outside them (football 21 / 14, basketball 15 / 10). Basketball
  also reads Torvik's projected line (`torvik.py`), because Vegas prices a game
  only the day before. The live fixes are in `LOG.md`; `config.json`'s comments
  carry his calls. A game with no line is still kept.

Settled on 2026-08-28.

* **Five sections** — Main Slate, Highlights, Football, Basketball, National, in
  that fixed order, replacing one section per league ordered by kickoff. The
  rules are written out in the README; the bowl test (Big Ten, ranked, or
  Power Four both sides) and the two halves of National are the parts worth
  re-reading before changing anything.
* **National broadcasts** for MLB/NBA/NHL are an inclusion rule of their own,
  roughly 4-5 games a night when all three are in season. ESPN's `national`
  flag is useless for this and must not be used.
* **College hockey** is Michigan, Cornell and the NCAA tournament. Conference
  tournaments are indistinguishable from regular season in ESPN's data.
* **Stripe colours** — three tests, each of which earned its place:
  `invisible_colour` (too dark), `washed_out` (too pale, which is what silver
  is), and the vivid exemption for bright colours whose luminance lies.
  Brightness alone was wrong twice; ask what kind of colour it is.
* **Display names** live in `team-names.json`, shared with the standings page.

Settled on 2026-08-26.

* **Crests** — `logos.py` measures both 500px variants and writes 77
  `logo_overrides` into `config.json`. Where neither variant reads, the mean
  colour of the default one decides: navy (r < g < b) and near-neutral crests
  keep the white silhouette, anything else takes the coloured variant. 22
  teams are left unreadable on purpose. **A backing disc was built and
  rejected** — only ~3% of teams would carry one, so it reads as a mistake,
  and a uniform version is impossible: ESPN's pre-composited files are 4096px
  and 150-270KB, and compositing the dark variant onto the team colour puts
  the Red Wings' red wheel on a red disc. Do not propose it again.
* **Row layout** — two stacked team lines on a shared four-column grid. See
  "How a row is built" in the README.
* **Shortening names on phones** — by measured width, not character count, and
  using ESPN's short name rather than its abbreviation. Both alternatives were
  tried and are recorded in the README; neither is worth revisiting.

These sat in this file as open questions and were all settled on 2026-08-24.

* **College tier 2** — settled in full. CFB: any Big Ten game, any AP top-25
  team, Power Four midweek only, FOX/CBS/NBC/ABC Saturdays only (FBS feed
  only), all bowls and CFP. CBB: Big Ten, ranked, FOX/CBS/NBC/ABC Fri-Sun.
* **College basketball postseason** — settled via `postseason_rules`, which
  *replace* the regular rules rather than OR-ing with them (every tournament
  team is ranked and on a major network, so OR-ing would admit the whole
  bracket). `include_postseason` stays off for basketball on purpose; it is not
  an oversight.
* **Soccer** — all 14 competitions configured. "The race" turned out not to
  need defining for a league table: tier 3 is rule-driven instead
  (Arsenal/Chelsea always, the big three Sat-Sun, table top five Sat-Sun
  Jan-May, FA/Carabao semis and finals).
* **Games Back tracking** — shipped. `race.snapshot()` builds the daily row,
  `record_history()` writes `output/history/<league>.csv`, and derived rows
  carry the gap inline ("Lions 2 GB", "Red Wings 6 pts back" — hockey uses
  points, chosen from the league's sport, not from whether a `points` field
  happens to exist). History is written only when the run is for today.
