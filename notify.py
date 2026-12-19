"""Pushover alerts for games worth turning on, sent while they are happening.

    python notify.py              check live games; send what is due
    python notify.py --dry-run    print instead of sending

Run every few minutes by the Notify workflow, which cron-job.org starts
(GitHub's own schedule runs hours late for this account). The rules live in
config.json under `notify`. Each game alerts at most once; what has been sent
is kept in a small state file the workflow carries between runs.

Credentials come from the environment, PUSHOVER_TOKEN and PUSHOVER_USER --
GitHub secrets, never config.json. Without them this prints instead.
"""

import argparse
import datetime
import json
import os
import sys
from zoneinfo import ZoneInfo

import requests

import espn
import filters
import sports_daily

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state", "notify.json")
PUSHOVER = "https://api.pushover.net/1/messages.json"


def _mine(game, config):
    """A game with one of his own teams in it -- never alerted."""
    teams = [t for key, names in (config.get("favorites") or {}).items()
             if not key.startswith("_") and isinstance(names, list) for t in names]
    return any(filters._matches(side, name)
               for side in (game["home"], game["away"]) for name in teams)


def _score(game, side):
    try:
        return int(game[side].get("score"))
    except (TypeError, ValueError):
        return None


def _name(team):
    rank = ("No. %d " % team["rank"]) if team.get("rank") else ""
    return rank + (team.get("label") or team.get("name") or "")


# Length of a period in seconds, for the clock at a break: the end of the
# third quarter reads as the start of the fourth, "4Q 15:00".
PERIOD_SECONDS = {"college-football": 900, "mens-college-basketball": 1200}
PERIOD_MARK = {"college-football": "Q", "mens-college-basketball": "H"}


def _when(game, key):
    """'4Q 15:00', '2H 9:30', 'OT 3:12' -- the game time, as he writes it."""
    period = game.get("period") or 0
    clock = game.get("clock")
    regular = 4 if key == "college-football" else 2
    if game.get("period_over"):
        period, clock = period + 1, PERIOD_SECONDS.get(key, 0)
    label = ("%d%s" % (period, PERIOD_MARK.get(key, ""))) if period <= regular \
        else ("OT" if period == regular + 1 else "%dOT" % (period - regular))
    # College football overtime has no clock: just "OT", "2OT".
    if not isinstance(clock, (int, float)) or (key == "college-football" and period > regular):
        return label
    clock = int(clock)
    return "%s %d:%02d" % (label, clock // 60, clock % 60)


def _minute(game):
    """'72'' -- ESPN's own minute, stoppage time included, else the clock."""
    detail = (game.get("status_detail") or "").strip()
    if detail.endswith("'"):
        return detail
    clock = game.get("clock")
    return ("%d'" % (int(clock) // 60)) if isinstance(clock, (int, float)) else "live"


def college_alert(game, league, config, kept):
    """(title, message) for a ranked favourite in trouble, or None."""
    rules = (config.get("notify") or {}).get("college") or {}
    point = rules.get(league["key"])
    if not point or game.get("state") != "in" or game.get("called_off"):
        return None
    note = game.get("note") or ""
    if any(skip.lower() in note.lower() for skip in rules.get("skip_notes") or []):
        return None
    if filters.is_exhibition(game):
        return None
    if not filters._reached(game, point):
        return None
    favourite = filters.upset_side(game, config)
    if not favourite or not filters.upset_happening(game, favourite, config):
        return None
    # Two lines, as he asked: the matchup, then what and when.
    title = "%s at %s" % (_name(game["away"]), _name(game["home"]))
    return title, "Close Game - %s" % _when(game, league["key"])


def _minute_reached(game, minute):
    period = game.get("period") or 0
    clock = game.get("clock")
    if period > 2:
        return True     # extra time
    return period == 2 and isinstance(clock, (int, float)) and clock >= minute * 60


def soccer_alert(game, league, config):
    """(title, message) for a big side in trouble late on, or None."""
    rules = (config.get("notify") or {}).get("soccer") or {}
    key = league["key"]
    if game.get("state") != "in" or game.get("called_off"):
        return None
    if not _minute_reached(game, rules.get("minute") or 70):
        return None
    home, away = _score(game, "home"), _score(game, "away")
    if home is None or away is None:
        return None
    sides = ("home", "away")

    def margin(side):
        """Goals ahead, from this side's point of view."""
        return (home - away) if side == "home" else (away - home)

    def named(names):
        return [s for s in sides if any(filters._matches(game[s], n) for n in names)]

    title = "%s vs %s" % (game["home"].get("label") or game["home"]["name"],
                          game["away"].get("label") or game["away"]["name"])
    line = "Close Game - %s" % _minute(game)
    # Arsenal or Chelsea held or behind, against anyone but each other.
    rivals = named(rules.get("rivals") or [])
    if key in (rules.get("rival_leagues") or []) and len(rivals) == 1 \
            and margin(rivals[0]) <= 0:
        return title, line
    # Big Six against the rest, the rest level or ahead.
    big = named(rules.get("big_six") or [])
    if key in (rules.get("big_six_leagues") or []) and len(big) == 1 \
            and margin(big[0]) <= 0:
        return title, line
    # An English side held or behind in a Champions League knockout.
    if key in (rules.get("english_leagues") or []) \
            and (game.get("round") or "") in (rules.get("english_rounds") or []):
        pool = espn.club_ids_in("soccer/eng.1")
        english = [s for s in sides if str(game[s].get("id") or "") in pool]
        if len(english) == 1 and margin(english[0]) <= 0:
            return title, line
    return None


def check(config, today, tz):
    """[(game_id, title, message)] due now."""
    block = config.get("notify") or {}
    college = set(k for k in (block.get("college") or {}) if not k.startswith("_")
                  and isinstance(block["college"][k], dict))
    soccer = block.get("soccer") or {}
    soccer_keys = set((soccer.get("big_six_leagues") or []) + (soccer.get("rival_leagues") or [])
                      + (soccer.get("english_leagues") or []))
    due = []
    for league in config.get("leagues", []):
        if not league.get("enabled", True):
            continue
        key = league["key"]
        if key not in college and key not in soccer_keys:
            continue
        # Yesterday too: a late tip-off is still going after midnight.
        games = []
        for day in (today - datetime.timedelta(1), today):
            games += espn.games_for(league, day.strftime("%Y%m%d"), tz, cache_minutes=1)
        for game in games:
            if game.get("state") != "in" or _mine(game, config):
                continue
            if key in college:
                # Cheap tests first: evaluate can ask for odds.
                if not any(t.get("rank") for t in (game["home"], game["away"])):
                    continue
                point = block["college"][key]
                if not filters._reached(game, point):
                    continue
                kept = filters.evaluate(game, league, config)[0]
                alert = college_alert(game, league, config, kept)
            else:
                if not _minute_reached(game, soccer.get("minute") or 70):
                    continue
                filters.evaluate(game, league, config)   # stamps the labels
                alert = soccer_alert(game, league, config)
            if alert:
                due.append((str(game.get("id")),) + alert)
    return due


def send(title, message, url):
    token, user = os.environ.get("PUSHOVER_TOKEN"), os.environ.get("PUSHOVER_USER")
    if not token or not user:
        print("  (no credentials) %s -- %s" % (title, message.replace("\n", " ")))
        return True
    resp = requests.post(PUSHOVER, data={"token": token, "user": user, "title": title,
                                         "message": message, "url": url,
                                         "url_title": "Sports Daily"}, timeout=20)
    if resp.status_code != 200:
        print("  pushover %d: %s" % (resp.status_code, resp.text[:200]))
        return False
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--state", default=STATE)
    args = parser.parse_args()

    config = sports_daily.load_config()
    block = config.get("notify") or {}
    if not block.get("enabled"):
        print("notify is switched off")
        return
    tz = ZoneInfo(config.get("timezone") or "America/New_York")
    today = datetime.datetime.now(tz).date()

    try:
        with open(args.state) as fh:
            sent = json.load(fh)
    except (OSError, ValueError):
        sent = {}
    # A week is plenty: a game id is never live again after that.
    cutoff = (today - datetime.timedelta(7)).isoformat()
    sent = {k: v for k, v in sent.items() if v >= cutoff}

    changed = False
    for game_id, title, message in check(config, today, tz):
        if game_id in sent:
            continue
        print("alert: %s -- %s" % (title, message.replace("\n", " ")))
        if args.dry_run:
            continue
        if send(title, message, block.get("page_url") or ""):
            sent[game_id] = today.isoformat()
            changed = True

    if changed:
        os.makedirs(os.path.dirname(args.state), exist_ok=True)
        with open(args.state, "w") as fh:
            json.dump(sent, fh, indent=1, sort_keys=True)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as fh:
            fh.write("changed=%s\n" % ("true" if changed else "false"))


if __name__ == "__main__":
    sys.exit(main())
