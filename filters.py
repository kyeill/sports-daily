"""Which games make the brief, and which of the three buckets they land in.

  favorite   your teams -- always kept, always first
  watch      key opponents from the sheet's watchlist (rivals, playoff races)
  interest   everything else that passes a league's rules

A game is kept if ANY rule matches; the rules are OR-ed, never AND-ed, so
widening the config can only add games. A game shows up once, in its highest
bucket.
"""

import collections
import datetime
import fnmatch
import json
import os
import re
import unicodedata

import collegehockey
import espn
import sheets

TIERS = ("favorite", "watch", "interest")

# Two rivals in one game has no honest answer, so the stripe takes neither
# side. Black said that too, but said it invisibly.
RIVAL_GREY = "a3a9ab"

# Black that can be seen on a black page. Overridable as `black_substitute`.
VISIBLE_BLACK = "45454e"


def _flat(text):
    """Lowercase, alphanumerics and '+' -- 'SEC Network' -> 'secnetwork'.

    The '+' must survive: dropping it collapsed 'ESPN+' onto 'ESPN' and let
    every streaming-only game through the national-TV rule.
    """
    return "".join(c for c in (text or "").lower() if c.isalnum() or c == "+")


def _matches(team, entry):
    """Exact abbreviation, or the entry appearing in the team's name.

    Substring is deliberate ('Michigan' should catch 'Michigan Wolverines'),
    which means short entries over-match -- prefer the fuller name.
    """
    entry = (entry or "").strip().lower()
    if not entry:
        return False
    if entry == (team.get("abbr") or "").lower():
        return True
    return entry in (team.get("name") or "").lower() \
        or entry in (team.get("short") or "").lower()


def never_dropped(game, config):
    """Whether a team here is one no rule may take off the page.

    `never_drop` in config.json. A favourite is already spared most of this by
    being a favourite, but "most" is not the promise: Cornell's football is an
    Ivy League side, so a run in the FCS bracket would meet
    `postseason_top_division_only`, and an exhibition would meet
    `exclude_exhibitions`. Naming the team says it once instead of guarding
    each rule and hoping the next one is remembered.

    Deliberately not every favourite. The same exemption would put thirteen
    Lions, Pistons and Red Wings preseason games back on the page, and
    preseason is what `exclude_exhibitions` was written for.
    """
    names = config.get("never_drop") or []
    if not names:
        return False
    sides = (game.get("home") or {}, game.get("away") or {})
    return any(_matches(team, name) for team in sides for name in names)


def favorites_for(config, league_key):
    """Teams that drive the playoff race AND get pinned."""
    return [f for f in (config.get("favorites") or {}).get(league_key, []) if f]


def following_for(config, league_key):
    """Teams that get pinned but never drive the race -- tier 'follow'."""
    return [f for f in (config.get("following") or {}).get(league_key, []) if f]


def pinned_for(config, league_key):
    return favorites_for(config, league_key) + following_for(config, league_key)


def watchlist_for(config, league_key):
    """Watchlist entries: dicts of {team, note, expires}.

    An `expires` date drops the entry once it has passed, which is what makes
    a season-long interest safe to write down: a team followed for one year
    stops being followed on its own, rather than waiting to be noticed and
    deleted a season late. Until now only the Sheet honoured this, so an entry
    added straight to config.json kept its expiry as decoration.

    Read against today rather than the day on screen: the list says who is
    worth following NOW, and browsing back to November should not resurrect
    somebody dropped since.
    """
    entries = (config.get("watchlist") or {}).get(league_key, [])
    return [e for e in entries if not sheets.expired(e.get("expires"))]


def display_networks(game, config, limit=1):
    """Networks worth printing: national ones first, junk dropped.

    Baseball lists MLB.TV plus both teams' regional feeds on every game, which
    crowds out the only entry that tells you anything (FOX, ESPN, ...).
    """
    hidden = {_flat(n) for n in (config.get("hide_networks") or [])}
    wanted = {_flat(n) for n in (config.get("national_networks") or [])}
    # Only ever the national feed. A regional sports network tells you nothing
    # unless it happens to be the one you get, so the regional entries are never
    # considered -- ESPN labels the market on every broadcast, and no genuinely
    # national channel is mislabelled, so nothing worth printing is lost.
    pool = game.get("tv_national") or []
    league = game.get("_league") or {}
    # A league may bury a name of its own: the NHL's exclusives come listed as
    # Disney+ and Hulu beside ESPN+, and ESPN+ is the one he reaches for.
    hidden |= {_flat(n) for n in (league.get("hide_networks") or [])}
    names = [n for n in pool if _flat(n) not in hidden]
    # A feed that carries nearly everything says nothing. ESPN+ has every
    # out-of-market NHL game -- 132 of 169 in a month, where the ones actually
    # worth knowing about are on NHL Network, ESPN or TNT. It earns its place
    # only when the game is exclusive to the streaming side, which Disney+
    # alongside it marks. Keyed per league, since ESPN+ means something quite
    # different on a college Saturday.
    conditional = league.get("hide_networks_unless") or {}
    if conditional:
        # Judged on what ESPN reported, not on what survived the hiding above:
        # Disney+ is the mark of an exclusive even though it is not the name
        # printed for one.
        present = {_flat(n) for n in pool}
        for name, unless in conditional.items():
            if name.startswith("_"):
                continue
            if _flat(name) in present and not any(
                    _flat(u) in present for u in (unless or [])):
                names = [n for n in names if _flat(n) != _flat(name)]
    # Streaming only earns a mention when it is the only way to watch: if a
    # game is on NBC there is no point also saying Peacock.
    streaming = {_flat(n) for n in (config.get("streaming_networks") or [])}
    on_tv = [n for n in names if _flat(n) not in streaming]
    if on_tv:
        names = on_tv
    names.sort(key=lambda n: 0 if _flat(n) in wanted else 1)
    # ESPN returns "SECN+" on some games and "SEC Network+" on others. The
    # short forms are the ones that fit the phone's column.
    # Matched without case: ESPN carries "FOX" on one game and "Fox" on the
    # next, in the same league on the same afternoon, and the column should
    # not read as two different channels.
    renames = {_flat(k): v for k, v in (config.get("network_names") or {}).items()}
    return [renames.get(_flat(n), n) for n in names[:limit]]


def _clock_minutes(text):
    """'15:30' -> 930. Minutes since midnight, for a window bound."""
    hours, minutes = str(text).split(":")
    return int(hours) * 60 + int(minutes)


def marquee_window(game, league, config, networks):
    """One of the showcase windows a competition names for itself.

    Matched on the network AND the kickoff together, never either alone: the
    same channel carries ordinary games at other hours -- FOX has a 3:30
    window of its own, NBC its Saturday night -- and only the named windows
    are meant to stand out. The bounds are a range rather than a time because
    a window occasionally shifts, and because Britain and the States change
    their clocks on different dates, which moves the Saturday match an hour.
    """
    windows = (league or {}).get("marquee_windows") or []
    if not windows or not networks:
        return False
    shown = set(networks)
    minutes = game["start_local"].hour * 60 + game["start_local"].minute
    for window in windows:
        if not _on_day(game, window.get("days")):
            continue
        if shown.isdisjoint(window.get("networks") or []):
            continue
        first, last = window.get("from"), window.get("to")
        if first and minutes < _clock_minutes(first):
            continue
        if last and minutes > _clock_minutes(last):
            continue
        return True
    return False


def _on_day(game, days):
    """True when the game falls on one of the named days ('Sat', 'Fri', ...).

    An empty or missing list means every day, so a rule without a day filter
    behaves exactly as it did before.
    """
    if not days:
        return True
    wanted = {str(d).strip().lower()[:3] for d in days}
    return game["start_local"].strftime("%a").lower() in wanted


def on_networks(game, names):
    wanted = {_flat(n) for n in names or []}
    return any(_flat(name) in wanted for name in game.get("tv") or [])


def matching_conference(game, wanted):
    """The configured conference this game matches, or ''."""
    conf = (game.get("conference") or "").lower()
    if not conf:
        return ""
    for entry in wanted or []:
        if (entry or "").lower() in conf:
            return entry
    return ""


def on_national_network(game, config):
    """True only for the named broadcast networks.

    Deliberately NOT ESPN's own broadcasts[].market == 'national' flag: ESPN+
    is marked national and carries nearly everything, which made the rule
    meaningless when it was tried that way.
    """
    wanted = {_flat(n) for n in (config.get("national_networks") or [])}
    return any(_flat(name) in wanted for name in game.get("tv") or [])


def _round_name(headline):
    """'NCAA ... - South Region - Sweet 16' -> 'Sweet 16'."""
    return (headline or "").rsplit(" - ", 1)[-1].strip()


def postseason_reasons(game, rules):
    """Tier-2 reasons for a tournament game, or [].

    These REPLACE the regular-season rules rather than adding to them: in March
    every tournament team is ranked and on a major network, so leaving the
    normal rules on would pull in the entire bracket from day one.

    Rules are tried in order and the first one whose `match` and `require` both
    fit decides the game. `require` failing means "not this rule" rather than
    "not eligible", so an NIT game reading "NIT - 1st Round" falls past the
    NCAA rules to the one meant for it.
    """
    headline = game.get("note") or ""
    lowered = headline.lower()
    for rule in rules.get("postseason_rules") or []:
        require = rule.get("require")
        if require and require.lower() not in lowered:
            continue
        if not any(m.lower() in lowered for m in rule.get("match") or []):
            continue
        if rule.get("tag") == "prefix":
            label = headline.split(" - ", 1)[0].strip()
        else:
            label = rule.get("tag") or _round_name(headline)
        if rule.get("all"):
            return ["round:%s" % label]
        sides = (game["home"], game["away"])
        if matching_conference(game, rule.get("conferences")):
            return ["round:%s" % label]
        if any(_matches(t, name) for t in sides for name in rule.get("teams") or []):
            return ["round:%s" % label]
        return []
    return []


def _club_names(team):
    """Every name ESPN might call this club, lowercased.

    Only the league table needs this now -- `soccer_table` is keyed by name,
    so there is nothing else to match on. Club membership is asked by id
    instead: these names include abbreviations, and those collide across
    countries (BRE is Brentford and Werder Bremen).
    """
    return {(team.get(k) or "").strip().lower() for k in ("name", "short", "abbr") if team.get(k)}


def _standalone_window_ok(game, rules):
    """Whether being alone in a kickoff minute counts on this day.

    It does on most days -- that is how Thursday, Saturday, Monday and
    Thanksgiving night are found, with no network list to maintain. It does
    not on an NFL Sunday: the 1:00, 4:05 and 4:25 slates are regional, and a
    week where a single game happens to sit alone at 4:05 was pulling it in as
    though it were Sunday night. Twelve did that over one season.

    A day the config does not name is unrestricted, so this changes nothing
    anywhere it is not asked for.
    """
    for day, slots in (rules.get("standalone_windows") or {}).items():
        if day.startswith("_") or not _on_day(game, [day]):
            continue
        minutes = game["start_local"].hour * 60 + game["start_local"].minute
        for slot in slots:
            start, end = slot.get("from"), slot.get("before")
            if start is not None and minutes < _clock_minutes(start):
                continue
            if end is not None and minutes >= _clock_minutes(end):
                continue
            return True
        return False
    return True


def rule_matches(game, rule):
    """One composite rule. Every condition present must hold (AND).

    Separate rules OR with each other, so the overall model is unchanged: a
    game is kept if any rule fits. Soccer needs the AND because "Champions
    League league phase featuring an English team" is two conditions, not one.
    """
    sides = (game["home"], game["away"])

    if rule.get("days") and not _on_day(game, rule["days"]):
        return False
    if rule.get("months") and game["start_local"].month not in rule["months"]:
        return False

    rounds = rule.get("round")
    if rounds:
        # Exact match with explicit wildcards, NOT substring: "final" as a
        # substring also matches "quarterfinals" and "semifinals", which would
        # quietly turn "semis and finals only" into the whole knockout stage.
        current = (game.get("round") or "").lower()
        if not current or not any(fnmatch.fnmatch(current, r.lower()) for r in rounds):
            return False

    # Every side on the list, not merely one: how a tie earns National on the
    # strength of the pairing -- Barcelona against PSG, Bayern against
    # Atletico -- where the same clubs against the other thirty of a league
    # phase do not.
    both = rule.get("both_teams")
    if both and not all(any(_matches(t, name) for name in both) for t in sides):
        return False

    teams = rule.get("teams")
    if teams:
        named = [t for t in sides if any(_matches(t, name) for name in teams)]
        if not named:
            return False
        # Two of them meeting is one rival beating another: the good result
        # and the bad one at once, and nothing to tune in for. The same
        # standoff `skip_when_both` already names among the outcome colours,
        # said here in the same word.
        if rule.get("skip_when_both") and len(named) > 1:
            return False

    pool_path = rule.get("clubs_from")
    if pool_path:
        pool = espn.club_ids_in(pool_path)
        if not pool or not any(str(t.get("id") or "") in pool for t in sides):
            return False

    # Both sides from the same short list of countries, which is how a tie
    # earns National on the strength of the matchup alone -- Real Madrid
    # against Bayern, Inter against Marseille. Matched on team ids, never
    # names: the union of four countries collides with English clubs on
    # abbreviations (BRE is Brentford and Werder Bremen), and one bad match
    # here would put an ordinary tie on the National shelf.
    pools = rule.get("both_clubs_from")
    if pools:
        ids = set()
        for path in pools:
            ids |= espn.club_ids_in(path)
        if not ids or not all(str(t.get("id") or "") in ids for t in sides):
            return False

    top = rule.get("table_top")
    if top:
        table = espn.soccer_table(top.get("path"))
        limit = top.get("n", 5)
        ranks = [table.get(n) for t in sides for n in _club_names(t)]
        if not any(r and r <= limit for r in ranks):
            return False

    headline = rule.get("headline")
    if headline:
        # Rounds live in the note for the US leagues: "World Series - Game 1",
        # "Stanley Cup Final - Game 4". The season slug is only "post-season".
        current = (game.get("note") or "").lower()
        if not current or not any(h.lower() in current for h in headline):
            return False

    if rule.get("networks") and not on_networks(game, rule["networks"]):
        return False

    if rule.get("source") and (game.get("source") or "") != rule["source"]:
        return False

    return True


def is_exhibition(game):
    """Preseason or a friendly -- nothing at stake, in any sport.

    The US leagues mark it as season type 1; soccer has no such type, so the
    round slug carries it ("preseason", "friendly"). This is the one rule that
    SUBTRACTS: it drops a game even when a favorite is playing.
    """
    if game.get("season_type") == 1:
        return True
    marker = "%s %s" % (game.get("round") or "", game.get("note") or "")
    return "preseason" in marker.lower() or "friendly" in marker.lower()


_place_cache = {}


def _ordinal(n):
    if 10 <= n % 100 <= 20:
        return "%dth" % n
    return "%d%s" % (n, {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def _division_places(league):
    """{team name: '2nd'} within its own division."""
    key = ("division", league["key"])
    if key not in _place_cache:
        groups = {}
        for row in espn.standings(league):
            if row.get("seed"):
                groups.setdefault(row["division"], []).append(row)
        places = {}
        for rows in groups.values():
            for spot, row in enumerate(sorted(rows, key=lambda r: r["seed"]), 1):
                places[row["team"].lower()] = _ordinal(spot)
        _place_cache[key] = places
    return _place_cache[key]


def _win_pct(row):
    wins = row.get("wins") or 0
    losses = row.get("losses") or 0
    ties = row.get("ties") or 0
    played = wins + losses + ties
    return (wins + 0.5 * ties) / played if played else 0.0


def _conference_places(league):
    """{team name: (place, seed)} within its conference or league.

    Place is by RECORD; seed is ESPN's playoff seed, and the two genuinely
    differ -- the NFL seeds division winners 1-4 regardless of record, so in
    2025 Pittsburgh held the 4 seed at 10-7 while Houston sat behind them at
    12-5. Hockey orders by points rather than win percentage.
    """
    key = ("conference", league["key"])
    if key not in _place_cache:
        by_points = (league.get("sport") or "").lower() == "hockey"
        groups = {}
        for row in espn.standings(league):
            groups.setdefault(row["conference"], []).append(row)
        places = {}
        for rows in groups.values():
            # Record first; equal records fall back to ESPN's own seed, which
            # already encodes the league's tiebreakers.
            ordered = sorted(
                rows,
                key=lambda r: (-((r.get("points") or 0) if by_points else _win_pct(r)),
                               r.get("seed") or 99))
            for spot, row in enumerate(ordered, 1):
                places[row["team"].lower()] = (spot, row.get("seed"))
        _place_cache[key] = places
    return _place_cache[key]


def _record(text):
    """"7-2" -> (7, 2), or None when there is nothing to read."""
    bits = (text or "").split("-")
    if len(bits) < 2:
        return None
    try:
        return int(bits[0]), int(bits[1])
    except ValueError:
        return None


def _games_back(leader, row):
    """How far behind the leader, in games: half the sum of the two gaps.

    Always to one decimal, his call -- half-games are the whole point of the
    figure, so `4 GB` beside `0.5 GB` reads as two different kinds of number
    when it is one. The leader shows `0.0 GB` rather than nothing, so the
    column says the same thing in every row.
    """
    gap = ((leader[0] - row[0]) + (row[1] - leader[1])) / 2.0
    return "%.1f" % max(gap, 0.0)


def _conference_standings(league):
    """{team: (conference, place, conference record, games back)}.

    College standings are ordered by the record inside the conference, and the
    gap is counted from the leader -- ESPN publishes a `gamesBehind` but it is
    not that: Indiana led the Big Ten at 7-2 and the field read 0.5, while
    Michigan at 3-6 read 1.5 against a true four games back.

    Shown for every conference game, however early -- his call, 2026-12-08,
    asked directly: "always show for all conference CBB games". So a December
    side at 0-0 in the conference reads `t-9th (0-0, 0.5 GB)` rather than
    falling back to its overall record, and before the conference's first game
    the whole field reads `t-1st (0-0, 0.0 GB)`, which is true if thin.
    """
    key = ("conference-standing", league["key"])
    if key not in _place_cache:
        groups = collections.defaultdict(list)
        for row in espn.standings(league):
            record = _record(row.get("conf_record"))
            if row.get("conference") and record:
                groups[row["conference"]].append((row, record))
        out = {}
        for conference, rows in groups.items():
            ordered = sorted(rows, key=lambda r: -_pct(r[1]))
            leader = ordered[0][1]
            for row, record in ordered:
                ahead = sum(1 for _, other in rows if _pct(other) > _pct(record))
                level = sum(1 for _, other in rows if _pct(other) == _pct(record))
                place = _ordinal(ahead + 1)
                out[(row.get("team") or "").lower()] = (
                    conference,
                    "t-%s" % place if level > 1 else place,
                    "%d-%d" % record,
                    _games_back(leader, record))
        _place_cache[key] = out
    return _place_cache[key]


def _standing_row(table, side, scraped):
    """A side's row, matched by exact name -- never by substring.

    The scraped table prints the short name, which is what ESPN calls
    `short` for all seven Big Ten sides. Matching on a substring instead
    would hand Michigan's row to Michigan Tech, Western Michigan and
    Northern Michigan, and Minnesota's to Duluth and Minnesota State, all of
    whom play in the same sport on the same page.
    """
    names = (side.get("short"), side.get("name")) if scraped else (side.get("name"),)
    for name in names:
        row = table.get((name or "").lower())
        if row:
            return row
    return None


def _scraped_standings(league):
    """{team: (conference, place, record, points back)} from outside ESPN.

    College hockey only, and read rather than derived -- see collegehockey.py
    for the proof that ESPN can supply neither the table nor the games to
    build one. Empty when the scrape fails, which sends the caller to the
    snapshot and then to the record.
    """
    key = ("scraped-standing", league["key"])
    if key not in _place_cache:
        out = {}
        if league.get("standing_source") == "collegehockeyinc":
            rows = collegehockey.table()
            leader = max([r["points"] for r in rows] or [0])
            for row in rows:
                place, level = row["place"]
                back = leader - row["points"]
                out[row["team"].lower()] = (
                    league.get("standing_conference", ""),
                    ("t-%s" if level else "%s") % _ordinal(place),
                    row["record"],
                    "%d" % back)                # the leader is 0 PB, not blank
        _place_cache[key] = out
    return _place_cache[key]


def _pct(record):
    played = record[0] + record[1]
    return record[0] / float(played) if played else 0.0


def _table_places(league):
    """{club name: ('3rd', '+7')} from a league table.

    Level on points is level in the table. ESPN's own rank breaks every tie on
    goal difference, which reads as a standing nobody has earned: Bournemouth
    and Tottenham both on nine came back 13th and 14th, as though a goal
    swing had settled something. Both are `t-13th` here -- the place is the
    number of clubs clear of them plus one, and the prefix says it is shared.

    So the points are counted rather than the rank read. A club alone on its
    total keeps the plain ordinal.

    Each club comes back as (place, gap): the gap is how many points it is
    above or below the club holding the league's qualifying spot, which
    `table_cutoff` names -- fourth in the Premier League, eighth in a European
    league phase. A league with no cutoff gets a gap of "".
    """
    key = ("table", league["key"])
    if key not in _place_cache:
        cutoff = league.get("table_cutoff")
        places = {}
        for rows in espn.soccer_groups(league["path"]):
            ordered = sorted((p for _, p in rows), reverse=True)
            mark = ordered[cutoff - 1] if cutoff and len(ordered) >= cutoff else None
            for name, points in rows:
                ahead = sum(1 for _, other in rows if other > points)
                level = sum(1 for _, other in rows if other == points)
                place = _ordinal(ahead + 1)
                places[name] = ("t-%s" % place if level > 1 else place,
                                "" if mark is None else "%+d" % (points - mark))
        _place_cache[key] = places
    return _place_cache[key]


# Letters that carry their sound in the glyph itself rather than in a mark,
# so NFKD leaves them alone and they need naming.
_LETTERS = {"ø": "o", "Ø": "O", "æ": "ae", "Æ": "AE",
            "đ": "d", "Đ": "D", "ł": "l", "Ł": "L",
            "ß": "ss", "œ": "oe", "Œ": "OE",
            "þ": "th", "Þ": "Th", "ð": "d", "Ð": "D"}


def _plain(text):
    """Accents stripped: Atletico, Malmo, Bodo/Glimt.

    Decomposing and dropping the combining marks handles most of Europe;
    the handful above have no mark to drop and are mapped by hand.
    """
    for letter, plain in _LETTERS.items():
        text = text.replace(letter, plain)
    return "".join(c for c in unicodedata.normalize("NFKD", text)
                   if not unicodedata.combining(c))


def _label(team, config, league=None):
    """The name to print: the shared table if it names this team, else a rule.

    ESPN's short name is not always what people say: Tottenham comes back as
    "Spurs".
    """
    # The shared table first: an exact ESPN name on the left, the name to
    # print on the right, keyed by league so two sports can disagree.
    exact = (config.get("team_labels") or {}).get(league.get("key") if league else "")
    if exact and team.get("name") in exact:
        return _plain(exact[team["name"]])

    overrides = config.get("team_names") or {}
    name = (team.get("name") or "").lower()
    for match, label in overrides.items():
        if match.lower() in name:
            return _plain(label)
    # A league whose full names are the point. ESPN's short form leaves TGL as
    # "Motor City" against "Boston", two place names with nothing to say they
    # are golf -- and the row no longer names the league, so the name is the
    # only thing that can. "Motor City Golf Club" says it on its own.
    if league and (league.get("team_label") or "") == "full":
        return _plain(team.get("name") or team.get("short") or "")
    # College and soccer teams are known by school or club, and ESPN's short
    # name abbreviates exactly that part -- "Boise St", "W Michigan", "Nottm
    # Forest". Its `location` is the same name written out. Pro teams are the
    # other way round: short is the nickname ("Tigers"), location the city.
    if league and (("college" in (league.get("key") or ""))
                   or (league.get("sport") or "") == "Soccer"):
        if team.get("location"):
            name = team["location"]
            # "Atlanta United FC", "Inter Miami CF" -- the suffix says nothing
            # on a page where every club is a football club, and it costs
            # width where there is least of it. A leading "FC Dallas" stays.
            parts = name.split()
            if len(parts) > 1 and parts[-1] in ("FC", "CF", "SC"):
                name = " ".join(parts[:-1])
            return _plain(name)
    return _plain(team.get("short") or team.get("name") or "")


def stamp_details(game, league, config):
    """What shows next to each team name: record, place, or nothing."""
    mode = league.get("team_detail", "record")
    for side in (game["home"], game["away"]):
        side["label"] = _label(side, config, league)
        if mode == "conference_place":
            found = _conference_places(league).get((side.get("name") or "").lower())
            place, seed = found if found else (None, None)
            if game.get("postseason"):
                # A regular-season place means nothing once the bracket starts.
                side["detail"] = "%d seed" % seed if seed else ""
            else:
                side["detail"] = _ordinal(place) if place else ""
        elif mode == "division_place":
            side["detail"] = _division_places(league).get((side.get("name") or "").lower(), "")
        elif mode == "table_place":
            # Only in the phase that has a table. UEFA runs a league phase and
            # then a bracket, and a place in the first means nothing in the
            # second -- a club that finished 24th is not 24th of anything once
            # it is in the last sixteen. Leagues with no `table_place_rounds`
            # have one phase all season and are unaffected.
            wanted = league.get("table_place_rounds")
            current = (game.get("round") or "").lower()
            in_phase = not wanted or any(
                fnmatch.fnmatch(current, r.lower()) for r in wanted)
            name = (side.get("name") or "").lower()
            if in_phase:
                place, gap = _table_places(league).get(name, ("", ""))
            else:
                # Past the league phase the table has stopped meaning
                # anything live, so the seeding it finished on is shown
                # instead, with no gap: there is nothing left to be behind.
                place, gap = (league.get("_locked_table") or {}).get(name, ""), ""
            side["detail"] = "%s (%s)" % (place, gap) if place and gap else place
            # A phone has room for the place and nothing after it.
            side["detail_short"] = place
        elif mode == "conference_standing":
            # Where a side stands in its conference, but only when the game
            # is one the standings will move. His own words: a non-conference
            # game does not touch the Big Ten table, so the record is the
            # more honest thing to print beside it.
            # Hockey's table is scraped, because ESPN has not got it. A
            # failed scrape falls to the last table written down, and a
            # build with neither shows the record -- never a guess.
            scraped = bool(league.get("standing_source"))
            if scraped:
                table = (_scraped_standings(league)
                         or league.get("_locked_standings") or {})
            else:
                table = _conference_standings(league)
            wanted = league.get("standing_conferences") or []
            rows = [_standing_row(table, t, scraped)
                    for t in (game["home"], game["away"])]
            shared = (rows[0] and rows[1] and rows[0][0] == rows[1][0]
                      and any(w.lower() in rows[0][0].lower() for w in wanted))
            here = _standing_row(table, side, scraped)
            if shared and here:
                _, place, record, back = here
                side["detail"] = "%s (%s%s)" % (
                    place, record, ", %s %s" % (
                        back, league.get("standing_unit", "GB")) if back else "")
                side["detail_short"] = place
            else:
                side["detail"] = side.get("record") or ""
        elif mode == "none":
            side["detail"] = ""
        else:
            side["detail"] = side.get("record") or ""
        side.setdefault("detail_short", side["detail"])


RIVAL_NOTE = "rival"
# The sheet's rooting lists. Deliberately NOT the rival note: a rival is
# promoted into Highlights, and these are meant to stay in the bottom
# section, changing nothing but the stripe.
ROOTING_FOR_NOTE = "rooting for"
ROOTING_AGAINST_NOTE = "rooting against"


def _rgb(value):
    text = (value or "").lstrip("#")
    if len(text) != 6:
        return None
    try:
        return int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16)
    except ValueError:
        return None


def invisible_colour(value):
    """True when a colour reads as black on the page's own near-black ground.

    Brightness alone is the wrong question -- Indiana's crimson and Michigan
    State's green sit at the same luminance as a navy that vanishes. So a
    colour is only rejected when it is near-neutral, or a genuine navy:
    navy runs r < g < b, while a purple of the same darkness runs g < r < b
    and reads perfectly well.
    """
    parts = _rgb(value)
    if not parts:
        return False
    red, green, blue = parts
    # A vivid colour shows however dark the luminance figure says it is. Blue
    # contributes almost nothing to luminance, so Brighton's #0606fa scores 24
    # -- darker than a navy -- while being a bright blue anyone can see. What
    # separates them is the strongest channel: a navy peaks around 64, that
    # blue at 250.
    if max(parts) >= 140:
        return False
    if 0.2126 * red + 0.7152 * green + 0.0722 * blue >= 55:
        return False
    if max(parts) - min(parts) < 40:
        return True
    return blue > red and blue > green and green >= red


def near_black(value):
    """True when a colour is black or a dark grey -- no hue left to show.

    The first half of `invisible_colour`, on its own. A dark navy is also
    invisible on this page but it is still navy, and swapping it for grey
    would throw away the one thing it was telling you.
    """
    parts = _rgb(value)
    if not parts:
        return False
    red, green, blue = parts
    if 0.2126 * red + 0.7152 * green + 0.0722 * blue >= 55:
        return False
    return max(parts) - min(parts) < 40


def washed_out(value):
    """True when a colour reads as white on the page: white itself, or a
    light grey with no colour left in it.

    Saturation is what separates them from a pale but real colour -- Leeds'
    #ffcd00 is brighter than the Yankees' silver and obviously yellow.
    """
    parts = _rgb(value)
    if not parts:
        return False
    red, green, blue = parts
    if max(parts) - min(parts) >= 45:
        return False
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue >= 170


_borrowed = {}


def _borrowed_colours(config, league):
    """{label: (colour, alternate)} from a sport that shares its schools.

    ESPN publishes no colour at all for college hockey -- not one of the 115
    teams -- but the same universities have one in basketball.
    """
    key = (league or {}).get("colour_from")
    if not key:
        return {}
    if key in _borrowed:
        return _borrowed[key]
    other = next((l for l in config.get("leagues") or [] if l.get("key") == key), None)
    table = {}
    if other:
        data = espn._get("%s/%s/teams" % (espn.SITE, other["path"]), {"limit": 1000},
                         cache_key="teams-%s" % key, max_age_min=60 * 24 * 7)
        try:
            entries = data["sports"][0]["leagues"][0]["teams"]
        except (KeyError, IndexError, TypeError):
            entries = []
        for entry in entries:
            team = entry.get("team") or {}
            label = _label({"name": team.get("displayName") or "",
                            "short": team.get("shortDisplayName") or "",
                            "location": team.get("location") or ""}, config, other)
            if label:
                table[label] = (team.get("color") or "", team.get("alternateColor") or "")
    _borrowed[key] = table
    return table


def _colour(team, config, league=None):
    """A team's stripe colour: the first candidate that will actually show.

    ESPN's primary is not always the one people picture -- Syracuse comes back
    navy, not orange -- so an override wins outright. Otherwise the primary is
    used unless it would read as black, in which case the alternate stands in:
    the Steelers become gold rather than a stripe you cannot see.
    """
    # A league's own overrides first: Michigan is maize in football and in
    # basketball and navy on the ice, and the name is the same all three
    # times. Then the shared list behind them.
    name = (team.get("name") or "").lower()
    for overrides in ((league or {}).get("team_colors") or {},
                      config.get("team_colors") or {}):
        for label, value in overrides.items():
            if label.lower() in name:
                return value.lstrip("#")

    candidates = [team.get("color") or "", team.get("alt_color") or ""]
    borrowed = _borrowed_colours(config, league).get(team.get("label") or "")
    if borrowed:
        candidates.extend(borrowed)
    candidates = [c.lstrip("#") for c in candidates if c]
    # ESPN answers "NULL" for a school it holds no colours for -- the small
    # hockey programmes, mostly -- and that is not a colour. Only real hex
    # survives, so the caller sees an honest nothing and can fall back.
    candidates = [c for c in candidates if re.fullmatch(r"[0-9a-fA-F]{6}", c)]

    # White is a last resort, not a preference: a white stripe says nothing
    # about who is playing, and a page of them says less. Silver counts as
    # white here -- the Yankees' #c4ced4 and the Cowboys' #b0b7bc read as
    # white on this page whatever the swatch calls them. So: a colour that
    # shows, then any colour, then a washed-out one because there is nothing
    # else.
    for candidate in candidates:
        if not washed_out(candidate) and not invisible_colour(candidate):
            return candidate
    for candidate in candidates:
        if not washed_out(candidate) and not near_black(candidate):
            return candidate          # a dark navy still says navy
    # Nothing here will show. Rather than print a black stripe on a black page
    # -- which is how seven clubs came to be written into `team_colors` by
    # hand, one at a time -- black and dark grey fall back to a grey that can
    # be seen. Newcastle, Fulham, Sunderland and Bournemouth were all this.
    chosen = candidates[0] if candidates else ""
    if chosen and near_black(chosen):
        return (config.get("black_substitute") or VISIBLE_BLACK).lstrip("#")
    return chosen


def _conference_of(league, team):
    return espn.conference_names(league["path"]).get(team.get("conference_id"), "")


def _same_conference(game):
    """Both sides in the one conference, by ESPN's id rather than a name.

    The id is what the page already trusts for `power_conferences_both`, and
    it does not care that the Big Ten is written three ways.
    """
    home = (game.get("home") or {}).get("conference_id")
    away = (game.get("away") or {}).get("conference_id")
    return bool(home) and home == away


def watch_spared(game, league, notable):
    """True when a watchlist team's game sits outside the blowout rule.

    His call, 2026-12-16, twice: a team he wrote into the sheet answers to the
    line in a NON-CONFERENCE college basketball game and nowhere else.
    "Preserve conference games (always)" -- the conference schedule is the
    season, the table moves, and an ugly night at Rutgers is still the Big Ten,
    while November's cupcakes are nobody's idea of a game. Said first of
    rivals and then of the rooting-for list, so it is the watchlist entire.
    Football says nothing, so its watchlist keeps the exemption whole.

    `spread_watchlist` on the league: absent or "never" spares them
    everywhere, "non_conference" spares only conference games, "always"
    spares none.
    """
    if not notable:
        return False
    mode = (league.get("spread_watchlist") or "never").strip().lower()
    if mode == "always":
        return False
    if mode == "non_conference":
        return _same_conference(game)
    return True


def _underdog_side(game):
    """'home', 'away' or '' -- which side is getting the points.

    The real line only. A college game Vegas has not priced yet -- anything
    more than a day or so out -- has no underdog here, so its stripe waits
    grey. Torvik's projection used to fill that gap until the site put a
    browser check in front of it (2026-11-10; retired 2026-12-20).
    """
    side = game.get("spread_side")
    if side in ("home", "away"):
        return "away" if side == "home" else "home"
    return ""


def _tint_fallback(game, sides, league, config):
    """Which side to colour when nobody involved is yours or notable.

    Two rooting rules. Conference comes FIRST: a ranked Big Ten team against an
    unranked outsider takes the Big Ten side. Only when both or neither are in
    the conference does the underdog rule decide -- the lower of two ranks, or
    where the poll has nothing to say, whoever is getting the points.
    """
    rules = config.get("tint_rules") or {}

    wanted = [c.lower() for c in (rules.get("prefer_conference") or [])]
    if wanted:
        excluded = [e.lower() for e in (rules.get("conference_exclude") or [])]
        in_conf = [any(w in _conference_of(league, t).lower() for w in wanted)
                   for t in sides]
        if in_conf[0] != in_conf[1]:
            pick = sides[0] if in_conf[0] else sides[1]
            if not any(e in (pick.get("name") or "").lower() for e in excluded):
                return pick

    if rules.get("prefer_unranked"):
        ranked = [bool(t.get("rank")) for t in sides]
        if ranked[0] != ranked[1]:
            return sides[0] if not ranked[0] else sides[1]
        # Both ranked: back the lower of the two, which is the bigger number.
        if ranked[0] and sides[0]["rank"] != sides[1]["rank"]:
            return max(sides, key=lambda t: t["rank"])
        # No poll to read, or no daylight in it: whoever is getting the
        # points is the one you watch for.
        side = _underdog_side(game)
        if side:
            return game[side]

    return game["home"]


def _preferred_sides(game, sides, league):
    """Sides whose own colour should win, if exactly one of them qualifies.

    Named clubs in the league (Liverpool, the Manchester pair) and, in the
    European competitions, any English club. Two of them in one game has no
    answer, so it falls through to the home side -- which is also why the
    domestic cups name nobody: both sides are English by definition.
    """
    found = []
    for name in league.get("tint_prefer_teams") or []:
        found.extend(t for t in sides if _matches(t, name) and t not in found)
    pool_path = league.get("tint_prefer_clubs_from")
    if pool_path:
        pool = espn.club_ids_in(pool_path)
        found.extend(t for t in sides
                     if str(t.get("id") or "") in pool and t not in found)
    return found


def _worth_colouring(game, sides, mine, notable, rivals, preferred, league, config):
    """Whether anything in this game earns a colour, or it goes grey.

    Reached only once nobody obvious has claimed the stripe, so the arguments
    are all empty by definition -- they are taken anyway so the test reads as
    the whole question rather than half of it.

    Without `tint_grey_unless` a league behaves as it always did, backing the
    home side rather than greying out. With it, the league says what counts:
    for the Premier League nothing beyond the big six, for a pro league its
    own team or a playoff race, for a college game a rank, the conference, a
    rival or Syracuse. Nothing qualifying means nothing to root for, and the
    stripe says so instead of picking the home side for want of an answer.
    """
    rules = league.get("tint_grey_unless")
    # Absent means the league never greys out; an empty list means nothing
    # beyond the names above can save it. The two are not the same, so this
    # tests for absence rather than emptiness.
    if rules is None:
        return True
    if mine or notable or rivals or preferred:
        return True
    # Kept as an option, though nothing asks for it now: a playoff run you are
    # not in is still someone else's, and greys out like any other game.
    if "postseason" in rules and game.get("postseason"):
        return True
    if "ranked" in rules and any(t.get("rank") for t in sides):
        return True
    # A line is a rooting interest of its own: it says who is supposed to lose,
    # and the underdog is who you watch for. Without one and without a poll
    # there is nothing to say about an unranked game between two teams he has
    # no stake in, and grey says exactly that.
    if "spread" in rules and _underdog_side(game):
        return True
    if "conference" in rules:
        # The same list the fallback roots with, rather than a second copy.
        wanted = (config.get("tint_rules") or {}).get("prefer_conference") or []
        if any(c.lower() in _conference_of(league, t).lower()
               for c in wanted for t in sides):
            return True
    return False


def _conference_neutral(sides, league, config):
    """The conference's own colour, when neither side is the one to back.

    Two unranked Big Ten teams have nothing to separate them: the conference
    rule in `_tint_fallback` only picks a side when exactly one of them is in
    it, and the underdog rule needs a rank to work with. What was left was the
    home side's colour, which says nothing about a game whose interest is the
    conference rather than either team.

    Reached only from the fallback path, so a game that belongs to you or to a
    rival -- Main Slate and Highlights -- has already taken its colour and
    never arrives here. Leagues without conferences answer "" and fall
    through, so no sport needs naming.
    """
    palette = (config.get("tint_rules") or {}).get("conference_colors") or {}
    if not palette or any(t.get("rank") for t in sides):
        return ""
    for name, colour in palette.items():
        if all(name.lower() in _conference_of(league, t).lower() for t in sides):
            return (colour or "").lstrip("#")
    return ""


def _tint_target(game, sides, pinned, notable, rivals, config, league,
          rooting_for=(), rooting_against=()):
    """The team the stripe backs -- or a colour of its own, or "" for grey.

    Returns the TEAM rather than its colour, because who the page is backing
    in a game is wanted twice over: the stripe is one, and the upset rule is
    the other. They used to answer separately and could disagree, which is
    how a ranked Big Ten side in a non-conference game came to have the
    stripe and be called an upset victim in the same row.

    Your team wins outright. Against a rival the stripe takes the OTHER team's
    colour -- you are watching for the rival to lose. Any other team of
    interest (Syracuse, Arsenal, the last-spot holder) colours itself. Two
    rivals in one game has no honest answer, so it goes black.
    """
    mine = [t for t in sides if any(_matches(t, f) for f in pinned)]
    if mine:
        return mine[0]
    if len(rivals) > 1:
        return RIVAL_GREY
    if rivals:
        other = [t for t in sides if t is not rivals[0]]
        if other:
            return other[0]
    # Teams whose opponent gets the stripe, whoever that opponent is: the rest
    # of the Lions' and Tigers' divisions, and the two clubs he wants beaten
    # every night. Only when ONE of them is playing -- two of them meeting is a
    # division game with nothing to choose between the sides, so it falls
    # through to the ordinary rules. His own teams are never on these lists and
    # would not reach here anyway, `mine` having answered first.
    # A league can add its own: the college rivals are watchlisted in football
    # and basketball, which colours them there, but in hockey they are only
    # National rows and would otherwise go grey. Naming them on the league
    # rather than globally keeps the sports they are already handled in
    # untouched.
    beaten = []
    for rule in ((config.get("tint_backs_opponent") or [])
                 + (league.get("tint_backs_opponent") or [])):
        beaten.extend(t for t in sides if t not in beaten
                      and any(_matches(t, n) for n in rule.get("teams") or []))
    if len(beaten) == 1:
        other = [t for t in sides if t is not beaten[0]]
        if other:
            return other[0]

    preferred = _preferred_sides(game, sides, league)
    named = [t for t in sides
             if any(_matches(t, n) for n in league.get("tint_prefer_teams") or [])]
    # Two clubs the league names outright -- a Manchester derby, either of
    # them against Liverpool -- is the same standoff as two rivals, and takes
    # the same grey. An all-English tie in Europe is a weaker coincidence and
    # still falls through to the home side.
    if len(named) > 1:
        return RIVAL_GREY
    # At home these three are watched the way a rival is: the interest is in
    # who can beat them, so the stripe goes to the other side. In Europe they
    # are the reason you are watching at all, and keep their own colour --
    # which they reach through `tint_prefer_clubs_from`, not this list.
    if len(named) == 1 and league.get("tint_named_backs_opponent"):
        other = [t for t in sides if t is not named[0]]
        if other:
            return other[0]
    if len(preferred) == 1:
        return preferred[0]
    if preferred:
        return game["home"]

    # The sheet's rooting lists, behind every category above: a team named
    # there is only reached once nothing closer to home has claimed the
    # stripe. Rooting against works the way a rival does -- the colour goes to
    # whoever might beat them -- but without the promotion into Highlights.
    if len(rooting_for) == 1:
        return rooting_for[0]
    if len(rooting_against) == 1 and not rooting_for:
        other = [t for t in sides if t is not rooting_against[0]]
        # Unless the opponent is one he wants beaten too. Green Bay at
        # Chicago on Christmas is both at once -- the Bears lead the division
        # his Lions are chasing, and Green Bay is on the list that hands its
        # stripe away -- and there is no side of that to take.
        if other and other[0] in beaten:
            return RIVAL_GREY
        if other:
            return other[0]
    # Two of them in one game is the two-rivals standoff again: both are
    # teams he wants beaten, and one of them cannot be.
    if len(rooting_against) > 1 and not rooting_for:
        return RIVAL_GREY
    if len(notable) == 1:
        return notable[0]
    if notable:
        return game["home"]
    # A club worth its own colour, but not ahead of the ones the league
    # prefers. Eintracht in Europe: its red against Bayern or Madrid, while an
    # English opponent still takes the stripe -- unless that opponent is a
    # rival, which the branch above has already answered by handing the colour
    # back to Eintracht.
    backup = [t for t in sides
              if any(_matches(t, n) for n in league.get("tint_backup_teams") or [])]
    if len(backup) == 1:
        return backup[0]
    if not _worth_colouring(game, sides, mine, notable, rivals, preferred,
                            league, config):
        return RIVAL_GREY
    neutral = _conference_neutral(sides, league, config)
    if neutral:
        return neutral
    return _tint_fallback(game, sides, league, config)


def side_colours(game, config, league):
    """{'home': 'ffcb05', 'away': '18453b'} -- both stripe colours.

    The page needs both, because a stripe flipped by hand has to reach the
    other team's colour without a rebuild to ask for it.
    """
    return dict((side, _colour(game[side], config, league) or "")
                for side in ("home", "away"))


def _tint(game, sides, pinned, notable, rivals, config, league,
          rooting_for=(), rooting_against=()):
    """(stripe colour, the side it backs) -- '' for a side when nobody is."""
    target = _tint_target(game, sides, pinned, notable, rivals, config, league,
                          rooting_for, rooting_against)
    if isinstance(target, dict):
        for side in ("home", "away"):
            if target is game[side]:
                return _colour(target, config, league), side
        return _colour(target, config, league), ""
    # A conference's own colour, or grey: a stripe that backs nobody.
    return (target or ""), ""

def _side_of(game, names):
    """Which side one of these teams is on, or ''."""
    for side in ("home", "away"):
        if any(_matches(game[side], n) for n in names or []):
            return side
    return ""


def soccer_line(game, league, config):
    """-> (side, label) for a soccer row, or ('', '') to leave it alone.

    Which price a row shows is decided by WHO is playing, not by who is
    favoured: the point is to read your own team's number every week, and the
    favourite's line does not tell you that when they are the underdog.

    Only asked for once a game is being kept, because it costs a request.
    """
    rules = config.get("soccer_odds") or {}
    if not rules or (game.get("sport") or "") != "Soccer":
        return "", ""
    # Nothing to bet on once it is over. The scoreboard drops its odds at the
    # whistle, which is why every other sport goes quiet on its own -- but the
    # core API keeps serving a price for a finished match, so this path has to
    # say no itself or a Final row sits there quoting a moneyline. It also
    # saves the request.
    if (game.get("state") or "") == "post" or game.get("called_off"):
        return "", ""
    watched = rules.get("opponent_double_chance") or []
    mine = _side_of(game, rules.get("mine"))
    theirs = _side_of(game, watched)
    if not mine and not theirs:
        return "", ""

    prices = espn.three_way(league, game.get("id"), game.get("id"))
    if not prices:
        return "", ""

    if mine:
        side = mine
        # Against a top-six club the moneyline on a match they may well lose
        # says little, so the bet that also covers the draw is shown instead.
        want_double = bool(
            _side_of(game, rules.get("double_chance_vs_top_six")) == side
            and _side_of(game, rules.get("top_six")))
        plus_money_only = any(_matches(game[side], n)
                              for n in rules.get("double_chance_if_plus_money") or [])
    elif all(any(_matches(game[s], n) for n in watched) for s in ("home", "away")):
        # Arsenal against Chelsea backs neither side, so the row shows the
        # plain favourite -- read from this same three-way market rather than
        # whichever single leg the scoreboard happened to carry.
        side = min(("home", "away"), key=lambda s: prices.get(s) or 999)
        return side, "%s ML" % espn._american(prices[side], 5)
    else:
        other = "away" if theirs == "home" else "home"
        # Watched for who can beat them -- but only while somebody might.
        # Favoured, and their own price is the number worth reading; against a
        # shorter-priced opponent, the bet on that opponent not losing is.
        # Compared between the two sides, so a short draw price cannot make
        # both of them underdogs.
        if (prices.get(theirs) or 999) <= (prices.get(other) or 999):
            side, want_double, plus_money_only = theirs, False, False
        else:
            side, want_double, plus_money_only = other, True, False

    own = prices.get(side)
    if not own:
        return "", ""
    if want_double or plus_money_only:
        combined = espn.double_chance(own, prices.get("draw"))
        # Plus money means the double chance is still worth a bet at all;
        # below that it is a formality and the moneyline says more.
        if combined and (want_double or combined >= 2):
            # Rounded to five: the last digit of a price worked out from three
            # others is arithmetic, not something anyone is offering.
            return side, "%s x2" % espn._american(combined, 5)
    return side, "%s ML" % espn._american(own, 5)


def _spread_points(game):
    """The number of points in 'IU -40.5', or None."""
    match = re.search(r"-\s*(\d+(?:\.\d+)?)", game.get("spread") or "")
    return float(match.group(1)) if match else None


def _too_close_to_be_an_upset(rules, first, second):
    """Two ranked sides near enough that one beating the other is no upset.

    Only ever asked when BOTH are ranked. Each rule may set any of three
    things, and every one it sets must hold:

      between           the range both ranks must fall inside; absent means
                        anywhere in the poll
      within            the largest gap that still counts as close; absent
                        means any gap, so #20 against #25 is close on the
                        strength of the band alone
      unless_both_top   the rule stands down when both sides are this high --
                        one place apart is nothing at #14 and #15, and
                        everything at #1 and #2

    A rule setting neither `between` nor `within` would swallow the whole
    poll, so it is ignored rather than trusted.
    """
    low, high = min(first, second), max(first, second)
    for band in rules.get("too_close") or []:
        edges = band.get("between") or []
        limit = band.get("within")
        if len(edges) != 2 and limit is None:
            continue
        if len(edges) == 2 and not (edges[0] <= low and high <= edges[1]):
            continue
        if limit is not None and (high - low) > limit:
            continue
        top = band.get("unless_both_top")
        if top is not None and high <= top:
            continue
        return True
    return False


def upset_favourite(game, config):
    """The side whose defeat would be an upset, before asking who he backs.

    A ranked college side against one nobody fancied: unranked, or ranked
    further down. Two exceptions, both his: a rival doing the upsetting is not
    a result to celebrate, and neither is his own team being on the wrong end
    of one.

    Separate from `upset_side` because the page can be told to back the other
    team by hand, and the yellow follows it there -- so the row has to carry
    who the favourite IS as well as whether the yellow is on by default.

    Only the eligibility is decided here. Whether it is ACTUALLY happening
    depends on the score, which changes while you watch.
    """
    rules = config.get("upset_watch") or {}
    if not rules or (game.get("_league") or {}).get("key") not in (rules.get("leagues") or []):
        return ""
    ranks = {}
    for side in ("home", "away"):
        rank = game[side].get("rank")
        ranks[side] = rank if isinstance(rank, int) and rank > 0 else None
    if ranks["home"] is None and ranks["away"] is None:
        return ""
    # The better rank is the favourite; an unranked side is always the longer
    # shot, however good it turns out to be.
    if ranks["home"] is None:
        favourite = "away"
    elif ranks["away"] is None:
        favourite = "home"
    elif ranks["home"] != ranks["away"]:
        favourite = "home" if ranks["home"] < ranks["away"] else "away"
    else:
        return ""
    underdog = "away" if favourite == "home" else "home"
    # Both ranked and close enough together that the result is unremarkable.
    if (ranks["home"] is not None and ranks["away"] is not None
            and _too_close_to_be_an_upset(rules, ranks["home"], ranks["away"])):
        return ""
    if any(_matches(game[underdog], n) for n in rules.get("never_the_underdog") or []):
        return ""
    if any(_matches(game[favourite], n) for n in rules.get("never_the_favourite") or []):
        return ""
    return favourite


def upset_side(game, config, backed=None):
    """`upset_favourite`, unless the page is backing that favourite.

    If the row is backing the favourite, its defeat is not a result to
    celebrate. His words -- the upset colour follows the same logic as why the
    game is on the page at all. A ranked Big Ten side in a non-conference game
    has the stripe because he is rooting for it, and Louisville has it because
    he put it on the rooting-for list; neither losing is an upset he was
    waiting for. A rival or his own team pulling the upset still lights up,
    because there the stripe is on the underdog.

    `backed` overrides the stamped answer, for a stripe flipped by hand. The
    live script runs this same comparison when he flips one.

    Needs `_backed`, which `evaluate` stamps, so this cannot be asked of a
    game that has not been through the filters. Without it the answer is the
    old one: every ranked favourite is fair game.
    """
    favourite = upset_favourite(game, config)
    if backed is None:
        backed = game.get("_backed")
    return "" if favourite and backed == favourite else favourite


def live_upset_rule(game, config):
    """{'within': n, 'after_period': n} for a game in progress, or {}."""
    live = ((config.get("upset_watch") or {}).get("live") or {})
    return live.get((game.get("_league") or {}).get("key")) or {}


def _period_now(game):
    """The period being played, counting a break as the start of the next.

    At halftime ESPN still says period 1, so "once the first half is done"
    read as not yet -- UCLA led Arizona at the break with nothing coloured.
    """
    period = game.get("period") or 0
    return period + 1 if game.get("period_over") else period


def upset_happening(game, favourite, config=None):
    """Whether the favoured side is in trouble, worth colouring.

    Finished, that means it lost. In progress it means something looser: the
    game is still close enough for the upset to be live -- a touchdown in
    football, two possessions in basketball -- because a ranked side three
    points up in the fourth is the story, not a settled result. Nothing shows
    in the opening period, where every game is close and none of it means
    anything yet.
    """
    if not favourite:
        return False
    state = game.get("state") or ""
    if state not in ("in", "post") or game.get("called_off"):
        return False
    other = "away" if favourite == "home" else "home"
    try:
        mine = int(game[favourite].get("score"))
        theirs = int(game[other].get("score"))
    except (TypeError, ValueError):
        return False
    if state == "post":
        # Level cannot really happen in these two, but 0-0 must not read as an
        # upset if a game is somehow filed finished before it began.
        return mine < theirs or (mine == theirs and mine + theirs > 0)
    rule = live_upset_rule(game, config or {})
    if not rule:
        return False
    period = _period_now(game)
    if period <= (rule.get("after_period") or 0):
        return False
    return (mine - theirs) <= rule.get("within", 0)


def reveal_rules(game, config):
    """The in-game points at which a filtered-out upset earns its row.

    [{'period': p, 'clock': c, 'within': w}, ...] from `upset_watch.reveal`:
    once period p has reached clock c -- or any later period -- a favourite
    leading by no more than w is enough. Halftime is period 1 at clock 0.
    """
    reveal = ((config.get("upset_watch") or {}).get("reveal") or {})
    rules = reveal.get((game.get("_league") or {}).get("key")) or []
    return [r for r in rules if isinstance(r, dict)]


def lurking_upset(game, config):
    """The ranked favourite's side in a game the filters dropped, or ''.

    Such a game is still built into the page, hidden, so the live script can
    show it the moment the favourite is in trouble -- the 25-point line that
    keeps a ranked team's November cupcake off the page is exactly what makes
    it news when the cupcake wins. Favourites must be RANKED: `upset_side`
    already insists on that, and keeps his own rules about rivals.
    """
    if not reveal_rules(game, config):
        return ""
    if game.get("called_off") or is_exhibition(game):
        return ""
    return upset_side(game, config)


def _reached(game, rule):
    period = game.get("period") or 0
    want = rule.get("period") or 0
    if period != want:
        return period > want
    clock = game.get("clock")
    return bool(game.get("period_over")) or (
        isinstance(clock, (int, float)) and clock <= (rule.get("clock") or 0))


def upset_revealed(game, favourite, config):
    """Whether a lurking upset should be on show: lost, or in trouble enough."""
    if not favourite or game.get("called_off"):
        return False
    state = game.get("state") or ""
    other = "away" if favourite == "home" else "home"
    try:
        mine = int(game[favourite].get("score"))
        theirs = int(game[other].get("score"))
    except (TypeError, ValueError):
        return False
    if state == "post":
        return mine < theirs
    if state != "in":
        return False
    return any(_reached(game, r) and mine - theirs <= r.get("within", 0)
               for r in reveal_rules(game, config))


def result_of(game):
    """'home', 'away', 'draw' or '' -- who won a finished game.

    The scoreline does not always say. A cup tie level after extra time is
    settled on penalties, and the second leg of a European tie on aggregate:
    Tottenham beat Atletico 3-2 in March and went out of the tie 7-5, and
    Paris drew the final 1-1 and lifted it 4-3 on penalties. Both would read
    backwards off the score alone -- one team struck through for winning, two
    italics on a match that produced a champion.

    ESPN answers it itself, marking the side that went through as the winner,
    and that is what is read here. The scores are the fallback, for a feed
    that does not carry the flag; both sides unmarked is also how it writes a
    genuine draw, which the scores then agree with.

    Soccer only. Nowhere else can the scoreline name the wrong winner, so
    there the flag has nothing to add and only one way to be wrong: trusted
    in every sport, a flag that disagreed with the score struck the side
    that scored more.
    """
    if (game.get("state") or "") != "post" or game.get("called_off"):
        return ""
    flags = [bool(game[s].get("winner")) for s in ("home", "away")]
    if (game.get("sport") or "").lower() == "soccer" and flags[0] != flags[1]:
        return "home" if flags[0] else "away"
    try:
        home, away = int(game["home"].get("score")), int(game["away"].get("score"))
    except (TypeError, ValueError):
        return ""
    if home == away:
        return "draw"
    return "home" if home > away else "away"


def _outcome_of(game, side):
    """'loss', 'draw', 'win' or '' for one side of a finished game."""
    result = result_of(game)
    if result in ("", "draw"):
        return result
    return "win" if result == side else "loss"


def _outcome_rule_hits(game, rule):
    """The side this rule is watching, when its result has come in."""
    named = [s for s in ("home", "away")
             if any(_matches(game[s], n) for n in rule.get("teams") or [])]
    if not named:
        return ""
    # Both sides on the same list cancels: one of them losing is not news.
    if rule.get("skip_when_both") and len(named) > 1:
        return ""
    side = named[0]
    other = "away" if side == "home" else "home"
    against = rule.get("unless_against") or []
    if against and any(_matches(game[other], n) for n in against):
        return ""
    return side if _outcome_of(game, side) in (rule.get("on") or []) else ""


def rival_derby(game, config):
    """Both sides on one rule's own list -- Ohio State against Michigan State.

    Whoever wins, a rival won, so the finished score stays grey: the result is
    the good one and the bad one at once, and reading it as either would be a
    lie. Only rules carrying `skip_when_both` count, which is exactly where
    those pairings are already named.
    """
    rules = config.get("outcome_colours") or {}
    for key in ("good", "bad"):
        for rule in rules.get(key) or []:
            if not rule.get("skip_when_both"):
                continue
            named = [s for s in ("home", "away")
                     if any(_matches(game[s], n) for n in rule.get("teams") or [])]
            if len(named) > 1:
                return True
    return False


def _finished(game):
    """Played to a result -- not merely called off before one."""
    return (game.get("state") or "") == "post" and not game.get("called_off")


def outcome_colour(game, config):
    """'good', 'bad' or '' -- how a finished game reads at a glance.

    Yellow for a result worth seeing: a rival beaten, or an upset. Grey for
    one that went the wrong way. Good wins a tie between the two, because a
    game can be both -- Michigan losing to Ohio State is only ever the bad
    one, but Michigan BEATING them lights up rather than staying quiet.
    """
    if _finished(game) and rival_derby(game, config):
        return "bad"
    rules = config.get("outcome_colours") or {}
    for key in ("good", "bad"):
        for rule in rules.get(key) or []:
            if _outcome_rule_hits(game, rule):
                return key
    return ""


def _is_college(game):
    return "college" in ((game.get("_league") or {}).get("key") or "")


def _rank_favoured(game):
    """'home'/'away' -- the better-ranked side, or '' if neither is ranked.

    A ranked side is favoured over an unranked one; between two ranked sides
    the lower number. This, not the line, is what makes a college result an
    upset: Notre Dame losing to TCU with neither in the poll is no upset,
    whatever Vegas made of it.
    """
    ranks = {s: (game[s].get("rank") or 0) for s in ("home", "away")}
    if not ranks["home"] and not ranks["away"]:
        return ""
    if not ranks["home"] or not ranks["away"]:
        return "home" if ranks["home"] else "away"
    if ranks["home"] == ranks["away"]:
        return ""
    return "home" if ranks["home"] < ranks["away"] else "away"


def _rival_upset(game, side):
    """Whether `side` losing would be an upset, in yellow rather than blue.

    College asks the poll: only a ranked side losing to an unranked or
    lower-ranked one. Everywhere else the line answers, and an unpriced game
    keeps its yellow.
    """
    if _is_college(game):
        return _rank_favoured(game) == side
    favoured = _favoured_side(game)
    return not favoured or favoured == side


def _live_upset(game, side):
    """`_rival_upset` for a rival in trouble mid-game: college only. Elsewhere
    a rival trailing live stays yellow whatever the line said."""
    return _rival_upset(game, side) if _is_college(game) else True


def _favoured_side(game):
    """'home'/'away' -- the side the line made favourite, or '' if unpriced.

    College goes by rank instead -- see `_rank_favoured`.

    `_was_favoured` is the ledger's memory of it, written while the game was
    still to come. It answers last because a live line is better evidence
    than a remembered one, and first among the finished, where ESPN has
    deleted the odds and there is nothing else left.
    """
    if _is_college(game):
        return _rank_favoured(game)
    return line_favoured(game)


def line_favoured(game):
    """The side the line made favourite, whatever the sport -- the ledger's."""
    for key in ("spread_side", "_was_favoured"):
        side = game.get(key)
        if side in ("home", "away"):
            return side
    return ""


def _good_side(game, config):
    """The side whose result turned this row yellow, or ''."""
    for rule in (config.get("outcome_colours") or {}).get("good") or []:
        side = _outcome_rule_hits(game, rule)
        if side:
            return side
    return ""


def _as_expected(game, config, colour):
    """'due' where the result is the one the line called for, else `colour`.

    One colour had been doing two jobs. A rival beaten is worth seeing, but a
    rival beaten by the side that was supposed to beat them is a different
    piece of news from a rival beaten by somebody who should have lost, and
    the page was shouting equally about both. Blue is the quieter one: the
    result everybody expected, and still the result he wanted.

    The same cut the other way for his own. A win he was favoured for goes
    blue; the upset he was not favoured for keeps the yellow, which it reaches
    before this is called.

    An unpriced game has no expectation to measure against and keeps whatever
    colour it had.
    """
    if colour == "good":
        beaten = _good_side(game, config)
        return "due" if beaten and not _rival_upset(game, beaten) else colour
    favoured = _favoured_side(game)
    if not favoured:
        return colour
    if not colour:
        mine = game.get("my_side")
        if mine and mine == favoured and _outcome_of(game, mine) == "win":
            return "due"
    return colour


def outcome_watch(game, config):
    """[(mood, side, 'LD')] -- what would colour this row, at any score.

    Who is playing is fixed; only the result is not. Resolving the rules here
    leaves the live script with nothing but a comparison of two numbers, and
    keeps one copy of the team lists rather than shipping them to the browser.
    """
    out = []
    if rival_derby(game, config):
        # Grey at any score, so there is no comparison to hand the browser.
        return out
    rules = config.get("outcome_colours") or {}
    favoured = _favoured_side(game)
    for key in ("good", "bad"):
        for rule in rules.get(key) or []:
            named = [s for s in ("home", "away")
                     if any(_matches(game[s], n) for n in rule.get("teams") or [])]
            if not named or (rule.get("skip_when_both") and len(named) > 1):
                continue
            side = named[0]
            other = "away" if side == "home" else "home"
            against = rule.get("unless_against") or []
            if against and any(_matches(game[other], n) for n in against):
                continue
            letters = "".join(o[0].upper() for o in (rule.get("on") or []))
            if letters:
                mood = key
                if key == "good" and not _rival_upset(game, side):
                    mood = "due"       # beaten by the side that should win
                out.append((mood, side, letters))
    # His own, winning the game he was favoured to win. No rule says this --
    # it is the absence of one, which is why it is added here rather than
    # written into `outcome_colours`.
    mine = game.get("my_side")
    if mine and favoured and mine == favoured:
        out.append(("due", mine, "W"))
    return out


def _period_reached(game, rule):
    """Whether the game is far enough in for a rule to speak.

    `after_period` waits for that period to end. `after_clock` also lets the
    same period count once its clock is down to that many seconds, which is
    the only way to say "ten minutes into a half" in a sport that has no
    quarters to count.

    `after_clock` assumes a clock that counts DOWN, as the American sports do.
    Soccer's counts up -- a finished match reads 5400 -- so a rule for it must
    use `after_period` alone, as the one for Arsenal and Chelsea does.
    """
    wanted = rule.get("after_period")
    if not wanted:
        return True
    period = _period_now(game)
    if period > wanted:
        return True
    limit = rule.get("after_clock")
    if limit is None or period != wanted:
        return False
    clock = game.get("clock")
    return isinstance(clock, (int, float)) and clock <= limit


def rival_live_hits(game, config):
    """A rival level or losing while the game is still on.

    Runs after the upset rules and catches what they cannot: these do not care
    about rankings, so a rival struggling against nobody in particular still
    shows. Only while the game is in progress -- the finished ones are already
    answered by `outcome_colours`.
    """
    block = config.get("rival_live") or {}
    if (game.get("state") or "") != "in" or game.get("called_off"):
        return ""
    for rule in block.get("rules") or []:
        leagues = rule.get("leagues")
        if leagues and (game.get("_league") or {}).get("key") not in leagues:
            continue
        named = [side for side in ("home", "away")
                 if any(_matches(game[side], n) for n in rule.get("teams") or [])]
        # Two of them in one game: whatever happens is both at once.
        if not named or len(named) > 1:
            continue
        if not _period_reached(game, rule):
            continue
        side = named[0]
        other = "away" if side == "home" else "home"
        try:
            mine, theirs = int(game[side].get("score")), int(game[other].get("score"))
        except (TypeError, ValueError):
            continue
        result = "draw" if mine == theirs else ("win" if mine > theirs else "loss")
        if result in (rule.get("on") or []):
            return side
    return ""


def rival_live_watch(game, config):
    """'side:LD:after_period:after_clock' for the live script, or ''.

    Resolved here for the same reason as the rest: who is playing cannot
    change, so the browser is left with the score and the clock.
    """
    block = config.get("rival_live") or {}
    for rule in block.get("rules") or []:
        leagues = rule.get("leagues")
        if leagues and (game.get("_league") or {}).get("key") not in leagues:
            continue
        named = [side for side in ("home", "away")
                 if any(_matches(game[side], n) for n in rule.get("teams") or [])]
        if not named or len(named) > 1:
            continue
        letters = "".join(o[0].upper() for o in (rule.get("on") or []))
        if not letters:
            continue
        # A fifth field, the colour: yellow only where the rival losing would
        # be an upset -- in college, by the poll. Otherwise blue.
        return "%s:%s:%d:%d:%s" % (named[0], letters, rule.get("after_period") or 0,
                                   rule.get("after_clock") if rule.get("after_clock")
                                   is not None else -1,
                                   "good" if _live_upset(game, named[0]) else "due")
    return ""


def score_highlight(game, config, favourite):
    """Which colour the two scores take, if any."""
    # Ahead of the yellow rules rather than behind them: once two rivals have
    # finished against each other, no reading of the score is worth having.
    if _finished(game) and rival_derby(game, config):
        return "bad"
    if upset_happening(game, favourite, config):
        return "good"
    # After the rules above, not instead of them: a rival in trouble reaches
    # games the ranking test ignores entirely.
    trouble = rival_live_hits(game, config)
    if trouble:
        return "good" if _live_upset(game, trouble) else "due"
    return _as_expected(game, config, outcome_colour(game, config))


def _spread_limit(game, league):
    """How lopsided is too lopsided here, which depends on the matchup.

    Two power-conference sides are worth more rope: a twenty-point line
    between them is a real game having a bad week, while the same number
    against a visiting cupcake is the whole story. A plain number in the
    config still means one limit for everything.
    """
    limit = league.get("max_spread")
    if not isinstance(limit, dict):
        return limit
    power = (league.get("include") or {}).get("power_conferences") or []
    both = bool(power) and _both_power(game, league, power)
    return limit.get("both_power" if both else "mismatch")


def is_blowout(game, league):
    """A game nobody expects to be competitive, and no reason to keep it.

    His own teams are exempt, whose bad weeks are still theirs, and a
    watchlist team as far as `spread_watchlist` says -- in basketball, its
    conference games. Everything else answers to the line, the sheet's own
    additions included: naming Louisville asks for Louisville's games, not for
    Louisville by thirty, and a rival forty points clear of a visitor in
    November is not the loss he is watching for either.

    Judged on what was known BEFORE the game, always. ESPN deletes the odds
    the moment a game ends, and the final margin was standing in for them --
    which took Kansas-Kentucky off the page for finishing by twenty when it
    had been priced at four and a half. A result is not a forecast, and this
    rule is about forecasts. With the line gone, a started game answers to
    the ledger instead (sports_daily._settle_started).
    """
    # A bracket game is on the page because it is the bracket. Texas were
    # twenty and a half over Boise State in the first round of the College
    # Football Playoff, which is a fact about the season rather than a reason
    # to leave it off.
    if game.get("postseason"):
        return False
    limit = _spread_limit(game, league)
    if not limit:
        return False
    # Vegas only. College basketball is not priced until about a day before,
    # so a game further out has no line and stays on the page until it is.
    # Torvik's projection stood in there until the site put a browser check
    # in front of it (2026-11-10); he chose Vegas alone over a new source
    # (2026-12-20).
    points = _spread_points(game)
    if points is None or points <= limit:
        return False

    sides = (game["home"], game["away"])
    for name in league.get("spread_exempt_teams") or []:
        if any(_matches(t, name) for t in sides):
            return False
    # The marquee windows are worth having on whatever the line says. The time
    # is matched with an hour of slack: these slots drift by a quarter-hour
    # from week to week, ABC's primetime moves between 7:30 and 8, and a
    # weather delay can push a start further still. Each network has only one
    # game in the window anyway, so the tolerance costs nothing.
    slack = league.get("spread_window_minutes", 60)
    start = game["start_local"].hour * 60 + game["start_local"].minute
    for slot in league.get("spread_exempt_windows") or []:
        hours, minutes = (slot.get("time") or "0:0").split(":")
        target = int(hours) * 60 + int(minutes)
        if (_on_day(game, slot.get("days")) and abs(start - target) <= slack
                and on_networks(game, [slot.get("network")])):
            return False
    return True


def one_sided(game, league):
    """True when the market has already decided this one.

    A competition he watches every round of still has nights where the tie is
    a formality -- City away at AEK, Villa in Norway. At worse than the price
    the league names, the favourite is a near-certainty and the match is an
    ordinary fixture rather than one of the evening's events.

    Costs one odds request, so it is asked only of a match already heading for
    Highlights on its competition's say-so. The core API keeps a price after
    the final whistle, so the answer does not change when the game ends; a
    fixture priced too far out to have odds yet simply is not one-sided yet.
    """
    rules = league.get("highlight_demote_odds") or {}
    limit = rules.get("worse_than")
    if limit is None:
        return False
    side, price = espn.event_favourite(league, game.get("id"), game.get("id"))
    if not side or not price:
        return False
    # Strictly worse: -200 itself is the line he drew, not past it.
    return espn.american_value(price) < limit


def national_rules_hit(rules, game):
    """A game its competition wants in National on its own terms.

    Deliberately not one of the ordinary `rules`: those feed the tier, and a
    league carrying `highlight_all` sweeps everything they match into
    Highlights -- which is the one thing these must not do. A match qualifies
    only when nothing else has already claimed it, so the sections it is
    meant to sit beside keep every game they had.

    `from_hour` is a floor on the local kickoff, not a fixed slot: Britain and
    the States change their clocks on different dates, so the early Sunday
    match drifts between 9:00, 9:30 and 10:00 Eastern across a season.
    """
    for rule in rules.get("national_rules") or []:
        if rule.get("standalone") and not game.get("standalone"):
            continue
        floor = rule.get("from_hour")
        if floor is not None and game["start_local"].hour < floor:
            continue
        # `standalone` and `from_hour` are this function's own; everything
        # else -- days, round, both_clubs_from -- is the ordinary rule
        # vocabulary, so a National rule can say "knockouts only" in exactly
        # the words the tier rules already use.
        if not rule_matches(game, rule):
            continue
        return rule.get("note") or "standalone"
    return ""


def evaluate(game, league, config):
    """Returns (keep, tier, reasons). Also stamps the game dict."""
    rules = league.get("include") or {}
    sides = (game["home"], game["away"])
    reasons = []

    pinned = pinned_for(config, league["key"])
    fav_hit = any(_matches(t, f) for t in sides for f in pinned)

    # Both sides can be on the watchlist -- a game between the division leader
    # and the wild card holder is doubly interesting, though the row no longer
    # says so: the note exists to keep the game, not to caption it.
    notable, rivals = [], []
    rooting_for, rooting_against = [], []
    watch_notes = []
    for entry in watchlist_for(config, league["key"]):
        hits = [t for t in sides if _matches(t, entry.get("team"))]
        notable.extend(t for t in hits if t not in notable)
        note_key = (entry.get("note") or "").strip().lower()
        # A race entry is marked rather than matched on its wording: the note
        # is the badge the row prints and a league may rename it
        # (`race_spot_label`), so the meaning cannot live in the text. Every
        # team race.py names is one standing between his and a place, which
        # is the rooting-against relationship exactly.
        if entry.get("against"):
            rooting_against.extend(t for t in hits if t not in rooting_against)
        elif note_key == RIVAL_NOTE:
            rivals.extend(t for t in hits if t not in rivals)
        elif note_key == ROOTING_FOR_NOTE:
            rooting_for.extend(t for t in hits if t not in rooting_for)
        elif note_key == ROOTING_AGAINST_NOTE:
            rooting_against.extend(t for t in hits if t not in rooting_against)
        if hits:
            note = entry.get("note") or "watchlist"
            if note not in watch_notes:
                watch_notes.append(note)
    # Rule-driven Key opponents, alongside the sheet's manual watchlist.
    for rule in rules.get("tier3_rules") or []:
        if rule_matches(game, rule):
            for name in rule.get("teams") or []:
                hits = [t for t in sides if _matches(t, name)]
                notable.extend(t for t in hits if t not in notable)
                if rule.get("rival"):
                    rivals.extend(t for t in hits if t not in rivals)
            note = rule.get("note") or "watchlist"
            if note not in watch_notes:
                watch_notes.append(note)
    watch_note = watch_notes[0] if watch_notes else ""

    for rule in rules.get("rules") or []:
        if rule_matches(game, rule):
            reasons.append("note:%s" % (rule.get("note") or "match"))

    tournament = bool(game.get("postseason") and rules.get("postseason_rules"))
    if tournament:
        reasons += postseason_reasons(game, rules)

    if rules.get("all") and not tournament:
        reasons.append("slate")
    if (not tournament and rules.get("standalone_only") and game.get("standalone")
            and _standalone_window_ok(game, rules)):
        reasons.append("standalone")
    if not tournament and rules.get("include_postseason") and game.get("postseason"):
        reasons.append("postseason")
    if not tournament and rules.get("national_tv") and on_national_network(game, config):
        reasons.append("national tv")
    within = None if tournament else rules.get("ranked_within")
    if within and any(t["rank"] and t["rank"] <= within for t in sides):
        reasons.append("ranked")

    # Conferences you always want, tagged with the conference that matched.
    conf_hit = "" if tournament else matching_conference(game, rules.get("conferences"))
    if conf_hit:
        reasons.append("conf:%s" % conf_hit)

    # Power conferences, but only on the days you asked for -- a midweek game
    # is a different proposition from Saturday's card in both college sports.
    power_day = _on_day(game, rules.get("power_conference_days"))
    if not tournament and rules.get("power_conferences") and power_day:
        wanted = rules["power_conferences"]
        if rules.get("power_conferences_both"):
            # Both sides must be Power Four, so resolve each team's own
            # conference -- game["conference"] is the two joined together and
            # cannot tell "SEC vs Sun Belt" from "SEC vs ACC".
            names = espn.conference_names(league["path"])
            sides_conf = [names.get(t.get("conference_id"), "") for t in sides]
            hit = all(any(w.lower() in (c or "").lower() for w in wanted)
                      for c in sides_conf)
        else:
            hit = bool(matching_conference(game, wanted))
        if hit:
            reasons.append("power")

    # The big broadcast networks, likewise day-limited.
    if not tournament and rules.get("major_networks") and _on_day(game, rules.get("major_network_days"))             and on_networks(game, rules["major_networks"]):
        reasons.append("national tv")

    # Conference tournaments are regular season (type 2) in ESPN's data and
    # only identifiable by their headline; plain regular-season games have none.
    patterns = [p.lower() for p in (rules.get("note_matches") or [])]
    if patterns:
        headline = (game.get("note") or "").lower()
        if headline and any(p in headline for p in patterns):
            reasons.append("tournament")

    # Some of your own teams sit in Highlights rather than the main slate
    # unless the game actually matters -- a Tigers game in June. Postseason
    # promotes them back.
    # Soccer has no postseason flag, so a competition can nominate the rounds
    # that count as one: the Leagues Cup knockouts, every Concacaf round.
    promoted = is_event_round(game, league)

    demoted = False
    to_national = False
    # A round that is still his team's, but not an event: the Nations League
    # third-place match goes to Soccer -- not up to Highlights with the
    # semis and the final, and not down to National with the group games.
    current_round = (game.get("round") or "").lower()
    soccer_round = bool(current_round) and any(
        fnmatch.fnmatch(current_round, r.lower())
        for r in league.get("soccer_section_rounds") or [])
    if fav_hit and not promoted and soccer_round:
        demoted = True
    elif fav_hit and not promoted:
        for name in league.get("highlight_teams") or []:
            if any(_matches(t, name) for t in sides):
                demoted = True
                break
        # A step further than `highlight_teams`: still yours, still kept, but
        # it belongs with the ordinary sections rather than up in Highlights.
        for name in league.get("national_teams") or []:
            if any(_matches(t, name) for t in sides):
                demoted, to_national = True, True
                break

    # A whole competition can live in Highlights -- every European club
    # fixture -- but never at the expense of your own team, who stays on the
    # main slate wherever they are playing.
    # A game here only because of a national rule must not be swept into
    # Highlights by highlight_all: sidestepping that catch-all is the whole
    # point of it. It stays tier "interest", which section_of files under
    # National.
    national_note = national_rules_hit(rules, game)
    national_only = bool(national_note) and not (fav_hit or watch_note or reasons)
    in_highlight_league = (bool(league.get("highlight_all")) and not fav_hit
                           and not national_only)
    # A one-sided tie drops out of Highlights and into the ordinary sections.
    # Only ever a game the competition swept up: a rival is still a rival at
    # any price, and `rivals` keeps Arsenal and Chelsea where they are
    # whatever this says.
    if in_highlight_league and not rivals and one_sided(game, league):
        in_highlight_league = False

    if fav_hit and not demoted:
        tier = "favorite"
    elif fav_hit or watch_note or in_highlight_league:
        tier = "watch"
    else:
        tier = "interest"

    keep = bool(fav_hit or watch_note or reasons or national_only)
    if fav_hit and rules.get("favorites") is False:
        keep = bool(reasons)  # a league can opt out of favorite-forcing

    # A national broadcast is reason enough on its own: it is the game the
    # whole country is being shown, whoever is playing.
    if rules.get("national_broadcast") and on_national_tv(game):
        keep = True
        if "national tv" not in reasons:
            reasons.append("national tv")

    # College hockey is Michigan and Cornell, and the NCAA tournament. Its
    # conference tournaments are filed as regular season by ESPN -- no round,
    # no headline -- so they cannot be told apart and are treated as such.
    # A National rule is the one way past this: the league says who else it
    # wants on the bottom shelf, and saying so is the whole point of the rule.
    if rules.get("only_my_teams_outside_postseason") and not game.get("postseason"):
        if not (fav_hit or watch_note or national_only):
            keep = False

    # A Division II visitor is nobody's idea of a game worth a row, and no
    # other rule can see it: there is no line on it to call it a blowout, and
    # the host alone is often reason enough to keep it.
    #
    # His own teams are exempt, and have to be. Cornell's football is an Ivy
    # League side playing Ivy League sides -- every game it has is below the
    # top division, so the rule would take the whole season rather than the
    # cupcakes it is aimed at. A favourite is already spared the blowout rule
    # for the same reason: these tests ask whether a game is worth watching,
    # and that question is already answered when it is his.
    if (rules.get("exclude_lower_division") and not fav_hit
            and not both_top_division(game, league)):
        keep = False

    # The FCS bracket rides in on the blanket postseason rule; it is not wanted.
    if (rules.get("postseason_top_division_only") and game.get("postseason")
            and not is_fbs(game, league)):
        keep = False

    if config.get("hide_finished") and game.get("state") == "post" and tier == "interest":
        keep = False

    if config.get("exclude_exhibitions", True) and is_exhibition(game):
        keep = False

    # The watchlist used to be exempt from this along with the favourites.
    # His call, and not to be undone: a team written into the sheet by hand
    # brings its games onto the page, and those games still have to be worth
    # watching. His own teams are spared, and a watchlist team as far as its
    # league says -- see `watch_spared`.
    if (not fav_hit and not watch_spared(game, league, notable)
            and is_blowout(game, league)):
        keep = False

    # Named in `never_drop`, and that is the end of the argument. Last, so it
    # answers after every rule above it rather than being undone by one.
    if never_dropped(game, config):
        keep, protected = True, True
    else:
        protected = False

    # Only a true favourite gets its regional feed; a "follow" team is pinned
    # but stays national-only.
    mine_side = ""
    for side_name in ("home", "away"):
        if any(_matches(game[side_name], f) for f in favorites_for(config, league["key"])):
            mine_side = side_name
            break
    game["my_side"] = mine_side
    stamp_details(game, league, config)
    # Grey is the floor: backing the opponent is no use when ESPN has no
    # colour for them, and a row with no stripe at all reads as a bug.
    tint, backed = _tint(game, sides, pinned, notable, rivals, config, league,
                         rooting_for, rooting_against)
    game["tint"] = tint or RIVAL_GREY
    # Which side the page is backing, for the upset rule to read. The stripe
    # already answers "who am I watching this for"; an upset he was hoping
    # for is the one worth yellow, and this is how the two stay in step.
    game["_backed"] = backed
    # Both a rival and a demoted favourite live in the Highlights block.
    game["highlight"] = bool(rivals) or (demoted and not to_national)         or in_highlight_league
    # Which of the three reasons it is here for. Only the rival keeps a soccer
    # match in Highlights off a Saturday, so the section needs to tell them
    # apart afterwards.
    game["has_rival"] = bool(rivals)
    # `national_teams` sent this one down on purpose -- Atlanta's regular
    # season, the USMNT outside the tournaments it leads the page for. Soccer
    # otherwise keeps its own, so the section needs to know the difference.
    game["_to_national"] = to_national
    game["_league"] = league
    game["tier"] = tier
    game["is_favorite"] = fav_hit
    game["_protected"] = protected
    game["reasons"] = reasons
    return keep, tier, reasons


def _postseason_tag(game):
    """'World Series - Game 1' -> 'World Series'; 'NFC Wild Card Playoffs' -> 'NFC Wild Card'."""
    headline = (game.get("note") or "").strip()
    if not headline:
        return "Playoff"
    headline = headline.split(" - Game ")[0].strip()
    for suffix in (" Playoffs", " Playoff"):
        if headline.endswith(suffix):
            headline = headline[: -len(suffix)]
    return headline


# Whitelisted, not blacklisted: league slugs are unpredictable -- the Premier
# League calls its regular season "2025-26-english-premier-league", which a
# blacklist happily turned into a tag.
KNOCKOUT_WORDS = ("final", "semifinal", "quarterfinal", "round", "playoff",
                  "cup", "knockout", "3rd-place", "third-place")


def _round_tag(game):
    """A readable round name from soccer's season slug, or ''.

    Soccer keeps the round in `season.slug` rather than the note, so a cup
    semi-final has nothing to label itself with unless we build it here.
    """
    slug = (game.get("round") or "").lower()
    if not slug or not any(w in slug for w in KNOCKOUT_WORDS):
        return ""
    # MLS uses "eastern-conference-playoffs---round-one"; the tail is the part
    # worth showing.
    slug = slug.split("---")[-1]
    words = [w for w in slug.replace("-", " ").split() if w]
    words = [w for w in words if w != "proper"]      # "Third Round Proper"
    # Europe's rounds are long; the short forms are what people say.
    joined = " ".join(words)
    if joined in ("round of 16", "round of 32"):
        return "R%s" % joined.rsplit(" ", 1)[1]
    small = ("of", "the", "and")
    pretty = " ".join(
        # The slug arrives lowercased, so an initialism has to be named:
        # "us open round 4" would otherwise come back as "Us Open".
        w.upper() if w in ("mls", "nit", "us")
        else w if (w in small and i) else w.capitalize()
        for i, w in enumerate(words))
    return pretty


# The five sections, in the order they appear. A section with no games is not
# drawn at all.
# Highlights is his own teams; Soccer is the soccer. The first was called
# Main Slate while a separate Highlights shelf existed above it, and that
# shelf is gone.
SECTIONS = ("Highlights", "Soccer", "Football", "Basketball", "National")

# Leagues that say nothing on the detail line. The four he recognises on
# sight earn nothing by it: in the playoffs the round already says what the
# game is, and on an ordinary national-TV night there is nothing to add, so
# the line goes away entirely rather than printing the league back at him.
# TGL is here for the opposite reason -- its teams are called Motor City Golf
# Club and Boston Common Golf, so the names carry the sport themselves and a
# "TGL" underneath is the third time of asking. His call.
QUIET_LEAGUES = ("NFL", "MLB", "NBA", "NHL", "TGL")

# Truly national: watchable without a local package. ESPN's own `national`
# flag cannot be used -- it marks every NHL game (ESPN+ carries all
# out-of-market) and MLB.TV likewise.
# Written the way _flat() leaves them -- lowercase, no spaces -- because that
# is what they are compared against. "apple tv" here would never match.
NATIONAL_TV = frozenset((
    "espn", "espn2", "espnu", "espnews", "abc", "fox", "fs1", "fs2", "cbs",
    "cbssn", "cbssportsnetwork", "nbc", "usanet", "usanetwork", "tnt", "tbs",
    "trutv", "hbomax", "max", "peacock", "appletv", "appletv+", "primevideo",
    "amazonprimevideo", "netflix", "mlbnetwork", "nbatv", "nhlnetwork"))


def on_national_tv(game):
    """Carried by a channel or service anyone can watch."""
    return any(_flat(n) in NATIONAL_TV for n in (game.get("tv") or []))


def _both_power(game, league, wanted):
    """Both sides in a power conference -- each team's own, not the pair's."""
    names = espn.conference_names(league.get("path") or "")
    confs = [names.get(t.get("conference_id"), "") for t in (game["home"], game["away"])]
    return all(any(w.lower() in (c or "").lower() for w in wanted) for c in confs)


# National mixes every sport, so it runs in two halves: the things that are
# an event in themselves, then the ordinary nightly slate. Each half is in
# start-time order; this list only breaks a tie between two games starting the
# same minute, and applies to both halves.
#
# "Soccer" stands for every competition of that sport EXCEPT MLS, which is
# named here in a place of its own. Anything unlisted -- College Hockey -- goes
# last, and only ever against a game starting the same minute.
NATIONAL_SPORT_ORDER = ("Soccer", "College Football", "College Basketball",
                        "NFL", "MLB", "MLS", "NBA", "NHL")

# Labels that sort as themselves rather than as their sport.
NATIONAL_OWN_SLOT = ("MLS", "NFL", "MLB", "NBA", "NHL",
                     "College Football", "College Basketball")

# Who wins a minute in National, in three bands. The college game and any
# bracket lead; college hockey -- the three rivals and nothing else -- comes
# next, ahead of a regular-season professional game or a tennis match, which
# is the rest of what lands here.
NATIONAL_LEADS = ("College Football", "College Basketball")
# The regular-season nights that are the furniture of National rather than a
# reason to read it. The NFL is not among them: there are sixteen of its games
# in a week and every one is worth knowing about.
BACKGROUND_LEAGUES = ("MLB", "NBA", "NHL")

# Competitions that go unnamed, by the section they are in. "" is every
# section. The Premier League is two English club names wherever it appears,
# and college hockey is his own team or a rival in both the places it can
# land -- the line was repeating what the row already said.
QUIET_LABELS = {
    "": ("Premier League",),
    "National": ("College Hockey",),
    "Highlights": ("College Hockey",),
}


def _unnamed(label, section):
    """Whether this competition keeps quiet in this section."""
    return (label in QUIET_LABELS.get("", ())
            or label in QUIET_LABELS.get(section or "", ()))
NATIONAL_SECOND = ("College Hockey",)


def worth_splitting(early, late, config):
    """Whether National's clock gap earns its place today.

    A Sunday whose whole National card is the morning game from London and
    the night game was being cut in two to separate one row from one row.
    The same test the basketball uses: enough rows to divide, and enough on
    each side of the line to be worth drawing.
    """
    rules = (config.get("national_windows") or {}).get("split_when") or {}
    if not rules:
        return True
    if len(early) + len(late) < (rules.get("min_games") or 0):
        return False
    least = rules.get("min_each") or 0
    return len(early) >= least and len(late) >= least


def national_bucket(game, config):
    """Which part of National a game is in: 0 washed, 1 early, 2 late, 3 hockey.

    The clock and nothing else. Mon-Fri the evening starts at six, Sunday at
    one -- the afternoon is the day there -- and Saturday is one card, because
    the day is already cut four ways above it. A start nobody has set yet goes
    late, where it sinks to the foot of the section anyway.
    """
    rules = config.get("national_windows") or {}
    if not rules:
        return 1
    start = game.get("start_local")
    if not start:
        return 2
    # The top of the section, whatever the hour: the washed rows -- his own
    # teams out of the regular season, the highlights that moved here. Asked
    # for on 2026-11-09; they used to sit at the foot.
    if row_washed(game, config):
        return 0
    # The foot, whatever the hour: the college hockey.
    if (game.get("league_label") or "") in NATIONAL_SECOND:
        return 3
    cut = rules.get(start.strftime("%a"), rules.get("default"))
    if not cut:
        return 1
    if undated(game):
        return 2
    minutes = start.hour * 60 + start.minute
    return 1 if minutes < _clock_minutes(cut) else 2


def all_background(games, config):
    """Nothing here but a regular-season night from the pro leagues.

    What decides whether his own teams lead National or follow it: a card of
    ordinary basketball and hockey is the background of an evening, where a
    college game, a bracket or a European tie is something he came to read.
    An empty card counts -- there is nothing in it to read past.
    """
    for game in games:
        if game.get("postseason"):
            return False
        if (game.get("league_label") or "") not in BACKGROUND_LEAGUES:
            return False
    return True


def _national_priority(game):
    label = game.get("league_label") or ""
    if label in NATIONAL_LEADS or game.get("postseason"):
        return 0
    if label in NATIONAL_SECOND:
        return 1
    return 2

# The last word between two games level on everything else -- same card, same
# minute, same sport, neither better ranked. In practice the hockey rivals,
# kicking off together on a Friday night.
# His own, in the order he reads them, and ahead of the sport order: the
# Cavaliers come last although basketball comes before hockey. Kept apart from
# the list below because these cross sports and that one does not.
NATIONAL_OWN_ORDER = ("Detroit Tigers", "Atlanta United", "Detroit Pistons",
                      "Detroit Red Wings", "Cleveland Cavaliers")

NATIONAL_TEAM_ORDER = ("Cornell Big Red", "Michigan State Spartans",
                       "Ohio State Buckeyes", "Notre Dame Fighting Irish")


def is_event_round(game, league):
    """A game that is an event in itself: a postseason game, or a round the
    competition has named as one.

    Soccer carries no postseason flag -- ESPN files the MLS bracket as regular
    season -- so a competition names its own knockouts in `promote_rounds`.
    """
    if game.get("postseason"):
        return True
    rounds = (league or {}).get("promote_rounds") or []
    current = (game.get("round") or "").lower()
    return bool(current) and any(fnmatch.fnmatch(current, r.lower()) for r in rounds)


def finished(game):
    """A game with nothing left to watch, which sinks below the rest."""
    return (game.get("state") or "") == "post"


def _national_sport(game):
    """The name a game sorts under in National."""
    label = game.get("league_label") or ""
    if label in NATIONAL_OWN_SLOT:
        return label
    if ((game.get("_league") or {}).get("sport") or "") == "Soccer":
        return "Soccer"
    return label


def own_team_row(game):
    """One of the teams National is sorted around -- the same five.

    Cornell is a favourite and is not on it: its hockey lands in National too,
    and he reads that section for the Detroit teams and the Cavaliers.
    """
    return _national_own_rank(game) < len(NATIONAL_OWN_ORDER)


def _national_own_rank(game):
    """Where a game sits on NATIONAL_OWN_ORDER, or past the end of it."""
    for i, name in enumerate(NATIONAL_OWN_ORDER):
        if any(_matches(t, name) for t in (game["home"], game["away"])):
            return i
    return len(NATIONAL_OWN_ORDER)


def _national_team_rank(game):
    """Where a game sits on NATIONAL_TEAM_ORDER, or past the end of it."""
    for i, name in enumerate(NATIONAL_TEAM_ORDER):
        if any(_matches(t, name) for t in (game["home"], game["away"])):
            return i
    return len(NATIONAL_TEAM_ORDER)


def national_order(game, config=None):
    """(bucket, done, start, tiebreak) -- the sort key for National.

    Finished games sink, then games with no time yet, and the rest is in
    start order. Everything after the kickoff only separates two games
    starting the same minute: the college game and the brackets, then college
    hockey, then anything that moved here out of Highlights, then the sport,
    then the better-ranked game, then the order he reads his rivals in.
    """
    name = _national_sport(game)
    rank = (NATIONAL_SPORT_ORDER.index(name) if name in NATIONAL_SPORT_ORDER
            else len(NATIONAL_SPORT_ORDER))
    return (national_bucket(game, config or {}),
            finished(game), undated(game), game["start_local"],
            _national_priority(game),
            # His own order before the "came out of Highlights" flag: Atlanta
            # reaches National by being sent there rather than by falling out
            # of Highlights, so it carries no flag, and the flag was putting
            # the Cavaliers above it on a 7:30 they share.
            _national_own_rank(game),
            0 if game.get("highlight") else 1,
            _national_team_rank(game),
            rank, _best_rank(game),
            game.get("league_label") or "")


def _best_rank(game):
    """The best rank in a game -- the lowest number -- or 999 if neither side
    is ranked. ESPN writes 99 for unranked, which is not a rank."""
    ranks = [t.get("rank") for t in (game["home"], game["away"])]
    ranks = [r for r in ranks if isinstance(r, int) and 0 < r < 99]
    return min(ranks) if ranks else 999


def _alphabetical(game):
    """The two names in order, as the last word on a tie."""
    return tuple(sorted((game["home"].get("name") or "",
                         game["away"].get("name") or "")))


def _order_rank(game, config, key):
    """Where a game sits on a named order list. See `_highlight_rank`."""
    return _highlight_rank(game, config, key)


def _highlight_rank(game, config, key="highlight_order"):
    """Where a Highlights game sits against another starting the same minute.

    `highlight_order` is one list read top to bottom, and the first rule the
    game answers to decides: his own teams, in the order he ranks them, then
    the rivals by sport. The answer is a pair -- which rule, then where inside
    it -- so "College Football before College Basketball" and "Ohio State
    before Michigan State" are the same mechanism at two depths.

    A rule naming only teams needs one of them in the game. A rule naming a
    league, a sport, or the postseason holds any game that fits, and one it
    does not name by team sits behind the ones it does: that is what makes
    "Arsenal, then Chelsea, then any other soccer" work.
    """
    league = game.get("_league") or {}
    label = game.get("league_label") or ""
    sport = league.get("sport") or ""
    sides = (game["home"], game["away"])
    for i, rule in enumerate(config.get(key) or []):
        # A team the rule steps aside for, so a later one can have it: the
        # college football group would otherwise swallow every Cornell game
        # on its way past, and Cornell football is meant to sit at the foot of
        # the list rather than among the rivals.
        skip = rule.get("except_teams") or []
        if skip and any(_matches(t, n) for t in sides for n in skip):
            continue
        # Not `postseason` alone: soccer carries no such flag, and a
        # competition names its own knockouts instead.
        wide = False
        if rule.get("postseason"):
            if not is_event_round(game, league):
                continue
            wide = True
        if rule.get("league"):
            if rule["league"] != label:
                continue
            wide = True
        if rule.get("sport"):
            if rule["sport"] != sport:
                continue
            wide = True
        teams = rule.get("teams") or []
        hit = next((j for j, name in enumerate(teams)
                    if any(_matches(t, name) for t in sides)), None)
        if hit is not None:
            return (i, hit)
        # `named_only` turns the league or sport into a filter rather than a
        # net: "Cornell, and only in basketball". Without it that rule caught
        # every college basketball game on its way past and stranded the
        # rivals' own group further down the list.
        if wide and not rule.get("named_only"):
            return (i, len(teams))
    return (99, 0)


def undated(game):
    """A kickoff ESPN has not been told yet. Sorts below every real time."""
    return bool(game.get("time_tbd"))


def sort_key_for(section, config):
    """How one section orders its games.

    The blue-washed rows come first, whenever they start -- they are the
    highlights that moved out of Highlights, and the rows he looks for.
    Then, in each half, finished games sink to the bottom in the order they
    started; the rest is the section's own business.
    """
    inner = _sort_key_for(section, config)
    if section == "National":
        # Its own way: the washed rows are a card of their own at the top.
        return inner
    return lambda g: (not row_washed(g, config),) + tuple(inner(g))


def _sort_key_for(section, config):
    if section == "National":
        return lambda g: national_order(g, config)
    if section == "Highlights":
        return lambda g: (finished(g), undated(g), g["start_local"],
                          _highlight_rank(g, config), _alphabetical(g))
    if section == "Soccer":
        # Its own list, not the Highlights one: a knockout leads the page from
        # Highlights but sits below Arsenal and Chelsea here, where the
        # section is the competition rather than the occasion.
        return lambda g: (finished(g), undated(g), g["start_local"],
                          _order_rank(g, config, "soccer_order"), _alphabetical(g))
    if section in ("Football", "Basketball"):
        # A rival first, whatever the poll says, then the poll, then Cornell,
        # then the names. The rivals read in a different order in each sport,
        # which is why the list is per section.
        rivals = (config.get("tiebreaks") or {}).get(section)
        return lambda g: (finished(g), undated(g), g["start_local"],
                          _order_rank(g, {"x": rivals}, "x"), _best_rank(g),
                          0 if _cornell(g, config) else 1, _alphabetical(g))
    return lambda g: (finished(g), undated(g), g["start_local"], _alphabetical(g))


def _cornell(game, config):
    """A Cornell game, which sits behind the ranking but ahead of the rest."""
    return any(_matches(t, "Cornell") for t in (game["home"], game["away"]))


def split_football(block, config):
    _mark_off_saturday(block, config, "football_windows")
    return split_windows(block, config, "football_windows", "Football")


def split_basketball(block, config):
    # In March the tournament has the main heading to itself, as the playoff
    # does in football: an NIT or Crown game the same day is the rest.
    if any(is_ncaa_tournament(g) and not g.get("_lurk") for g in block):
        for game in block:
            if not is_ncaa_tournament(game):
                game["_various"] = True
    _mark_off_saturday(block, config, "basketball_windows")
    return split_windows(block, config, "basketball_windows", "Basketball")


def split_national(block, config):
    """National's cards, cut by league on the days that ask, or None.

    Christmas is the NFL and the NBA running side by side all day, so there
    the league says more than the clock. The gap alone says it: one National
    heading, as ever. None on any other day, or with only one of the leagues
    playing, and the page cuts it by the clock as usual. A game from a league
    the day does not name gets a last card rather than being lost.
    """
    start = block[0].get("start_local") if block else None
    by_date = (config.get("national_windows") or {}).get("by_league") or {}
    leagues = by_date.get(start.strftime("%m-%d")) if start else None
    if not leagues:
        return None
    groups = [[g for g in block if g.get("league_label") == name]
              for name in leagues]
    groups = [g for g in groups if g]
    if len(groups) < 2:
        return None
    # One card each, so a final sinks past the evening's games too: the block
    # arrives sorted by the clock's halves, which mean nothing here. Washed
    # rows still lead, the order the live script keeps.
    for games in groups:
        games.sort(key=lambda g: (not row_washed(g, config),)
                   + tuple(national_order(g, config)[1:]))
    rest = [g for g in block if g.get("league_label") not in leagues]
    return groups + ([rest] if rest else [])


def _mark_off_saturday(block, config, key):
    """Off a Saturday, cut the card into the ranked games and the rest.

    A February Tuesday is fourteen to eighteen games and basketball IS the
    page; a Monday is two. So the split is asked for by size rather than by
    the day: enough games to be worth dividing, and enough on each side of
    the line to be worth drawing. The tip-offs cluster too tightly for the
    clock to divide them -- six o'clock would leave one side empty.
    """
    rules = (config.get(key) or {}).get("off_saturday_split") or {}
    if not rules or not block:
        return
    start = block[0].get("start_local")
    if not start or start.weekday() == SATURDAY:
        return
    # Counted on the rows a reader can see. The hidden upset-watch rows are
    # all ranked favourites, so counting them could make a "Ranked" half of
    # nothing but hidden rows -- which hides, leaving "Basketball | Various"
    # standing alone over the whole card (12/22).
    shown = [g for g in block if not g.get("_lurk")]
    if len(shown) < (rules.get("min_games") or 0):
        return
    rest = [g for g in block
            if not (g.get("postseason")
                    or any(t.get("rank") for t in (g["home"], g["away"])))]
    seen_rest = [g for g in rest if not g.get("_lurk")]
    least = rules.get("min_each") or 0
    if len(seen_rest) < least or len(shown) - len(seen_rest) < least:
        return
    for game in rest:
        game["_various"] = True


def split_windows(block, config, key, plain):
    """[(heading, games)] -- one section, cut into start-time windows.

    One entry unless the named block says otherwise, so a month outside the
    season, or a config without it, behaves exactly as before. The games and
    their order are untouched: this only decides where the headings fall.

    A start ESPN has not set yet belongs in no window and says so, rather than
    being filed under a time nobody chose. On a Saturday still a fortnight out
    that can be the whole card.

    Football and basketball want different cuts of the day -- three windows
    against two, a season against the whole year -- but the cutting is the
    same, so they share it and differ only in what the config says.
    """
    rules = config.get(key) or {}
    groups = rules.get("groups") or []
    # Lifted out before anything else, and kept out of the windows: these are
    # here because they are football rather than because of when they start,
    # and a kickoff window is the wrong thing to file them under.
    whole = list(block)
    various = [g for g in block if g.get("_various")]
    if various:
        block = [g for g in block if not g.get("_various")]
    tail = [("%s | Various" % plain, various)] if various else []

    def done(groups):
        """Every exit goes through here, so the heading is named once."""
        # With a VARIOUS group beside it, the plain heading is doing two jobs:
        # naming the sport and saying which half this is. Asked for per sport,
        # because only the basketball splits often enough to need it: the
        # football does so once a season, on a Saturday still far enough out
        # to have no kickoff times, and the windows replace it a few days
        # later anyway.
        if rules.get("ranked_title") and tail and len(groups) == 1                 and groups[0][0] == plain:
            groups = [("%s | Ranked" % plain, groups[0][1])]
        # VARIOUS says "the rest", and needs something beside it to be the
        # rest of. Alone -- a weekday of nothing but minor bowls, or beside
        # headings whose rows are all hidden upset-watch ones -- it is simply
        # the sport.
        # The hidden rows join it rather than keep a heading of their own,
        # so one that is revealed does not bring a second "Football" with it.
        if tail and not any(any(not g.get("_lurk") for g in rows)
                            for _, rows in groups):
            return [(plain, whole)]
        return groups + tail

    if not block or not groups:
        return done([(plain, block)] if block else [])
    months = rules.get("months") or []
    if months and block[0]["start_local"].month not in months:
        return done([(plain, block)])
    # College football kickoffs are set about two Mondays out, so the times
    # only reach ESPN around twelve days before. Splitting a day further off
    # than that sorts a card that is almost entirely TBD into windows nobody
    # has chosen yet, which says less than one heading does. Inside the window
    # it splits; outside it, the ordinary sort still puts the known times
    # first and the TBDs behind them.
    ahead = rules.get("split_within_days")
    if ahead is not None:
        when = block[0]["start_local"]
        today = datetime.datetime.now(when.tzinfo).date()
        if (when.date() - today).days > ahead:
            return done([(plain, block)])
    # Saturday is the only day with enough football to be worth sorting into
    # windows; a Thursday night game under a "Primetime" heading of its own
    # says less than one plain heading does.
    if rules.get("days") and not _on_day(block[0], rules["days"]):
        return done([(plain, block)])

    buckets = [[] for _ in groups]
    undecided = []
    for game in block:
        if undated(game):
            undecided.append(game)
            continue
        minutes = game["start_local"].hour * 60 + game["start_local"].minute
        for slot, group in zip(buckets, groups):
            start = group.get("from")
            end = group.get("before")
            if start is not None and minutes < _clock_minutes(start):
                continue
            if end is not None and minutes >= _clock_minutes(end):
                continue
            slot.append(game)
            break
        else:
            undecided.append(game)

    out = [(group.get("title") or plain, games)
           for group, games in zip(groups, buckets) if games]
    if undecided:
        out.append((rules.get("tbd_title") or (plain + " - Time TBD"), undecided))
    return done(out or [(plain, block)])


def bracket_heading(title, games):
    """The bracket's own name, for a heading with nothing else under it.

    "Football" over four playoff games is "College Football Playoff", and
    "Basketball | Afternoon" in March is "NCAA Tournament | Afternoon" (asked
    2027-01-01). Applied last, after the sections are in order, because the
    splitting and Saturday's running order both go by the sport's name.
    """
    sport, bar, window = title.partition(" | ")
    test, name = {"Football": (is_cfp, "College Football Playoff"),
                  "Basketball": (is_ncaa_tournament, "NCAA Tournament"),
                  }.get(sport, (None, ""))
    if not test or not games or not all(test(g) for g in games):
        return title
    # "Ranked" only ever meant "not Various"; the bracket says so already.
    return name if window in ("", "Ranked") else name + bar + window


def window_titles(config):
    """Every heading the splitters can produce, for the renderer to spot.

    Both sports' windows are wrapped and numbered together, so a finished one
    sinks past the rest whichever sport it belongs to.
    """
    titles = set()
    for key in ("football_windows", "basketball_windows"):
        rules = config.get(key) or {}
        titles |= {g.get("title") for g in (rules.get("groups") or []) if g.get("title")}
        if rules.get("tbd_title"):
            titles.add(rules["tbd_title"])
    # A March Saturday's windows carry the tournament's name instead.
    titles |= {t.replace("Basketball", "NCAA Tournament", 1) for t in titles
               if t.startswith("Basketball | ")}
    return titles


def _event_name(game):
    """"Fort Myers Tip-Off - Beach Division" -> "Fort Myers Tip-Off".

    The bracket is a detail about a detail. The article goes too: "The
    Greenbrier Tip-Off" is the Greenbrier Tip-Off, and ESPN files that one
    both ways, so stripping it also stops the same event counting twice.
    """
    name = (game.get("note") or "").split(" - ")[0].strip()
    return name[4:].strip() if name[:4].lower() == "the " else name


def _event_draw(game):
    """"Fort Myers Tip-Off - Beach Division" -> "Beach Division".

    Named apart from `is_event_round`, soccer's knockout test, which this has
    nothing to do with.

    Whatever ESPN files after the dash: a round on the closing day, a bracket
    or a division before it. Printed with the event rather than dropped, so a
    row says which half of the draw it is and how far in.
    """
    parts = (game.get("note") or "").split(" - ", 1)
    return parts[1].strip() if len(parts) > 1 else ""


# A multi-team event is played off in one sitting: Monday, Tuesday, Wednesday,
# or with one day's rest in the middle. Two games more than this far apart are
# two occasions, whatever the sponsor calls them.
MTE_GAP = 2


# ESPN fills a side it does not know yet with one of these. They are not
# teams, and counted as teams they are a draw all by themselves.
UNDECIDED = ("tbd", "tba", "")


# How many rounds the winners' path has, by the size of the field: four teams
# is semis and a final, sixteen is four rounds. The losers' half is not
# counted and does not need to be -- Qtrs and Semis only mean anything to a
# team still winning, and nobody wants to read "Eleventh Place".
DRAW_SHAPES = {4: 2, 8: 3, 16: 4}

# What a round's name may grow to before it stops being worth the room. The
# detail line has about 172px on a phone, which is a little over thirty
# characters; this is the slack beyond that a once-a-year title may take.
ROUND_WIDTH = 40

# What to call a round by how many are left after it, the final included.
ROUND_BY_DEPTH = {1: "Final", 2: "Semis", 3: "Qtrs", 4: "First"}

# What ESPN writes after the dash when it is naming half a draw rather than a
# round. Two of these run side by side and each is its own bracket.
DIVISION_WORDS = ("bracket", "division", "series")

# A round, as opposed to half a draw. An event that names one of these has a
# bracket in it somewhere, whatever shape the rest of it is.
ROUND_WORDS = ("championship", "final", "semi", "quarter", "consolation",
               "place", "title")


def _division_of(game):
    """"Fort Myers Tip-Off - Palms Division" -> "Palms Division", else "".

    The word has to be the last one. "Championship Bracket" is half a draw;
    "Bracket Final" is a round in one, and reading it as a division would file
    the Players Era's last two games under a heading of their own.
    """
    head = _event_draw(game).split(" - ")[0].strip()
    last = head.lower().split()[-1] if head else ""
    return head if last in DIVISION_WORDS else ""


def _names_a_round(game):
    """Whether ESPN's suffix names a round rather than a division."""
    parts = [p.strip() for p in _event_draw(game).split(" - ") if p.strip()]
    if parts and _division_of(game):
        parts = parts[1:]
    text = " ".join(parts).lower()
    return any(word in text for word in ROUND_WORDS)


def _draw_depth(games):
    """How many rounds the winners' path has here, or None if it is no draw.

    The field has to halve cleanly -- 4, 8 or 16 -- and nobody may play more
    games than the path is long, which is what a round robin does: the
    Lafayette Classic is four teams playing three each, and three is one more
    than a four-team draw can hold.

    Beyond that it needs one sign of a real bracket, because a fixture list
    can halve cleanly by accident. Either somebody has actually reached the
    final, or ESPN names a round somewhere in it. The Texas Legends Classic
    is eight teams playing two games apiece: it fits the field and it fits
    the limit, and it has no final and no round named in it, so it is eight
    teams playing twice rather than a draw.
    """
    field = {n for game in games for n in _named_sides(game)}
    depth = DRAW_SHAPES.get(len(field))
    if not depth:
        return None
    played = collections.Counter()
    for game in games:
        for team in _named_sides(game):
            played[team] += 1
    if played and max(played.values()) > depth:
        return None
    # Somebody has reached the final, so the path is real and has been walked.
    if max(played.values(), default=0) == depth:
        return depth
    # Or the draw is the right size for the field even though the later rounds
    # are still TBD, which is how every one of these looks before it starts:
    # four teams and four games is a semi-final, a final and the third-place
    # game beside it.
    if len(games) == len(field) * depth // 2:
        return depth
    # Or ESPN names a round in it, which is what carries the Players Era 16 --
    # two eight-team draws and a championship, twenty-five games, a shape no
    # arithmetic recognises.
    return depth if any(_names_a_round(game) for game in games) else None


def _named_sides(game):
    """The two teams, where ESPN knows who they are yet."""
    out = []
    for side in ("home", "away"):
        name = ((game.get(side) or {}).get("name") or "").strip()
        if name and name.lower() not in UNDECIDED:
            out.append(name)
    return out


def bracket_rounds(slates, brackets):
    """{game id: "Semis"} -- the round, worked out from the draw itself.

    ESPN does not publish one. Over six weeks of this season it puts a round
    after the dash on 16% of the games in a bracket, and the word "semifinal"
    appears nowhere at all: it goes from silence straight to "Championship".
    But the fixture list knows. Every game of an event is in hand, so the
    field, each team's place in the order and who is still unbeaten are all
    there to be counted.

    Only where the shape is certain. `DRAW_SHAPES` is the test, and a round
    robin fails it rather than being guessed at.

    Reported from the end backwards, because that is what a reader wants: the
    last round is the Final, the one before it the Semis. A team that has
    already lost is in the consolation half and gets "Con" rather than a guess
    at which placing it is playing for.
    """
    rounds = {}
    groups = collections.defaultdict(list)
    for games in slates:
        for game in games:
            if game.get("id") not in brackets or not game.get("start_local"):
                continue
            town = (game.get("venue_city") or game.get("venue") or "").strip().lower()
            groups[(_event_name(game), _division_of(game), town)].append(game)

    for games in groups.values():
        games.sort(key=lambda g: g["start_local"])
        depth = _draw_depth(games)
        if not depth:
            continue
        played = collections.Counter()
        beaten = set()
        for game in games:
            sides = _named_sides(game)
            if len(sides) != 2:
                continue
            step = max(played[t] for t in sides) + 1
            for team in sides:
                played[team] += 1
            if any(t in beaten for t in sides):
                label = "Con"
            else:
                label = ROUND_BY_DEPTH.get(depth - step + 1, "")
            if label:
                rounds[game.get("id")] = label
            # Only a finished game can put a team in the consolation half.
            winner = result_of(game)
            if winner in ("home", "away"):
                loser = "away" if winner == "home" else "home"
                name = ((game.get(loser) or {}).get("name") or "").strip()
                if name:
                    beaten.add(name)
    return rounds


def bracket_games(slates):
    """The ids of the games that sit inside a bracket.

    A bracket is a draw: somebody's opponent is not known until an earlier
    game has been played. A round robin is not one, whatever it calls itself
    -- the Lafayette Classic is four teams playing three games each, every
    pairing fixed in advance, and it takes its town like any other sponsored
    afternoon.

    Two ways to tell, and an event needs one of them.

    **Its shape.** `DRAW_SHAPES` wants a field of 4, 8 or 16 with every team
    playing exactly log2 of that many games: four playing two, eight playing
    three. That is a bracket with its placement games and nothing else is.

    **Or ESPN names a round in it.** The Players Era 16 is twenty-three games
    and no tidy shape, but a Championship and a Third Place Game are in there,
    and an event with a final has a draw behind it.

    Read per event, per half of the draw, per town, and per sitting -- no more
    than `MTE_GAP` days between games, because the Bad Boy Mowers Series is
    twelve games from November to December with Indiana in three of them, and
    counted loosely a television series reads as a tournament.
    """
    by_site = collections.defaultdict(list)
    seen = set()
    for games in slates:
        for game in games:
            # A late game comes back on two UTC dates, and counted twice it
            # looks like a team playing itself into the second round.
            ident = game.get("id")
            if ident is None or ident in seen:
                continue
            seen.add(ident)
            name = _event_name(game)
            if name and game.get("start_local"):
                town = (game.get("venue_city") or game.get("venue") or "").strip().lower()
                by_site[(name, _division_of(game), town)].append(game)

    inside = set()

    def settle(run):
        if not run:
            return
        if _draw_depth(run) or any(_names_a_round(game) for game in run):
            inside.update(game.get("id") for game in run)

    for here in by_site.values():
        here.sort(key=lambda g: g["start_local"])
        run, previous = [], None
        for game in here:
            day = game["start_local"].date()
            if previous is not None and (day - previous).days > MTE_GAP:
                settle(run)                      # a different occasion
                run = []
            previous = day
            run.append(game)
        settle(run)
    return inside


def _round_label(game, config):
    """The round to print beside an event's name, or "".

    ESPN's own word first, shortened -- "Seventh Place Game" is forty pixels
    of a phone's detail line and "7th" is nine. A division in front of it goes
    ("Mayan Division - Championship" is a Final, and which half of the draw it
    was does not survive the trip to a 375px screen). Where ESPN says nothing,
    the round worked out from the draw's own shape stands in. Where neither
    has anything and ESPN named only a division, the division is still better
    than silence.
    """
    short = config.get("round_names") or {}
    parts = [p.strip() for p in _event_draw(game).split(" - ") if p.strip()]
    if len(parts) > 1 and any(w in parts[0].lower() for w in DIVISION_WORDS):
        parts = parts[1:]
    tail = " - ".join(parts)
    if tail and not any(w in tail.lower() for w in DIVISION_WORDS):
        return short.get(tail, tail)
    return game.get("_round") or short.get(tail, tail)


def mark_shared_events(games, brackets, rounds=None):
    """Flag the games whose event earns its name on the row.

    `brackets` is the id set from `bracket_games`, which is the whole of the
    test: this game sits in a draw somebody plays twice in. A shared name was
    the old test and it was the wrong one -- the ACC/SEC Men's Challenge puts
    eleven games on eleven campuses under one title, and a row in Chapel Hill
    wants the town.
    """
    for game in games:
        game["_event_shared"] = game.get("id") in brackets
        game["_round"] = (rounds or {}).get(game.get("id"), "")


def join_soccer_section(buckets, config):
    """Atlanta joins the soccer when there is a soccer section to join.

    Its own section every night would be one row; among his teams at the foot
    of National it reads as one of them, which is what it is. But on a night
    the soccer is already on the page it belongs with the soccer.
    """
    names = (config.get("saturday_layout") or {}).get("join_soccer") or []
    if not names or not buckets.get("Soccer"):
        return
    moving = [g for g in buckets.get("National") or []
              if any(_matches(t, n) for t in (g["home"], g["away"]) for n in names)]
    for game in moving:
        buckets["National"].remove(game)
        game["_section"] = "Soccer"
        buckets["Soccer"].append(game)


def sink_finished_soccer(groups):
    """Put the soccer last once every match in it is over.

    It kicks off in the morning and is finished before the evening starts, so
    by the time there is anything else to read it is a section of results
    sitting above a section of games.
    """
    done = [g for g in groups
            if g[0] == "Soccer" and g[1] and all(finished(x) for x in g[1])]
    if not done:
        return groups
    return [g for g in groups if g not in done] + done


def order_sections(groups, config):
    """Saturday's running order, when both sports have windows.

    Football and basketball alternate rather than running one after the other
    -- the afternoon basketball belongs with the afternoon, not behind the
    night's football. Only the window headings move; Main Slate, Soccer and
    National keep the places they already had, and each moved heading lands in
    a slot one of them had vacated.
    """
    order = (config.get("saturday_layout") or {}).get("section_order") or []
    if not order or not groups:
        return groups
    first = next((g[1][0] for g in groups if g[1]), None)
    if not saturday_split(config, first):
        return groups
    rank = {title: i for i, title in enumerate(order)}
    slots = [i for i, g in enumerate(groups) if g[0] in rank]
    if len(slots) < 2:
        return groups
    movable = sorted((groups[i] for i in slots), key=lambda g: rank[g[0]])
    out = list(groups)
    for slot, group in zip(slots, movable):
        out[slot] = group
    return out


SATURDAY = 5


def saturday_split(config, game=None):
    """The Saturday layout, or '' when it does not apply.

    Saturday already reads differently -- the football splits into its kickoff
    windows and fills the page -- and Highlights on that day was a shelf of
    unrelated sports sitting above the section each one belonged in. So on a
    Saturday Highlights keeps only the soccer and everything else goes to the
    section it would have had, carrying its wash with it.
    """
    rules = config.get("saturday_layout") or {}
    if not rules:
        return {}
    if game is not None:
        start = game.get("start_local")
        if not start or start.weekday() != SATURDAY:
            return {}
    return rules


def moved_from_highlights(game, config):
    """A game that used to sit in Highlights and now goes to its own sport.

    Highlights was a shelf above the sections each of its games belonged in:
    the Tigers over the baseball, a rival's basketball over the basketball.
    Everything on it now goes where its sport goes and keeps the wash, so it
    still reads as a highlight without needing a section to say so. Soccer is
    the exception -- it has nowhere else to be, so it keeps the section and
    the section takes its name.
    """
    if not game.get("highlight"):
        return False
    return ((game.get("_league") or {}).get("sport") or "") != "Soccer"


def row_washed(game, config):
    """Whether this row is drawn on the Highlights wash.

    A game that moved out of Highlights keeps the wash, so it still reads as
    one in the section it landed in. The soccer section gives it up -- a whole
    section of blue says nothing -- except for the few he is watching for, and
    Atlanta carries it into National so it sits with his own teams.
    """
    rules = config.get("saturday_layout") or {}
    if not rules:
        return False
    # Highlights has its own wash and the blue would paint over it. Spurs
    # against Chelsea is the case worth naming: a favourite carries
    # `highlight` because the rival is in the game.
    if game.get("_section") == "Highlights":
        return False
    if moved_from_highlights(game, config):
        return True
    if ((game.get("_league") or {}).get("sport") or "") != "Soccer":
        return False
    return any(_matches(t, n) for t in (game["home"], game["away"])
               for n in (rules.get("wash_teams") or []))


QUIET_BLOCKERS = "quiet_night"


def drop_crowded_national(games, config):
    """Take the national-TV pro games off a night with something better on.

    A Tuesday on TNT earns its place by being the only thing on. Once there is
    college football, college basketball, any NFL game or a playoff anywhere,
    it is the fifth thing on the page and nobody is watching it. Measured over
    a year: 346 of these games, 39 of them on a night with nothing competing.

    European soccer never counts as competition -- it is finished by the time
    these start, and most of it is not something he would sit down for either.
    His own teams are untouched: they are never in this tier.

    Judged across the whole day at once, which is why it is a pass over the
    kept list rather than a rule inside `evaluate`.
    """
    rules = config.get(QUIET_BLOCKERS) or {}
    blockers = rules.get("blocked_by") or []
    if not blockers or not games:
        return games, []
    busy = False
    for game in games:
        if rules.get("postseason_blocks") and game.get("postseason"):
            busy = True
            break
        if any(_blocks(game, b) for b in blockers):
            busy = True
            break
    if not busy:
        return games, []
    # A row that has already been on the page through a game is not taken off
    # it again, whatever else the night turned out to hold.
    dropped = [g for g in games
               if _only_on_national_tv(g) and not g.get("_pinned")]
    if not dropped:
        return games, []
    keep = [g for g in games if g not in dropped]
    return keep, dropped


def _blocks(game, blocker):
    """Whether this game is the better thing on.

    A blocker may name a window as well as a league, which is how the NFL
    blocks on its own nights without Christmas afternoon counting: three games
    on Netflix and FOX on a Friday are not the reason nobody is watching the
    basketball, and the basketball that day is the whole point of the day.
    """
    if (game.get("league_label") or "") != blocker.get("league"):
        return False
    if blocker.get("days") and not _on_day(game, blocker["days"]):
        return False
    floor = blocker.get("from")
    if floor is not None:
        start = game.get("start_local")
        if not start:
            return False
        if start.hour * 60 + start.minute < _clock_minutes(floor):
            return False
    return True


def _only_on_national_tv(game):
    """Kept for the broadcast alone -- no team here he follows, no bracket."""
    league = game.get("_league") or {}
    if not league.get("quiet_night_only"):
        return False
    if game.get("postseason") or game.get("tier") != "interest":
        return False
    return "national tv" in (game.get("reasons") or [])


def section_of(game, config):
    """Which of the five a game belongs to.

    Main Slate and Highlights are decided by tier, exactly as before. The rest
    is by sport, with the college split turning on whether a game is ranked --
    except in the postseason, where the bracket decides instead.
    """
    if game.get("tier") == "favorite":
        return "Highlights"
    # All of it, not just the matches with a name in them: a Champions League
    # night is the soccer section, and a tie reading as a National row among
    # the basketball said nothing about what it was. The exceptions are the
    # ones sent down by name.
    if ((game.get("_league") or {}).get("sport") or "") == "Soccer"             and not game.get("_to_national"):
        return "Soccer"
    # Sent down by name. The branch above has always done this for the soccer;
    # for a team in any other sport the sport-shaped rules below answered
    # first, so `national_teams` was read and then quietly ignored -- which is
    # why Cornell's football sat in the Football section with the Power Four
    # for a season, where an Ivy League Saturday is the smallest thing on the
    # page. It goes to National, with the college hockey.
    if game.get("_to_national"):
        return "National"
    if game.get("highlight"):
        if not moved_from_highlights(game, config):
            return "Soccer"
        # The rivals join the football, in whichever kickoff window they
        # belong to -- ranked or not, which the ordinary college rule would
        # have decided for them. Everything else goes to National's top half,
        # above the nightly slate rather than in it.
        label = game.get("league_label") or ""
        if label == "College Football":
            # A rival's bowl goes with the other bowls, under Various, unless
            # it is the playoff. The wash it keeps is what sorts it to the top
            # of that list (`sort_key_for`).
            if game.get("postseason") and not is_cfp(game):
                game["_various"] = True
            return "Football"
        if label == "College Basketball":
            return "Basketball"
        return "National"

    label = game.get("league_label") or ""
    league = game.get("_league") or {}
    ranked = any(t.get("rank") for t in (game["home"], game["away"]))

    if label == "College Football":
        # Every bowl, as with every regular-season game: it is football and it
        # goes with the football. The filler used to go to National, which put
        # one game below the whole page on a December afternoon. Only the
        # playoff takes the main heading; every other bowl -- ranked, Power
        # Four, whoever -- goes under Football | Various (asked 2026-12-16).
        if game.get("postseason"):
            if not is_cfp(game):
                game["_various"] = True
            return "Football"
        if ranked:
            return "Football"
        # The unranked games are still football. One of them sitting in
        # National below the football and the basketball was the oddest row
        # on a Friday night. They keep their own heading instead, on Saturday
        # and on any other day the card is big enough to divide.
        if saturday_split(config, game):
            game["_various"] = True
        return "Football"
    # The NFL used to lead the Football section on a Sunday, which made the
    # heading mean two different things depending on the month. It is National
    # now, every week of the year, and Football is the college game.
    if label == "NFL":
        return "National"
    if label == "College Basketball":
        # Saturday takes the lot. The windows are the point of that day, and a
        # card split by tip-off says more than one split by who the pollsters
        # like -- which on a winter Saturday was leaving National twenty rows
        # long and the basketball section nearly empty.
        if saturday_split(config, game):
            # The windows are for the games worth planning a day around; the
            # rest is still basketball and still wanted, under its own
            # heading rather than filed under a tip-off time.
            if not (game.get("postseason") or ranked):
                game["_various"] = True
            return "Basketball"
        # Basketball is basketball, whatever the poll says. It used to split,
        # the ranked games to their own section and the rest down among the
        # hockey and the NBA, and reading a Tuesday meant looking in two
        # places for the same sport.
        return "Basketball"
    return "National"


def is_cfp(game):
    return "college football playoff" in (game.get("note") or "").lower()


def is_ncaa_tournament(game):
    """The men's basketball bracket, and not the NIT or the Crown."""
    return "ncaa men's basketball championship" in (game.get("note") or "").lower()


def bowl_in_blue(game, config):
    """A bowl with a Big Ten team in it, whose network is printed in blue.

    Never a playoff game, which has a heading of its own: Kyle's call,
    2027-01-01, after seeing the quarterfinals in blue. Each side's own
    conference is asked, because `game["conference"]` is the two joined
    together.
    """
    if (game.get("league_label") or "") != "College Football":
        return False
    if not game.get("postseason") or "bowl" not in (game.get("note") or "").lower():
        return False
    if is_cfp(game):
        return False
    wanted = config.get("bowl_blue_conferences") or []
    league = game.get("_league") or {}
    return any(_conference_of(league, game[side]) in wanted
               for side in ("home", "away"))


def is_fbs(game, league):
    """Either side in the top division. The FCS bracket is not wanted."""
    ids = fbs_team_ids(league)
    if not ids:
        return _feed_says_top(game, league)
    return any(str(t.get("id")) in ids for t in (game["home"], game["away"]))


def both_top_division(game, league):
    """BOTH sides in the top division -- a real fixture, not an exhibition.

    November is full of Division II visitors, and they are invisible to every
    other rule: nobody prices them, so the blowout filter has no line to read,
    and the host is usually from a conference worth keeping. The division is
    the only honest signal, and it is one the host's own list carries.
    """
    ids = fbs_team_ids(league)
    if not ids:
        return _feed_says_top(game, league)
    # A side still to be decided -- "TBD", id -2, a playoff quarterfinal
    # waiting on the first round -- is on no list, and must not count against
    # the game: the Fiesta Bowl quarterfinal was dropped for it.
    return all(str(t.get("id")) in ids or _undecided(t) for t in (game["home"], game["away"]))


def _undecided(team):
    """A placeholder side ESPN has not filled in yet."""
    return str(team.get("id") or "").startswith("-") or (team.get("name") or "") in ("TBD", "TBA")


_fbs_cache = {}
# The last list that arrived, committed with the history so a build whose
# fetch fails still has one. The Actions runner keeps no cache between runs.
_DIVISION_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "output", "history")


def _feed_says_top(game, league):
    """With no division list at all, the feed is the next-best witness.

    College football is fetched twice, FBS (groups=80) and then FCS
    (groups=81), and a game keeps the first feed that carried it. So a game
    only the FCS feed knows has no FBS side: off the page -- the FCS bracket,
    the Celebration Bowl. FBS against FCS still passes, as it always has with
    no list. A league without labelled feeds (basketball) is not judged.
    """
    if not league.get("params_variants"):
        return True
    return (game.get("source") or "") != "FCS"


def fbs_team_ids(league):
    """Team ids in college football's top division, from the core API.

    The teams endpoint ignores ?groups=, so this is the only way to ask.
    """
    spec = league.get("top_division")
    if not spec:
        return set()
    key = spec.get("group")
    if key in _fbs_cache:
        return _fbs_cache[key]
    data = espn._get("%s/%s/leagues/%s/seasons/%s/types/2/groups/%s/teams"
                     % (espn.CORE, spec["sport"], spec["league"],
                        spec.get("season", 2025), key),
                     {"limit": 500}, cache_key="division-%s-%s" % (spec["league"], key),
                     max_age_min=60 * 24 * 30)
    ids = {(item.get("$ref") or "").rsplit("/", 1)[-1].split("?")[0]
           for item in (data or {}).get("items") or []}
    ids.discard("")
    saved = os.path.join(_DIVISION_DIR, "division-%s-%s.json" % (spec["league"], key))
    if ids:
        # Kept for the day the fetch fails. Written only when it changes, so
        # the history commit does not churn.
        try:
            old = set(json.load(open(saved)))
        except (OSError, ValueError):
            old = None
        if old != ids:
            try:
                with open(saved, "w") as fh:
                    json.dump(sorted(ids), fh)
            except OSError:
                pass
    else:
        try:
            ids = set(json.load(open(saved)))
            print("    division list unavailable; using the saved one (%d teams)" % len(ids))
        except (OSError, ValueError):
            ids = set()
    _fbs_cache[key] = ids
    return ids


def _unsponsored(label, config):
    """"Union Home Mortgage Gasparilla Bowl" -> "Gasparilla Bowl".

    A list rather than a rule, because the sponsor is sometimes the whole
    name: nobody calls the Pop-Tarts Bowl anything else, and the Cure Bowl
    is a charity, not a brand bolted on the front. `bowl_sponsors` names the
    ones to take off, wherever they sit -- in front of a bowl, or inside a
    playoff title, where "at the Chick-fil-A Peach Bowl" is a mouthful for a
    row that has two team names to fit as well.
    """
    for name in config.get("bowl_sponsors") or []:
        pattern = re.compile(r"(?:^|(?<=\s))%s\s+" % re.escape(name), re.I)
        label = pattern.sub("", label, count=1)
    # "...National Championship Presented by AT&T" is the same noise with a
    # preposition in front of it. ESPN also files it as "Pres. by".
    label = re.split(r"\s+pres(?:ented|\.)?\s+by\s+", label, maxsplit=1, flags=re.I)[0]
    # "CFP Semifinal at the Sugar Bowl" is a sentence; the bowl is an aside
    # and reads as one. And a round does not need the word Game after it.
    label = re.sub(r"\s+at the\s+(.+)$", r" (\1)", label.strip())
    label = re.sub(r"\s+Game$", "", label)
    # The Cotton Bowl Classic is the Cotton Bowl once it is in brackets after
    # a round name, and those four characters are the ones that wrap a phone.
    # Same for the Rose Bowl Game, whose Game the line above cannot reach.
    label = re.sub(r"\bBowl (?:Classic|Game)\b", "Bowl", label)
    return label.strip()


def _spell_out(label, config):
    """Numerals and league shorthand written the way people say them."""
    for short, full in (config.get("round_spellings") or {}).items():
        if label == short:
            return full
        if label.endswith(" " + short):          # "East 1st Round"
            return label[: -len(short)] + full
        if label.startswith(short + " "):
            return full + label[len(short):]
    return label


def round_label(game, config=None, league=None):
    """The round, shown beside the matchup: 'Second Round', 'World Series'."""
    reasons = game.get("reasons") or []
    explicit = [r.split(":", 1)[1] for r in reasons if r.startswith("round:")]
    if explicit:
        label = explicit[0]
    elif "postseason" in reasons:
        label = _postseason_tag(game)
    else:
        label = _round_tag(game)
    # Per-league wording: MLS calls its bracket "Playoffs Round One", and its
    # showpiece "MLS Cup Final" rather than plain "MLS Cup".
    for pattern, wording in ((league or {}).get("round_overrides") or {}).items():
        if fnmatch.fnmatch((game.get("round") or "").lower(), pattern.lower()):
            label = wording.replace("{round}", label)
            break
    if config:
        label = _unsponsored(_spell_out(label, config), config)
        # A final is somewhere, and the somewhere is the other half of what
        # it is: "CFP National Championship (Las Vegas)". Only when the title
        # has no bracket already -- a semi-final names its bowl instead -- and
        # only on neutral ground, where the venue is news rather than a team's
        # own address.
        if (game.get("neutral") and "(" not in label
                and re.search(r"\bchampionship\b|\bfinal$", label, re.I)):
            town = _where(game, config)
            longer = "%s (%s)" % (label, town)
            # Only where it fits. The NCAA hockey championship already runs to
            # 39 characters before anything is added to it, and "(Washington)"
            # takes it to 52 on a line that has about 33.
            if (town and town.lower() not in label.lower()
                    and len(longer) <= ROUND_WIDTH):
                label = longer

    leg = leg_of(game)
    if label and leg:
        return "%s - %s" % (label, leg)
    return label or leg


def leg_of(game):
    """'1st Leg' / '2nd Leg' for a two-legged European tie, else ''."""
    headline = (game.get("note") or "")
    for leg in ("1st Leg", "2nd Leg"):
        if headline.startswith(leg):
            return leg
    return ""


def _series_short(summary):
    """'LAD lead series 2-1' -> 'LAD 2-1'; 'Series tied 1-1' -> 'Tied 1-1'.

    Who first, the way it is said out loud: the score on its own says nothing
    until you know whose it is.
    """
    if not summary:
        return ""
    score = re.search(r"(\d+)-(\d+)", summary)
    if not score:
        return ""
    if "tied" in summary.lower():
        return "Tied %s" % score.group(0)
    who = re.match(r"^([A-Z][A-Za-z]{1,4})\b", summary.strip())
    return "%s %s" % (who.group(1), score.group(0)) if who else score.group(0)


HOCKEY_REGIONS = ("Worcester", "Sioux Falls", "Allentown", "Fort Wayne",
                  "Toledo", "Providence", "Manchester", "Bridgeport",
                  "Springfield", "Loveland", "Albany", "Grand Rapids")


def _hockey_round(text):
    """'NCAA Men's Hockey Championship - Worcester Regional Semifinal' is a
    mouthful, and the host city says nothing. -> 'NCAA Hockey - Regional
    Semifinal'."""
    if "Hockey Championship" not in text and "Hockey National Championship" not in text:
        return text
    tail = text.split(" - ", 1)[1] if " - " in text else "National Championship"
    for city in HOCKEY_REGIONS:
        tail = tail.replace(city + " ", "")
    return "NCAA Hockey - %s" % tail


def competition_label(game):
    """The competition a soccer row names on its own detail line, or ''.

    A second answer to the same question `label_for` asks, because a club row
    reaches the line by a different route: the competition is prepended to
    whatever round the row already carries, which is how "Carabao Cup Second
    Round" reads. The section still decides -- in National the Premier League
    is two English club names and says nothing.
    """
    label = game.get("league_label") or ""
    if _unnamed(label, game.get("_section") or ""):
        return ""
    return label


# The college labels, for the rules that treat the three the same way.
COLLEGE_LABELS = ("College Football", "College Basketball", "College Hockey")


def _where(game, config=None):
    """The place a neutral game names: a college town, an arena otherwise.

    A neutral college game is really saying "this is being played somewhere
    odd", and the town carries that where the building does not -- nobody can
    place the Rock Hill Sports & Event Center, everybody can place Rock Hill.

    An event's name beats both, but only where there is a bracket to name --
    somebody playing twice, which `bracket_events` is the test for. A game at
    the Players Era is there for the Players Era; an ACC/SEC Men's Challenge
    tie in Chapel Hill is a home game with a title on it, and the US Hockey
    Hall of Fame Game is one night in Cedar Park. Those take the town.

    Where the name is shown the round goes with it: which half of the draw
    and how far in is the whole of what a bracket has to say, and "Fort Myers
    Tip-Off" on three different days running says none of it.

    A real tournament never reaches here: a named round becomes the caption
    and the location is dropped, which is why this needs no test for one.
    """
    place = game.get("venue_city") or game.get("venue") or ""
    if (game.get("league_label") or "") not in COLLEGE_LABELS:
        # The town, like everywhere else -- Munich says more than FC Bayern
        # Munich Stadium, and Mexico City more than Estadio Banorte. London is
        # the exception the NFL makes for itself: three games a year in two
        # buildings, and which one it is in is the only thing the row has left
        # to say. Tennis has no town in the payload and falls through to the
        # venue, which is where it keeps "New York, USA".
        if place in ((config or {}).get("stadium_cities") or []):
            return game.get("venue") or place
        return ((config or {}).get("city_names") or {}).get(place, place)
    # A town nobody can place is no better than the arena it was standing in
    # for. `city_names` in config.json trades it for whatever a reader would
    # actually recognise: the metropolis it is a suburb of, the state, the
    # country, or now and then the building itself.
    place = ((config or {}).get("city_names") or {}).get(place, place)
    event = _event_name(game)
    # ESPN files the Beanpot as "Beanpot Tournament" on semi-final night and
    # "Beanpot - Championship" a week later. `event_names` settles that, and
    # anything else whose filed name is not the one to print.
    event = ((config or {}).get("event_names") or {}).get(event, event)
    # A handful of events are worth their name without a bracket to earn it --
    # the Beanpot is a real draw whose two rounds are a week apart, and the
    # Lake Tahoe Classic beats "Nevada" on any screen. Named in config rather
    # than guessed at, because the test that would catch them catches the US
    # Hockey Hall of Fame Game too, and that one wants Austin.
    always = (config or {}).get("always_name_events") or []
    # And a few are not worth it however the tests read. The Acrisure Series
    # is twenty-eight teams at one arena over six days with a championship
    # bolted on the end; the championship makes it pass for a draw, and the
    # twenty-three games of pool play in front of it are a fixture list with
    # a sponsor on it. Palm Springs says more about any of them.
    if event in ((config or {}).get("never_name_events") or []):
        return place
    if not (event and (game.get("_event_shared") or event in always)):
        return place
    draw = _round_label(game, config)
    shown = "%s - %s" % (event, draw) if draw else event
    # The town, for a screen too narrow for the event's name. The round
    # survives the swap: it is the half worth keeping.
    game["_where_alt"] = (shown, "%s - %s" % (place, draw) if draw else place)
    return shown


def label_for(game, section):
    """The competition named on the detail line, or "".

    College hockey always says so, and everything in National does -- that
    section mixes every sport, so a row that does not name itself is a guess.
    The four he knows on sight are the exception, and say nothing at all.
    """
    label = game.get("league_label") or ""
    if not label:
        return ""
    if not (section == "National" or label == "College Hockey"):
        return ""
    if _unnamed(label, section):
        return ""
    if label in QUIET_LEAGUES:
        # A playoff game already names its round, and a national-TV night has
        # nothing to say beyond the two teams.
        return ""
    return label


def series_text(game):
    """'(ATL 1-0)' for a postseason game, or '' when there is no score yet.

    Before a series starts ESPN says "Series starts 10/3", which carries no
    score and so yields nothing -- the row still gets an empty slot to fill,
    because the summary gains a score the moment the first game ends.
    """
    if not game.get("postseason"):
        return ""
    short = _series_short(game.get("series"))
    return "(%s)" % short if short else ""


def detail_of(game, config=None, league=None):
    """The single line under a matchup.

    Everything about the state of a tie belongs together rather than split
    across two lines: "World Series Gm 3 (LAD 2-1)".
    """
    headline = game.get("note") or ""
    lead = round_label(game, config, league)
    if " - Game " in headline:
        # ESPN spells out "Game 7 If Necessary". The words cost more width
        # than they carry -- an asterisk says the same thing, and on a phone
        # the round already fills the line.
        tail = headline.split(" - Game ", 1)[1].strip()
        maybe = re.sub(r"\s*if\s+necessary\s*$", "", tail, flags=re.I)
        if maybe != tail:
            tail = maybe + "*"
        lead = ("%s Game %s" % (lead, tail)).strip()
    # ESPN also files a regular-season head-to-head under `series`, which read
    # as "(CLE 4-3)" on an ordinary November game -- indistinguishable from a
    # playoff series.
    series = _series_short(game.get("series")) if game.get("postseason") else ""
    if series:
        lead = ("%s (%s)" % (lead, series)).strip()

    if game.get("decider"):
        lead = ("%s (%s)" % (lead, game["decider"])).strip()

    lead = _hockey_round(lead)

    # The competition, where the section does not already say it. Skipped when
    # the round names itself -- "College Hockey NCAA Hockey - Regional Final"
    # is nobody's idea of a caption.
    named = label_for(game, game.get("_section") or "")
    if named and not (lead.startswith("NCAA") or lead.startswith("CFP")
                      or lead.lower().startswith(named.split(" - ")[0].lower())):
        lead = ("%s · %s" % (named, lead)) if lead else named

    parts = [lead]
    # A named round already says where you are; a bowl game does not also need
    # the stadium, nor a regional final its arena.
    if game.get("neutral") and game.get("venue") and not lead:
        parts.append(_where(game, config))
    return " · ".join(p for p in parts if p)

