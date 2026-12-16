/**
 * Sports Daily -- the stripe flips, shared between his devices.
 *
 * WHERE THIS LIVES: bound to the sports-daily control Sheet, the one with the
 * Teams tab the rooting list is read from. Open that Sheet, Extensions ->
 * Apps Script, and this file is what belongs there.
 *
 * WHAT IT IS FOR: holding a row on the page flips its colour stripe, and until
 * now that lived in the browser's own storage -- so a flip made on the phone
 * meant nothing on the laptop. The page can READ a Sheet by itself (Google's
 * CSV endpoint answers any origin and needs no credentials), but it cannot
 * WRITE one. This is the write half, and the only thing it can do.
 *
 * WHAT IT DELIBERATELY CANNOT DO: there is no read action and no listing. The
 * page reads the Flips tab over the public CSV endpoint like every other tab,
 * so nothing here has to hand data out. One action, one tab, one token.
 *
 * THE TOKEN is not in this file and never should be. Run
 *   setFlipToken('the-secret-you-chose')
 * once from the editor and it lives in Script Properties, invisible to anyone
 * reading the repo. It is a DIFFERENT secret from the colour list's token on
 * purpose: this one goes into a browser on each of his devices, and it must
 * not also be able to rewrite the team colours three sites read.
 */

var FLIPS_TAB = 'Flips';
var TZ = 'America/New_York';

// A flip matters only while its game is still on the page, and the page shows
// a fortnight. Six weeks is far enough past that to lose nothing, and keeps
// the tab from growing for ever.
var KEEP_DAYS = 45;

var HEADERS = ['Game', 'Matchup', 'Side', 'At', 'Changed'];

/** Store the write token. Run ONCE from the editor, with your own secret:
 *    setFlipToken('something-long-and-random')
 * Do not paste the example. */
function setFlipToken(value) {
  var token = String(value || '').trim();
  if (token.length < 16) {
    return 'refused: pick at least 16 characters (got ' + token.length + ')';
  }
  PropertiesService.getScriptProperties().setProperty('flipToken', token);
  return 'stored (' + token.length + ' chars)';
}

/**
 * The editor cannot pass an argument to a function you run from the menu, so
 * this is the one you run.
 *
 *   1. Replace PUT-YOUR-SECRET-HERE below with the secret you were given --
 *      the SAME string that goes on the end of the address on each device.
 *      The capitals are a placeholder, not a value: do not run it as it is.
 *   2. Save, choose storeMyToken in the function box at the top, and Run.
 *      It should answer "stored (NN chars)".
 *   3. Put PUT-YOUR-SECRET-HERE back and save, so this copy matches the one
 *      in the repo. The token is already stored; blanking the line here does
 *      not undo it.
 */
function storeMyToken() {
  return setFlipToken('PUT-YOUR-SECRET-HERE');
}

function checkFlipToken(given) {
  var want = PropertiesService.getScriptProperties().getProperty('flipToken');
  return !!want && String(given || '') === want;
}

/**
 * The only public entry point. Everything it can be asked is one flip.
 *
 * Called from the page as a plain GET, because an Apps Script web app answers
 * a POST with a redirect the browser re-issues without the body -- the write
 * would arrive empty. A GET is also what the page already uses elsewhere.
 */
function doGet(e) {
  var p = (e && e.parameter) || {};
  var out = {ok: false};
  try {
    if (p.action !== 'flip') {
      out.error = 'unknown action';
    } else if (!checkFlipToken(p.token)) {
      out.error = 'bad token';
    } else {
      var res = setFlip(p.game, p.side, p.at, p.label);
      out.ok = res.ok;
      if (res.action) { out.action = res.action; }
      if (res.error) { out.error = res.error; }
    }
  } catch (err) {
    out.error = String(err);
  }
  return ContentService.createTextOutput(JSON.stringify(out))
    .setMimeType(ContentService.MimeType.JSON);
}

/** The Flips tab, made if it is not there yet, with its header row. */
function flipsSheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(FLIPS_TAB);
  if (!sheet) {
    sheet = ss.insertSheet(FLIPS_TAB);
    sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
    sheet.setFrozenRows(1);
    // Game ids are nine digits and At is thirteen. As numbers they come back
    // from the CSV endpoint in scientific notation, which matches no game.
    sheet.getRange(2, 1, sheet.getMaxRows() - 1, 1).setNumberFormat('@');
    sheet.getRange(2, 4, sheet.getMaxRows() - 1, 1).setNumberFormat('@');
  }
  return sheet;
}

/**
 * Upsert one row. Returns {ok, action} or {ok: false, error}.
 *
 * `side` is 'home', 'away' or 'auto' -- the last meaning he took a flip back
 * off. That has to be written down rather than simply deleted: a device that
 * still remembers the flip needs something NEWER than it to learn the flip is
 * gone, and an absent row says nothing at all.
 */
function setFlip(game, side, at, label) {
  game = String(game || '').trim();
  side = String(side || '').trim().toLowerCase();
  label = String(label || '').trim().slice(0, 80);
  var stamp = Number(at);
  if (!/^[0-9]+$/.test(game)) { return {ok: false, error: 'not a game id: ' + game}; }
  if (side !== 'home' && side !== 'away' && side !== 'auto') {
    return {ok: false, error: 'side must be home, away or auto: ' + side};
  }
  if (!stamp || stamp < 1500000000000) { return {ok: false, error: 'bad timestamp: ' + at}; }

  var sheet = flipsSheet();
  var when = Utilities.formatDate(new Date(stamp), TZ, 'yyyy-MM-dd HH:mm');
  var row = [game, label, side, String(stamp), when];

  var last = sheet.getLastRow();
  var ids = last > 1 ? sheet.getRange(2, 1, last - 1, 1).getDisplayValues() : [];
  for (var i = 0; i < ids.length; i++) {
    if (String(ids[i][0]).trim() === game) {
      var target = sheet.getRange(i + 2, 1, 1, HEADERS.length);
      // An older write must not undo a newer one: two devices out of step
      // would otherwise take turns overwriting each other for ever.
      var held = Number(sheet.getRange(i + 2, 4).getDisplayValue());
      if (held && held > stamp) { return {ok: true, action: 'kept newer'}; }
      target.setNumberFormats([['@', '@', '@', '@', '@']]);
      target.setValues([row]);
      prune(sheet);
      return {ok: true, action: 'updated'};
    }
  }
  var fresh = sheet.getRange(last + 1, 1, 1, HEADERS.length);
  fresh.setNumberFormats([['@', '@', '@', '@', '@']]);
  fresh.setValues([row]);
  prune(sheet);
  return {ok: true, action: 'added'};
}

/** Drop rows older than KEEP_DAYS. Bottom up, so the indexes hold still. */
function prune(sheet) {
  var cutoff = new Date().getTime() - KEEP_DAYS * 86400000;
  var last = sheet.getLastRow();
  if (last < 3) { return; }
  var stamps = sheet.getRange(2, 4, last - 1, 1).getDisplayValues();
  for (var r = stamps.length - 1; r >= 0; r--) {
    var at = Number(stamps[r][0]);
    if (at && at < cutoff) { sheet.deleteRow(r + 2); }
  }
}

/** A hand check from the editor: writes a flip, then takes it back off.
 *  Leaves the tab exactly as it found it, apart from one pruned row. */
function selftest() {
  var fake = '999999999';
  var now = new Date().getTime();
  var lines = [];
  lines.push('write: ' + JSON.stringify(setFlip(fake, 'home', now, 'Test at Test')));
  lines.push('older is refused: ' + JSON.stringify(setFlip(fake, 'away', now - 5000, 'Test at Test')));
  lines.push('revert: ' + JSON.stringify(setFlip(fake, 'auto', now + 1000, 'Test at Test')));
  lines.push('bad side: ' + JSON.stringify(setFlip(fake, 'sideways', now, '')));
  lines.push('bad game: ' + JSON.stringify(setFlip('not-an-id', 'home', now, '')));
  // Clean up after itself.
  var sheet = flipsSheet();
  var ids = sheet.getRange(2, 1, Math.max(sheet.getLastRow() - 1, 1), 1).getDisplayValues();
  for (var i = ids.length - 1; i >= 0; i--) {
    if (String(ids[i][0]).trim() === fake) { sheet.deleteRow(i + 2); }
  }
  lines.push('test row removed');
  return lines.join('\n');
}
