/* Device sign-in page (owner decisions 11 Dec 2026).
   First sign-in on a device: a one-time code (QR or link, #enter=...) made by the system owner or an Org Focal
   Point. Then a passkey (fingerprint / face) or a PIN, so later sign-ins need no email and no new code.
   The server (signin.py) turns a valid code or passkey into a sign-in for the person's own account; access cards
   still decide, on every request, what that account may see. The code travels in the #fragment, so it never
   reaches GitHub's logs or the visit counter. */
(function () {
  'use strict';
  var BASE = 'https://mhpss5ws-tdp3xtfnsq-as.a.run.app';
  var A = window.BaselineAuth;
  function $(id) { return document.getElementById(id); }
  function show(id) { ['vEnter', 'vSetup', 'vOut', 'vIn'].forEach(function (v) { $(v).classList.toggle('hidden', v !== id); }); }
  function say(id, text, ok) { var e = $(id); e.textContent = text || ''; e.className = 'msg' + (text ? (ok ? ' ok' : ' bad') : ''); }

  function b64uToBuf(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u.buffer; }
  function bufToB64u(buf) { var u = new Uint8Array(buf), s = ''; for (var i = 0; i < u.length; i++) s += String.fromCharCode(u[i]); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }

  async function call(path, body, token) {
    var h = {}; if (body !== undefined) h['Content-Type'] = 'application/json'; if (token) h.Authorization = 'Bearer ' + token;
    var r = await fetch(BASE + path, { method: body === undefined ? 'GET' : 'POST', headers: h, body: body === undefined ? undefined : JSON.stringify(body) });
    var j = {}; try { j = await r.json(); } catch (e) { /* empty body */ }
    if (!r.ok) throw Error(j.error || ('The service did not answer (' + r.status + '). Try again.'));
    return j;
  }
  async function authed(path, body) { return call(path, body, await A.token()); }

  var inApp = /FBAN|FBAV|Instagram|Line\/|WhatsApp|Viber|MicroMessenger|Messenger|; wv\)/i.test(navigator.userAgent || '');
  if (inApp) $('inapp').classList.remove('hidden');
  function passkeysWork() { return !!(window.PublicKeyCredential && navigator.credentials && navigator.credentials.create) && !inApp; }

  function creationOptions(pk) {
    var o = JSON.parse(JSON.stringify(pk));
    o.challenge = b64uToBuf(o.challenge); o.user.id = b64uToBuf(o.user.id);
    (o.excludeCredentials || []).forEach(function (c) { c.id = b64uToBuf(c.id); });
    return o;
  }
  function requestOptions(pk) {
    var o = JSON.parse(JSON.stringify(pk));
    o.challenge = b64uToBuf(o.challenge);
    (o.allowCredentials || []).forEach(function (c) { c.id = b64uToBuf(c.id); });
    return o;
  }
  function credentialJSON(c) {
    var r = c.response, out = { id: c.id, rawId: bufToB64u(c.rawId), type: c.type,
      clientExtensionResults: c.getClientExtensionResults ? c.getClientExtensionResults() : {}, response: { clientDataJSON: bufToB64u(r.clientDataJSON) } };
    if (c.authenticatorAttachment) out.authenticatorAttachment = c.authenticatorAttachment;
    if (r.attestationObject) { out.response.attestationObject = bufToB64u(r.attestationObject); if (r.getTransports) out.response.transports = r.getTransports(); }
    else { out.response.authenticatorData = bufToB64u(r.authenticatorData); out.response.signature = bufToB64u(r.signature); out.response.userHandle = r.userHandle ? bufToB64u(r.userHandle) : null; }
    return out;
  }
  function friendly(e) {
    var m = (e && e.message) || String(e);
    if (e && (e.name === 'NotAllowedError' || e.name === 'AbortError')) return 'Cancelled or timed out. Try again when ready.';
    if (e && e.name === 'InvalidStateError') return 'This device already has a fingerprint or face sign-in for this account.';
    if (/weak-password/.test(m)) return 'Use at least 6 digits or letters.';
    if (/wrong-password|invalid-credential|user-not-found/.test(m)) return 'Email or PIN not recognised.';
    if (/too-many-requests/.test(m)) return 'Too many tries. Wait a few minutes, then try again.';
    return m;
  }
  function label() {
    var ua = navigator.userAgent || '';
    var os = /iPhone|iPad/.test(ua) ? 'iPhone/iPad' : /Android/.test(ua) ? 'Android' : /Mac OS X/.test(ua) ? 'Mac' : /Windows/.test(ua) ? 'Windows' : 'Device';
    return os + ' · ' + new Date().toISOString().slice(0, 10);
  }

  async function addPasskey(msgId) {
    if (!passkeysWork()) { say(msgId, inApp ? 'Open this page in Chrome or Safari first.' : 'This browser does not support fingerprint or face sign-in. Use a PIN instead.', false); return false; }
    try {
      var o = await authed('/signin/passkey/register-options', {});
      var c = await navigator.credentials.create({ publicKey: creationOptions(o.publicKey) });
      await authed('/signin/passkey/register', { credential: credentialJSON(c), label: label() });
      say(msgId, 'Done. Next time choose "Sign in with fingerprint or face".', true); return true;
    } catch (e) { say(msgId, friendly(e), false); return false; }
  }

  async function passkeySignIn() {
    if (!passkeysWork()) { say('outPasskeyMsg', inApp ? 'Open this page in Chrome or Safari first.' : 'This browser does not support fingerprint or face sign-in. Use email and PIN.', false); return; }
    $('outPasskey').disabled = true; say('outPasskeyMsg', '');
    try {
      var o = await call('/signin/passkey/login-options', {});
      var c = await navigator.credentials.get({ publicKey: requestOptions(o.publicKey), mediation: 'optional' });
      var r = await call('/signin/passkey/login', { credential: credentialJSON(c) });
      await A.signInWithTicket(r.customToken);
    } catch (e) { say('outPasskeyMsg', friendly(e), false); }
    finally { $('outPasskey').disabled = false; }
  }

  // ---- arriving with a one-time code ----
  var enter = (location.hash.match(/^#enter=([A-Za-z0-9_-]{40,64})$/) || [])[1] || '';
  var setupMode = false;
  if (enter) {
    history.replaceState({}, document.title, location.pathname + location.search);
    show('vEnter');
    (async function () {
      try {
        var r = await call('/signin/redeem', { token: enter });
        await A.signInWithTicket(r.customToken);
        setupMode = true; render();
      } catch (e) { $('enterMsg').textContent = friendly(e); setTimeout(function () { show('vOut'); }, 4000); }
    })();
  }

  // ---- views ----
  var lastUid = null, meLoaded = false;
  function render(u) {
    u = u || A.currentUser();
    if (enter && !setupMode) return;
    if (!u) { show('vOut'); return; }
    if (setupMode) { $('setupWho').textContent = u.email || ''; $('pinUser').value = u.email || ''; show('vSetup'); return; }
    $('inWho').textContent = u.email || ''; show('vIn');
    if (lastUid !== u.uid) { lastUid = u.uid; meLoaded = false; loadSignedIn(); }
  }
  async function loadSignedIn() {
    try {
      var m = await authed('/signin/passkey/mine');
      $('pkState').textContent = m.passkeys.length ? ('Fingerprint or face sign-in is set up on ' + m.passkeys.length + ' device' + (m.passkeys.length > 1 ? 's' : '') + '.') : 'No fingerprint or face sign-in yet.';
    } catch (e) { $('pkState').textContent = 'Fingerprint or face sign-in: ' + friendly(e); }
    try {
      var me = await call('/access/me', undefined, await A.token());
      if (me.role === 'focal' || me.role === 'admin') { $('give').classList.remove('hidden'); loadTeam(); }
    } catch (e) { /* no access card: nothing to give */ }
    meLoaded = true;
  }
  async function loadTeam() {
    try {
      var t = await call('/access/team', undefined, await A.token()), seen = {}, dl = $('giveList'); dl.innerHTML = '';
      (t.people || []).concat(t.invitations || []).forEach(function (p) {
        if (p.enabled === false || seen[p.email]) return; seen[p.email] = 1;
        var o = document.createElement('option'); o.value = p.email; o.label = (p.org || '') + ' · ' + (p.role || ''); dl.appendChild(o);
      });
    } catch (e) { /* the email can still be typed */ }
  }

  // ---- give access ----
  var timer = null;
  async function give() {
    var email = $('giveEmail').value.trim().toLowerCase(), mode = (document.querySelector('input[name=mode]:checked') || {}).value || 'qr';
    if (!email) { say('giveMsg', 'Type their email.', false); return; }
    $('giveBtn').disabled = true; say('giveMsg', ''); $('giveOut').classList.add('hidden');
    try {
      var t = await authed('/signin/ticket', { email: email, mode: mode });
      var url = location.origin + location.pathname + '#enter=' + t.token;
      var qr = qrcode(0, 'M'); qr.addData(url); qr.make();
      $('giveQr').innerHTML = qr.createSvgTag({ cellSize: 6, margin: 3, scalable: true });
      $('giveLink').textContent = url; $('giveOut').classList.remove('hidden');
      say('giveMsg', (mode === 'qr' ? 'Ask ' + email + ' to scan this with their phone camera.' : 'Send this link to ' + email + ' only.'), true);
      clearInterval(timer);
      var tick = function () {
        var s = t.expires - Math.floor(Date.now() / 1000);
        if (s <= 0) { clearInterval(timer); $('giveCount').textContent = 'Expired. Make a new code.'; $('giveQr').style.opacity = '.25'; return; }
        $('giveQr').style.opacity = '1';
        $('giveCount').textContent = 'Valid for ' + (s >= 3600 ? Math.floor(s / 3600) + ' h ' + Math.floor(s % 3600 / 60) + ' min' : Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'));
      };
      tick(); timer = setInterval(tick, 1000);
    } catch (e) { say('giveMsg', friendly(e), false); }
    finally { $('giveBtn').disabled = false; }
  }

  // ---- wiring ----
  $('outPasskey').onclick = passkeySignIn;
  $('outPin').onsubmit = async function (e) {
    e.preventDefault(); say('outPinMsg', '');
    try { await A.signIn($('outEmail').value.trim().toLowerCase(), $('outPinVal').value); $('outPinVal').value = ''; }
    catch (x) { say('outPinMsg', friendly(x), false); }
  };
  $('outLink').onsubmit = async function (e) {
    e.preventDefault();
    try { await A.sendLink($('linkEmail').value.trim().toLowerCase()); say('outLinkMsg', 'Link sent. It can take a while; check Junk or Spam. Open it on this device.', true); }
    catch (x) { say('outLinkMsg', 'The link could not be sent. Check the address and try again.', false); }
  };
  $('setupPasskey').onclick = function () { addPasskey('setupPasskeyMsg'); };
  $('pinForm').onsubmit = async function (e) {
    e.preventDefault(); var pin = $('pinNew').value;
    if (pin.length < 6) { say('pinMsg', 'Use at least 6 digits or letters.', false); return; }
    try { await A.setPin(pin); $('pinNew').value = ''; say('pinMsg', 'PIN saved. Next time: email and PIN.', true); }
    catch (x) { say('pinMsg', friendly(x), false); }
  };
  $('inPasskey').onclick = async function () { if (await addPasskey('inMsg')) { lastUid = null; render(); } };
  $('inOut').onclick = function () { setupMode = false; A.signOut(); };
  $('giveBtn').onclick = give;
  $('giveCopy').onclick = function () { try { navigator.clipboard.writeText($('giveLink').textContent); say('giveMsg', 'Link copied.', true); } catch (e) { /* select by hand */ } };
  if (!passkeysWork()) { $('setupPasskey').disabled = !inApp ? true : false; }

  A.onChange(function (u, st) { if (st && st.restoration === 'restoring') return; render(u); });
})();
