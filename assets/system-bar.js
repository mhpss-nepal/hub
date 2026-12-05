/* =====================================================================
   MHPSS Nepal — one system bar on every dashboard and field-form page
   (29 Nov 2026)

   Why it exists: a person who came from the public website into the
   dashboard or a field form had no way back to the website, and each page
   named its own way out differently ("Back to Home", "Dashboard →",
   "My Dashboard", "← Forms"). This bar is the one way between the three
   parts of the system, in the same place, at the same size, in the same
   words, on every page:

       ← MHPSS Nepal website          Dashboard · Field forms · ENG/NEP

   ONE SOURCE. Hub pages load it as assets/system-bar.js and field-form
   pages as ../hub/assets/system-bar.js, so there is one copy to change.
   It is placed as the first script in <body> (after the skip link) so the
   bar paints with the page and is already there when i18n.js looks for a
   [data-i18n-toggle] slot; the language switch therefore lands in this bar
   and the old dark language strips are hidden.

   Words come from the shared dictionary (nav.* keys), so the bar follows
   the page language. English sits in the markup as the fallback for the
   few pages that do not load i18n.js.

   Unsaved entries: a page whose form keeps no draft on the phone passes
   data-guard="<form selector>" on this script tag. Once the person has
   typed into that form, leaving the page (by this bar or any other way)
   asks the browser's own "leave site?" question, until the form is saved
   or cleared. Pages that already keep drafts on the phone do not need it.

   Presentation only: no data, no storage, no network.
   ===================================================================== */
(function () {
  "use strict";
  if (document.getElementById("mx-sysbar")) return;
  /* a page shown inside another page (the 5Ws dashboard is framed into the
     hub's dashboard view) takes the bar of the page around it, not a second one */
  try { if (window.self !== window.top) return; } catch (e) { return; }
  var me = document.currentScript;
  var src = (me && me.src) || "";
  var ROOT = /hub\/assets\/system-bar\.js/.test(src)
    ? src.replace(/hub\/assets\/system-bar\.js(\?.*)?$/, "")
    : "/";
  var here = /\/form\//.test(location.pathname) ? "forms" : "dashboard";

  /* ---- the bar, and the shared frame every page sits in -------------- */
  var css = document.createElement("style");
  css.id = "mx-sysbar-css";
  css.textContent = [
    /* the bar: website palette (deep teal, cream, amber marker) */
    "#mx-sysbar{--mx-deep:#0e3b43;--mx-cream:#f6efe3;--mx-amber:#e8a33d;background:var(--mx-deep);color:var(--mx-cream);",
    "font:500 14.5px/1.2 'Mukta','Noto Sans Devanagari','Noto Sans',system-ui,-apple-system,'Segoe UI',sans-serif;",
    "position:relative;z-index:70;box-sizing:border-box;border-bottom:1px solid rgba(246,239,227,.14)}",
    "#mx-sysbar *{box-sizing:border-box}",
    "#mx-sysbar .mx-in{display:flex;align-items:center;justify-content:space-between;gap:12px;",
    "min-height:52px;padding:4px clamp(12px,3.2vw,40px);margin:0 auto;max-width:none}",
    "#mx-sysbar a{color:var(--mx-cream);text-decoration:none;display:inline-flex;align-items:center;min-height:44px;",
    "padding:0 10px;border-radius:6px;white-space:nowrap;text-align:left}",
    "#mx-sysbar a:hover{background:rgba(246,239,227,.10)}",
    "#mx-sysbar a:focus-visible{outline:2px solid var(--mx-amber);outline-offset:1px}",
    "#mx-sysbar .mx-site{font-weight:600;margin-left:-10px}",
    "#mx-sysbar .mx-site .mx-ar{margin-right:6px}",
    "#mx-sysbar .mx-r{display:flex;align-items:center;gap:4px}",
    "#mx-sysbar .mx-r a{position:relative;color:#d9e6e4}",
    "#mx-sysbar .mx-r a[aria-current]{color:#fff;font-weight:700}",
    "#mx-sysbar .mx-r a[aria-current]::after{content:'';position:absolute;left:10px;right:10px;bottom:7px;height:2px;",
    "background:var(--mx-amber);border-radius:2px}",
    "#mx-sysbar .mx-sep{width:1px;height:20px;background:rgba(246,239,227,.22);margin:0 4px}",
    "#mx-sysbar .mx-short{display:none}",
    /* the language switch i18n.js mounts into the slot */
    "#mx-sysbar .mx-lang{display:flex;align-items:center;margin-left:6px}",
    "#mx-sysbar .mx-lang:empty{display:none}",
    "#mx-sysbar #i18nbar{position:static!important;margin:0!important;box-shadow:none!important;border-color:rgba(246,239,227,.38)}",
    "#mx-sysbar #i18nbar button{min-width:44px!important;min-height:40px!important;padding:6px 10px!important;",
    "background:transparent!important;color:#d9e6e4!important;font-family:inherit!important;font-weight:700!important;font-size:12px!important;line-height:1!important;letter-spacing:.05em}",
    "#mx-sysbar #i18nbar button[aria-pressed=true]{background:var(--mx-cream)!important;color:var(--mx-deep)!important}",
    "#mx-sysbar #i18nprog{display:none}",
    /* the dark language strips the bar replaces: hidden once the switch has moved here */
    ".language-slot:not(:has(#i18nbar)),.l2f-lang:not(:has(#i18nbar)){display:none!important}",
    /* hub pages with the fixed dark rail (access, form entries): the bar runs
       the full width above the rail and stays in view, the rail starts under it */
    "@media (min-width:1000px){body.hub:has(> aside.rail) > #mx-sysbar{position:sticky;top:0}",
    "body.hub > aside.rail{top:53px!important}}",
    "@media (max-width:640px){#mx-sysbar .mx-long{display:none}#mx-sysbar .mx-short{display:inline}",
    "#mx-sysbar{font-size:14px}#mx-sysbar a{padding:0 7px}#mx-sysbar .mx-site{margin-left:-7px}",
    "#mx-sysbar .mx-sep{display:none}#mx-sysbar .mx-in{gap:6px}#mx-sysbar #i18nbar button{min-width:40px;padding:6px 7px}}",
    "@media (max-width:360px){#mx-sysbar .mx-site .mx-ar{margin-right:2px}#mx-sysbar a{padding:0 5px}}",
    "@media print{#mx-sysbar{display:none}}",
    /* 5 Dec 2026 (owner decision): one way back on every page. A trail under the bar
       ("← Dashboard › Service Directory › Directory", "← Field forms › 5Ws Activity Report");
       its first step always returns to the home of that part. It replaces the page's own
       "← Dashboard home" row and the "All forms" button in form headers. */
    "#mx-sysbar .mx-trail{background:#eef4fa;color:#24476b;border-bottom:1px solid #d6e2ee;",
    "font:600 14px/1.35 'Mukta','Noto Sans Devanagari','Noto Sans',system-ui,-apple-system,'Segoe UI',sans-serif;",
    "display:flex;flex-wrap:wrap;align-items:center;gap:2px 8px;padding:6px clamp(12px,3.2vw,40px);min-height:40px}",
    "#mx-sysbar .mx-trail[hidden]{display:none}",
    "#mx-sysbar .mx-trail a{color:#1f5f8b;min-height:32px;padding:0 4px;margin-left:-4px;text-decoration:none}",
    "#mx-sysbar .mx-trail a:hover{background:#dde9f5;text-decoration:underline}",
    "#mx-sysbar .mx-trail .mx-tsep{color:#8aa0b5}",
    "#mx-sysbar .mx-trail .mx-tcur{color:#20313b}",
    "@media (max-width:640px){#mx-sysbar .mx-trail .mx-tmid{display:none}}",
    "body.mx-has-trail .l2f-bar,body.mx-has-trail #dashboard>.dashbar{display:none!important}",
    "body.mx-has-trail .spacer+a[href='index.html'],body.mx-has-trail .sp+a[href='index.html']{display:none!important}",
    "body.mx-has-trail nav[aria-label='Training navigation']>a[href='./'],body.mx-has-trail #trainingProcessed{display:none!important}",

    /* ---- one frame: the same page ground, card shape, padding and gaps on
       every dashboard and form page (29 Nov 2026). Two card sizes only:
         tile  = a figure or a link card in a grid  (16px 18px, radius 12)
         panel = a block of content or a form step  (20px,      radius 12)
       Grids of tiles keep 16px between cards. Coloured top accents and the
       pages' own colours stay; only shape and spacing are shared. */
    "html.mx-frame body{background-color:#f3f6f8}",
    "html.mx-frame :is(.kpi,.kc,.wn-c,.ml-card,.house-stat){border-radius:12px;padding:16px 18px}",
    "html.mx-frame :is(.fx .card,body>main .card,.saved,body.hub .wrap .card){border-radius:12px;padding:20px}",
    "html.mx-frame #landing .card{border-radius:12px}",
    "html.mx-frame :is(.panel2,.tbl-wrap){border-radius:12px}",
    "html.mx-frame :is(.fx .banner,body>main .banner,body.hub .wrap .banner:not(.kpi .banner)){border-radius:10px}",
    "html.mx-frame :has(> :is(.kpi,.kc,.wn-c,.ml-card,.house-stat)):is(div,section,ul){gap:16px}",
    "html.mx-frame #landing>main.grid{gap:16px}",
    "@media (max-width:640px){html.mx-frame :is(.fx .card,body>main .card,.saved,body.hub .wrap .card){padding:16px}",
    "html.mx-frame :is(.kpi,.kc,.wn-c,.ml-card,.house-stat){padding:14px 16px}}"
  ].join("");
  document.documentElement.classList.add("mx-frame");
  document.head.appendChild(css);

  function el(tag, cls, text, key) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    if (key) n.setAttribute("data-i18n", key);
    return n;
  }
  function link(href, cls, longText, longKey, shortText, shortKey) {
    var a = el("a", cls);
    a.href = href;
    var l = el("span", shortText ? "mx-long" : null, longText, longKey);
    a.appendChild(l);
    if (shortText) a.appendChild(el("span", "mx-short", shortText, shortKey));
    return a;
  }

  var bar = el("nav");
  bar.id = "mx-sysbar";
  bar.setAttribute("aria-label", "MHPSS Nepal");
  var inner = el("div", "mx-in");

  var site = el("a", "mx-site");
  site.href = ROOT;
  site.appendChild(el("span", "mx-long", "MHPSS Nepal website", "nav.website"));
  site.appendChild(el("span", "mx-short", "Website", "nav.websiteShort"));

  var right = el("div", "mx-r");
  var dash = link(ROOT + "hub/", "mx-dash", "Dashboard", "nav.coordination");
  var forms = link(ROOT + "form/", "mx-forms", "Field forms", "nav.forms", "Forms", "nav.formsShort");
  (here === "forms" ? forms : dash).setAttribute("aria-current", "page");
  var slot = el("span", "mx-lang");
  slot.setAttribute("data-i18n-toggle", "");
  right.append(dash, el("span", "mx-sep"), forms, slot);
  right.querySelector(".mx-sep").setAttribute("aria-hidden", "true");

  inner.append(site, right);
  bar.appendChild(inner);

  /* ---- the trail (5 Dec 2026) ----------------------------------------- */
  var trail = el("div", "mx-trail");
  trail.setAttribute("role", "navigation");
  trail.setAttribute("aria-label", "You are here");
  trail.hidden = true;
  bar.appendChild(trail);
  var FORM_PAGES = {
    "5ws-report.html": ["5Ws Activity Report", "nav.t.5ws"],
    "training-report.html": ["Training report", "nav.t.training"],
    "cards.html": ["Form cards", "nav.t.cards"],
    "phq9.html": ["PHQ-9", "nav.t.phq9"],
    "selfreport.html": ["Self-report", "nav.t.selfreport"],
    "service-point.html": ["Service point register", "nav.t.servicepoint"],
    "provider-register.html": ["Provider register", "nav.t.provider"],
    "referral-directory.html": ["Full directory form", "nav.t.dirform"],
    "grief-early-assessment.html": ["Grief conversation", "nav.t.grief"],
    "referral-directory-workshop.html": ["Workshop entry page", "nav.t.workshop"]
  };
  function word(key, en) {
    try { if (window.I18N && I18N.lang() !== "en") { var v = I18N.t(key); if (v && v !== key && v.charAt(0) !== "[") return v; } } catch (e) { /* English */ }
    return en;
  }
  function currentHouse() {
    var a = document.querySelector("[data-house][aria-current], [data-house].active, [data-house][aria-selected='true']");
    return a ? a.getAttribute("data-house") : "training";
  }
  function file() { var p = location.pathname; return p.slice(p.lastIndexOf("/") + 1); }
  /* the steps for this page: [[text, href]...]; the last one is where the person is */
  function steps() {
    var f = file(), q = new URLSearchParams(location.search), M = window.DASH_MENU;
    if (here === "forms") {
      if (!f || f === "index.html" || f === "all-forms.html") return null;
      var t = FORM_PAGES[f];
      var name = t ? word(t[1], t[0]) : (document.title || "").split(/ [·—|] /)[0];
      return [[word("nav.forms", "Field forms"), ROOT + "form/"], [name]];
    }
    var inBaseline = /\/review-analytics-v\d+\//.test(location.pathname);
    if (!inBaseline && (!f || f === "index.html") && q.get("view") !== "dashboard") return null;
    var first = [word("nav.coordination", "Dashboard"), ROOT + "hub/"];
    var it = null;
    if (M) {
      var key = inBaseline ? "baseline"
        : (!f || f === "index.html") ? (q.get("open") === "admin" ? "admin" : (q.get("house") || currentHouse()))
        : null;
      if (key) it = M.find(key);
      else {
        var h = location.hash.replace(/^#/, "");
        var c = M.ITEMS.filter(function (x) { return x.href && x.href.split(/[?#]/)[0] === f; });
        it = c.filter(function (x) { return h && x.hash === h; })[0] || c[0] || null;
        if (!it && f === "training.html") it = M.find("training");
      }
    }
    var out = [first];
    if (it) {
      var g = it.group && M.GROUPS.filter(function (x) { return x.key === it.group; })[0];
      if (g) out.push([word(g.i18n, g.name)]);
      else if (it.status === "manage") out.push([word("dm.manage", "Manage")]);
      else if (it.status === "archive") out.push([word("dm.archive", "Archive")]);
      out.push([word(it.tkey || ("dm." + it.key + ".t"), it.name)]);
    } else if (key === "admin" || (q.get("open") === "admin")) {
      out.push([word("dm.manage", "Manage")], [word("l2f.admin.t", "Administration")]);
    } else if (f === "training.html") {
      out.push([word("dm.grp.reports", "Reports")], [word("dm.training.t", "Training & orientation")]);
    } else {
      out.push([(document.title || "").split(/ [·—|] /)[0]]);
    }
    return out;
  }
  function drawTrail() {
    var s = null;
    try { s = steps(); } catch (e) { s = null; }
    trail.textContent = "";
    if (!s || s.length < 2) { trail.hidden = true; document.body && document.body.classList.remove("mx-has-trail"); return; }
    s.forEach(function (st, i) {
      var last = i === s.length - 1;
      if (i) trail.appendChild(el("span", "mx-tsep" + (i > 1 ? " mx-tmid" : ""), "›")).setAttribute("aria-hidden", "true");
      var n;
      if (!last && st[1]) { n = el("a", i ? "mx-tmid" : null, (i ? "" : "← ") + st[0]); n.href = st[1]; }
      else n = el("span", last ? "mx-tcur" : "mx-tmid", st[0]);
      if (last) n.setAttribute("aria-current", "page");
      trail.appendChild(n);
    });
    trail.hidden = false;
    if (document.body) document.body.classList.add("mx-has-trail");
  }
  drawTrail();
  document.addEventListener("DOMContentLoaded", drawTrail);
  window.addEventListener("load", drawTrail);
  window.addEventListener("popstate", drawTrail);
  window.addEventListener("hashchange", drawTrail);
  document.addEventListener("i18n:changed", drawTrail);
  /* the dashboard view switches sections without loading a page: redraw after a click settles */
  document.addEventListener("click", function () { setTimeout(drawTrail, 60); }, true);

  /* The bar is always the first thing on the page after the skip link.
     Notices that other scripts add to the top of <body> later (the
     machine-translation notice, "Saved to this phone", the connection line)
     go under it, so the bar sits in the same place on every page. */
  function isSkip(n) { return n.tagName === "A" && /(^|\s)(skip|a11y-skip)(\s|$)/.test(n.className); }
  function lift() {
    var body = document.body;
    if (!body) return;
    var n = body.firstElementChild;
    while (n && (isSkip(n) || n.tagName === "SCRIPT" || n.tagName === "STYLE")) {
      if (n === bar) return;
      n = n.nextElementSibling;
    }
    if (n === bar) return;
    body.insertBefore(bar, n || null);
  }
  /* Some pages pad <body> to make room for a side rail. The bar still runs
     edge to edge: it takes back whatever side padding the body has. */
  function fit() {
    if (!document.body) return;
    var cs = getComputedStyle(document.body);
    var l = parseFloat(cs.paddingLeft) || 0, r = parseFloat(cs.paddingRight) || 0;
    bar.style.marginLeft = l ? -l + "px" : "";
    bar.style.marginRight = r ? -r + "px" : "";
  }
  function place() { lift(); fit(); }
  place();
  if (window.MutationObserver && document.body) {
    new MutationObserver(lift).observe(document.body, { childList: true });
  }
  document.addEventListener("DOMContentLoaded", fit);
  window.addEventListener("load", fit);
  window.addEventListener("resize", fit);

  /* ---- unsaved-entry guard (only where asked for) --------------------- */
  var guardSel = me && me.getAttribute("data-guard");
  if (!guardSel) return;
  var dirty = false;
  function form() { return document.querySelector(guardSel); }
  function inForm(t) { var f = form(); return !!(f && t && f.contains(t)); }
  document.addEventListener("input", function (e) { if (e.isTrusted && inForm(e.target)) dirty = true; }, true);
  document.addEventListener("change", function (e) { if (e.isTrusted && inForm(e.target)) dirty = true; }, true);
  /* Save pressed, or the form cleared: the person has acted on the entry, so
     the browser stops asking. Typing again after that asks again. */
  document.addEventListener("reset", function (e) { if (e.target === form()) dirty = false; }, true);
  document.addEventListener("submit", function (e) { if (e.target === form()) dirty = false; }, true);
  window.addEventListener("beforeunload", function (e) {
    if (!dirty) return;
    e.preventDefault();
    e.returnValue = "";
    return "";
  });
  window.MHPSS_SYSBAR = { isDirty: function () { return dirty; }, clean: function () { dirty = false; } };
})();
