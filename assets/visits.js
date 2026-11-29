/* =====================================================================
   MHPSS Nepal — visit statistics page (hub/visits.html), 29 Nov 2026
   Reads ONE file: the daily summary that .github/workflows/
   visit-stats-daily.yml writes to the visit-stats branch. No key, no
   storage. 30 Nov 2026: shown only after sign-in to an account whose role
   is admin (AccessAPI.me); the summary is read only then. Draws: four totals, visits per day (stacked by the
   three parts of the system), pages, referrers, screen sizes, countries.
   Off the live site a ?data=<same-folder path> may point at a local copy,
   for previews and tests; on the live site the address is fixed.
   ===================================================================== */
(function () {
  "use strict";

  var LIVE = "https://raw.githubusercontent.com/mhpss-nepal/hub/visit-stats/visits-summary.json";
  var GROUPS = ["site", "forms", "hub"];
  var COLOR = { site: "var(--g-site)", forms: "var(--g-forms)", hub: "var(--g-hub)" };
  var GNAME = { site: "Public website", forms: "Field forms", hub: "Dashboard" };

  var NAMES = {
    "/": "Home", "/index.html": "Home",
    "/flood-response.html": "Flood Response", "/iec.html": "IEC materials",
    "/referral-directory.html": "Referral Directory", "/resources.html": "Resources",
    "/videos.html": "Videos", "/contact-us.html": "Contact",
    "/access-explained.html": "How access works",
    "/form/": "Field forms: list of forms", "/form/5ws-report.html": "5Ws report",
    "/form/cards.html": "Access cards", "/form/phq9.html": "PHQ-9",
    "/form/provider-register.html": "Provider register", "/form/selfreport.html": "Self-report",
    "/form/service-point.html": "Service point", "/form/training-report.html": "Training report",
    "/form/preview/grief-early-assessment.html": "Grief early assessment",
    "/form/preview/referral-directory.html": "Referral Directory form",
    "/form/preview/referral-directory-workshop.html": "Referral Directory form (workshop)",
    "/hub/": "Dashboard home", "/hub/access.html": "Access", "/hub/directory.html": "Directory",
    "/hub/field-output-home.html": "Field output", "/hub/forms.html": "Forms",
    "/hub/grief.html": "Grief", "/hub/legacy-dashboard.html": "Earlier dashboard",
    "/hub/staff-5ws-shell.html": "5Ws (staff)", "/hub/team.html": "Team and access",
    "/hub/training.html": "Training"
  };

  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function fmt(n) { return (n || 0).toLocaleString("en-US"); }
  function pct(a, b) { return b ? Math.round((a / b) * 100) + "%" : "0%"; }

  /* "/hub" and "/hub/index.html" are the same page as "/hub/" */
  function canon(path) {
    var p = String(path || ""), q = "";
    var i = p.indexOf("?");
    if (i >= 0) { q = p.slice(i); p = p.slice(0, i); }
    if (p === "/hub" || p === "/form") p += "/";
    p = p.replace(/\/index\.html$/, "/");
    return p + q;
  }
  function label(path) {
    var c = canon(path), i = c.indexOf("?");
    if (i < 0) return NAMES[c] || c;
    var base = NAMES[c.slice(0, i)] || c.slice(0, i);
    var sp = new URLSearchParams(c.slice(i + 1)), bits = [];
    if (sp.get("house")) bits.push(sp.get("house"));
    if (sp.get("view")) bits.push(sp.get("view"));
    return base + (bits.length ? ": " + bits.join(", ") : "");
  }

  function addDays(day, n) {
    var d = new Date(day + "T00:00:00Z");
    d.setUTCDate(d.getUTCDate() + n);
    return d.toISOString().slice(0, 10);
  }
  function dayLabel(day, withYear) {
    var d = new Date(day + "T00:00:00Z");
    return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: withYear ? "numeric" : undefined, timeZone: "UTC" });
  }

  /* ---------------------------------------------------------- the model */
  function model(S, win) {
    var end = (S.range && S.range.end) || S.generated;
    var lastDay = new Date(new Date(end).getTime() - 1000).toISOString().slice(0, 10);
    (S.pages || []).forEach(function (p) {            /* GoatCounter days follow the site's time zone */
      Object.keys(p.daily || {}).forEach(function (d) { if (d > lastDay) lastDay = d; });
    });
    var first = S.counting_since;
    var from = win === "all" ? first : addDays(lastDay, -(win - 1));
    if (from < first) from = first;
    var days = [];
    for (var d = from; d <= lastDay; d = addDays(d, 1)) days.push(d);
    var perDay = {}, pages = {}, tot = { site: 0, forms: 0, hub: 0 };
    days.forEach(function (x) { perDay[x] = { site: 0, forms: 0, hub: 0 }; });
    (S.pages || []).forEach(function (p) {
      var g = GROUPS.indexOf(p.group) >= 0 ? p.group : "site";
      var key = canon(p.path), n = 0;
      Object.keys(p.daily || {}).forEach(function (day) {
        if (!perDay[day]) return;
        var v = +p.daily[day] || 0;
        perDay[day][g] += v; tot[g] += v; n += v;
      });
      if (n) {
        if (!pages[key]) pages[key] = { path: key, group: g, n: 0 };
        pages[key].n += n;
      }
    });
    var list = Object.keys(pages).map(function (k) { return pages[k]; })
      .sort(function (a, b) { return b.n - a.n || a.path.localeCompare(b.path); });
    var wkey = win === 7 ? "7d" : win === 30 ? "30d" : "all";
    return { days: days, perDay: perDay, tot: tot, all: tot.site + tot.forms + tot.hub,
             pages: list, side: (S.windows || {})[wkey] || {}, from: from, to: lastDay };
  }

  /* ---------------------------------------------------------- drawing */
  function kpis(M) {
    $("kTotal").textContent = fmt(M.all);
    $("kTotalS").textContent = M.days.length + (M.days.length === 1 ? " day" : " days") + ", " + dayLabel(M.from) + " to " + dayLabel(M.to);
    [["site", "kSite"], ["forms", "kForms"], ["hub", "kHub"]].forEach(function (a) {
      $(a[1]).textContent = fmt(M.tot[a[0]]);
      $(a[1] + "S").textContent = pct(M.tot[a[0]], M.all) + " of all visits";
    });
  }

  function niceMax(v) {
    if (v <= 4) return 4;
    var p = Math.pow(10, Math.floor(Math.log10(v))), m = v / p;
    return (m <= 1 ? 1 : m <= 2 ? 2 : m <= 2.5 ? 2.5 : m <= 5 ? 5 : 10) * p;
  }

  var current = null;
  function chart(M) {
    var box = $("chart"), tip = $("tip");
    var old = box.querySelector("svg"); if (old) old.remove();
    var W = Math.max(280, box.clientWidth), H = W < 500 ? 200 : 240;
    var padL = 34, padR = 6, padT = 10, padB = 26;
    var iw = W - padL - padR, ih = H - padT - padB;
    var max = 0;
    M.days.forEach(function (d) { var t = M.perDay[d].site + M.perDay[d].forms + M.perDay[d].hub; if (t > max) max = t; });
    var top = niceMax(max), n = M.days.length;
    var slot = iw / n, bw = Math.max(2, Math.min(36, slot * 0.68)), gap = n > 60 ? 0 : 2;
    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Visits per day, " + dayLabel(M.from) + " to " + dayLabel(M.to) + ": " + fmt(M.all) + " visits");
    var y = function (v) { return padT + ih - (v / top) * ih; };
    var html = "";
    for (var k = 0; k <= 4; k++) {
      var val = top * k / 4, yy = y(val).toFixed(1);
      html += '<line class="' + (k ? "gl" : "base") + '" x1="' + padL + '" x2="' + (W - padR) + '" y1="' + yy + '" y2="' + yy + '"/>';
      if (val === Math.round(val)) html += '<text class="ax" x="' + (padL - 6) + '" y="' + (+yy + 4) + '" text-anchor="end">' + fmt(val) + "</text>";
    }
    var every = Math.max(1, Math.ceil(n / Math.max(2, Math.floor(iw / 70))));
    M.days.forEach(function (d, i) {
      var x = padL + slot * i + (slot - bw) / 2, base = y(0), vals = M.perDay[d];
      var stack = GROUPS.filter(function (g) { return vals[g] > 0; });
      stack.forEach(function (g, j) {
        var seg = (vals[g] / top) * ih, yt = base - seg;
        var cut = j < stack.length - 1 ? Math.min(gap, seg / 2) : 0;   /* 2px surface gap above each lower segment */
        var h = Math.max(0.5, seg - cut);
        if (j === stack.length - 1) {          /* rounded data-end on the top segment */
          var r = Math.min(4, bw / 2, h);
          html += '<path fill="' + COLOR[g] + '" d="M' + x + "," + (yt + h) + "V" + (yt + r) + "Q" + x + "," + yt + " " + (x + r) + "," + yt +
            "H" + (x + bw - r) + "Q" + (x + bw) + "," + yt + " " + (x + bw) + "," + (yt + r) + "V" + (yt + h) + 'Z"/>';
        } else {
          html += '<rect fill="' + COLOR[g] + '" x="' + x + '" y="' + (yt + cut) + '" width="' + bw + '" height="' + h + '"/>';
        }
        base = yt;
      });
      if (i % every === 0 || i === n - 1) {
        html += '<text class="ax" x="' + (padL + slot * i + slot / 2) + '" y="' + (H - 6) + '" text-anchor="middle">' + dayLabel(d) + "</text>";
      }
      html += '<rect class="hit" tabindex="0" data-i="' + i + '" x="' + (padL + slot * i) + '" y="' + padT + '" width="' + slot + '" height="' + ih + '"/>';
    });
    svg.innerHTML = html;
    box.insertBefore(svg, tip);

    function show(ev) {
      var t = ev.target; if (!t.classList || !t.classList.contains("hit")) return;
      var d = M.days[+t.getAttribute("data-i")], v = M.perDay[d], all = v.site + v.forms + v.hub;
      tip.innerHTML = "<b>" + esc(dayLabel(d, true)) + ": " + fmt(all) + (all === 1 ? " visit" : " visits") + "</b>" +
        GROUPS.map(function (g) {
          return '<div class="r"><span><i style="background:' + COLOR[g] + '"></i>' + esc(GNAME[g]) + "</span><span>" + fmt(v[g]) + "</span></div>";
        }).join("");
      tip.style.display = "block";
      var br = box.getBoundingClientRect(), rr = t.getBoundingClientRect();
      var left = rr.left - br.left + rr.width / 2 - tip.offsetWidth / 2;
      left = Math.max(0, Math.min(left, br.width - tip.offsetWidth));
      tip.style.left = left + "px";
      tip.style.top = Math.max(0, y(all) - tip.offsetHeight - 10) * (br.width / W) + "px";
    }
    function hide() { tip.style.display = "none"; }
    svg.addEventListener("mouseover", show);
    svg.addEventListener("focusin", show);
    svg.addEventListener("mouseleave", hide);
    svg.addEventListener("focusout", hide);

    /* the same numbers as a table, newest first */
    var rows = M.days.slice().reverse().map(function (d) {
      var v = M.perDay[d];
      return "<tr><td>" + esc(dayLabel(d, true)) + "</td>" + GROUPS.map(function (g) { return '<td class="num">' + fmt(v[g]) + "</td>"; }).join("") +
        '<td class="num"><b>' + fmt(v.site + v.forms + v.hub) + "</b></td></tr>";
    }).join("");
    $("dayTable").innerHTML = '<thead><tr><th>Day</th><th class="num">' + GNAME.site + '</th><th class="num">' + GNAME.forms +
      '</th><th class="num">' + GNAME.hub + '</th><th class="num">All</th></tr></thead><tbody>' + rows + "</tbody>";
  }

  function pagesTable(M) {
    var max = M.pages.length ? M.pages[0].n : 0;
    if (!M.pages.length) {
      $("pages").innerHTML = '<tbody><tr><td>No visits in this period.</td></tr></tbody>';
      return;
    }
    $("pages").innerHTML = '<thead><tr><th>Page</th><th>Part</th><th class="num">Visits</th><th style="width:28%"></th></tr></thead><tbody>' +
      M.pages.map(function (p) {
        var c = COLOR[p.group];
        return '<tr><td class="pg"><b>' + esc(label(p.path)) + '</b><span class="mono">' + esc(p.path) + "</span></td>" +
          '<td class="partc"><span class="part"><i style="background:' + c + '"></i>' + esc(GNAME[p.group]) + "</span></td>" +
          '<td class="num"><b>' + fmt(p.n) + '</b> <span class="mono">' + pct(p.n, M.all) + "</span></td>" +
          '<td class="barc"><div class="bar"><span style="width:' + (max ? (p.n / max) * 100 : 0).toFixed(1) + "%;background:" + c + '"></span></div></td></tr>';
      }).join("") + "</tbody>";
  }

  function list(id, rows, denom, rename) {
    var el = $(id);
    if (!rows || !rows.length) { el.innerHTML = '<li><span class="empty">Nothing recorded in this period.</span></li>'; return; }
    var max = rows[0][1];
    el.innerHTML = rows.slice(0, 8).map(function (r) {
      var name = rename ? rename(r[0]) : r[0];
      return '<li><span>' + esc(name) + '</span><span class="v">' + fmt(r[1]) + ' <span class="mono">' + pct(r[1], denom) + "</span></span>" +
        '<div class="bar"><span style="width:' + (max ? (r[1] / max) * 100 : 0).toFixed(1) + '%"></span></div></li>';
    }).join("");
  }
  var SIZES = { phone: "Phones", largephone: "Tablets and large phones", tablet: "Tablets and large phones",
                desktop: "Computer screens", desktophd: "Large computer screens", unknown: "(unknown)" };

  function render(S, win) {
    var M = model(S, win);
    current = M;
    kpis(M); chart(M); pagesTable(M);
    list("refs", M.side.refs, M.all);
    list("sizes", M.side.sizes, M.all, function (s) { return SIZES[s] || s; });
    list("locs", M.side.locations, M.all);
  }

  function meta(S) {
    var t = new Date(S.generated);
    var when = isNaN(t) ? S.generated : t.toLocaleString("en-GB", { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit", timeZone: "Asia/Kathmandu" }) + " Nepal time";
    $("meta").innerHTML = "Updated <b>" + esc(when) + "</b> · counting since <b>" + esc(dayLabel(S.counting_since, true)) + "</b>";
  }

  function source() {
    var live = /(^|\.)mhpss-nepal\.github\.io$/.test(location.hostname);
    var q = new URLSearchParams(location.search).get("data");
    if (!live && q && /^[A-Za-z0-9._\/-]+\.json$/.test(q) && q.indexOf("..") < 0 && q.charAt(0) !== "/") return q;
    return LIVE;
  }

  function start() {
    fetch(source(), { cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer" })
      .then(function (r) {
        if (r.status === 404) return null;
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (S) {
        $("loading").classList.add("hidden");
        if (!S || S.schema !== 1 || !Array.isArray(S.pages)) { $("nodata").classList.remove("hidden"); return; }
        meta(S);
        $("app").classList.remove("hidden");
        var win = 30;
        var chips = document.querySelectorAll(".chip[data-w]");
        chips.forEach(function (b) {
          b.addEventListener("click", function () {
            chips.forEach(function (o) { o.setAttribute("aria-pressed", o === b ? "true" : "false"); });
            win = b.getAttribute("data-w") === "all" ? "all" : +b.getAttribute("data-w");
            render(S, win);
          });
        });
        render(S, win);
        var w0 = $("chart").clientWidth, timer;
        window.addEventListener("resize", function () {
          clearTimeout(timer);
          timer = setTimeout(function () { if ($("chart").clientWidth !== w0) { w0 = $("chart").clientWidth; chart(current); } }, 150);
        });
      })
      .catch(function () {
        $("loading").classList.add("hidden");
        $("failed").classList.remove("hidden");
      });
  }

  /* administrators only: the summary is fetched after the server confirms role admin */
  function show(id) {
    ["loading", "signedOut", "noAdmin", "nodata", "failed", "app"].forEach(function (k) {
      $(k).classList.toggle("hidden", k !== id);
    });
  }
  var checking = false, started = false;
  function check() {
    if (checking || started) return;
    checking = true;
    window.AccessAPI.me().then(function (me) {
      checking = false;
      if (me && me.role === "admin") { started = true; show("loading"); start(); }
      else show("noAdmin");
    }).catch(function () { checking = false; show("signedOut"); });
  }
  function gate() {
    var A = window.AccessAPI;
    if (!A || !window.BaselineAuth) { show("failed"); return; }
    A.signInPanel($("signin"), check);
    BaselineAuth.onChange(function (u, st) {
      if (!u) { started = false; if (!st || st.restoration !== "restoring") show("signedOut"); }
    });
    setTimeout(function () { if (!started && !checking && !$("loading").classList.contains("hidden")) show("signedOut"); }, 8000);
  }

  window.MHPSSVisits = { canon: canon, label: label, model: model };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", gate); else gate();
})();
