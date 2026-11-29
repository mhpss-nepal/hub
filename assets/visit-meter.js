/* =====================================================================
   MHPSS Nepal — visit meter for the working tools (added 29 Nov 2026)
   ---------------------------------------------------------------------
   Counts page openings of the field forms and the coordination hub in
   the project's GoatCounter site (mhpss-nepal), so the team can see how
   often each tool is opened. Totals only.

   Why this file and not GoatCounter's own count.js: these pages can carry
   secrets in the address -- the access key on form cards (?k=) and the
   Firebase sign-in link (?oobCode=, ?apiKey=, ?continueUrl=). count.js
   always sends location.search and the referrer. This sender sends ONLY:
     - the page path, plus `view` and `house` when present (an allow-list:
       they say which dashboard was opened and carry nothing personal);
       every other parameter and the #hash are dropped;
     - the same text as the title, never document.title;
     - screen size (device type), and no referrer at all
       (referrerPolicy no-referrer; r= empty).
   No cookies, no storage, no identifiers. Offline or blocked: it fails
   silently and the page is unaffected. Not sent from http:, file: or
   localhost, so previews and tests are not counted.
   tests: test_visit_meter.py in this repository.
   ===================================================================== */
(function () {
  "use strict";
  try {
    if (location.protocol !== "https:") return;
    if (/^(localhost|127\.|0\.0\.0\.0)/.test(location.hostname)) return;
    if (navigator.webdriver) return;
    var ALLOW = ["view", "house"];
    var q = new URLSearchParams(location.search), keep = [];
    for (var i = 0; i < ALLOW.length; i++) {
      var v = q.get(ALLOW[i]);
      if (v && /^[a-z0-9_-]{1,32}$/i.test(v)) keep.push(ALLOW[i] + "=" + v);
    }
    var p = location.pathname.replace(/\/index\.html$/, "/") + (keep.length ? "?" + keep.join("&") : "");
    var s = [screen.width, screen.height, window.devicePixelRatio || 1].join(",");
    var u = "https://mhpss-nepal.goatcounter.com/count?p=" + encodeURIComponent(p) +
      "&t=" + encodeURIComponent(p) + "&r=&s=" + encodeURIComponent(s) +
      "&b=0&rnd=" + Math.random().toString(36).slice(2, 7);
    fetch(u, { method: "POST", mode: "no-cors", credentials: "omit",
      referrerPolicy: "no-referrer", keepalive: true, cache: "no-store" })
      .catch(function () {});
  } catch (e) { /* never let counting break a form */ }
})();
