"""The Big Ten hockey table, read from College Hockey Inc.

ESPN cannot supply this one. Its standings carry no conference record and no
conference points for college hockey at all -- nought of sixty-two rows have
either -- and its fixture list is incomplete besides: of the twenty-eight Big
Ten conference games played by 8 December 2026 it held twenty-three, missing
games for four of the seven teams. A table derived from it would have been
wrong for most of the conference, quietly.

So this reads the table rather than computing one. College Hockey Inc prints
the conference record, the points, and the overtime and shootout columns that
produce them, and states the rule it uses: three points for a regulation win,
two for an overtime or shootout win, one for an overtime or shootout loss,
nought for a regulation loss. Its figures agree exactly with bigten.org and
College Hockey News, which is the strongest confirmation available.

Nothing here is computed from the numbers, so there is no arithmetic of ours
to be wrong. Every failure is silent and returns {}, and the caller falls back
to the table it wrote down last time -- or, failing that, to the record, which
is what the page showed before any of this existed. A scrape that cannot be
trusted shows nothing rather than something.
"""
import os
import re
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")

URL = "https://collegehockeyinc.com/conferences/big-ten/standings27.php"

# The conference block comes first on the row, so the first column of each
# name is the conference one and the repeats later are the overall figures.
WANTED = ("GP", "PTS", "W", "L", "T")


def _cells(row):
    out = []
    for cell in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S | re.I):
        text = re.sub(r"<[^>]+>", " ", cell)
        text = text.replace("&nbsp;", " ").replace("&amp;", "&")
        out.append(" ".join(text.split()))
    return out


def parse(html):
    """[{team, place, record, points}] in table order, or [] if unreadable.

    The header row is read rather than assumed: a column added to the page
    moves the data without moving this. If the five columns it needs are not
    all there, the page is not the page this expects and nothing is returned.

    The printed rank is deliberately ignored. The page leaves it blank for a
    team level with the one above -- Ohio State and Penn State both show an
    empty cell -- so the place is counted from the points instead, which also
    gets the shared ordinal the rest of the page uses: Michigan State and Ohio
    State on nine are both fourth, and Minnesota and Penn State are both
    sixth.
    """
    table = next((t for t in re.findall(r"<table.*?</table>", html, re.S | re.I)
                  if "PTS" in t), None)
    if not table:
        return []
    rows = [_cells(r) for r in re.findall(r"<tr.*?</tr>", table, re.S | re.I)]
    header = next((r for r in rows if "PTS" in r and "GP" in r), None)
    if not header:
        return []
    where = {}
    for name in WANTED:
        if name not in header:
            return []
        where[name] = header.index(name)       # the conference one, being first
    width = max(where.values())

    read = []
    for row in rows:
        if row is header or len(row) <= width or not row[1].strip():
            continue
        try:
            points = int(row[where["PTS"]])
            record = "%d-%d-%d" % (int(row[where["W"]]), int(row[where["L"]]),
                                   int(row[where["T"]]))
        except ValueError:
            continue                            # a heading, not a team
        read.append({"team": row[1].strip(), "record": record, "points": points})

    # Seven teams is what this conference is. Anything else means the page has
    # changed in a way not worth guessing at, and nothing is better than a
    # table that is quietly short of a side.
    if len(read) != 7:
        return []
    for row in read:
        ahead = sum(1 for o in read if o["points"] > row["points"])
        level = sum(1 for o in read if o["points"] == row["points"])
        row["place"] = (ahead + 1, level > 1)
    return read


def table(max_age_min=180, url=URL):
    """The Big Ten table, or [] -- cached on disk like every other source."""
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "b1g-hockey.html")
    fresh = (os.path.exists(path)
             and time.time() - os.path.getmtime(path) < max_age_min * 60)
    if fresh:
        try:
            with open(path, encoding="utf-8") as fh:
                return parse(fh.read())
        except OSError:
            pass
    try:
        reply = requests.get(url, headers={"User-Agent": "sports-daily/1.0"},
                             timeout=30)
        reply.raise_for_status()
    except requests.RequestException as problem:
        print("  ! Big Ten hockey standings unavailable: %s" % str(problem)[:70])
        return []
    rows = parse(reply.text)
    if rows:
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(reply.text)
        except OSError:
            pass
    else:
        print("  ! Big Ten hockey standings did not parse; leaving them alone")
    return rows
