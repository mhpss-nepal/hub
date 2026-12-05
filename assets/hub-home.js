/* =====================================================================
   MHPSS Nepal hub -- the home page (Coordination Hub), behaviour. 5 Dec 2026
   - Every card is visible to everyone. A card that needs an account asks
     for sign-in only when it is tapped (a small dialog), and opens straight
     away after sign-in.
   - Signed in: "Start here" becomes "My account". A card outside the
     person's role is dimmed and locked (the Admin desk for now).
   - The server decides what each person may read; this only guides.
   Loaded after assets/landing.js, before assets/refine-hub.js.
   ===================================================================== */
(function () {
  "use strict";
  var home = document.getElementById("landing");
  if (!home || !home.querySelector(".hh-grid")) return;
  var KEY = "mhpss-hh-dest";
  function t(k, en, v) {
    var s = en;
    try { if (window.I18N && I18N.lang() !== "en") { var x = I18N.t(k); if (x && x !== k) s = x; } } catch (e) { /* English */ }
    if (v) for (var p in v) s = s.split("{" + p + "}").join(v[p]);
    return s;
  }
  function user() { try { return window.BaselineAuth && BaselineAuth.currentUser && BaselineAuth.currentUser(); } catch (e) { return null; } }
  function isOwner(u) { return !!(u && window.DASH_MENU && DASH_MENU.isOwner(u.email)); }
  function isAdmin(u) {
    var nav = document.getElementById("adminNav");
    return isOwner(u) || !!(nav && !nav.hidden);
  }

  /* the sign-in dialog, built once */
  var veil = document.createElement("div");
  veil.className = "hh-veil"; veil.hidden = true;
  veil.innerHTML = '<div class="hh-dlg" role="dialog" aria-modal="true" aria-labelledby="hhDlgH">' +
    '<h3 id="hhDlgH"></h3><p class="hh-dlg-p"></p>' +
    '<div class="hh-dlg-row"><button type="button" class="hh-dk"></button><button type="button" class="hh-link hh-reg"></button></div>' +
    '<small class="hh-dlg-after"></small><button type="button" class="hh-x" aria-label="Close">×</button></div>';
  document.body.appendChild(veil);
  var last = null;
  function close() { veil.hidden = true; if (last) last.focus(); }
  veil.addEventListener("click", function (e) { if (e.target === veil) close(); });
  veil.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  veil.querySelector(".hh-x").onclick = close;
  function go(view) {
    veil.hidden = true;
    var b = home.querySelector('[data-view="' + view + '"]');
    if (b) b.click();
  }
  veil.querySelector(".hh-dk").onclick = function () { go("login"); };
  veil.querySelector(".hh-reg").onclick = function () { go("register"); };
  function ask(card) {
    var name = card.querySelector("h2").textContent;
    veil.querySelector("h3").textContent = t("hh.dlg.h", "Sign in to open {name}", { name: name });
    veil.querySelector(".hh-dlg-p").textContent = t("hh.dlg.p", "{name} shows the work of your organisation, so we need to know who you are.", { name: name });
    veil.querySelector(".hh-dk").textContent = t("hh.dlg.go", "Continue to sign in");
    veil.querySelector(".hh-reg").textContent = t("hh.dlg.reg", "First time? Register");
    veil.querySelector(".hh-dlg-after").textContent = t("hh.dlg.after", "After you sign in, {name} opens straight away.", { name: name });
    veil.querySelector(".hh-x").setAttribute("aria-label", t("hh.dlg.close", "Close"));
    try { sessionStorage.setItem(KEY, card.getAttribute("data-dest") || ""); } catch (e) { /* storage blocked */ }
    last = card; veil.hidden = false; veil.querySelector(".hh-dk").focus();
  }

  /* cards that need an account: asked here, before the page's own handlers run */
  document.addEventListener("click", function (e) {
    var card = e.target.closest && e.target.closest(".hh-card[data-needs]");
    if (!card || !home.contains(card)) return;
    var u = user();
    if (!u) { e.preventDefault(); e.stopPropagation(); ask(card); return; }
    if (card.classList.contains("hh-lock")) { e.preventDefault(); e.stopPropagation(); }
  }, true);

  /* the state of the cards follows the sign-in */
  function paint() {
    var u = user(), signed = !!u;
    home.classList.toggle("hh-signed", signed);
    home.querySelector(".hh-start").hidden = signed;
    home.querySelector(".hh-acc").hidden = !signed;
    var mine = home.querySelector(".hh-acc [data-view='entries']");
    if (mine) mine.hidden = !isOwner(u);          /* My entries lists the parked 5Ws: owner only for now */
    var desk = home.querySelector(".hh-desk"), lock = signed && !isAdmin(u);
    desk.classList.toggle("hh-lock", lock);
    desk.setAttribute("aria-disabled", String(lock));
    desk.querySelector(".hh-go").hidden = lock;
    desk.querySelector(".hh-lk").hidden = !lock;
  }
  function arrived() {
    var dest = null;
    try { dest = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch (e) { /* storage blocked */ }
    if (!dest) return;
    if (dest === "dashboard") { var b = home.querySelector('.hh-card[data-view="dashboard"]'); if (b) b.click(); }
    else location.assign(dest);
  }
  if (window.BaselineAuth && BaselineAuth.onChange) BaselineAuth.onChange(function (u) { paint(); if (u) arrived(); });
  var nav = document.getElementById("adminNav");
  if (nav && window.MutationObserver) new MutationObserver(paint).observe(nav, { attributes: true, attributeFilter: ["hidden"] });
  home.querySelector(".hh-out").onclick = function () { var b = document.getElementById("signOut"); if (b) b.click(); };
  paint();

  /* one screen, no scrolling: the page is as tall as the screen below the bar above it */
  function fit() {
    var w = home.querySelector(".hh-wrap");
    if (!w || home.hidden) return;
    var top = Math.max(0, Math.round(w.getBoundingClientRect().top + (window.pageYOffset || 0)));
    home.style.setProperty("--hh-top", top + "px");
  }
  fit();
  window.addEventListener("resize", fit);
  window.addEventListener("load", fit);
  if (window.MutationObserver) new MutationObserver(fit).observe(document.body, { attributes: true, attributeFilter: ["data-view"] });
  var note = document.getElementById("accountNotice");
  if (note && window.MutationObserver) new MutationObserver(fit).observe(note, { childList: true, characterData: true, subtree: true });
})();
