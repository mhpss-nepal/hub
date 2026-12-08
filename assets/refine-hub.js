/* =====================================================================
   MHPSS Nepal hub -- plain labels (script part), 4 Dec 2026
   Loaded last on the hub pages.
   1. dictionary: trailing arrows removed from the entries that carry one
      (EN and NE, the character only); layer labels in sentence case (EN)
   2. buttons and links drawn by the page scripts: trailing arrow removed
   3. alignment: text is justified only where it runs past three lines
   Colours, layout and the page scripts are not touched.
   ===================================================================== */
(function () {
  "use strict";

  /* 1. dictionary */
  var S = window.I18N_STRINGS;
  if (S && S.en) {
    var CASE = {
      "hub.d1.layer": "Layer 1 · Field",
      "hub.d2.layer": "Layer 2 · Coordination",
      "hub.d3.layer": "Layer 3 · Public",
      "hub.ref": "Reference"
    };
    var k;
    for (k in CASE) if (Object.prototype.hasOwnProperty.call(CASE, k) && typeof S.en[k] === "string") S.en[k] = CASE[k];
    var tail = /\s*[→↓](\s*<\/a>)?\s*$/;
    [S.en, S.ne].forEach(function (d) {
      if (!d) return;
      for (var key in d) {
        if (!Object.prototype.hasOwnProperty.call(d, key) || key === "hub.oneway" || typeof d[key] !== "string") continue;
        if (tail.test(d[key])) d[key] = d[key].replace(tail, "$1");
      }
    });
  }

  /* 2. arrows on buttons and links drawn by the page scripts */
  var ARROW = /\s*[→↓]\s*$/;
  function arrows() {
    var els = document.querySelectorAll("button, a, .action"), i, el, n;
    for (i = 0; i < els.length; i++) {
      el = els[i];
      n = el.lastChild;
      while (n && n.nodeType !== 3 && n.lastChild) n = n.lastChild;
      if (n && n.nodeType === 3 && ARROW.test(n.nodeValue)) n.nodeValue = n.nodeValue.replace(ARROW, "");
    }
  }

  /* 3. Justify only what runs past three lines. Measured, because the same
     sentence is two lines on a laptop and six on a phone. */
  /* 8 Dec 2026 (owner rule, applied both ways): text that runs past three lines is
     justified even where the page set it flush left; three lines or fewer stay flush left. */
  var SKIP = "nav, button, th, label, select, option, .chip, .l2f-side, .rail, .kpi, .l2-sk, [style*='text-align:center']";
  function align() {
    var els = document.querySelectorAll("p, li, dd, td, h3, .note, figcaption, .card p, .sub, .meta, .lead, .secsay, .src, .help, .rd-status, .gm-live");
    var i, el, cs, lh, h, n, short = [], long = [];
    for (i = 0; i < els.length; i++) { els[i].classList.remove("fx-short"); els[i].classList.remove("fx-long"); }
    for (i = 0; i < els.length; i++) {
      el = els[i];
      if (!el.offsetHeight || (el.closest && el.closest(SKIP))) continue;
      cs = getComputedStyle(el);
      if (cs.textAlign === "center" || cs.textAlign === "right" || cs.textAlign === "end") continue;
      if (el.tagName === "TD" && cs.textAlign !== "justify") continue;
      lh = parseFloat(cs.lineHeight);
      if (!lh) lh = parseFloat(cs.fontSize) * 1.5;
      h = el.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
      n = Math.round(h / lh);
      if (n <= 3) { if (cs.textAlign === "justify") short.push(el); }
      else if (cs.textAlign !== "justify") long.push(el);
    }
    for (i = 0; i < short.length; i++) short[i].classList.add("fx-short");
    for (i = 0; i < long.length; i++) long[i].classList.add("fx-long");
  }

  var timer;
  function run() { arrows(); align(); }
  function later() { clearTimeout(timer); timer = setTimeout(run, 120); }

  function boot() {
    document.addEventListener("i18n:changed", later);
    window.addEventListener("resize", later);
    window.addEventListener("load", later);
    window.addEventListener("hashchange", later);
    document.addEventListener("click", later);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(later);
    /* Lists and tables drawn after the page has loaded are measured when
       they change. The script only changes classes and text values, which
       this observer does not watch, so it cannot loop. */
    if (window.MutationObserver) {
      new MutationObserver(later).observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["hidden"] });
    }
    run();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
