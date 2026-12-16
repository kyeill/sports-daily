"""Build the installable web app: a fortnight in one page, plus PWA plumbing.

    python site.py                 -> output/site/
    python site.py --days 8

--days counts from today, and yesterday is always added in front of it, so
--days 15 builds 16 tabs. The app still opens on today.

One HTML file holds every day, with a day picker that toggles between them.
No fetch, no JSON round trip: once the page is open, switching days is instant
and works offline, which is most of what a service worker would otherwise have
to arrange.
"""

import argparse
import json
import os
import struct
import zlib
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import espn
import race
import render
import sheets
import sports_daily

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "output", "site")

BG = (0x16, 0x16, 0x1A)
FG = (0xE0, 0x83, 0x4F)


def _flips(config):
    """Where the page reads and writes his stripe flips, or {} if nowhere.

    Both values go into the public page, and both are safe there. The sheet id
    is already in this repo and the sheet is readable by link -- that is how
    the build reads the rooting list in the first place. The endpoint can do
    exactly one thing and refuses to do it without a token, which is never in
    the page, the repo or this file: he pastes it into each device once.
    """
    return config.get("flips_sheet") or {}

APP_CSS = """
.days {
  position: sticky; top: 0; z-index: 5; display: flex; gap: 6px;
  overflow-x: auto; padding: 10px 0 12px; margin: 0 0 18px;
  background: var(--bg); border-bottom: 1px solid var(--line);
  -webkit-overflow-scrolling: touch; scrollbar-width: none;
}
.days::-webkit-scrollbar { display: none; }
.days button {
  flex: 0 0 auto; font: inherit; font-size: 13px; line-height: 1.15;
  padding: 7px 11px; border-radius: 9px; cursor: pointer; text-align: center;
  background: var(--card); color: var(--ink); border: 1px solid var(--line);
}
.days button b { display: block; font-size: 15px; font-weight: 600; }
.days button small { color: var(--muted); font-size: 11px; }
.days button[aria-current="true"] {
  background: var(--accent); border-color: var(--accent); color: #fff;
}
.days button[aria-current="true"] small { color: rgba(255,255,255,.85); }
/* On a phone the bar is a scroller and the last tab is reached by swiping.
   On a desktop there is no swipe to suggest, so a tab half off the edge just
   looks broken, and a tab on a second row looks worse.

   The strip has to hold 16 tabs in 860px. They are not all the same width:
   "Nov 7" measures 43.2px and "Nov 10" 48.6px, so the bar grows through the
   month as the single-digit days fall off the front of it. Sized for the
   worst case instead of for today -- all 16 two-digit, which happens from the
   10th of any month -- that is 876px at the old 8px padding, and it wrapped
   on 2026-11-08. At 7px padding and a 5px gap the same 16 come to 829px, so
   there is 31px in hand. `flex-wrap` stays as the net if the day count ever
   grows. */
@media (min-width: 769px) {
  .days { flex-wrap: wrap; overflow-x: visible; gap: 5px; }
  .days button { padding: 7px 7px; }
}
.day { display: none; }
.day.on { display: block; }
.day > h1 { font-size: 22px; margin: 0 0 2px; }
"""

APP_JS = """
(function () {
  // The day this page was built for, in the timezone it prints times in.
  var BUILT = '%%BUILT%%';
  var bar = document.getElementById('days');
  var days = Array.prototype.slice.call(document.querySelectorAll('.day'));
  // A detail line is one line, always. A row with shorter forms of it
  // (data-alts, e.g. an event's town for its name) takes the first that fits
  // on this screen; CSS cuts whatever still does not. Only visible lines can
  // be measured -- a hidden tab or row has no width -- so this runs again
  // whenever something comes into view.
  function fitNotes() {
    Array.prototype.forEach.call(document.querySelectorAll('.s-note[data-alts]'),
      function (el) {
        if (el.offsetParent === null) { return; }
        if (el.dataset.full === undefined) { el.dataset.full = el.innerHTML; }
        var alts = [];
        try { alts = JSON.parse(el.dataset.alts) || []; } catch (e) {}
        el.innerHTML = el.dataset.full;
        for (var i = 0; i < alts.length && el.scrollWidth > el.clientWidth; i++) {
          el.textContent = alts[i];
        }
      });
    // A pro team carrying a line drops its nickname -- "Columbus Blue Jackets
    // (-1.5)" to "Columbus (-1.5)", a club to its short name, "Brighton (+130
    // ML)" -- only where the two would otherwise take
    // two lines: on a phone, where a long name wraps rather than being cut.
    // Measured against the name's own first line, so the font is the one on
    // screen. Without a line (it goes when the game ends) the name comes back.
    var phone = window.matchMedia && window.matchMedia('(max-width: 640px)').matches;
    Array.prototype.forEach.call(document.querySelectorAll('.t[data-short]'),
      function (t) {
        if (t.dataset.full === undefined) { t.dataset.full = t.textContent; }
        t.textContent = t.dataset.full;
        var cell = t.parentNode;
        if (!phone || !cell || cell.offsetParent === null
            || !cell.querySelector('.s-spread')) { return; }
        var first = t.getClientRects()[0];
        var tall = cell.getBoundingClientRect().height;
        if (first && tall > first.height * 1.5) {
          t.textContent = t.dataset.short;
          // On the narrowest phones -- 90px for "Brighton (+130 ML)" -- even
          // the short form takes two lines. It stays if that is still fewer
          // than the full name took ("Brighton & / Hove / Albion"), and goes
          // back if it bought nothing.
          if (cell.getBoundingClientRect().height >= tall) { t.textContent = t.dataset.full; }
        }
      });
  }
  var fitTimer = null;
  window.addEventListener('resize', function () {
    clearTimeout(fitTimer);
    fitTimer = setTimeout(fitNotes, 150);
  });
  // Measured before the webfont lands, the line describes the fallback font.
  if (document.fonts && document.fonts.ready) { document.fonts.ready.then(fitNotes); }

  function show(id) {
    days.forEach(function (d) { d.classList.toggle('on', d.id === id); });
    Array.prototype.forEach.call(bar.children, function (b) {
      b.setAttribute('aria-current', b.dataset.day === id ? 'true' : 'false');
    });
    try { localStorage.setItem('day', id); } catch (e) {}
    window.scrollTo(0, 0);
    fitNotes();
  }
  bar.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (b) { show(b.dataset.day); }
  });
  // Deliberately not restoring the stored day: opening the app should always
  // land on today, which is the whole point of it. Today is no longer the
  // first panel -- yesterday sits ahead of it -- so it is asked for by name.
  // The real day first, the build's day second: a page built yesterday still
  // has today in it, and opening on the stale day is what "it is not synced"
  // looks like from the sofa.
  var start_id = 'd' + localDay();
  var opening = document.getElementById(start_id)
      || document.getElementById('d' + BUILT)
      || document.querySelector('.day');
  if (localDay() !== BUILT) {
    // The build wrote "Today" onto its own tab. Move the word to the tab that
    // is actually today, and give the build's day its weekday back.
    var mine = bar.querySelector('button[data-day="d' + localDay() + '"] b');
    var theirs = bar.querySelector('button[data-day="d' + BUILT + '"] b');
    if (mine && theirs) {
      theirs.textContent = new Date(BUILT + 'T12:00:00')
        .toLocaleDateString(undefined, { weekday: 'short' });
      mine.textContent = 'Today';
    }
  }
  if (opening) {
    show(opening.id);
    var here = bar.querySelector('button[data-day="' + opening.id + '"]');
    // Yesterday is off to the left; bring today into view without moving the
    // page itself.
    if (here && here.scrollIntoView) {
      here.scrollIntoView({ inline: 'center', block: 'nearest' });
      window.scrollTo(0, 0);
    }
  }
  // Swipe between days. Only horizontal gestures count, so a normal vertical
  // scroll never changes the day by accident.
  var x0 = null, y0 = null;
  document.addEventListener('touchstart', function (e) {
    if (e.touches.length !== 1) { x0 = null; return; }
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
  }, { passive: true });
  document.addEventListener('touchend', function (e) {
    if (x0 === null) { return; }
    var dx = e.changedTouches[0].clientX - x0;
    var dy = e.changedTouches[0].clientY - y0;
    x0 = null;
    if (Math.abs(dx) < 60 || Math.abs(dx) < Math.abs(dy) * 1.5) { return; }
    var ids = days.map(function (d) { return d.id; });
    var at = ids.indexOf(document.querySelector('.day.on').id);
    var next = at + (dx < 0 ? 1 : -1);
    if (next >= 0 && next < ids.length) {
      show(ids[next]);
      var btn = bar.children[next];
      if (btn && btn.scrollIntoView) {
        btn.scrollIntoView({ inline: 'center', block: 'nearest' });
      }
    }
  }, { passive: true });

  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  }

  // An installed app resumed from the home screen does not reload -- it shows
  // whatever it last rendered, for days, however fresh the server is. So when
  // it comes back into view, reload if the page was built for another day or
  // has simply been sitting a while. BUILT is the day this page was made, in
  // the same timezone the page prints its times in.
  var seen = Date.now();
  function localDay() {
    var now = new Date();
    return new Date(now.getTime() - now.getTimezoneOffset() * 60000)
      .toISOString().slice(0, 10);
  }
  function stale() {
    return localDay() !== BUILT || (Date.now() - seen) > 30 * 60 * 1000;
  }
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'hidden') { seen = Date.now(); return; }
    // reload(true) is long gone; a plain reload still revalidates, and the
    // service worker is network-first, so this fetches the current build.
    if (stale()) { location.reload(); }
  });
  // A desktop tab restored from the back/forward cache fires no
  // visibilitychange, so it needs its own hook -- same problem, same test.
  window.addEventListener('pageshow', function (e) {
    if (e.persisted && stale()) { location.reload(); }
  });

  // ---- flipping a stripe by hand -----------------------------------------
  // The rules get who he is rooting for right nearly always, and when they do
  // not it is for one game on one night -- a reason too particular to write a
  // rule around. So: press and hold a row for a couple of seconds and the stripe
  // goes to the other team. Hold it again to put it back.
  //
  // The orange follows, which is the point of it. `data-fav` is the side whose
  // defeat would be an upset and `data-backs` is the side the page is backing;
  // the build compares them to decide `data-upset`, and so does this, so a
  // flipped row never shows a stripe on one team and calls the other an upset
  // victim. That disagreement is the bug this whole pairing exists to prevent.
  //
  // Kept in localStorage, so it lives on the device and outlasts every
  // rebuild -- the key is ESPN's game id, which does not change. Nothing is
  // sent anywhere, and nothing about it reaches the build: this is his page on
  // his phone disagreeing with his own rules, which is exactly what he asked
  // for. It does mean a flip made on the phone is not on the desktop.
  var FLIPS = 'tints';
  var HOLD_MS = 2000;   // his call: three felt long with a thumb held still
  // Where the flips are shared. Empty strings mean no sheet is set up, and
  // everything below quietly does nothing -- the page works exactly as it did
  // when a flip lived on one device only.
  var FLIP_SHEET = '%%FLIPSHEET%%';
  var FLIP_TAB = '%%FLIPTAB%%';
  var FLIP_URL = '%%FLIPURL%%';
  var FLIPKEY = 'flipkey';
  var flips = {};
  try { flips = JSON.parse(localStorage.getItem(FLIPS) || '{}') || {}; } catch (e) { flips = {}; }
  // A game drops out of the window after a fortnight and its flip is dead
  // weight; ninety days is long enough that nothing is lost and short enough
  // that the store does not grow for ever.
  (function () {
    var cutoff = Date.now() - 90 * 86400 * 1000, dropped = false;
    Object.keys(flips).forEach(function (id) {
      if (!flips[id] || !(flips[id].at > cutoff)) { delete flips[id]; dropped = true; }
    });
    if (dropped) { saveFlips(); }
  })();

  function saveFlips() {
    try { localStorage.setItem(FLIPS, JSON.stringify(flips)); } catch (e) {}
  }

  // Who the row is backing right now: his flip if there is one, else the
  // build's answer.
  function backing(row) {
    var flip = flips[row.dataset.game];
    // A flip with no side is him having taken one back OFF, which is a thing
    // that has to be written down rather than forgotten: the other device
    // still remembers the flip, and only something newer can tell it not to.
    // Here it means the same as never having flipped -- the build's answer.
    if (flip && flip.side) { return flip.side; }
    return row.dataset.backs || '';
  }

  // Paint a row to match whoever it is backing. Called on load for the
  // flipped ones and after every flip; a row with no flip is already right
  // from the build and is never touched.
  function paintRow(row) {
    var side = backing(row);
    var colour = side ? (row.dataset['tint' + (side === 'home' ? 'Home' : 'Away')] || '') : '';
    if (colour) {
      row.style.setProperty('--tint', '#' + colour);
      row.classList.add('tinted');
    } else {
      // Back to automatic. The build's own stripe goes back exactly as it
      // was -- which for two rivals meeting is a grey belonging to neither
      // side, so it has to be restored rather than recomputed.
      var built = row.dataset.builtTint || '';
      if (built) { row.style.setProperty('--tint', '#' + built); }
      else { row.style.removeProperty('--tint'); row.classList.remove('tinted'); }
    }
    // The orange, recomputed the way the build computes it.
    var fav = row.dataset.fav || '';
    if (fav && fav !== side) { row.dataset.upset = fav; }
    else { delete row.dataset.upset; }
  }

  // The next side in the cycle. A row the build already colours has one other
  // side to offer and then goes back to automatic. A grey row -- two rivals,
  // or nothing worth colouring -- has no side yet, so it offers the top team
  // first, then the bottom one, then automatic again.
  function nextSide(row) {
    var now = backing(row);
    var built = row.dataset.backs || '';
    if (built) { return now === built ? (built === 'home' ? 'away' : 'home') : built; }
    if (!now) { return 'away'; }
    return now === 'away' ? 'home' : null;
  }

  function flipRow(row) {
    var side = nextSide(row);
    var back = (side === null || side === (row.dataset.backs || ''));
    var entry = { side: back ? '' : side, at: Date.now() };
    flips[row.dataset.game] = entry;
    saveFlips();
    pushFlip(row.dataset.game, entry, rowLabel(row));
    paintRow(row);
    remood(row);
    // A game in progress needs the period to judge how close is close, and
    // that is not kept -- so the next poll settles those, brought forward to
    // now rather than waited for.
    if (row.dataset.state === 'in') { refresh(); }
    // A short buzz where the hardware has one: the only confirmation that
    // does not put something on the page.
    if (navigator.vibrate) { try { navigator.vibrate(18); } catch (e) {} }
  }

  // The score's colour, worked out again after a flip. Only the upset half of
  // it depends on who the page is backing -- a rival's result and his own do
  // not -- so the rest is recomputed exactly as the poll does it, in the same
  // order, from the state last remembered.
  function remood(row) {
    var st = remembered[row.dataset.game];
    if (!st || st.state !== 'post') { return; }
    var scores = { home: st.home, away: st.away };
    st.mood = row.dataset.derby ? 'bad'
      : upsetHappening(row, scores, 'post', 0) ? 'good'
      : moodFor(row, scores, st.settled);
    applyState(row, st);
    remember(row.dataset.game, st);
  }

  var held = null, holdTimer = null, holdAt = null, flipped = 0;

  function endHold() {
    if (holdTimer) { clearTimeout(holdTimer); holdTimer = null; }
    if (held) {
      held.classList.remove('holding');
      held.style.removeProperty('--hold');
      held.style.removeProperty('--hold-for');
    }
    held = null; holdAt = null;
  }

  function startHold(row, x, y) {
    endHold();
    // No colours in the page at all (`show_colors` off) means nothing to
    // flip, so the press should do nothing rather than store a preference
    // that can never show.
    if (!row || !row.dataset.game || !row.dataset.tintHome) { return; }
    var side = nextSide(row);
    var colour = side ? (row.dataset['tint' + (side === 'home' ? 'Home' : 'Away')] || '') : '';
    held = row; holdAt = { x: x, y: y };
    // What the stripe is about to become, climbing the left edge. Going back
    // to automatic on a grey row has no colour to show, so the plain ink
    // stands in -- something has to move, or the hold looks dead.
    row.style.setProperty('--hold', colour ? '#' + colour : 'var(--ink)');
    // The fill is told how long it has, so the bar and the timer are one
    // number rather than two that have to be kept in step.
    row.style.setProperty('--hold-for', (HOLD_MS / 1000) + 's');
    row.classList.add('holding');
    holdTimer = setTimeout(function () {
      var target = held;
      endHold();
      if (target) { flipped = Date.now(); flipRow(target); }
    }, HOLD_MS);
  }

  document.addEventListener('pointerdown', function (e) {
    // Left button or a finger. A right-click is somebody after the context
    // menu, and the middle button is nobody.
    if (e.button !== undefined && e.button !== 0) { return; }
    var row = e.target.closest ? e.target.closest('.row') : null;
    if (row) { startHold(row, e.clientX, e.clientY); }
  }, { passive: true });

  // Any real movement is a scroll or a swipe between days, not a press. Ten
  // pixels is slack for a thumb that cannot hold perfectly still for three
  // seconds without being asked to.
  document.addEventListener('pointermove', function (e) {
    if (!held || !holdAt) { return; }
    if (Math.abs(e.clientX - holdAt.x) > 10 || Math.abs(e.clientY - holdAt.y) > 10) { endHold(); }
  }, { passive: true });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (name) {
    document.addEventListener(name, endHold, { passive: true });
  });
  window.addEventListener('scroll', endHold, { passive: true });
  window.addEventListener('blur', endHold);
  // Three seconds into a press, a phone offers to select the text or copy the
  // link. Neither is wanted here, and both land on top of the row.
  document.addEventListener('contextmenu', function (e) {
    if (held && e.target.closest && e.target.closest('.row') === held) { e.preventDefault(); }
  });
  // Letting go still counts as a click, and the kick-off time inside every row
  // is a link to ESPN -- so without this, holding one of them flips the stripe
  // and then walks off the page to espn.com. Capture, because the anchor's own
  // handling would otherwise have gone first.
  document.addEventListener('click', function (e) {
    if (!flipped || Date.now() - flipped > 700) { return; }
    if (!e.target.closest || !e.target.closest('.row')) { return; }
    flipped = 0;
    e.preventDefault();
    e.stopPropagation();
  }, true);

  // Every flip he has made, applied to this build's rows. Called after
  // `primeFromMemory`, not here: that replays the last state each row was
  // seen in, and the colour in it was worked out under the OLD backing. A
  // finished game is never polled again, so a flip made yesterday would have
  // kept the wrong score colour for good.
  function paintFlips() {
    Array.prototype.forEach.call(document.querySelectorAll('.row[data-game]'),
      function (row) {
        if (!flips[row.dataset.game]) { return; }
        paintRow(row);
        remood(row);
      });
  }

  // ---- the same flips on every device -------------------------------------
  //
  // The page can READ a Google Sheet by itself: the CSV endpoint answers any
  // origin and needs no credentials, which is how the build reads the rooting
  // list. It cannot WRITE one, so an Apps Script web app does that half, and
  // writing is the only thing it can do.
  //
  // The write token is NOT in this page. It is pasted once per device, as
  // #key=... on the end of the address, and lives in that device's own
  // storage from then on. A hash is never sent to any server, so it cannot
  // turn up in a log the way a ?query would, and it is taken back out of the
  // address bar immediately. A device with no key still reads every flip made
  // elsewhere and can still flip for itself; it just keeps that to itself.
  //
  // Both halves are last-write-wins on a millisecond stamp, and the script
  // refuses a write older than the row it would replace, so two devices out
  // of step settle rather than take turns overwriting each other.

  // Pasting the keyed address into a tab that is ALREADY open changes only
  // the fragment, so nothing reloads and nothing would have noticed. The one
  // moment he needs telling something worked is also the one moment the live
  // poll is about to write over the only place there is to say it, so the
  // acknowledgement holds the stamp for its two and a half seconds.
  var ackUntil = 0;
  function ackKey() {
    var el = document.getElementById('updated');
    if (!el) { return; }
    var was = el.textContent;
    ackUntil = Date.now() + 2500;
    el.textContent = 'Sync on';
    setTimeout(function () {
      ackUntil = 0;
      if (el.textContent === 'Sync on') { el.textContent = was; }
    }, 2500);
  }

  window.addEventListener('hashchange', function () {
    if (takeKeyFromHash()) { ackKey(); syncFlips(); }
  });

  function flipKey() {
    try { return localStorage.getItem(FLIPKEY) || ''; } catch (e) { return ''; }
  }

  function takeKeyFromHash() {
    var m = (location.hash || '').match(/^#key=(.+)$/);
    if (!m) { return false; }
    var key = decodeURIComponent(m[1]).trim();
    try { localStorage.setItem(FLIPKEY, key); } catch (e) {}
    try { history.replaceState(null, '', location.pathname + location.search); }
    catch (e) { location.hash = ''; }
    return !!key;
  }

  // "Michigan at Ohio State", for his eyes only: the Sheet is a column of
  // nine-digit ids otherwise, and he is the one who has to read it.
  function rowLabel(row) {
    var away = row.querySelector('.t[data-side="away"]');
    var home = row.querySelector('.t[data-side="home"]');
    if (!away || !home) { return ''; }
    return (away.textContent || '') + ' at ' + (home.textContent || '');
  }

  // A real CSV reader, because the Matchup column has a comma in it the first
  // time two teams with commas in their names meet.
  function csvRows(text) {
    // The two line endings, spelled by code point. This is inside a Python
    // string on the way out, and a backslash-n here would arrive as a real
    // newline in the middle of a JavaScript quote.
    var LF = String.fromCharCode(10), CR = String.fromCharCode(13);
    var rows = [], row = [], field = '', quoted = false;
    for (var i = 0; i < text.length; i++) {
      var c = text.charAt(i);
      if (quoted) {
        if (c !== '"') { field += c; }
        else if (text.charAt(i + 1) === '"') { field += '"'; i++; }
        else { quoted = false; }
      } else if (c === '"') { quoted = true; }
      else if (c === ',') { row.push(field); field = ''; }
      else if (c === LF) { row.push(field); rows.push(row); row = []; field = ''; }
      else if (c !== CR) { field += c; }
    }
    if (field !== '' || row.length) { row.push(field); rows.push(row); }
    return rows;
  }

  // The Flips tab as {gameId: {side, at}}. Anything that is not a plain game
  // id, a known side and a sane stamp is dropped rather than trusted -- the
  // id goes into a selector, and the Sheet is a text box he can type in.
  function readFlips() {
    var url = 'https://docs.google.com/spreadsheets/d/' + FLIP_SHEET
      + '/gviz/tq?tqx=out:csv&headers=1&sheet=' + encodeURIComponent(FLIP_TAB)
      + '&_=' + Date.now();
    return fetch(url).then(function (r) {
      if (!r.ok) { throw new Error('sheet ' + r.status); }
      return r.text();
    }).then(function (body) {
      // A sheet that is not shared, or a tab that is not there, answers 200
      // with a page rather than a row.
      if (String(body).trim().charAt(0) === '<') { throw new Error('not csv'); }
      var rows = csvRows(body);
      if (!rows.length) { return {}; }
      var head = rows[0].map(function (h) { return String(h).trim().toLowerCase(); });
      var cGame = head.indexOf('game'), cSide = head.indexOf('side'),
          cAt = head.indexOf('at');
      if (cGame < 0 || cSide < 0 || cAt < 0) { throw new Error('no headers'); }
      var out = {};
      rows.slice(1).forEach(function (r) {
        var id = String(r[cGame] || '').trim();
        var side = String(r[cSide] || '').trim().toLowerCase();
        var at = Number(String(r[cAt] || '').trim());
        if (!/^[0-9]+$/.test(id)) { return; }
        if (side !== 'home' && side !== 'away' && side !== 'auto') { return; }
        if (!(at > 1500000000000)) { return; }
        out[id] = { side: side === 'auto' ? '' : side, at: at };
      });
      return out;
    });
  }

  function repaint(id) {
    Array.prototype.forEach.call(
      document.querySelectorAll('.row[data-game="' + id + '"]'), function (row) {
        paintRow(row);
        remood(row);
      });
  }

  // One flip on its way out. Nothing is sent without a key, and a write that
  // does not land is marked so the next sync tries it again -- a flip made in
  // the car park has to survive the drive home.
  function pushFlip(id, entry, label) {
    if (!FLIP_URL || !FLIP_SHEET) { return; }
    var key = flipKey();
    if (!key) { entry.dirty = true; saveFlips(); return; }
    var url = FLIP_URL + '?action=flip&token=' + encodeURIComponent(key)
      + '&game=' + encodeURIComponent(id)
      + '&side=' + (entry.side || 'auto')
      + '&at=' + entry.at
      + '&label=' + encodeURIComponent(label || '');
    fetch(url).then(function (r) { return r.json(); }).then(function (reply) {
      if (reply && reply.ok) { delete entry.dirty; }
      else { entry.dirty = true; }
      saveFlips();
    }).catch(function () { entry.dirty = true; saveFlips(); });
  }

  // Read the sheet, take anything newer than what this device has, then send
  // anything this device has that the sheet has not caught up with.
  var syncing = false;
  function syncFlips() {
    if (!FLIP_SHEET || syncing) { return; }
    syncing = true;
    readFlips().then(function (remote) {
      var moved = [];
      Object.keys(remote).forEach(function (id) {
        var mine = flips[id];
        if (mine && !(remote[id].at > mine.at)) { return; }
        flips[id] = remote[id];
        moved.push(id);
      });
      if (moved.length) { saveFlips(); moved.forEach(repaint); }
      Object.keys(flips).forEach(function (id) {
        var mine = flips[id], theirs = remote[id];
        if (mine.dirty || !theirs || mine.at > theirs.at) {
          var row = document.querySelector('.row[data-game="' + id + '"]');
          pushFlip(id, mine, row ? rowLabel(row) : '');
        }
      });
    }).catch(function () {
      // An unreachable sheet is not an empty sheet: nothing here changes.
    }).then(function () { syncing = false; });
  }

  // ---- live scores -------------------------------------------------------
  // ESPN's API sends Access-Control-Allow-Origin: *, so the page can ask it
  // directly, and cache-control: max-age=6 says they expect to be polled. The
  // build sets the slate; this only keeps the numbers current.
  //
  // It can never change WHICH games are listed -- the filters run at build
  // time against standings and odds. Scores and status only.
  var LIVE_MS = 60000;
  // How long a game that finished while the page watched is still re-checked.
  var SETTLE_MS = 30 * 60 * 1000;
  var live = null;

  function todayPanel() {
    // The day that can be live is the real one, not the day the page was
    // built for. They are the same on any normal morning -- but when a build
    // runs late or not at all, the page still carries a panel for the real
    // date, and watching the build's day instead left the poller asking ESPN
    // about today while holding yesterday's rows: no id ever matched, so
    // nothing updated at all. That is how a missed build took the live scores
    // down with it.
    return document.getElementById('d' + localDay())
        || document.getElementById('d' + BUILT);
  }

  function rowsToWatch() {
    var panel = todayPanel();
    if (!panel) { return []; }
    return Array.prototype.filter.call(
      panel.querySelectorAll('.row[data-game][data-path]'),
      function (row) {
        // A finished playoff game is still worth asking about. ESPN moves the
        // series on at the whistle but not always in the same breath as the
        // status, and a row dropped from the list the moment it went final
        // read one poll too early and kept the old caption for good. Only
        // postseason rows carry the slot, so this is a handful of games.
        //
        // Nor is a game this page watched end. The first poll to say Final
        // used to be the last one, and it was remembered and painted back on
        // every reload -- so a scoreboard that went final a beat before its
        // score did, or corrected one afterwards, held the wrong result all
        // night. It is asked about for half an hour after it ends instead.
        var settled = Number(row.dataset.finalAt || 0);
        return row.dataset.state !== 'post' || !!row.querySelector('.series')
          || (settled > 0 && Date.now() - settled < SETTLE_MS);
      });
  }

  // What a reload paints first is the build's own numbers -- a start time and
  // two records, hours stale by evening -- and the fetch only replaces them a
  // moment later, which reads as a flash of yesterday's page. So the last
  // live state is kept per game and painted back at once on load; the fetch
  // that follows usually just confirms it.
  // Versioned: a stored state is only as good as the fields the code that
  // wrote it knew about, so widening what is remembered retires the old ones
  // rather than trying to interpret them.
  // live3: states saved before scores were placed by team id can hold the two
  // sides swapped (Gonzaga's 78-72 as Purdue's), and painting one back would
  // put the swap over a build that has it right.
  var MEMORY = 'live3:' + BUILT;
  // When the numbers below the date were last confirmed against ESPN. The
  // build writes its own time into the page; every successful poll replaces
  // it, and it is stored so a reload shows the real last update rather than
  // jumping back to 6am.
  var STAMPED = 'updated:' + BUILT;
  var TZ = '%%TZ%%';

  function clockText(ms) {
    try {
      return new Date(ms).toLocaleTimeString('en-US', {
        timeZone: TZ, hour: 'numeric', minute: '2-digit'
      }).replace('AM', 'am').replace('PM', 'pm');
    } catch (e) { return null; }
  }

  function setStamp(ms, store) {
    var el = document.getElementById('updated');
    var text = clockText(ms);
    if (!el || !text) { return; }
    // Not while the stamp is being borrowed to say a key landed.
    if (!(Date.now() < ackUntil)) { el.textContent = 'Updated ' + text; }
    if (!store) { return; }
    try {
      Object.keys(localStorage).forEach(function (k) {
        if (k.indexOf('updated:') === 0 && k !== STAMPED) {
          localStorage.removeItem(k);
        }
      });
      localStorage.setItem(STAMPED, String(ms));
    } catch (e) {}
  }

  var remembered = {};
  try {
    remembered = JSON.parse(localStorage.getItem(MEMORY) || '{}') || {};
  } catch (e) { remembered = {}; }

  function remember(id, st) {
    remembered[id] = st;
    try {
      // Only ever this build's key, so nothing accumulates day after day.
      Object.keys(localStorage).forEach(function (k) {
        if (/^live\\d?:/.test(k) && k !== MEMORY) {
          localStorage.removeItem(k);
        }
      });
      localStorage.setItem(MEMORY, JSON.stringify(remembered));
    } catch (e) {}
  }

  // A finished game sinks to the bottom of its card, in the order it
  // started -- the same rule the build sorts by, so a reload changes nothing.
  // Rows are direct children of the card, and the two halves of National are
  // separate cards, so a final never crosses the gap between them.
  //
  // The blue-washed rows stay above everything else, finished or not -- the
  // same two halves the build sorts by -- so a final sinks only within its
  // own half.
  function resort(card) {
    var rows = Array.prototype.slice.call(card.children);
    if (!rows.some(function (r) { return r.dataset.state === 'post'; })) { return; }
    function byStart(a, b) {
      var x = a.dataset.start || '', y = b.dataset.start || '';
      return x < y ? -1 : x > y ? 1 : 0;
    }
    var order = [];
    [true, false].forEach(function (washed) {
      var half = rows.filter(function (r) { return r.classList.contains('washed') === washed; });
      var done = half.filter(function (r) { return r.dataset.state === 'post'; });
      // Still to come keeps the order the build gave it.
      order = order.concat(half.filter(function (r) { return r.dataset.state !== 'post'; }),
                           done.sort(byStart));
    });
    var same = order.every(function (r, i) { return r === rows[i]; });
    if (!same) { order.forEach(function (r) { card.appendChild(r); }); }
  }

  function applyState(row, st) {
    var when = row.querySelector('.when');
    if (!when) { return; }
    when.textContent = st.text;
    ['home', 'away'].forEach(function (side) {
      var cell = row.querySelector('.s-rec[data-side="' + side + '"]');
      var name = row.querySelector('.t[data-side="' + side + '"]');
      if (cell && st[side] != null && st.state !== 'pre') {
        cell.textContent = st[side];
        cell.classList.add('score');
      }
      // Only when this state has an opinion. A remembered one from before
      // these colours existed carries no `mood` at all, and clearing on that
      // stripped the class the BUILD had put there -- on a finished game,
      // which is never polled again, so it never came back.
      if (cell && st.mood !== undefined) {
        cell.classList.toggle('good', st.mood === 'good');
        cell.classList.toggle('due', st.mood === 'due');
        cell.classList.toggle('bad', st.mood === 'bad');
      }
      if (name) {
        name.classList.toggle('lost', st.losing === side);
        // A draw has no loser, so both names lean rather than one striking.
        name.classList.toggle('drew', !!st.drawn);
      }
    });
    // ESPN drops the odds node the moment a game is final -- checked over 315
    // finished games, not one kept a spread -- so a build never prints one on
    // a finished game. A page open through the final whistle has to do the
    // same thing itself, or it would sit there showing a line to bet on a
    // game that is over.
    if (st.state === 'post') {
      Array.prototype.forEach.call(row.querySelectorAll('.s-spread'),
        function (el) { el.parentNode.removeChild(el); });
    }
    if (st.series) {
      var slot = row.querySelector('.series');
      if (slot) { slot.textContent = ' (' + st.series + ')'; }
    }
    row.dataset.state = st.state;
    if (st.finalAt) { row.dataset.finalAt = String(st.finalAt); }
    // A filtered-out upset, shown -- and kept shown, even if the favourite
    // recovers: a row that came and went would read as a fault.
    if (st.revealed && row.classList.contains('lurk')) {
      row.classList.remove('lurk');
      var wrap;
      while ((wrap = row.parentNode && row.parentNode.closest
              ? row.parentNode.closest('.lurk-sect') : null)) {
        wrap.classList.remove('lurk-sect');
      }
    }
    if (st.state === 'post' && row.parentNode) { resort(row.parentNode); }
  }

  // The same rule the build uses: each sport counts its own way, and a delay
  // is worth nothing without saying how far in it got. The league path on the
  // row is enough to tell them apart.
  function periodLabel(path, period) {
    if (!period || period < 1) { return ''; }
    function ord(n) {
      if (n % 100 >= 10 && n % 100 <= 20) { return n + 'th'; }
      return n + ({1: 'st', 2: 'nd', 3: 'rd'}[n % 10] || 'th');
    }
    if (path.indexOf('baseball/') === 0) { return ord(period); }
    if (path.indexOf('hockey/') === 0) { return period <= 3 ? ord(period) : 'OT'; }
    if (path.indexOf('football/') === 0) { return period <= 4 ? period + 'Q' : 'OT'; }
    if (path.indexOf('soccer/') === 0) { return period <= 2 ? period + 'H' : 'ET'; }
    if (path.indexOf('basketball/') === 0) {
      if (path.indexOf('mens-college-basketball') >= 0) {
        return period <= 2 ? period + 'H' : 'OT';
      }
      return period <= 4 ? period + 'Q' : 'OT';
    }
    return '';
  }

  // Behind or level: the favourite is named on the row, the score is not.
  // Finished, an upset means the favoured side lost. In progress it means the
  // game is still close enough for one -- the row carries how close counts and
  // which period must be done first, so the sport's own numbers stay in config.
  function upsetHappening(row, scores, state, period) {
    var victim = row.dataset.upset;
    if (!victim || (state !== 'in' && state !== 'post')) { return false; }
    var other = victim === 'home' ? 'away' : 'home';
    if (scores[victim] == null || scores[other] == null) { return false; }
    var mine = Number(scores[victim]), theirs = Number(scores[other]);
    if (state === 'post') {
      return mine < theirs || (mine === theirs && mine + theirs > 0);
    }
    var close = (row.dataset.close || '').split(':');
    if (close.length !== 2) { return false; }
    if (!period || period <= Number(close[1])) { return false; }
    return (mine - theirs) <= Number(close[0]);
  }

  // The row carries what would colour it -- "good:home:LD|bad:away:L" -- so
  // only the result is worked out here. Good beats bad where both apply:
  // Michigan beating Ohio State is the good one, not the quiet one.
  // `settled` is who went through, when that is not simply who scored more:
  // the same question filters.result_of answers for the build.
  function moodFor(row, scores, settled) {
    var spec = row.dataset.mood;
    if (!spec) { return ''; }
    var best = '';
    spec.split('|').forEach(function (part) {
      var bits = part.split(':');
      var side = bits[1], letters = bits[2] || '';
      var other = side === 'home' ? 'away' : 'home';
      if (scores[side] == null || scores[other] == null) { return; }
      var mine = Number(scores[side]), theirs = Number(scores[other]);
      var result = settled
        ? (settled === 'draw' ? 'D' : settled === side ? 'W' : 'L')
        : mine === theirs ? 'D' : (mine > theirs ? 'W' : 'L');
      if (letters.indexOf(result) < 0) { return; }
      // Orange outranks blue outranks grey: a row that is both an upset and
      // an expected result is the upset.
      if (bits[0] === 'good') { best = 'good'; }
      else if (bits[0] === 'due') { if (best !== 'good') { best = 'due'; } }
      else if (!best) { best = 'bad'; }
    });
    return best;
  }

  // A rival level or losing while the game is on, whatever the ranks say.
  // "side:LD:after_period:after_clock" -- -1 for no clock rule.
  function rivalInTrouble(row, scores, state, period, clock) {
    if (state !== 'in') { return false; }
    var spec = (row.dataset.rival || '').split(':');
    if (spec.length < 4) { return false; }
    var side = spec[0], other = side === 'home' ? 'away' : 'home';
    if (scores[side] == null || scores[other] == null) { return false; }
    var after = Number(spec[2]), limit = Number(spec[3]);
    if (after) {
      var deep = period > after;
      if (!deep && limit >= 0 && period === after) {
        deep = typeof clock === 'number' && clock <= limit;
      }
      if (!deep) { return false; }
    }
    var mine = Number(scores[side]), theirs = Number(scores[other]);
    var result = mine === theirs ? 'D' : (mine > theirs ? 'W' : 'L');
    // Which colour: "due" (blue) where losing would be no upset -- in
    // college, a rival not ranked above whoever is beating them.
    return spec[1].indexOf(result) >= 0 ? (spec[4] || 'good') : false;
  }

  // "ATL leads series 1-0" -> "ATL 1-0"; "Series tied 1-1" -> "Tied 1-1".
  // The same shapes filters._series_short handles, in the same order: who
  // first. "Series starts 10/3" carries no score and yields nothing.
  function seriesShort(summary) {
    if (!summary) { return ''; }
    var score = summary.match(/(\d+)-(\d+)/);
    if (!score) { return ''; }
    if (/tied/i.test(summary)) { return 'Tied ' + score[0]; }
    // (?![A-Za-z]) rather than a word boundary: this file is a Python
    // string, and a backslash-b in it is a backspace, not a regex.
    var who = summary.trim().match(/^([A-Z][A-Za-z]{1,4})(?![A-Za-z])/);
    return who ? who[1] + ' ' + score[0] : score[0];
  }

  // Whether a hidden row's upset is on: the ranked favourite lost, or the row
  // names a point in the game -- "period:clock:within", comma-separated --
  // that has been reached with the favourite leading by no more than that.
  // The same test filters.upset_revealed makes for the build.
  function upsetRevealed(row, scores, state, period, clock, onBreak) {
    var fav = row.dataset.upset;
    if (!fav || !row.dataset.reveal) { return false; }
    var other = fav === 'home' ? 'away' : 'home';
    if (scores[fav] == null || scores[other] == null) { return false; }
    var lead = Number(scores[fav]) - Number(scores[other]);
    if (state === 'post') { return lead < 0; }
    if (state !== 'in') { return false; }
    return row.dataset.reveal.split(',').some(function (part) {
      var bits = part.split(':').map(Number);
      if (bits.length !== 3) { return false; }
      var reached = period !== bits[0] ? period > bits[0]
        : onBreak || (typeof clock === 'number' && clock <= bits[1]);
      return reached && lead <= bits[2];
    });
  }

  function paint(row, event) {
    var comp = (event.competitions || [])[0];
    if (!comp) { return; }
    var type = ((comp.status || {}).type) || {};
    var state = type.state || '';
    // ESPN moves the series on the moment a playoff game is final, so the
    // caption can follow without waiting for tomorrow's build. Carried on the
    // state rather than written straight to the slot, so it is remembered:
    // painted on the DOM alone it survived until the next reload, which put
    // the build's stale caption back on a row that is never polled again.
    var series = row.querySelector('.series')
      ? seriesShort(((comp.series || {}).summary) || '') : '';
    var when = row.querySelector('.when');
    if (!when) { return; }
    // Each side by the team's id, the way the build printed it, and ESPN's
    // home/away only when an id does not match. The label can change after
    // the build -- a neutral-site game re-designated during the day -- and
    // read by label, the scores and the strikethrough landed on the wrong
    // names: Gonzaga's 78-72 win over Purdue showed as Purdue's.
    function sideOf(c) {
      var id = String((c.team || c.athlete || {}).id || c.id || '');
      if (id && id === row.dataset.homeId) { return 'home'; }
      if (id && id === row.dataset.awayId) { return 'away'; }
      return c.homeAway;
    }
    var scores = {};
    (comp.competitors || []).forEach(function (c) {
      scores[sideOf(c)] = c.score;
    });
    // Who went through, which on a cup tie is not always who won on the
    // night: penalties settle a draw, and a second leg goes on aggregate.
    // ESPN marks the side that advanced, so that is read first and the
    // scores are the fallback -- the same order filters.result_of uses.
    // Soccer only, as there: anywhere else the score already says who won,
    // and a flag that disagreed with it would strike the side that scored more.
    var won = {};
    if ((row.dataset.path || '').indexOf('soccer/') === 0) {
      (comp.competitors || []).forEach(function (c) { won[sideOf(c)] = !!c.winner; });
    }
    var settled = null;
    if (state === 'post' && scores.home != null && scores.away != null) {
      settled = won.home !== won.away ? (won.home ? 'home' : 'away')
        : Number(scores.home) === Number(scores.away) ? 'draw'
        : Number(scores.home) > Number(scores.away) ? 'home' : 'away';
    }
    // A draw has no losing side, so the word carries it.
    var drawn = settled === 'draw';
    var losing = settled === 'home' ? 'away' : settled === 'away' ? 'home' : null;
    // A delay reads as in-progress and buries the period in ESPN's own prose
    // ("Rain Delay, Top 1st"), so it is rewritten the way the build writes it.
    var name = String(type.name || '').toUpperCase();
    var delayed = name.indexOf('DELAY') >= 0;
    // Never played: ESPN calls these "post", which would read as Final, and
    // at 0-0 would be struck through as a draw.
    var calledOff = name.indexOf('POSTPONED') >= 0 || name.indexOf('CANCEL') >= 0
      || name.indexOf('SUSPEND') >= 0;
    var stopped = periodLabel(row.dataset.path || '', (comp.status || {}).period);
    // At halftime, or between quarters, ESPN still numbers the period just
    // finished, so "once the first half is done" read as not yet: UCLA led
    // Arizona at the break with nothing coloured. A break counts as the next.
    var reached = ((comp.status || {}).period || 0)
      + (name.indexOf('HALFTIME') >= 0 || name.indexOf('END_PERIOD') >= 0 ? 1 : 0);
    if (calledOff) {
      applyState(row, {state: state, text: type.description || 'Postponed',
                       drawn: false, losing: null});
      return;
    }
    var st = {
      state: state,
      text: delayed ? (stopped ? 'Delay - ' + stopped : 'Delay')
        : state === 'post' ? 'Final'
        : state === 'in' ? (type.shortDetail || 'live')
        : when.textContent,
      home: scores.home, away: scores.away,
      drawn: drawn, losing: losing, series: series,
      // Who went through, where that is not simply who scored more. Kept so
      // a stripe flipped by hand can have its colour worked out again from
      // the remembered state rather than waiting for the next poll.
      settled: settled,
      // When this page first saw it final, so it is re-checked for a while
      // rather than trusted from that one poll. Only a game seen going final
      // live gets one; the build's own finals are settled long before.
      finalAt: state !== 'post' ? 0
        : (Number(row.dataset.finalAt || 0)
           || (row.dataset.state !== 'post' ? Date.now() : 0)),
      // An upset shows while it is happening; the rest are results, so they
      // wait for the final whistle. A finished derby comes first: whoever won,
      // a rival won, so nothing about that score is worth lighting up.
      mood: (state === 'post' && row.dataset.derby) ? 'bad'
        : upsetHappening(row, scores, state, reached) ? 'good'
        : (rivalInTrouble(row, scores, state, reached, (comp.status || {}).clock)
           || (state === 'post' ? moodFor(row, scores, settled) : ''))
    };
    if (row.dataset.reveal) {
      st.revealed = row.dataset.revealed === '1'
        || upsetRevealed(row, scores, state, (comp.status || {}).period || 0,
                         (comp.status || {}).clock,
                         name.indexOf('HALFTIME') >= 0 || name.indexOf('END_PERIOD') >= 0);
      if (st.revealed) { row.dataset.revealed = '1'; }
    }
    applyState(row, st);
    // A game still to start has nothing worth remembering: the build's own
    // time is already the right answer.
    if (state !== 'pre') { remember(row.dataset.game, st); }
  }

  // A Saturday's football windows sink as they finish: once every game in
  // "Early Window" is over it drops below the windows still to come, and the
  // afternoon follows it down, so what is left to watch stays at the top.
  // Finished windows keep their own order among themselves.
  function resortWindows(panel) {
    var wins = Array.prototype.slice.call(panel.querySelectorAll('.fwin'));
    if (wins.length < 2) { return; }
    var parent = wins[0].parentNode;
    var after = wins[wins.length - 1].nextSibling;
    function over(win) {
      var rows = win.querySelectorAll('.row[data-state]');
      if (!rows.length) { return false; }
      return Array.prototype.every.call(rows, function (r) {
        return r.dataset.state === 'post';
      });
    }
    var order = wins.slice().sort(function (a, b) {
      var x = over(a) ? 1 : 0, y = over(b) ? 1 : 0;
      if (x !== y) { return x - y; }
      return Number(a.dataset.window) - Number(b.dataset.window);
    });
    var same = order.every(function (w, i) { return w === wins[i]; });
    if (same) { return; }
    order.forEach(function (w) { parent.insertBefore(w, after); });
  }

  // The soccer is over before the evening starts, and a section of results
  // above a section of games reads as the wrong way round. The build already
  // files it last when it is finished; this is for the match that ends while
  // the page is open.
  function sinkSoccer(panel) {
    var sect = panel.querySelector('.sect.soccer');
    if (!sect || !sect.parentNode) { return; }
    var rows = sect.querySelectorAll('.row[data-state]');
    if (!rows.length) { return; }
    var over = Array.prototype.every.call(rows, function (r) {
      return r.dataset.state === 'post';
    });
    if (over && sect.nextSibling) { sect.parentNode.appendChild(sect); }
  }

  function primeFromMemory() {
    try {
      var was = Number(localStorage.getItem(STAMPED) || 0);
      // Anything older than the build is the build's own line already.
      if (was) { setStamp(was, false); }
    } catch (e) {}
    var panel = todayPanel();
    if (!panel) { return; }
    Array.prototype.forEach.call(
      panel.querySelectorAll('.row[data-game]'), function (row) {
        var st = remembered[row.dataset.game];
        if (st) { applyState(row, st); }
      });
  }

  function refresh() {
    var rows = rowsToWatch();
    if (!rows.length) { return; }
    // One request per league, not per game.
    var byPath = {};
    rows.forEach(function (row) {
      (byPath[row.dataset.path] = byPath[row.dataset.path] || []).push(row);
    });
    var when = new Date();
    var stamp = when.getFullYear()
      + ('0' + (when.getMonth() + 1)).slice(-2) + ('0' + when.getDate()).slice(-2);
    function ask(path, groups) {
      var url = 'https://site.api.espn.com/apis/site/v2/sports/' + path
        + '/scoreboard?dates=' + stamp + '&limit=400'
        + (groups ? '&groups=' + encodeURIComponent(groups) : '');
      return fetch(url, { headers: { Accept: 'application/json' } })
        .then(function (r) { return r.ok ? r.json() : null; });
    }
    Object.keys(byPath).forEach(function (path) {
      var rows = byPath[path];
      var byId = {};
      function take(data) {
        (data && data.events || []).forEach(function (ev) { byId[ev.id] = ev; });
      }
      // Without the build's `groups` ESPN may answer with only its featured
      // games -- a ranked team's November opponent is not always one -- so a
      // row it left out is asked about again with them. Only then: with
      // them, a college scoreboard is every Division I game of the day.
      ask(path, '')
        .then(function (data) {
          take(data);
          var groups = '';
          rows.forEach(function (row) {
            if (!byId[row.dataset.game] && row.dataset.groups) { groups = row.dataset.groups; }
          });
          return groups ? ask(path, groups).then(take, function () {}) : null;
        })
        .then(function () {
          if (!Object.keys(byId).length) { return; }
          rows.forEach(function (row) {
            var ev = byId[row.dataset.game];
            if (ev) { paint(row, ev); }
          });
          setStamp(Date.now(), true);
          var panel = todayPanel();
          if (panel) { resortWindows(panel); sinkSoccer(panel); }
          // A revealed upset brings a detail line that has never been measured.
          fitNotes();
        })
        // Silence is the right failure: the page keeps the build's numbers,
        // which is exactly what it showed before any of this existed.
        .catch(function () {});
    });
  }

  // A page kept on screen across midnight shows a slate for a day that has
  // ended, and the reload that fires on returning to the app never runs
  // because you never left. So the tick watches the date as well.
  //
  // It cannot just reload until the date matches: the new build does not
  // publish until 6am, so from midnight onwards the reload would fetch the
  // same page and go round again every minute. The time of the last one
  // therefore lives in sessionStorage -- which survives a reload, where a
  // variable would not -- and holds the next off for half an hour. That also
  // picks the morning's build up shortly after it lands.
  var ROLL_MS = 30 * 60 * 1000;
  function mayReloadForNewDay() {
    if (localDay() === BUILT) { return false; }
    try {
      var last = Number(sessionStorage.getItem('rolled') || 0);
      if (Date.now() - last < ROLL_MS) { return false; }
      sessionStorage.setItem('rolled', String(Date.now()));
      return true;
    } catch (e) {
      // With no storage there is no way to hold the next reload off, and a
      // loop is far worse than a stale page: returning to the app still
      // catches the new day.
      return false;
    }
  }

  function start() {
    if (live) { clearInterval(live); }
    if (document.visibilityState !== 'visible') { return; }
    refresh();
    live = setInterval(function () {
      if (document.visibilityState !== 'visible') { return; }
      if (mayReloadForNewDay()) { location.reload(); return; }
      refresh();
    }, LIVE_MS);
  }

  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible') { start(); syncFlips(); }
    else if (live) { clearInterval(live); live = null; }
  });
  primeFromMemory();
  paintFlips();
  if (takeKeyFromHash()) { ackKey(); }
  syncFlips();
  (function () {
    var p = todayPanel();
    if (p) { resortWindows(p); sinkSoccer(p); }
  })();
  start();
})();
"""

SW_JS = """
/* Network-first for the page so a new build wins, cache as the fallback. */
var CACHE = 'sports-daily-v1';
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; })
                           .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') { return; }
  /* The Sheet and its writer are left to the browser. The read carries a
     cache-buster, so caching it would grow the store by a row every sync, and
     a cached "ok" replayed for a write that never left the device would be a
     lie this page tells itself. */
  if (e.request.url.indexOf('gviz/tq') > -1
      || e.request.url.indexOf('script.google.com') > -1) { return; }
  e.respondWith(
    fetch(e.request).then(function (res) {
      var copy = res.clone();
      // Cross-origin font responses are opaque and cache.put rejects them;
      // swallowing that keeps the fetch handler from logging on every load.
      caches.open(CACHE)
        .then(function (c) { return c.put(e.request, copy); })
        .catch(function () {});
      return res;
    }).catch(function () { return caches.match(e.request); })
  );
});
"""


def _png(size):
    """A flat icon drawn by pixel maths -- no image library on this machine.

    A ring on a dark ground: legible at 48px on a home screen, and it costs
    nothing to generate at every size the manifest wants.
    """
    centre = (size - 1) / 2.0
    outer = size * 0.34
    inner = size * 0.22
    rows = []
    for y in range(size):
        row = bytearray([0])            # filter byte: none
        for x in range(size):
            dx, dy = x - centre, y - centre
            dist = (dx * dx + dy * dy) ** 0.5
            on_ring = inner <= dist <= outer
            # A gap on the diagonal, so it reads as a ring rather than a blob.
            if on_ring and abs(dx - dy) < size * 0.06 and dx > 0:
                on_ring = False
            row += bytes(FG if on_ring else BG)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def _clock(when):
    """'9:10 am' -- %-I is not portable on Windows, so strip the zero by hand."""
    return when.strftime("%I:%M %p").lstrip("0").lower()


def build(config, days=8, out=SITE):
    tz = ZoneInfo(config.get("timezone", "America/New_York"))
    today = sports_daily.parse_day(None, tz)
    os.makedirs(out, exist_ok=True)

    race.merge_into(config, today=today)
    # The cloud build owns the games-back history now; nothing depends on a
    # machine at home being switched on.
    for line in sports_daily.record_history(config, today, tz):
        print("  history: %s" % line)
    # Yesterday is kept as an extra tab -- last night's finals are the thing
    # you most want on waking -- so the run covers `days` from today, plus one
    # behind it. Today stays the tab the app opens on; it is now the second.
    # One reading of the brackets for the whole build, so no two tabs can
    # disagree about a game.
    brackets, rounds = sports_daily.bracket_games_for(
        config, today, tz, offsets=range(-1 - sports_daily.BRACKET_SPAN,
                                         days + sports_daily.BRACKET_SPAN))
    # What has already been on the page. Read once and handed to every day, so
    # a row that has been seen through a game cannot be taken off any tab.
    shown, last_build = sports_daily.load_shown()
    tables = sports_daily.load_tables()
    tabs, panels = [], []
    for offset in range(-1, days):
        day = today + timedelta(days=offset)
        games, _ = sports_daily.collect(config, day, tz, lurkers=True,
                                        brackets=brackets, rounds=rounds,
                                        shown=shown, tables=tables,
                                        last_build=last_build, build_day=today)
        today_info = None
        if offset == 0 and espn.FAILURES:
            today_info = ["Some data could not be loaded today: %s"
                          % ", ".join(sorted(espn.FAILURES))]
        body = render.day_body(day, games, config, info=today_info)
        ident = "d%s" % day.isoformat()
        label = "Today" if offset == 0 else day.strftime("%a")
        tabs.append(
            '<button data-day="%s" aria-current="false"><b>%s</b>'
            '<small>%s</small></button>'
            % (ident, label, day.strftime("%b %d").replace(" 0", " ")))
        # Only today's panel carries the stamp: no other day has numbers that
        # can go out of date while you are looking at them.
        stamp = ('<div class="updated" id="updated">Updated %s</div>'
                 % _clock(datetime.now(tz))) if offset == 0 else ""
        panels.append(
            '<section class="day" id="%s"><h1>%s</h1>%s%s</section>'
            % (ident, day.strftime("%A, %B %d").replace(" 0", " "), stamp, body))
        print("  %s  %d games" % (day.isoformat(), len(games)))

    sports_daily.save_shown(shown, today)
    sports_daily.save_tables(tables)

    page = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,'
        'viewport-fit=cover">'
        '<title>Games</title>' + render.FONT_LINK +
        '<link rel="manifest" href="manifest.webmanifest">'
        '<meta name="theme-color" content="#16161a">'
        '<meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
        '<link rel="apple-touch-icon" href="icon-180.png">'
        # Its own file, deliberately not one of the manifest's. Pointing this
        # at icon-192 meant the same asset was both the tab favicon and the
        # maskable app icon, and the adaptive icon stopped being applied on
        # Android. Nothing here should name a file the manifest claims.
        '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">'
        '<style>%s%s</style></head><body><div class="wrap">'
        '<nav class="days" id="days">%s</nav>%s'
        '</div><script>%s</script></body></html>'
    ) % (render.CSS, APP_CSS, "".join(tabs), "".join(panels),
         APP_JS.replace("%%BUILT%%", today.isoformat())
                .replace("%%TZ%%", config.get("timezone", "America/New_York"))
                .replace("%%FLIPSHEET%%", _flips(config).get("sheet_id") or "")
                .replace("%%FLIPTAB%%", _flips(config).get("tab") or "Flips")
                .replace("%%FLIPURL%%", _flips(config).get("endpoint") or ""))

    manifest = {
        "name": "Sports Daily", "short_name": "Games",
        "start_url": ".", "scope": ".", "display": "standalone",
        "background_color": "#16161a", "theme_color": "#16161a",
        # Separate entries per purpose rather than "any maskable" on one:
        # a combined purpose leaves the browser to decide, and at least one of
        # the two always ends up wrong. The art is safe-zone compliant -- the
        # ring sits inside the middle 80% -- so one file can serve both, but
        # it has to SAY so twice.
        "icons": [{"src": "icon-%d.png" % s, "sizes": "%dx%d" % (s, s),
                   "type": "image/png", "purpose": purpose}
                  for s in (192, 512) for purpose in ("any", "maskable")],
    }

    files = {
        "index.html": page.encode("utf-8"),
        "manifest.webmanifest": json.dumps(manifest, indent=2).encode("utf-8"),
        "sw.js": SW_JS.encode("utf-8"),
        ".nojekyll": b"",           # GitHub Pages must not run Jekyll over this
    }
    files["favicon-32.png"] = _png(32)
    for size in (180, 192, 512):
        files["icon-%d.png" % size] = _png(size)

    for name, data in files.items():
        with open(os.path.join(out, name), "wb") as fh:
            fh.write(data)

    # Committed alongside the history, so the workflow's later slot can tell
    # whether the earlier one actually ran.
    stamp_dir = os.path.join(HERE, "output", "history")
    os.makedirs(stamp_dir, exist_ok=True)
    with open(os.path.join(stamp_dir, "_last_build.txt"), "w", encoding="utf-8") as fh:
        fh.write(today.isoformat())
    return out, len(page)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the Sports Daily web app")
    ap.add_argument("--days", type=int, default=15,
                    help="days from today; yesterday is always added as well")
    ap.add_argument("--out", default=SITE)
    args = ap.parse_args(argv)

    config = sports_daily.load_config()
    sheets.load(config)
    print("  " + sheets.load_rooting(config))
    # The shared colour list. THIS is the build the workflow runs -- putting it
    # only in sports_daily.main() left it in a path that never executes.
    print("  " + sheets.load_colors(config))
    out, size = build(config, days=args.days, out=args.out)
    print("wrote %s (%.0f KB page)" % (out, size / 1024.0))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
