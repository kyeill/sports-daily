"""Render the day's games as a single self-contained HTML page."""

import html
import json
from datetime import datetime

import filters

# Google Sans for everything but the page title, which is Roboto Slab: the
# pair all his apps share. With the system stack behind it so a cold offline load still
# looks right. Only the weights the page actually uses are requested.
FONT_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    'family=Google+Sans:wght@400;600&family=Roboto+Slab:wght@700'
    '&display=swap">'
)

CSS = """
/* Dark only, deliberately: the page is read at a glance and should look the
   same on every device, rather than following each one's system setting. */
:root {
  --bg: #121414; --card: #1c1f20; --ink: #fffff7; --muted: #a3a9ab;
  --line: #343839; --accent: #f8ee58; --pin: #2a2814; --pin-line: #5a5526;
  /* The wash's colour of last resort: a row with no team colour of its own,
     or a page with colours switched off. */
  --watch: #244798;
  /* Ranks read better in light blue: a dark navy would vanish against the
     background the same way the black stripe does. */
  --rank: #6ab4e3;
  --slab: "Roboto Slab", Rockwell, Georgia, serif;
  /* One team line: tall enough for the 20px crest and the name above it.
     The right-hand column uses the same figure, which is the only reason the
     time and the network stay level with the teams they belong to. */
  --line-h: 22px; --line-gap: 3px;
}
html { color-scheme: dark; }
* { box-sizing: border-box; }
body {
  margin: 0; padding: 24px 16px 64px; background: var(--bg); color: var(--ink);
  font: 15px/1.5 "Google Sans", -apple-system, "Segoe UI", Roboto, Helvetica,
        Arial, sans-serif;
  /* its default 1 is far narrower than its 0, so every figure is fixed-width */
  font-variant-numeric: tabular-nums;
}
.wrap { max-width: 860px; margin: 0 auto; }
/* Google Sans draws its digits taller and wider than Source Sans 3 did at the
   same size, so the sizes below are smaller than they read: they land about
   where the old page had them. */
h1 { font-family: var(--slab); font-weight: 700; font-size: 24px; margin: 0 0 2px; letter-spacing: -0.01em; }
.sub { color: var(--muted); font-size: 13px; margin-bottom: 26px; }
.warn {
  background: var(--pin); border: 1px solid var(--pin-line); border-radius: 8px;
  padding: 8px 12px; font-size: 12px; margin-bottom: 18px;
}
.info { color: var(--muted); font-size: 11.5px; margin: -14px 0 20px; }
/* Sits under the date on today's panel only, saying when the numbers below
   it were last confirmed against ESPN. Same font, size and colour as a
   section heading, but not its uppercase tracking: directly beneath the date
   that would read as a heading for the day rather than a note about it. */
.updated { color: var(--muted); font-size: 12.3px; font-weight: 600; margin: 0; }
/* .info pulls itself up under the date; with the stamp there it must not. */
.updated + .info { margin-top: 6px; }
h2 {
  font-size: 12.3px; text-transform: uppercase; letter-spacing: 0.08em;
  color: var(--muted); margin: 30px 0 10px; font-weight: 600;
}
.card {
  background: var(--card); border: 1px solid var(--line); border-radius: 10px;
  overflow: hidden;
}
/* The two halves of National, afternoon and evening. The gap matches the one
   between a heading and its card, so the break reads as deliberate. */
.card.second { margin-top: 10px; }
/* One row on the Highlights wash inside a card that is not. Saturday sends
   the rivals to the football and the rest to National, and this is what keeps
   them reading as highlights once they are there.

   The wash takes the row's own colour rather than one blue for all of them --
   the same colour the stripe carries, which is already the team the row is
   worth watching for: yours, or whoever can beat the rival. Ten per cent,
   because a dark page turns any hue muddy long before it turns it bright:
   maize at a quarter strength is olive. The stripe stays at full strength and
   does the colour work; this only says which rows belong together. A row with
   no colour of its own, or a page with colours switched off, keeps the blue. */
/* Your teams take the same wash, each row its own colour. The amber card they
   used to sit on said the same thing about all of them at once, and said it
   in a colour none of them play in. */
.row.washed, .pinned .row {
  background: color-mix(in srgb, var(--tint, var(--watch)) 10%, var(--card));
}
/* One game is two stacked team lines sharing a four-column grid -- crest,
   rank, name, record -- so every field lines up down the page regardless of
   how long the names are. The time and networks sit in a column of their own
   behind a rule. */
.row {
  display: grid; grid-template-columns: 1fr 168px; gap: 14px;
  /* stretch, not center: the right-hand cell has to span the row so its rule
     runs the full height, while the time inside it lines up with the teams. */
  align-items: stretch; padding: 10px 14px;
  border-bottom: 1px solid var(--line); border-left: 3px solid transparent;
}
.row:last-child { border-bottom: none; }
.row.tinted { border-left-color: var(--tint); }
/* Press and hold a row and the stripe goes to the other
   team -- for the nights the rules have him on the wrong side. The hold needs
   to show it is working, and the thing it is about to change is the stripe
   itself, so that is what fills: the new colour climbs the left edge over the
   hold and is simply there at the end. Nothing else appears, and a
   release before the end leaves no trace.

   `position: relative` on the row and nothing else: the fill is absolutely
   placed over the border, 3px wide in the same place, so a row mid-hold is
   exactly as tall as it was. */
.row { position: relative; }
.row.holding {
  /* A long press on a phone otherwise selects the names or raises the text
     callout, both of which land on top of what he is doing. */
  -webkit-user-select: none; user-select: none; -webkit-touch-callout: none;
}
.row.holding::before {
  content: ""; position: absolute; left: -3px; bottom: 0; width: 3px;
  background: var(--hold, var(--ink));
  /* The length comes from the script, which owns the timer -- one number, so
     the fill cannot finish early or late if the hold is ever retimed. */
  animation: hold-fill var(--hold-for, 2s) linear forwards;
}
@keyframes hold-fill { from { height: 0; } to { height: 100%; } }
/* He has said no slide or swipe animations; this is not one -- it is the
   progress of a press he is actively making, and it stops the moment he lets
   go. Still, anyone who has asked the system for less motion gets a plain
   bar that appears at once and holds. */
@media (prefers-reduced-motion: reduce) {
  .row.holding::before { animation: none; height: 100%; opacity: .45; }
}
.teams {
  display: grid;
  grid-template-columns: 24px 20px 1fr auto; align-items: center;
  column-gap: 7px; row-gap: var(--line-gap);
  /* The grid is this cell itself now, not an anchor sitting inside it, so it
     stretches to the row's full height -- and its two auto tracks would take
     that height with it. A row whose right-hand cell is the taller of the two
     -- a network under the time -- pushed the team names 41px apart instead of
     3. start, so the pair stays at the top however tall the row gets. */
  align-content: start;
  /* minmax, not a fixed height: a name that wraps on a phone still needs the
     room. The competition line below takes its own height. */
  grid-template-rows: minmax(var(--line-h), auto) minmax(var(--line-h), auto);
}
/* The link is the right-hand cell now, so the hover mark belongs on the time
   rather than on the team names. */
.right:hover .when { text-decoration: underline; }
.s-logo { display: flex; align-items: center; height: 20px; }
.s-logo img { width: 20px; height: 20px; object-fit: contain; }
.s-rank { color: var(--rank); font-weight: 600; font-size: 10.4px;
  text-align: right; }
/* The line rides inside the name cell rather than in a column of its own: a
   column would align it across both rows, stranding it far from a short name.
   The name is what gives way when space runs out, never the line. */
.s-name { font-size: 13.9px; display: flex; align-items: baseline;
  min-width: 0; }
.s-name .t { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
/* margin rather than a flex gap, because the narrow layout makes this cell a
   block and gaps stop applying there -- which ran the line into the name. */
.s-spread { color: var(--muted); font-size: 10.9px; flex: 0 0 auto;
  margin-left: 5px; }
.s-rec { color: var(--muted); font-size: 10.9px; text-align: right;
  white-space: nowrap; }
/* A score, once there is one, is worth more than the record it replaces. */
/* A ranked side losing to, or level with, one nobody fancied. Both scores
   carry it, because an upset is a fact about the game rather than about one
   team. Set at build time as far as the eligibility goes -- ranks and who is
   playing do not change mid-match -- and toggled by the live script as the
   score does. */
.s-rec.score.good { color: var(--accent); }
/* The same grey the records and table places use, so a result that went the
   wrong way recedes to the weight of the thing it replaced. */
.s-rec.score.bad { color: var(--muted); }
/* The result the line called for: a rival beaten by the side that was meant
   to beat them, or one of his winning as a favourite. Worth marking, not
   worth the yellow. */
.s-rec.score.due { color: var(--rank); }
.s-rec.score { color: var(--ink); font-size: 11.6px;
  font-variant-numeric: tabular-nums; }
/* The team that lost. Struck through and dimmed -- the line alone is easy to
   miss at this size. */
.t.lost { text-decoration: line-through; color: var(--muted); }
/* A drawn game has no loser to strike through, so both names lean instead.
   Marking the teams rather than the word "Final" puts the fact where you are
   already looking -- and reads at a glance, which a one-word cue did not. */
/* The lean needs somewhere to land. A flex item is sized to the text's
   ADVANCE width, which for an italic excludes the part of the last glyph
   that overhangs it, and `overflow: hidden` on the cell then shaves that
   overhang off -- the d of "Newcastle United" losing its tail. The padding
   widens only the clip box; the negative margin takes the same space back
   out of the layout, so nothing beside it moves. Below 640px the cell is
   `overflow: visible` and none of this applies, which is why it only ever
   showed above that width. */
.t.drew { font-style: italic; padding-right: 0.16em; margin-right: -0.16em; }
/* Third row of the same grid, starting at the name column, so it lines up
   with the names above however the columns are sized. */
.s-note { grid-column: 3 / -1; color: var(--muted); font-size: 11.4px;
  margin-top: 1px;
  /* One line, always. A row's longer forms fall back to shorter ones in the
     page (data-alts); whatever still does not fit is cut, never wrapped. */
  min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
/* A league's `phone_detail` shorthand: both wordings are in the page, and the
   width picks one -- a build cannot know the screen it will be read on. */
.s-note .phone { display: none; }
.s-rec .phone { display: none; }
/* A filtered-out game kept in reserve for an upset; see `lurking_upset`. */
.row.lurk, .lurk-sect { display: none; }
/* ...and an empty day stops saying so once one of them is shown. */
.day:has(.row:not(.lurk)) .no-games { display: none; }
/* Time and networks sit against the two team lines, not centred on the row:
   a competition line underneath would otherwise push them out of line with
   the teams they belong to. */
.right {
  border-left: 1px solid var(--line); padding-left: 12px; min-height: 44px;
  display: flex; flex-direction: column; justify-content: flex-start;
  gap: var(--line-gap);
  /* An anchor, so it has a link colour and an underline to undo. */
  color: inherit; text-decoration: none;
}
/* A time with nothing under it has no second line to pair with, so it centres
   against the pair of team lines instead of sitting on the first. Half of one
   line plus the gap is exactly that offset. */
.right.solo { padding-top: calc((var(--line-h) + var(--line-gap)) / 2); }
/* Both lines are laid out identically -- a block whose line box is exactly a
   team line tall -- so the time lands against the first team and the network
   against the second, and neither drifts relative to the other. Getting this
   wrong is subtle: while the time was flex-centred and the network was a
   block, the two sat on different baselines, one 2.4px above its record and
   the other 1.3px below. Measured with the webfont loaded, this leaves both
   0.3px from the record beside them, which is why there is no nudge here any
   more -- the 1px that used to be was covering for that mismatch.

   Clipping lives here rather than in the narrow rules so both columns keep
   the same mechanism at every width. */
.when, .nets {
  display: block; min-height: var(--line-h); line-height: var(--line-h);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.when { font-size: 11.6px; font-variant-numeric: tabular-nums; }
/* A game actually on now. Keyed off the row's state rather than a class of
   its own, so the live script bolds and unbolds it just by updating that
   attribute as a game starts and finishes. */
.row[data-state="in"] .when { font-weight: 600; color: var(--rank); }
/* Same size and face as the time, differing only in colour, so the two read
   as one block rather than as a label and a badge. */
.nets { font-size: 11.9px; color: var(--muted); }
/* The showcase windows a competition names for itself -- FOX's noon kickoff,
   CBS at 3:30, NBC on Saturday night, the Saturday Premier League match --
   carry the network in the same blue the ranks use, so the week's marquee
   games are findable without reading every row. Matched on network AND
   kickoff: the same channels carry ordinary games at other hours. A bowl
   with a Big Ten team in it gets the same; see `bowl_in_blue`. */
.nets.marquee { color: var(--rank); }
/* One of his own in National, on a channel anyone can watch. Down there the
   network is the point of the row, and the muted grey read as small print. */
.nets.mine { color: var(--ink); }
.empty { color: var(--muted); padding: 14px; }
@media (max-width: 640px) {
  /* A phone has about 200px for the teams once the right-hand column is paid
     for, so everything gives up a little: the columns, the gaps, the type. */
  /* Measured at 11.2px, after the webfont has loaded: the widest networks
     shown are "ACC Network" at 69.9px and "USA Network" at 69.5, against a
     48.5px time. 84px of column less the 9px padding and the 1px rule leaves
     74px, so they fit with 4px to spare -- but it is now the thing setting this width, where the
     time used to be. The ones that cannot are shortened in config -- CBS
     Sports Network, ACC Network Extra, and SEC Network+ at 74.2. */
  .row { grid-template-columns: 1fr 84px; gap: 9px; padding: 9px 11px; }
  .right { padding-left: 9px; }
  .teams { grid-template-columns: 22px 18px 1fr auto; column-gap: 6px; }
  .s-name { font-size: 13.3px; letter-spacing: -.025em; }
  /* A long name wraps onto a second line rather than being cut off or
     swapped for an abbreviation. Abbreviating by length was tried and looked
     arbitrary -- it caught "Michigan State" and "Crystal Palace", which read
     perfectly well, so a quarter of the page turned into three-letter codes.
     Only one team in eighty-two is long enough to need two lines. */
  .s-name { display: block; }
  /* A name too long for the column wraps onto a second line rather than
     being cut short or swapped for something briefer. */
  .s-name .t { display: inline; white-space: normal; overflow: visible;
    text-overflow: clip; }
  /* Whole or not at all: "(+130" on one line and "ML)" on the next reads as
     two broken things. Where it cannot fit beside the name it drops below. */
  .s-spread { display: inline; white-space: nowrap; }
  .s-rec, .s-spread { font-size: 10.6px; }
  .s-rec.score { font-size: 11.6px; }
  .when, .nets { font-size: 11.6px; }
  .when { font-size: 11.4px; }
  .s-note .wide { display: none; }
  .s-note .phone { display: inline; }
  .s-rec .wide { display: none; }
  .s-rec .phone { display: inline; }
}
"""


def _esc(text):
    return html.escape(str(text or ""))


def _alternatives(text, game):
    """' data-alts=...' -- shorter lines to fall back to if this one does not
    fit on one line on the reader's screen, or ''.

    The event's name is the first thing to go, for the town it is played in:
    "Greenbrier Tip-Off" becomes "White Sulphur Springs". Which one fits is
    measured in the page, never guessed here -- the build cannot know the
    screen.
    """
    event, place = game.get("_where_alt") or ("", "")
    if not (event and place and event in text) or event == place:
        return ""
    return " data-alts=\"%s\"" % _esc(json.dumps([_pipes(text.replace(event, place, 1))]))


def _pipes(text):
    """A detail line's spaced hyphens as pipes: "Quarterfinals | 1st Leg".

    Done here, as the line is written, rather than wherever each part is made
    -- legs, draws, hockey regionals and ESPN's own headlines all arrive with
    " - " -- so every footer reads the same. "Tip-Off" has no spaces and stays.
    """
    return text.replace(" - ", " | ")


def _detail_html(detail, team, score):
    """The record cell: one wording, or a wide one and a phone one.

    A table place carries its gap to the qualifying spot on a screen with room
    for it -- "10th (-4)" -- and the place alone on one without. Both are
    written out and CSS picks, the same way the detail line does. A score has
    replaced the detail by the time it gets here, so this never splits one.
    """
    if score is not None:
        return _esc(detail)
    short = team.get("detail_short")
    if not short or short == detail:
        return _esc(detail)
    return ('<span class="wide">%s</span><span class="phone">%s</span>'
            % (_esc(detail), _esc(short)))


def _phone_wording(text, game):
    """The detail line, escaped, with a shorter form for phones if it has one.

    A league's `phone_detail` maps phrases to what a phone shows instead --
    "Concacaf Nations League Quarterfinals" reads "Nations Lg Qtrs" there.
    Both are written out and CSS picks by width.
    """
    short = text
    for phrase, brief in ((game.get("_league") or {}).get("phone_detail") or {}).items():
        if not phrase.startswith("_"):
            short = short.replace(phrase, brief)
    if short == text:
        return _esc(_pipes(text))
    return ('<span class="wide">%s</span><span class="phone">%s</span>'
            % (_esc(_pipes(text)), _esc(_pipes(short))))


def _logo(team, config):
    """ESPN's CDN crest, in whichever variant actually reads on a dark page.

    Normally the `-dark` one, but for some teams that is a flat white
    silhouette. `logos.py` measures the pixels and records those in
    `logo_overrides`, where the default variant reads better. Hot-linked, so
    an onerror swap covers a missing file.
    """
    if not config.get("show_logos", True) or not team.get("logo"):
        return ""
    name = team.get("name") or ""
    src = ((config.get("logo_overrides") or {}).get(name)
           or team.get("logo_dark") or team["logo"])
    swap = "this.onerror=null;this.src=&quot;%s&quot;" % _esc(team["logo"])
    return ('<img src="%s" alt="" loading="lazy" onerror="%s">'
            % (_esc(src), swap))


def _side_html(team, show_records, config, line="", score=None, lost=False,
               side="", drew=False, mood="", city=""):
    """One team as four grid cells: crest, rank, name, record.

    Four cells rather than one run of text, because both teams share the grid:
    that is what makes the names start at the same place whether or not a team
    is ranked, and the records finish at the same place whatever the names do.

    Names are not shortened to fit. Deciding that at build time meant guessing
    the reader's screen -- the budget was worked out for a 375px phone, so on
    any wider one it condensed names that had room to spare. A name that
    genuinely cannot fit wraps instead, which costs a line only where it is
    really needed and never has to guess.

    The one exception is named outright in `short_name_with_spread`, and only
    when this side is carrying the line. "Washington Commanders" is the widest
    name in the four American leagues at 151px against a 145px cell, and the
    spread pushes it to 177px -- the only one that cannot fit with a line
    beside it. It is a named team, not a length rule, so nothing else is
    silently abbreviated.
    """
    rank = ('%d' % team["rank"]) if team.get("rank") else ""
    # Once a game starts the score takes the record's place: that is where a
    # scoreboard puts it, and it is the thing worth reading by then.
    detail = score if score is not None else (team.get("detail") if show_records else "")
    # <wbr>: the two spans meet with nothing between them, so without it a
    # one-word name and its line have nowhere to break and run off the edge.
    spread = ('<wbr><span class="s-spread">(%s)</span>' % _esc(line)) if line else ""
    label = team.get("label") or team.get("short") or team.get("name") or ""
    if line:
        label = (config.get("short_name_with_spread") or {}).get(label, label)
    # data-side lets the live script find the two halves of a row without
    # depending on their order in the grid.
    at = ' data-side="%s"' % side if side else ""
    # The city, for the page to fall back to if the name and its line would
    # take two lines on this screen -- measured there, never guessed here.
    short = (' data-short="%s"' % _esc(city)) if (line and city and city != label) else ""
    name = '<span class="t%s%s"%s%s>%s</span>' % (
        " lost" if lost else "", " drew" if drew else "", at, short, _esc(label))
    return (
        '<span class="s-logo">%s</span>'
        '<span class="s-rank">%s</span>'
        '<span class="s-name">%s%s</span>'
        '<span class="s-rec%s%s"%s>%s</span>'
    ) % (_logo(team, config), rank, name, spread,
         " score" if score is not None else "",
         (" " + mood) if (mood and score is not None) else "", at,
         _detail_html(detail, team, score))


def _ordinal(number):
    """1 -> '1st', 2 -> '2nd', 11 -> '11th'."""
    if 10 <= number % 100 <= 20:
        return "%dth" % number
    return "%d%s" % (number, {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th"))


def _period_label(game):
    """Which part of the game it is in, in that sport's own words.

    Each sport counts differently and says so differently: innings and hockey
    periods are ordinals, football and the NBA use quarters, soccer and
    college basketball halves. Beyond regulation they all become OT, except
    soccer, where it is extra time.
    """
    period = game.get("period") or 0
    if period < 1:
        return ""
    sport = game.get("sport") or ""
    if sport == "Baseball":
        return _ordinal(period)
    if sport == "Hockey":
        return _ordinal(period) if period <= 3 else "OT"
    if sport == "Football":
        return "%dQ" % period if period <= 4 else "OT"
    if sport == "Soccer":
        return "%dH" % period if period <= 2 else "ET"
    if sport == "Basketball":
        # College plays halves, the NBA quarters.
        if game.get("league") == "mens-college-basketball":
            return "%dH" % period if period <= 2 else "OT"
        return "%dQ" % period if period <= 4 else "OT"
    return ""


def _when(game):
    # Postponed, cancelled or suspended: ESPN files these as state "post", so
    # without this they read as "Final" on a game that was never played.
    if game.get("called_off"):
        return game.get("status_note") or "Postponed"
    # A delay reads as in-progress and hides the period inside prose ESPN
    # writes for it -- "Rain Delay, Top 1st". Whatever stopped it, what
    # matters is how far in it got.
    if game.get("delayed"):
        label = _period_label(game)
        return "Delay - %s" % label if label else "Delay"
    if game["state"] == "in":
        return game.get("status_detail") or "live"
    if game["state"] == "post":
        # The score sits beside each team now, so this only names the state.
        return "Final"
    if game.get("time_tbd"):
        return "TBD"
    # %-I is not portable on Windows; strip the leading zero by hand.
    return game["start_local"].strftime("%I:%M %p").lstrip("0")


def _scores(game):
    """(per-side score strings, losing side, whether it was a draw).

    Scores are read per team, so the soccer print order cannot flip them --
    which is the mistake that reported every soccer result backwards when the
    score was built as one string.
    """
    if game.get("state") not in ("in", "post"):
        return {}, None, False
    # A called-off game carries 0-0, which is not a result and certainly not
    # the draw the equal scores would otherwise be read as.
    if game.get("called_off"):
        return {}, None, False
    out = {}
    for side in ("home", "away"):
        value = game[side].get("score")
        out[side] = "" if value is None else str(value)
    if game.get("state") != "post":
        return out, None, False
    # Not off the scoreline: a tie settled on penalties or on aggregate has a
    # loser the ninety minutes do not name.
    result = filters.result_of(game)
    if not result:
        return out, None, False
    if result == "draw":
        return out, None, True
    return out, ("away" if result == "home" else "home"), False


def _game_html(game, show_league, config):
    show_records = config.get("show_records", True)
    # Soccer is written home side first; every other sport is away at home.
    # With the teams stacked, that order is what says which is which -- there
    # is no "at" between them any more.
    if (game.get("sport") or "") == "Soccer":
        first, second, order = game["home"], game["away"], ("home", "away")
    else:
        first, second, order = game["away"], game["home"], ("away", "home")

    # The line belongs against the team it is about: a point spread where the
    # sport has one, otherwise the moneyline, which espn.py labels ML.
    lines = {"home": "", "away": ""}
    # A pro side with a line can fall back to its city on a phone too narrow
    # for "Columbus Blue Jackets (-1.5)": the city alone is still unambiguous
    # there. Not soccer ("Manchester"), not college (a school is named by its
    # place already), and not when both sides share one -- the Lakers and the
    # Clippers would both read "Los Angeles" -- or the Rangers and Islanders.
    cities = {}
    if ((game.get("league_label") or "") not in filters.COLLEGE_LABELS
            and (game.get("sport") or "") in ("Football", "Basketball", "Hockey", "Baseball")):
        places = {s: (game[s].get("location") or "").strip() for s in ("home", "away")}
        # ESPN writes the Clippers' city "LA" and the Lakers' "Los Angeles".
        same = {"LA": "Los Angeles", "NY": "New York"}
        full = {s: same.get(places[s], places[s]) for s in places}
        if places["home"] and places["away"] and full["home"] != full["away"]:
            # Spelled out here too, never "LA" (his call 2026-12-31).
            cities = full
        elif places["home"] and places["away"]:
            # One city, two teams: the nickname is what tells them apart, so
            # that is what stays -- "Rangers (-1.5)" against the Islanders.
            for s in ("home", "away"):
                name = (game[s].get("name") or "").strip()
                if name.startswith(places[s] + " "):
                    cities[s] = name[len(places[s]):].strip()
    # Soccer falls back to ESPN's short club name instead -- "Brighton (+130
    # ML)", "New England (+150 ML)" -- the name a club is called by anyway.
    # Not the city ("Manchester"), and not when both sides would share one.
    if (game.get("sport") or "") == "Soccer":
        shorts = {s: (game[s].get("short") or "").strip() for s in ("home", "away")}
        if shorts["home"] and shorts["away"] and shorts["home"] != shorts["away"]:
            cities = shorts
    if config.get("show_odds", True) and game.get("spread_side"):
        lines[game["spread_side"]] = game.get("spread_label") or ""

    detail = filters.detail_of(game, config, game.get("_league"))
    # Which competition, for a club that plays in several -- on the detail line
    # rather than as a right-hand badge: "Carabao Cup Second Round".
    if show_league and (game.get("sport") or "") == "Soccer":
        label = filters.competition_label(game)
        # "MLS MLS Cup" reads badly; the round already names it.
        if label and not detail.startswith(label):
            detail = ("%s %s" % (label, detail)).strip()
    # Stacking drops the "at"/"vs", and with it the only sign of a neutral
    # site. Bowls and tournament rounds already say so by name, so this only
    # speaks up when nothing else would.
    if game.get("neutral") and not detail:
        detail = "Neutral site"
    # The series sits in a slot of its own so the live script can rewrite it
    # when a playoff game ends -- ESPN updates its own summary the moment the
    # result is in, so no arithmetic is needed. The slot is emitted empty for
    # a series that has not started, which is how Game 1 gains "(ATL 1-0)"
    # without a reload.
    series = filters.series_text(game)
    body = detail
    if series and (" " + series) in body:
        body = body.replace(" " + series, "", 1)
    if detail and game.get("postseason"):
        note = ('<span class="s-note">%s<span class="series">%s</span></span>'
                % (_phone_wording(body, game), _esc(" " + series) if series else ""))
    else:
        note = (('<span class="s-note"%s>%s</span>'
                 % (_alternatives(detail, game), _phone_wording(detail, game)))
                if detail else "")

    shown = filters.display_networks(game, config)
    networks = "/".join(shown)
    # A playoff game is never blue, even in a Saturday window.
    marquee = (not filters.is_cfp(game)
               and (filters.marquee_window(game, game.get("_league"), config, shown)
                    or filters.bowl_in_blue(game, config)))

    # Your team's colour when you are involved, otherwise whichever team makes
    # the game interesting; black when both sides do.
    tint = (game.get("tint") or "").strip()
    washed = " washed" if filters.row_washed(game, config) else ""
    attrs = (' class="row tinted%s" style="--tint:#%s"' % (washed, _esc(tint)))         if tint and config.get("show_colors", True) else ' class="row%s"' % washed
    # Press and hold flips the stripe to the other side; see `holdFlip` in
    # site.py. Both colours and the backed side travel with the row so the
    # flip needs no rebuild and no second request.
    if config.get("show_colors", True):
        pair = filters.side_colours(game, config, game.get("_league") or {})
        attrs += ' data-tint-home="%s" data-tint-away="%s"' % (
            _esc(pair["home"]), _esc(pair["away"]))
        attrs += ' data-backs="%s"' % _esc(game.get("_backed") or "")
        # The stripe as the build drew it, so undoing a flip can put it back
        # exactly. Needed because a row can be a colour that belongs to
        # NEITHER side -- the grey of two rivals meeting, or a conference's own
        # colour -- which no amount of reading data-tint-home can recover.
        attrs += ' data-built-tint="%s"' % _esc(tint)
    # What the live script needs to refresh this row: which game, which
    # scoreboard to ask, and whether it is worth asking at all.
    league = game.get("_league") or {}
    favourite = filters.upset_side(game, config)
    # Who the favourite is, and who the page is backing, both written out --
    # so a stripe flipped by hand can work the yellow out for itself. The
    # build's own answer is `data-upset`, which is this pair compared.
    eligible = filters.upset_favourite(game, config)
    if eligible:
        attrs += ' data-fav="%s"' % _esc(eligible)
    if favourite:
        attrs += ' data-upset="%s"' % _esc(favourite)
    if eligible:
        # "within:after_period" -- how close still counts, and the period
        # before which nothing does. Written whenever there is a favourite at
        # all, not only when the yellow is on: a flip can turn it on later,
        # and the rule has to be there when it does.
        close = filters.live_upset_rule(game, config)
        if close:
            attrs += ' data-close="%d:%d"' % (close.get("within", 0),
                                              close.get("after_period", 0))
    rival = filters.rival_live_watch(game, config)
    if rival:
        attrs += ' data-rival="%s"' % _esc(rival)
    # A game the filters dropped, built in hidden for the live script to show
    # if the ranked favourite gets into trouble: "period:clock:within" per
    # point at which it would.
    if game.get("_lurk"):
        attrs = attrs.replace(' class="row', ' class="row lurk', 1)
        attrs += ' data-reveal="%s"' % _esc(",".join(
            "%d:%d:%d" % (r.get("period") or 0, r.get("clock") or 0, r.get("within", 0))
            for r in filters.reveal_rules(game, config)))
    # The scoreboard query the build used. The live script asks without it
    # first, and only repeats the request with it when a row is missing.
    groups = (league.get("params") or {}).get("groups")
    if groups:
        attrs += ' data-groups="%s"' % _esc(groups)
    # Two rivals against each other: grey once it is over, whoever won, so the
    # live script needs no score comparison -- just the fact of the pairing.
    if filters.rival_derby(game, config):
        attrs += ' data-derby="1"'
    # What would colour this row once it finishes, whatever the score does.
    watch = filters.outcome_watch(game, config)
    if watch:
        attrs += ' data-mood="%s"' % _esc(
            "|".join("%s:%s:%s" % parts for parts in watch))
    # Which team is which, by ESPN id. The live script places scores by these
    # rather than by the feed's home/away, which can change after the build:
    # with the labels swapped on a neutral floor, Gonzaga's 78-72 win over
    # Purdue was written against the wrong names, the winner struck through.
    attrs += ' data-home-id="%s" data-away-id="%s"' % (
        _esc(game["home"].get("id") or ""), _esc(game["away"].get("id") or ""))
    attrs += ' data-game="%s" data-path="%s" data-state="%s" data-start="%s"' % (
        _esc(game.get("id") or ""), _esc(league.get("path") or ""),
        _esc(game.get("state") or ""),
        # The order finished games take once they sink. ISO sorts as text.
        _esc(game["start_local"].isoformat()))

    # An empty network line would still occupy a team line's worth of height,
    # so it is left out entirely -- and when nothing else is there, the time
    # centres rather than sitting against the first team.
    # One of his own, down in National, carried by something anyone can
    # watch: the network is the whole point of the row, and in the muted grey
    # it read like the small print. Only in National -- Highlights has the
    # amber card to say the same thing.
    mine_on_tv = (game.get("_section") == "National"
                  and filters.own_team_row(game) and not marquee)
    nets = ('<div class="nets%s%s">%s</div>'
            % (" marquee" if marquee else "", " mine" if mine_on_tv else "",
               _esc(networks))) if networks else ""
    solo = " solo" if not networks else ""

    scores, loser, drawn = _scores(game)
    mood = filters.score_highlight(game, config, favourite)
    # A draw is marked on the two team names, not on the word "Final".
    when = _esc(_when(game))

    # The right-hand column is the link, not the names: it is the whole cell
    # behind the rule, so the time and the network both lead to the gamecast,
    # and the names stay plain text you can read without them looking tappable.
    return (
        '<div%s>'
        '<div class="teams">%s%s%s</div>'
        '<a class="right%s" href="%s"><div class="when">%s</div>%s</a>'
        '</div>'
    ) % (attrs,
         _side_html(first, show_records, config, lines[order[0]],
                    scores.get(order[0]), loser == order[0], order[0], drawn, mood,
                    cities.get(order[0], "")),
         _side_html(second, show_records, config, lines[order[1]],
                    scores.get(order[1]), loser == order[1], order[1], drawn, mood,
                    cities.get(order[1], "")),
         note, solo, _esc(game["link"]), when, nets)


def _all_lurking(games):
    return bool(games) and all(g.get("_lurk") for g in games)


def _section(title, games, show_league, config):
    if not games:
        return ""
    rows = "".join(_game_html(g, show_league, config) for g in games)
    html = '<h2>%s</h2><div class="card">%s</div>' % (_esc(title), rows)
    # Nothing but hidden rows: the heading and card hide with them, and the
    # live script lifts this when one is shown.
    return '<div class="lurk-sect">%s</div>' % html if _all_lurking(games) else html


def _national(block, config):
    """National under one heading, in two cards split by the clock.

    It split by what kind of game it was once, and the gap did less than it
    cost -- a reader looking for a time had to find which half it was in
    first. Split by the time itself the gap says something the reader is
    already looking for: here is the afternoon, here is tonight.
    """
    # The washed rows lead, in a card of their own, whatever the clock says.
    top = [g for g in block if filters.national_bucket(g, config) == 0]
    parts = [[g for g in block if filters.national_bucket(g, config) == n]
             for n in (1, 2, 3)]
    # The gap says "here is the afternoon, here is tonight", which is worth
    # nothing when either side of it is a single row.
    if not filters.worth_splitting(parts[0], parts[1], config):
        parts = [parts[0] + parts[1], [], parts[2]]
    # His own move up past any card that is nothing but a regular-season night
    # of basketball or hockey -- the background of an evening rather than the
    # thing he opened the page for. Past that card, not to the top: a European
    # tie or a bracket above it is still something he came to read.
    mine = parts.pop()
    if mine:
        at = next((i for i, group in enumerate(parts)
                   if group and filters.all_background(group, config)), len(parts))
        parts.insert(at, mine)
    parts.insert(0, top)
    # Christmas: a card per league instead, whatever the clock says.
    parts = filters.split_national(block, config) or parts
    cards = []
    for group in parts:
        if not group:
            continue
        # The gap belongs between the halves, so it is only asked for once
        # there is something above to separate from.
        cls = "card second" if cards else "card"
        if _all_lurking(group):
            cls += " lurk-sect"
        cards.append('<div class="%s">%s</div>'
                     % (cls, "".join(_game_html(g, True, config) for g in group)))
    html = "<h2>National</h2>" + "".join(cards)
    return '<div class="lurk-sect">%s</div>' % html if _all_lurking(block) else html


def sections_for(games, config):
    """[(heading, games)] in the fixed five-section order, empties dropped.

    Shared by the page and the console output so the two cannot drift -- they
    already had once, with the console missing a split the page had.
    """
    buckets = {name: [] for name in filters.SECTIONS}
    for game in games:
        section = filters.section_of(game, config)
        # The row needs to know, so its detail line can name the sport in
        # National without naming it everywhere else.
        game["_section"] = section
        buckets[section].append(game)
    filters.join_soccer_section(buckets, config)
    out = []
    for name in filters.SECTIONS:
        block = buckets[name]
        if not block:
            continue
        # Finished games sink to the bottom of their section, in the order
        # they started. Everything still to come keeps its place, and each
        # section says for itself how to separate two games starting together.
        ordered = sorted(block, key=filters.sort_key_for(name, config))
        # The football section can carry its own headings -- one per kickoff
        # window -- without changing which games are in it or their order.
        if name == "Football":
            out.extend(filters.split_football(ordered, config))
        elif name == "Basketball":
            out.extend(filters.split_basketball(ordered, config))
        elif name == "National":
            cards = filters.split_national(ordered, config)
            out.append((name, sum(cards, []) if cards else ordered))
        else:
            out.append((name, ordered))
    out = filters.sink_finished_soccer(filters.order_sections(out, config))
    return [(filters.bracket_heading(name, block), block) for name, block in out]


def day_body(day, games, config, notes=None, info=None):
    """The sections for one day, without the page chrome.

    Shared by the single-day page and the multi-day app so there is exactly one
    renderer; the app only adds a day picker around this.
    """
    return _body(games, config, notes, info)


def summary(games):
    """'12 games - 3 for your teams - 2 other highlights'."""
    games = [g for g in games if not g.get("_lurk")]
    pinned = [g for g in games if g.get("tier") == "favorite"]
    watching = [g for g in games if g.get("tier") == "watch"]
    counts = "%d game%s" % (len(games), "" if len(games) == 1 else "s")
    if pinned:
        counts += " &middot; %d for my teams" % len(pinned)
    if watching:
        counts += " &middot; %d highlighted" % len(watching)
    return counts


def _body(games, config, notes=None, info=None):
    parts = []
    for note in notes or []:
        parts.append('<div class="warn">%s</div>' % _esc(note))
    for line in info or []:
        parts.append('<div class="info">%s</div>' % _esc(line))

    # Highlights -- his own teams -- keeps its tinted card; everything else is
    # plain, and marks its own rows instead.
    wrapper = {"Highlights": "pinned"}
    # The football windows are wrapped and numbered so the live script can move
    # a finished one below the rest without having to pair each heading with
    # its own card by hand.
    windows = filters.window_titles(config)
    seen = 0
    for name, block in sections_for(games, config):
        if name == "National":
            parts.append(_national(block, config))
            continue
        html = _section(name, block, True, config)
        if name in windows:
            parts.append('<div class="fwin" data-window="%d">%s</div>' % (seen, html))
            seen += 1
            continue
        if name == "Soccer":
            # Wrapped so the live script can move the whole section once its
            # last match ends: the soccer kicks off in the morning and is over
            # before the evening starts, and a dead section sat above a live
            # one until the next build.
            parts.append('<div class="sect soccer">%s</div>' % html)
            continue
        cls = wrapper.get(name)
        parts.append('<div class="%s">%s</div>' % (cls, html) if cls else html)

    if not [g for g in games if not g.get("_lurk")]:
        parts.append('<div class="card no-games"><div class="empty">'
                     'No games match your filters today.</div></div>')
    return "".join(parts)


def render(day, games, config, generated=None, notes=None, info=None):
    """A standalone single-day page."""
    body = _body(games, config, notes, info)
    games = sorted(games, key=lambda g: (g["start_local"], g["league_label"]))
    pinned = [g for g in games if g.get("tier") == "favorite"]
    watching = [g for g in games if g.get("tier") == "watch"]

    counts = summary(games)

    return (
        '<title>Games &middot; %s</title>' + FONT_LINK + '\n<style>%s</style>\n'
        '<div class="wrap"><h1>%s</h1>%s</div>'
    ) % (
        _esc(day.strftime("%b %d").replace(" 0", " ")),
        CSS,
        _esc(day.strftime("%A, %B %d").replace(" 0", " ")),
        body,
    )
