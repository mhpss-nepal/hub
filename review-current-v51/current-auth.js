/* Same project and Firebase Auth provider as the website. Auth-only: no Firestore
   import, legacy queue reader/flush, role lookup, report watcher or publication. */
(function () {
  'use strict';
  var SDK = 'https://www.gstatic.com/firebasejs/10.13.0/', auth, api, user = null, callbacks = [], ready = false, error = '';
  var signedOutIntent = false, lifecycle = 0, pendingLink = false;
  var restoration = 'restoring', errorCode = '', failureStage = '';
  var authTail = Promise.resolve();
  function serializeAuth(operation) {
    var job = authTail.then(operation);
    authTail = job.catch(function () {});
    return job;
  }
  var safeCodes = ['auth/invalid-action-code', 'auth/expired-action-code', 'auth/invalid-email', 'auth/network-request-failed', 'auth/web-storage-unsupported', 'auth/operation-not-allowed', 'auth/unauthorized-domain', 'auth/user-disabled', 'auth/invalid-credential', 'auth/too-many-requests', 'auth/invalid-custom-token', 'auth/weak-password', 'auth/requires-recent-login', 'auth/wrong-password', 'auth/user-not-found'];
  function state() { return { ready: ready, error: error, linkPending: pendingLink, restoration: restoration, errorCode: errorCode, failureStage: failureStage }; }
  function clearFailure() { error = ''; errorCode = ''; failureStage = ''; }
  function fail(e, stage) {
    errorCode = e && safeCodes.indexOf(e.code) !== -1 ? e.code : 'auth/unknown';
    failureStage = stage;
    var guidance = errorCode === 'auth/network-request-failed' ? 'Connection failed. Reconnect and retry this operation.' :
      errorCode === 'auth/web-storage-unsupported' ? 'Browser storage is unavailable. Session restoration cannot be confirmed.' :
      errorCode === 'auth/invalid-action-code' || errorCode === 'auth/expired-action-code' ? 'This link is invalid, expired, already used, or does not match the entered email. Existing sign-in has not been cleared.' :
      'Authentication could not complete. Existing sign-in has not been cleared. Share only this error code with support.';
    error = guidance + ' (' + errorCode + ')'; notify();
  }
  function storedEmail() { try { return localStorage.getItem('mhpss-np-linkmail'); } catch (e) { return null; } }
  function forgetEmail() { try { localStorage.removeItem('mhpss-np-linkmail'); } catch (e) { /* Storage is optional for link completion. */ } }
  async function consumeLink(email) {
    var credential = await api.signInWithEmailLink(auth, email, location.href);
    pendingLink = false; forgetEmail();
    history.replaceState({}, document.title, window.STAFF_AUTH_RETURN ? new URL(window.STAFF_AUTH_RETURN).pathname + new URL(window.STAFF_AUTH_RETURN).search : location.pathname + '?source=current');
    return credential;
  }
  function currentUser() { return signedOutIntent ? null : user; }
  function notify() { callbacks.forEach(function (f) { f(currentUser(), state()); }); }
  function commitSignIn(operation, mine, stage) {
    return serializeAuth(async function () {
      if (mine !== lifecycle) throw Error('Sign-in cancelled by newer account action');
      var credential;
      try { credential = await operation(); }
      catch (e) { if (mine === lifecycle) fail(e, stage); throw e; }
      // Provider completion itself writes persistent credentials. Clear that late
      // write before this lane may admit any later deliberate sign-in.
      if (mine !== lifecycle) {
        await api.signOut(auth);
        user = null; restoration = 'signed-out'; notify();
        throw Error('Sign-in cancelled by newer account action');
      }
      var nextUser = credential && credential.user || user;
      if (nextUser && typeof nextUser.getIdToken === 'function') {
        user = nextUser; signedOutIntent = false; restoration = 'signed-in'; clearFailure(); notify();
      }
      return credential;
    });
  }
  async function completeSignIn(operation) {
    var mine = lifecycle;
    await initialized;
    if (!ready) throw Error(error);
    return commitSignIn(operation, mine, pendingLink ? 'email-link' : 'sign-in');
  }
  var initialized = (async function () {
    var initialLifecycle = lifecycle;
    try {
      var app = await import(SDK + 'firebase-app.js');
      api = await import(SDK + 'firebase-auth.js');
      auth = api.getAuth(app.getApps().length ? app.getApp() : app.initializeApp(window.FB_CONFIG));
      // One persistent store only: Firebase's default (IndexedDB, then localStorage as fallback).
      // Switching stores at every page load let two open pages erase each other's session (11 Dec 2026).
      pendingLink = api.isSignInWithEmailLink(auth, location.href);
      ready = true;
      // Do not call an un-restored null user a completed signed-out session.
      await new Promise(function (resolve, reject) {
        api.onIdTokenChanged(auth, function (value) {
          user = value || null; restoration = currentUser() ? 'signed-in' : 'signed-out'; notify(); resolve();
        }, reject);
      });
      if (pendingLink && initialLifecycle === lifecycle && !signedOutIntent) {
        var email = storedEmail();
        if (email) {
          var automaticLifecycle = initialLifecycle;
          try { await commitSignIn(function () { return consumeLink(email); }, automaticLifecycle, 'email-link'); }
          catch (e) { /* commitSignIn preserves safe failure and sign-out precedence. */ }
        } else {
          error = 'Enter the email address that requested this link and choose Complete email sign-in. No new link has been requested.';
        }
        notify();
      }
    } catch (e) { ready = false; restoration = 'failed'; fail(e, 'initialization'); }
  })();
  window.BaselineAuth = Object.freeze({
    onChange: function (f) { callbacks.push(f); f(currentUser(), state()); },
    currentUser: currentUser,
    token: async function () {
      var mine = lifecycle;
      await initialized;
      var value = currentUser();
      if (!value || !ready) throw Error('Sign in required');
      var token = await value.getIdToken();
      if (mine !== lifecycle || currentUser() !== value) throw Error('Sign in required');
      return token;
    },
    // 11 Dec 2026 (device sign-in): a custom token from the server's one-time ticket or passkey check, for the
    // person's own account. Same single store and lane as every other sign-in.
    signInWithTicket: function (customToken) { return completeSignIn(function () { return api.signInWithCustomToken(auth, customToken); }); },
    // A PIN is the account password (6+ characters), set right after a ticket sign-in, as the fallback for phones without passkeys.
    setPin: async function (pin) { await initialized; var value = currentUser(); if (!value || !ready) throw Error('Sign in required'); await api.updatePassword(value, pin); },
    signIn: function (email, password) { return completeSignIn(function () { return api.signInWithEmailAndPassword(auth, email, password); }); },
    signOut: async function () {
      signedOutIntent = true; lifecycle += 1; restoration = 'signed-out'; notify();
      // Clear immediately even while an automatic link is still completing.
      // Any late credential write is cleared again by commitSignIn's lane.
      if (ready) {
        var immediate = api.signOut(auth);
        serializeAuth(function () { return api.signOut(auth); }).catch(function (e) { fail(e, 'sign-out'); });
        return immediate;
      }
      await initialized;
      if (ready) return serializeAuth(function () { return api.signOut(auth); });
    },
    finishLink: function (email) {
      return completeSignIn(function () {
        if (!pendingLink || !email) throw Error('Email sign-in link and address required');
        return consumeLink(email);
      });
    },
    sendLink: async function (email) {
      await initialized; if (!ready) throw Error(error);
      await api.sendSignInLinkToEmail(auth, email, { url: window.STAFF_AUTH_RETURN || location.origin + location.pathname + '?source=current', handleCodeInApp: true });
      try { localStorage.setItem('mhpss-np-linkmail', email); } catch (e) { /* Re-enter the address in the receiving browser. */ }
    }
  });
})();
