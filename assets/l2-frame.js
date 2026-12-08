/* =====================================================================
   MHPSS Nepal — one frame for every Layer 2 page (QC 20 Nov 2026)
   Wraps a stand-alone Layer 2 page (Service Directory, Grief Mapping,
   Team and checking) in the same frame as the main dashboard, so the top
   bar, back bar and sidebar stay in the same place when moving between
   sections. Presentation only: no data, no storage. The menu is drawn from
   assets/dash-menu.js, like the main dashboard's; links that belong to the main dashboard go
   back to index.html. Load right after the page content, before i18n.js.
   ===================================================================== */
(function () {
  "use strict";
  var me_ = document.currentScript && document.currentScript.src;
  var BASE = me_ ? me_.replace(/assets\/l2-frame\.js(\?.*)?$/, "") : "./";
  var page = (document.body.getAttribute("data-l2-page") || "").trim();
  var content = document.querySelector("main#dashboard-main") || document.querySelector(".tw");
  if (!page || !content || !window.DASH_MENU) return;
  function el(tag, cls, text, key) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; if (key) n.setAttribute("data-i18n", key); return n; }
  var title = (content.querySelector("h1") || {}).textContent || document.title;

  /* the old per-page navigation goes; the frame replaces it */
  ["nav[aria-label='Home navigation']", ".l2-menu", ".l2-backdrop", "aside.rail"].forEach(function (s) {
    Array.prototype.forEach.call(document.querySelectorAll(s), function (n) { n.remove(); });
  });
  document.body.classList.remove("l2-shell");
  document.body.classList.add("l2-frame");

  /* 29 Nov 2026: the language switch now lives in the shared system bar
     (assets/system-bar.js), so this frame no longer builds its own dark strip.
     The slot stays as a fallback for a page that does not load the bar; the
     bar's CSS hides it whenever it is empty. */
  var lang = el("div", "l2f-lang"); lang.setAttribute("data-i18n-toggle", "");
  var bar = el("div", "l2f-bar");
  var back = el("a", "l2f-back", "← Dashboard home"); back.href = BASE;
  back.setAttribute("data-i18n", "nav.dashHome");
  bar.append(back, el("p", null, "Coordination dashboard", "l2f.ctx"));
  var layout = el("div", "l2f-layout");
  var side = el("aside", "l2f-side"); side.id = "l2f-sidebar"; side.setAttribute("aria-label", "Dashboard sections");
  var scope = el("p", "l2f-scope", "");
  var nav = el("nav"); nav.setAttribute("aria-label", "Dashboard sections");
  /* null until the server has answered; the menu then draws what this browser saw last time */
  var isAdmin = null;
  var adm = el("div", "l2f-admin"); adm.hidden = !window.DASH_MENU.lastAdmin();
  var admA = el("a"); admA.href = BASE + "index.html?view=dashboard&open=admin";
  admA.append(el("span", null, "Administration", "l2f.admin.t"), el("small", null, "Server-authorized records only", "l2f.admin.s"));
  var admNav = el("div"); admNav.append(admA); adm.append(admNav);
  var host = el("div", "dm-manage");
  var cardForms = [];
  function paint() { window.DASH_MENU.render({ nav: nav, host: host, admin: isAdmin, forms: cardForms, current: window.DASH_MENU.resolve(page, location.hash), base: BASE, adminNode: adm }); }
  paint();
  /* Two menu items can open the same page at different places (#id). The page draws its content after
     sign-in, so the scroll waits until the page has been quiet for a moment, scrolls, and corrects once
     more if the content above moves; it stops at the first wheel, touch or key press. */
  var settleTimer = null, settleObs = null, settleStop = null;
  function settle() {
    var id = (location.hash || "").replace(/^#/, "");
    if (settleStop) settleStop();
    if (!id || !window.DASH_MENU.hasHash(id)) return;
    var until = Date.now() + 8000, last = null;
    function go() {
      var t = document.getElementById(id);
      if (t && t.getClientRects().length) {
        var top = Math.round(t.getBoundingClientRect().top + window.pageYOffset);
        if (top !== last) { last = top; t.scrollIntoView(); }
      }
      if (Date.now() > until) settleStop();
    }
    function kick() { clearTimeout(settleTimer); settleTimer = setTimeout(go, 350); }
    settleStop = function () {
      clearTimeout(settleTimer); if (settleObs) settleObs.disconnect(); settleObs = null; settleStop = null;
      ["wheel", "touchstart", "keydown"].forEach(function (e) { window.removeEventListener(e, settleStop0, true); });
    };
    var settleStop0 = function () { if (settleStop) settleStop(); };
    ["wheel", "touchstart", "keydown"].forEach(function (e) { window.addEventListener(e, settleStop0, { capture: true, passive: true }); });
    if (window.MutationObserver) {
      settleObs = new MutationObserver(kick);
      settleObs.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden", "class", "style"] });
    }
    kick();
  }
  window.addEventListener("hashchange", function () {
    var a = document.activeElement, k = a && a.getAttribute && a.getAttribute("data-house");
    paint();
    if (k) { var n = nav.querySelector('[data-house="' + k + '"]') || host.querySelector('[data-house="' + k + '"]'); if (n) n.focus(); }
    settle();
  });
  if (document.readyState === "complete") settle(); else window.addEventListener("load", settle);

  /* 5 Dec 2026 (performance pass): a line that only says the page is loading its data becomes a
     grey block of the same place (assets/l2-frame.css .l2-sk), so the page keeps its shape while
     the data comes; the words stay for screen readers. */
  var WAIT = /^(Loading|Reading|Restoring your browser sign-in)\b[^]{0,90}$/, WAITS = null;
  function waitWords() {
    if (WAITS) return WAITS;
    var S = window.I18N_STRINGS; if (!S) return {};
    WAITS = {};
    [S.en, S.ne].forEach(function (d) { if (d) for (var k in d) if (/\.loading$/.test(k) && typeof d[k] === "string") WAITS[d[k].trim()] = 1; });
    return WAITS;
  }
  function skeletons() {
    var all = document.querySelectorAll(".l2f-content p, .l2f-content div, .l2f-content td, .l2f-content li, .l2f-content span"), i, n, t;
    for (i = 0; i < all.length; i++) {
      n = all[i];
      if (n.children.length && !(n.children.length === 1 && n.firstElementChild.tagName === "SPAN")) { n.classList.remove("l2-sk"); continue; }
      t = (n.textContent || "").trim();
      n.classList[WAIT.test(t) || waitWords()[t] ? "add" : "remove"]("l2-sk");
    }
  }
  var skTimer = null;
  if (window.MutationObserver) new MutationObserver(function () { if (!skTimer) skTimer = setTimeout(function () { skTimer = null; skeletons(); }, 30); })
    .observe(document.body, { childList: true, subtree: true, characterData: true });
  skeletons();

  /* the same rail colours on every page that uses this frame */
  if (!document.querySelector('link[href*="palet-bingkai.css"]')) {
    var pal = document.createElement("link"); pal.rel = "stylesheet"; pal.href = BASE + "assets/palet-bingkai.css";
    document.head.appendChild(pal);
  }
  var stick = el("div", "dm-stick");
  stick.append(el("h2", null, "MHPSS Nepal"), scope, nav, host);
  side.append(stick);
  var main = el("div", "l2f-main");
  var ctx = el("div", "l2f-context");
  var left = el("div"); left.style.display = "flex"; left.style.gap = "8px"; left.style.flexWrap = "wrap";
  var refresh = el("button", null, "Refresh access", "l2f.refresh"); refresh.type = "button"; refresh.onclick = function () { location.reload(); };
  var menu = el("button", "l2f-menu", "☰ Dashboard sections", "l2f.menu"); menu.type = "button";
  menu.setAttribute("aria-controls", "l2f-sidebar"); menu.setAttribute("aria-expanded", "false");
  menu.onclick = function () { var o = side.classList.toggle("open"); menu.setAttribute("aria-expanded", String(o)); };
  left.append(refresh, menu);
  var ctxScope = el("span", null, "");
  ctx.append(left, ctxScope);
  var holder = el("div", "l2f-content");
  content.parentNode.insertBefore(lang, content);
  content.parentNode.insertBefore(bar, content);
  content.parentNode.insertBefore(layout, content);
  holder.append(content); main.append(ctx, holder); layout.append(side, main);
  /* the page heading moves into the content so it sits where the main dashboard puts its heading */
  var head = document.querySelector("body > header.top");
  if (head) holder.insertBefore(head, content);

  /* who is signed in: the same line the main dashboard shows under the name */
  /* QC 20 Nov 2026: the last confirmed role and organisation (no personal data) are kept for this
     browser tab, so moving between pages does not make the scope line and admin items appear late. */
  var KEY = "mhpss-l2f-scope";
  function apply(me) {
    var t = me.role + " · " + (me.org || "all organisations");
    scope.textContent = t; ctxScope.textContent = t;
    isAdmin = me.role === "admin";
    cardForms = Array.isArray(me.forms) ? me.forms : [];
    paint();
    adm.hidden = !isAdmin;
  }
  try { var c = JSON.parse(sessionStorage.getItem(KEY) || "null"); if (c && c.role) apply(c); } catch (e) { /* storage blocked */ }
  function fetchMe() {
    if (window.AccessAPI && AccessAPI.me) return AccessAPI.me();
    /* pages that do not load the access client ask the same server directly */
    return BaselineAuth.token().then(function (tok) {
      return fetch("https://mhpss5ws-tdp3xtfnsq-as.a.run.app/access/me", { headers: { Authorization: "Bearer " + tok } })
        .then(function (r) { return r.ok ? r.json() : null; });
    });
  }
  var done = false;
  function who(u, st) {
    if (!window.BaselineAuth) return false;
    if (!u && st && (st.restoration === "signed-out" || st.restoration === "failed")) {
      try { sessionStorage.removeItem(KEY); } catch (e) { /* storage blocked */ }
      scope.textContent = ""; ctxScope.textContent = "";
      isAdmin = false; cardForms = []; paint(); adm.hidden = true;
      return true;
    }
    if (!u || done) return false;
    done = true;
    fetchMe().then(function (me) {
      if (!me || !me.role) return;
      apply(me);
      try { sessionStorage.setItem(KEY, JSON.stringify({ role: me.role, org: me.org || "", forms: Array.isArray(me.forms) ? me.forms : [] })); } catch (e) { /* storage blocked */ }
    }).catch(function () { done = false; /* offline: the menu still works */ });
    return true;
  }
  /* the sign-in script loads after this file on most pages: wait for it, then follow its changes */
  var waits = 0, hook = setInterval(function () {
    if (window.BaselineAuth && BaselineAuth.onChange) {
      clearInterval(hook);
      try { BaselineAuth.onChange(function (u, st) { if (!u) done = false; who(u, st); }); } catch (e) { /* optional */ }
    } else if (++waits > 80) clearInterval(hook);
  }, 50);
})();
