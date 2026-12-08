"""Sports Daily: read the control sheet, fetch, filter, render the day.

    python sports_daily.py                 today, write output/today.html
    python sports_daily.py --date tomorrow
    python sports_daily.py --text          print to the console instead
    python sports_daily.py --check         validate the sheet's team names and exit
    python sports_daily.py --no-sheet      ignore the sheet, use config.json only
"""

import argparse
import collections
import difflib
import fnmatch
import json
import os
import sys
import webbrowser
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import espn
import filters
import race
import torvik
import render
import sheets

HERE = os.path.dirname(os.path.abspath(__file__))


def _expand_lists(node, lists):
    """Replace any "@name" with the list `team_lists` gives that name.

    A typo is fatal rather than quietly left as a string: a rule testing
    against the literal "@europen_elite" would match nothing and say nothing.
    """
    if isinstance(node, dict):
        for key, value in list(node.items()):
            if isinstance(value, str) and value.startswith("@"):
                name = value[1:]
                if name not in lists:
                    raise SystemExit(
                        'config.json: "%s" names no entry in team_lists' % value)
                node[key] = list(lists[name])
            else:
                _expand_lists(value, lists)
    elif isinstance(node, list):
        for item in node:
            _expand_lists(item, lists)


def load_config(path=None):
    path = path or os.path.join(HERE, "config.json")
    # utf-8-sig: Notepad and PowerShell write a BOM that plain json rejects.
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    try:
        config = json.loads(text)
    except ValueError as exc:
        # Hand-editing JSON goes wrong in exactly two ways: a trailing comma
        # and a missing one. Show the line rather than a bare traceback.
        line = getattr(exc, "lineno", 0)
        context = text.splitlines()[line - 1].strip() if line else ""
        raise SystemExit(
            "config.json is not valid JSON: %s\n"
            "  line %s: %s\n"
            "  (usually a missing comma between entries, or a stray comma "
            "before a closing } or ])" % (exc, line, context))

    # One club named once. The European elite are now the test in five rules
    # across three competitions, and a list copied five times is a list that
    # ends up disagreeing with itself.
    _expand_lists(config, config.get("team_lists") or {})

    # Display names live in their own file so other tools can read the same
    # table -- see team-names.json. Missing is fine: every league without an
    # entry falls back to the rules in filters._label().
    names_path = os.path.join(os.path.dirname(path) or HERE, "team-names.json")
    try:
        with open(names_path, encoding="utf-8-sig") as fh:
            config["team_labels"] = {
                k: v for k, v in json.load(fh).items() if not k.startswith("_")}
    except (OSError, ValueError):
        config["team_labels"] = {}
    return config


def parse_day(raw, tz):
    today = datetime.now(tz).date()
    if not raw:
        return today
    lowered = raw.strip().lower()
    if lowered == "today":
        return today
    if lowered == "tomorrow":
        return today + timedelta(days=1)
    if lowered == "yesterday":
        return today - timedelta(days=1)
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%m/%d/%Y", "%m/%d"):
        try:
            parsed = datetime.strptime(raw, fmt)
            if fmt == "%m/%d":
                parsed = parsed.replace(year=today.year)
            return parsed.date()
        except ValueError:
            continue
    raise SystemExit("Could not read date: %s" % raw)


def check_names(config):
    """Validate every configured name against ESPN. Returns a problem count.

    Group-aware: a cup competition's team list holds only the clubs currently
    in it, so Tottenham is legitimately missing from the Europa League roster
    while playing in the Champions League. A name is only wrong if it resolves
    nowhere in its group.
    """
    seen = {}       # (group, tier, name) -> {"ok": [labels], "ambig": [...], "miss": [...]}
    rosters = {}
    for league in config.get("leagues", []):
        group = league.get("team_group") or league["key"]
        roster = rosters.setdefault(league["key"], espn.team_list(league))
        entries = [(t, "favorite") for t in filters.favorites_for(config, league["key"])]
        entries += [(t, "follow") for t in filters.following_for(config, league["key"])]
        entries += [(e.get("team"), "watch")
                    for e in filters.watchlist_for(config, league["key"])]
        for raw, tier in entries:
            record = seen.setdefault((group, tier, raw),
                                     {"ok": [], "ambig": [], "miss": [], "names": []})
            if not roster:
                continue
            record["names"] = record["names"] or [d for _, d in roster]
            matched = [display for abbr, display in roster
                       if filters._matches({"abbr": abbr, "name": display,
                                            "short": display}, raw)]
            if len(matched) > 1:
                record["ambig"].append((league["label"], matched))
            elif matched:
                record["ok"].append(league["label"])
            else:
                record["miss"].append(league["label"])

    problems = 0
    for (group, tier, raw), record in seen.items():
        if record["ambig"]:
            # Matching is substring, so "Michigan" also means Michigan State.
            problems += 1
            label, matched = record["ambig"][0]
            print("  AMBIG %-16s %-9s %s -- matches %d teams: %s" % (
                label, tier, raw, len(matched), ", ".join(matched[:4])))
        elif record["ok"]:
            where = record["ok"][0]
            extra = "" if not record["miss"] else                 "  (not in %s -- expected for cups)" % ", ".join(record["miss"][:2])
            print("  ok   %-16s %-9s %s%s" % (where, tier, raw, extra))
        else:
            problems += 1
            close = difflib.get_close_matches(raw, record["names"], n=2, cutoff=0.5)
            hint = (" -- did you mean %s?" % " / ".join(close)) if close else ""
            print("  BAD  %-16s %-9s %s%s" % (group, tier, raw, hint))
    return problems


def mark_standalone(games):
    """Stamp games that are the only one in their kickoff slot.

    This is how the NFL's standalone windows (TNF/SNF/MNF, Thanksgiving, the
    December Saturdays) are identified -- verified to catch all of them and to
    reject every regional Sunday-window game, with no network list to maintain.
    """
    slots = {}
    for game in games:
        slots[game["start_local"]] = slots.get(game["start_local"], 0) + 1
    for game in games:
        game["standalone"] = slots[game["start_local"]] == 1


HISTORY_COLUMNS = ["date", "team", "seed", "division", "wins", "losses", "points",
                   "clincher", "leads_division", "gap_to_division", "gap_to_last_spot"]


def record_history(config, day, tz):
    """Append one row per favorite per day to output/history/.

    Only ever writes for TODAY: browsing to another date must not stamp that
    date with standings that are current rather than historical. One row per
    team per day, so re-running is harmless.
    """
    if day != datetime.now(tz).date():
        return []
    written = []
    folder = os.path.join(HERE, "output", "history")
    os.makedirs(folder, exist_ok=True)
    for league in config.get("leagues", []):
        if not league.get("enabled", True) or not league.get("playoff_race"):
            continue
        snap = race.snapshot(config, league)
        if not snap:
            continue
        path = os.path.join(folder, "%s.csv" % league["key"])
        stamp = day.isoformat()
        existing = ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                existing = fh.read()
        if ("\n" + stamp + ",") in existing or existing.startswith(stamp + ","):
            continue
        row = dict(snap, date=stamp)
        with open(path, "a", encoding="utf-8", newline="") as fh:
            if not existing:
                fh.write(",".join(HISTORY_COLUMNS) + "\n")
            fh.write(",".join(str(row.get(c, "")).replace(",", " ")
                              for c in HISTORY_COLUMNS) + "\n")
        written.append("%s %s" % (league["label"], snap["team"]))
    return written


# A multi-team event runs three or four days, so a day either side of the one
# being built is not enough to see one whole.
BRACKET_SPAN = 4


def bracket_games_for(config, day, tz, offsets=None, only=None):
    """(games in a bracket, their rounds) from the days around `day`.

    Only the college leagues are asked, and only for days the build is
    fetching anyway or has in cache, so this costs reading rather than
    requests.
    """
    offsets = range(-BRACKET_SPAN, BRACKET_SPAN + 1) if offsets is None else offsets
    slates = []
    for league in config.get("leagues", []):
        if not league.get("enabled", True):
            continue
        if (league.get("label") or "") not in filters.COLLEGE_LABELS:
            continue
        if only and league["key"] not in only:
            continue
        for offset in offsets:
            when = (day + timedelta(days=offset)).strftime("%Y%m%d")
            slates.append(espn.games_for(league, when, tz,
                                         cache_minutes=config.get("cache_minutes", 30)))
    brackets = filters.bracket_games(slates)
    return brackets, filters.bracket_rounds(slates, brackets)


# Games that have been on the page at some point. Lives beside the games-back
# history because it is the same kind of thing: a fact about what was shown,
# which cannot be worked out again afterwards. The build commits it back.
SHOWN = os.path.join(HERE, "output", "history", "shown.json")

# Long enough to cover the page's own window several times over. A row older
# than this cannot be reached from any tab, so remembering it costs and buys
# nothing.
SHOWN_DAYS = 45


# The last league-phase table of each European competition. Beside the
# games-back history for the same reason: once the knockouts start, nobody
# publishes the table that produced the seeding, and a place nobody can look
# up again is exactly the kind of fact that has to be written down.
TABLES = os.path.join(HERE, "output", "history", "tables.json")


def load_tables(path=TABLES):
    """{league key: {captured, places}} -- the league phase as it finished."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_tables(tables, path=TABLES):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(tables, fh, indent=1, sort_keys=True)
    except OSError as problem:
        print("  ! could not write %s: %s" % (os.path.basename(path), problem))


def keep_table(tables, league, games, today):
    """Write the table down while the league phase is still running.

    Refreshed every build it is still the current phase, so what survives is
    the last state before the knockouts -- the finishing order, which is the
    seeding, which is what a knockout row wants to show.
    """
    # A scraped table is written down every build it reads, so a later build
    # whose scrape fails still has yesterday's rather than nothing. College
    # hockey is the only one: ESPN cannot supply that table at all.
    if league.get("standing_source"):
        rows = filters._scraped_standings(league)
        if rows:
            entry = tables.setdefault(league["key"], {})
            entry["captured"] = today.isoformat()
            entry["standings"] = {name: list(row) for name, row in rows.items()}

    rounds = league.get("table_place_rounds")
    if not rounds:
        return
    live = any(any(fnmatch.fnmatch((g.get("round") or "").lower(), r.lower())
                   for r in rounds) for g in games)
    if not live:
        return
    places = {name: place
              for name, (place, _) in filters._table_places(league).items()}
    if places:
        entry = tables.setdefault(league["key"], {})
        entry["captured"] = today.isoformat()
        entry["places"] = places


def _entry(value):
    """A ledger row as a dict, however old the file that holds it.

    It used to be the build date alone. It now carries the favoured side with
    it, because ESPN deletes the line the moment a game ends and the page
    wants to know afterwards what was expected of it.
    """
    if isinstance(value, dict):
        return value
    return {"build": value} if isinstance(value, str) else {}


def load_shown(path=SHOWN):
    """({game id: {build, fav}}, the build before this one).

    The second half is what makes the ledger mean anything. A row is pinned
    only if it survived the LAST build before it started -- so a fixture that
    lost its qualification during the week, which is the line moving and is
    allowed, was already off the page by then and stays off. A row that was
    still there when the ball went up was on the page while it was played, and
    that is the thing that cannot be taken back.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict) and isinstance(data.get("games"), dict):
            return ({k: _entry(v) for k, v in data["games"].items()},
                    data.get("build") or "")
    except (OSError, ValueError):
        pass
    return {}, ""


def save_shown(shown, today, path=SHOWN, keep_days=SHOWN_DAYS):
    """Write the ledger back, dropping what has scrolled out of reach."""
    cutoff = (today - timedelta(days=keep_days)).isoformat()
    trimmed = {k: v for k, v in shown.items()
               if (_entry(v).get("build") or "") >= cutoff}
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"build": today.isoformat(), "games": trimmed},
                      fh, indent=1, sort_keys=True)
    except OSError as problem:
        print("  ! could not write %s: %s" % (os.path.basename(path), problem))
    return trimmed


def _settle_started(kept, slate, shown, last_build):
    """The ledger is the record for a game that has started.

    Before kickoff the filters are answering a question -- is this worth
    watching -- and may change their mind as the line moves. Once the ball is
    up the question is settled: what was on the page stays on it, whatever a
    poll or a crowded night says afterwards, and what was not on it does not
    appear. ESPN deletes a line the moment a game ends, so without this a
    played football blowout has nothing left to be judged on and walks back in.

    An upset revealed tonight is exempt -- it is joining the page for the first
    time and the ledger cannot have heard of it yet.

    The safety net: if the ledger vouches for nothing on a day that plainly has
    started games on it, it has no record of that day -- a lost file, or the
    first run -- and it is ignored rather than believed.
    """
    if shown is None or not last_build:
        return kept
    started = lambda g: (g.get("state") or "") != "pre"
    vouched = {g.get("id") for g in slate
               if started(g) and _entry(shown.get(g.get("id"))).get("build") == last_build}
    if not vouched and any(started(g) for g in kept):
        return kept
    settled = [g for g in kept
               if not started(g) or g.get("id") in vouched
               or g.get("_upset") or g.get("_protected")]
    known = {id(g) for g in settled}
    for game in slate:
        if started(game) and game.get("id") in vouched and id(game) not in known:
            game["_pinned"] = True
            settled.append(game)
    return settled


def collect(config, day, tz, only=None, lurkers=False, brackets=None,
            rounds=None, shown=None, last_build="", build_day=None, tables=None):
    """Fetch every enabled league and keep the games that pass its filters.

    A ranked team that lost to someone the filters dropped is put back,
    finished or in trouble at build time. With `lurkers`, the rest of those
    games -- the ones still to be decided -- come along too, flagged
    `_lurk`, for the live page to keep hidden until the favourite slips.
    """
    kept, stats, upsets, lurking, slate = [], [], [], [], []
    date_key = day.strftime("%Y%m%d")
    for league in config.get("leagues", []):
        if not league.get("enabled", True):
            continue
        if only and league["key"] not in only:
            continue
        games = espn.games_for(league, date_key, tz,
                               cache_minutes=config.get("cache_minutes", 30))
        # ESPN answers by UTC date; a late West-coast game lands on the next
        # UTC day, so trust our own local-day comparison instead.
        games = [g for g in games if g["start_local"].date() == day]
        slate.extend(games)
        # The league phase, written down while it is still there to read, and
        # handed back to the league so a knockout row can show the seeding.
        if tables is not None:
            keep_table(tables, league, games, build_day or day)
            stored = (tables.get(league["key"]) or {}).get("places")
            if stored:
                league["_locked_table"] = stored
            written = (tables.get(league["key"]) or {}).get("standings")
            if written:
                league["_locked_standings"] = {
                    name: tuple(row) for name, row in written.items()}
        # What the line said before kickoff, read back from the ledger. ESPN
        # deletes the odds the moment a game ends, so without this a finished
        # row has no idea whether its result was the expected one.
        for game in games:
            remembered = _entry((shown or {}).get(game.get("id"))).get("fav")
            if remembered:
                game["_was_favoured"] = remembered
        mark_standalone(games)
        # A projected line for the leagues whose real one arrives too late to
        # be any use when the page is built. Before evaluate, which is where
        # the blowout rule reads it.
        torvik.mark_projected(games, league, date_key,
                              config.get("cache_minutes_projection", 720))
        passed = [g for g in games if filters.evaluate(g, league, config)[0]]
        for game in games:
            if game in passed:
                continue
            favourite = filters.lurking_upset(game, config)
            if not favourite:
                continue
            if filters.upset_revealed(game, favourite, config):
                game["_upset"] = True
                upsets.append(game)
            elif lurkers and game.get("state") != "post":
                game["_lurk"] = True
                lurking.append(game)
        # Soccer shows a chosen team's price rather than the favourite's, which
        # needs the three-way market. Asked for only on games being kept, so it
        # costs a handful of requests rather than one per fixture on the card.
        for game in passed:
            side, label = filters.soccer_line(game, league, config)
            if side and label:
                game["spread_side"], game["spread_label"] = side, label
        kept.extend(passed)
        stats.append((league["label"], len(passed), len(games)))
    # Decided across the whole day rather than game by game: a national
    # broadcast earns its row by being the only thing on.
    kept, dropped = filters.drop_crowded_national(kept, config)
    # After the crowding rule, which is about what is on national TV: an
    # upset is on the page because it happened, not for its channel.
    kept.extend(upsets)
    kept = _settle_started(kept, slate, shown, last_build)
    # Which games sit in a bracket. Judged on the whole day's fixtures
    # rather than on the handful that survive: the one Players Era tie good
    # enough for the page is still a Players Era tie, and saying "Las Vegas"
    # of it was the page forgetting what it was watching.
    if brackets is None:
        brackets, rounds = bracket_games_for(config, day, tz, only=only)
    filters.mark_shared_events(slate, brackets, rounds)
    if dropped:
        gone = collections.Counter(g.get("league_label") for g in dropped)
        stats = [(label, passed - gone.get(label, 0), total)
                 for label, passed, total in stats]
    # Written before the lurkers join: a hidden row has not been on the page.
    if shown is not None:
        # The build's own date, not the day being built: one run covers
        # sixteen tabs and they all belong to the same build.
        stamp = (build_day or day).isoformat()
        for game in kept:
            ident = game.get("id")
            if not ident:
                continue
            was = _entry(shown.get(ident))
            row = {"build": stamp}
            # Who the line favoured, remembered from while it still existed.
            # Written only before kickoff, and never written over: afterwards
            # ESPN has deleted the odds and the live game knows nothing.
            favoured = (filters.line_favoured(game)
                        if (game.get("state") or "") == "pre" else "")
            keep_fav = favoured or was.get("fav") or ""
            if keep_fav:
                row["fav"] = keep_fav
            shown[ident] = row
    kept.extend(lurking)
    return kept, stats


def as_text(day, games, config, notes=None):
    lines = [day.strftime("%A, %B %d").replace(" 0", " "), ""]
    for note in notes or []:
        lines.append("  (%s)" % note)
    if notes:
        lines.append("")

    def line(game, with_league=True):
        when = ("TBD" if game.get("time_tbd")
                else game["start_local"].strftime("%I:%M %p").lstrip("0"))
        if game["state"] == "in":
            when = game.get("status_detail") or "live"
        elif game["state"] == "post":
            when = "final"

        # Once a game has started the score takes the record's place, the same
        # swap the page makes -- the console showing records beside a finished
        # game was the two drifting apart again.
        started = game.get("state") in ("in", "post")

        def side(team):
            rank = "#%d " % team["rank"] if team["rank"] else ""
            score = team.get("score")
            if started and score is not None:
                extra = " (%s)" % score
            elif team.get("detail") and config.get("show_records", True):
                extra = " (%s)" % team["detail"]
            else:
                extra = ""
            return "%s%s%s" % (rank, team.get("label") or team["short"] or team["name"], extra)

        tail = list(filters.display_networks(game, config))
        if config.get("show_odds", True) and game.get("spread_label"):
            tail.append(game["spread_label"])
        suffix = "  [%s]" % ", ".join(tail) if tail else ""
        if (game.get("sport") or "") == "Soccer":
            first, second, joiner = game["home"], game["away"], "vs"
        else:
            first, second, joiner = game["away"], game["home"], "at"
        if game.get("neutral"):
            joiner = "vs"          # nobody is "at" a neutral site
        detail = filters.detail_of(game, config, game.get("_league"))
        # Which competition, for a club that plays in several.
        if with_league and (game.get("sport") or "") == "Soccer":
            label = game["league_label"]
            # "MLS MLS Cup" reads badly; the round already names it.
            if not detail.startswith(label):
                detail = ("%s %s" % (label, detail)).strip()
        if detail:
            suffix = "%s  (%s)" % (suffix, detail)
        return "  %-9s %s %s %s%s" % (when, side(first), joiner, side(second), suffix)

    # Every section through the shared splitter, including the first two.
    # Building those here by hand was the drift this was meant to prevent:
    # they came out in plain start-time order, so the tiebreakers the page
    # applies -- Arsenal before Chelsea at the same kickoff -- were missing,
    # and a finished game did not sink to the foot of its section either.
    # Only the top two name the competition; the rest are already by sport.
    for label, block in render.sections_for(games, config):
        lines.append(label.upper())
        named = label in ("Highlights", "Soccer")
        lines += [line(g, with_league=named) for g in block]
        lines.append("")

    if not games:
        lines.append("  (nothing matches your filters today)")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sports Daily")
    ap.add_argument("--date", help="YYYY-MM-DD, MM/DD, today, tomorrow, yesterday")
    ap.add_argument("--text", action="store_true", help="print instead of writing HTML")
    ap.add_argument("--open", action="store_true", help="open the HTML when done")
    ap.add_argument("--league", action="append", help="limit to a league key (repeatable)")
    ap.add_argument("--check", action="store_true",
                    help="validate the sheet's team names and exit")
    ap.add_argument("--no-sheet", action="store_true", help="ignore the control sheet")
    ap.add_argument("--config", help="path to an alternate config.json")
    ap.add_argument("--out", help="override the output path")
    args = ap.parse_args(argv)

    config = load_config(args.config)
    notes = sheets.load(config, use_sheet=not args.no_sheet)
    notes.append(sheets.load_rooting(config, use_sheet=not args.no_sheet))
    # The shared colour list, read separately from the control sheet: that one
    # expects Teams/Options tabs and is switched off, and enabling it by
    # accident would parse the wrong tab as a watchlist.
    print("  " + sheets.load_colors(config, use_sheet=not args.no_sheet))
    tz = ZoneInfo(config.get("timezone", "America/New_York"))
    day = parse_day(args.date, tz)
    only = set(args.league) if args.league else None

    # The race window follows the day being shown, not the day it is run, so
    # browsing to a November date shows November's race.
    race_log = race.merge_into(config, today=day)
    race_log += ["history: %s" % w for w in record_history(config, day, tz)]
    # Only failures reach the page now. The race used to print its odds here
    # -- "Detroit Lions 66% to make the playoffs" -- every day for months.
    info = []

    if args.check:
        print("Checking team names against ESPN...")
        problems = check_names(config)
        if problems:
            print("%d name%s need attention" %
                  (problems, " needs" if problems == 1 else "s need"))
        else:
            print("All names resolve.")
        return 1 if problems else 0

    ledger, last_build = load_shown()
    tables = load_tables()
    build_day = datetime.now(tz).date()
    games, stats = collect(config, day, tz, only=only, shown=ledger,
                           last_build=last_build, build_day=build_day,
                           tables=tables)
    save_shown(ledger, build_day)
    save_tables(tables)
    if espn.FAILURES:
        info.append("Some data could not be loaded today: %s"
                    % ", ".join(sorted(espn.FAILURES)))

    if args.text:
        print(as_text(day, games, config, notes + info))
    else:
        out = args.out or config.get("output", "output/today.html")
        if not os.path.isabs(out):
            out = os.path.join(HERE, out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(render.render(day, games, config, notes=notes, info=info))
        print("wrote %s" % out)
        if args.open:
            webbrowser.open("file:///" + out.replace("\\", "/"))

    for line in race_log:
        print("  race: %s" % line)
    for note in notes + info:
        print("  note: %s" % note)
    shown = sum(s[1] for s in stats)
    found = sum(s[2] for s in stats)
    print("%s: %d of %d games kept" % (day.isoformat(), shown, found))
    for label, kept, total in stats:
        if total:
            print("  %-18s %3d / %-3d" % (label, kept, total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
