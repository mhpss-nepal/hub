/* =====================================================================
   MHPSS Nepal — shared text and labels for the dashboard sections drawn by
   script (5Ws Reports, Training & orientation, Provider register, Service
   points). 29 Nov 2026 review.
   - Page text comes from the shared dictionary (hst.* keys), so the ENG/NEP
     switch reaches the page body, as on the Referral Directory and Grief
     Mapping pages. English is the fallback; Nepali is a machine draft.
   - Codes become names: organisation, district and palika codes are shown
     with the names in the shared code list (assets/codes.js).
   - Times are shown as a date and a clock time, not as raw server strings.
   Presentation only: no data, no storage, no change to who can read what.
   ===================================================================== */
(function (root) {
  "use strict";
  function ne() { try { return !!(root.I18N && root.I18N.lang() !== "en"); } catch (e) { return false; } }
  function fill(s, v) { if (v) for (var x in v) s = s.split("{" + x + "}").join(v[x]); return s; }
  /* L(key, english, vars): the Nepali draft when NEP is on and the key exists, else the English */
  function L(k, en, v) {
    var s = "";
    try { if (ne()) s = root.I18N.t(k, v); } catch (e) { s = ""; }
    return s || fill(en, v);
  }
  /* T(tag, key, english, cls): an element whose text follows the language switch by itself */
  function T(tag, k, en, cls) {
    var n = document.createElement(tag);
    n.textContent = L(k, en);
    if (k) n.setAttribute("data-i18n", k);
    if (cls) n.className = cls;
    return n;
  }
  function E(tag, text, cls) {
    var n = document.createElement(tag);
    if (text !== undefined && text !== null) n.textContent = String(text);
    if (cls) n.className = cls;
    return n;
  }
  var C = function () { return root.CODES || {}; };
  function orgName(code) {
    if (!code) return "";
    var o = (C().orgByCode || {})[code];
    return o && o.name ? o.name : String(code);
  }
  function districtName(code) {
    if (!code) return "";
    var d = (C().districtByCode || {})[code];
    return d && d.name ? d.name : String(code);
  }
  function palikaName(code) {
    if (!code) return "";
    try { var n = C().palikaName && C().palikaName(code); if (n) return n; } catch (e) { /* unknown code */ }
    return String(code);
  }
  function siteName(code) {
    if (!code) return "";
    var s = (C().siteByCode || {})[code];
    return s && s.name ? s.name : String(code);
  }
  /* "28 Nov 2026, 15:45" in the viewer's own time zone */
  function when(iso) {
    var t = Date.parse(iso);
    if (!Number.isFinite(t)) return iso ? String(iso) : "";
    try {
      return new Date(t).toLocaleString("en-GB", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
    } catch (e) { return new Date(t).toISOString(); }
  }
  /* a date (YYYY-MM-DD, AD) as "24 Nov 2026" */
  function day(d) {
    if (!d || !/^\d{4}-\d{2}-\d{2}$/.test(String(d))) return d ? String(d) : "";
    var p = String(d).split("-");
    var m = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][Number(p[1]) - 1];
    return Number(p[2]) + " " + m + " " + p[0];
  }
  /* one header line used by every section: title, one sentence, the main action on the right */
  function heading(host, o) {
    var head = E("header", undefined, "house-heading");
    head.append(T("h1", o.titleKey, o.title), T("p", o.subKey, o.sub));
    if (o.href) {
      var a = T("a", o.actionKey, o.action, "primary house-new");
      a.href = o.href;
      head.append(a);
    }
    host.append(head);
    return head;
  }
  /* segmented view switch: the chosen view is the dark one, as on the Training page */
  function tabs(items, label) {
    var wrap = E("div", undefined, "house-tabs");
    wrap.setAttribute("role", "group");
    wrap.setAttribute("aria-label", label);
    var out = items.map(function (it) {
      var b = T("button", it[0], it[1]);
      b.type = "button";
      wrap.append(b);
      return b;
    });
    return { wrap: wrap, buttons: out, set: function (i) { out.forEach(function (b, j) { b.setAttribute("aria-pressed", String(i === j)); }); } };
  }
  /* call fn whenever the reader switches ENG/NEP; returns the remover */
  function onLang(fn) {
    var h = function () { try { fn(); } catch (e) { /* a repaint error must not block the switch */ } };
    document.addEventListener("i18n:changed", h);
    return function () { document.removeEventListener("i18n:changed", h); };
  }
  root.HOUSE_KIT = Object.freeze({ L: L, T: T, E: E, orgName: orgName, districtName: districtName, palikaName: palikaName, siteName: siteName, when: when, day: day, heading: heading, tabs: tabs, onLang: onLang });
})(window);
