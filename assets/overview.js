/* MHPSS Nepal -- Overview for coordination leads (5 Dec 2026, owner decision).
   Laid out like the NDRRMA 5W dashboard the leads already use: Who, What, Where, for Whom, When; page
   tabs; filters; a palika map. Aggregates only, from sources the dashboard already reads. No record about a
   person is read. People counts under MIN are shown as "fewer than 5" (owner decision 5 Dec 2026).
   Services are placed on the Tool 4 codes as on the Service Directory page (SRC_MAP, owner ACC 5 Dec 2026).
   Until the Viewer role exists, administrators only. */
(function () {
  "use strict";
  var MIN = 5;
  var $ = function (s) { return document.querySelector(s); };
  function L(k, en, v) { var s = ""; try { if (window.I18N && I18N.lang() !== "en") { s = I18N.t(k); if (s && s.charAt(0) === "[") s = ""; } } catch (e) { s = ""; } if (!s) s = en; if (v) for (var x in v) s = s.split("{" + x + "}").join(v[x]); return s; }
  function esc(v) { return String(v == null ? "" : v).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function stamp(d) { try { return new Date(d).toLocaleString("en-GB", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "Asia/Kathmandu" }) + " NPT"; } catch (e) { return ""; } }
  function day(d) { try { return new Date(d).toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric", timeZone: "Asia/Kathmandu" }); } catch (e) { return ""; } }
  function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }
  function people(n) { return n > 0 && n < MIN ? { t: L("ov.few", "fewer than 5"), s: true } : { t: String(n) }; }
  function big(items) { return items.map(function (x) { var v = typeof x[0] === "object" ? x[0] : { t: String(x[0]), s: !/^[0-9,.≥ ]+$/.test(String(x[0])) }; return "<div><b" + (v.s ? ' class="s"' : "") + ">" + esc(v.t) + "</b><span>" + esc(x[1]) + "</span></div>"; }).join(""); }

  /* ---- service codes, as on the Service Directory page ---- */
  var T4 = typeof DIRECTORY_SERVICES !== "undefined" ? DIRECTORY_SERVICES : [], T4G = typeof DIRECTORY_GROUPS !== "undefined" ? DIRECTORY_GROUPS : [];
  var SRC_MAP = { "Psychological first aid": ["FC"], "Basic psychosocial support": ["FC"], "Individual counselling": ["24"], "Group counselling": ["24"], "Creative / recreational activities": ["17"], "School-based activities": ["19"], "Specialised mental health care": ["31"], "GBV case management": ["28"], "Child protection case management": ["28"] };
  function svcName(id) { if (id === "FC") return L("rdd.svc.fcS", "First contact (PFA)"); if (id.indexOf("X:") === 0) return id.slice(2); var t = T4.filter(function (x) { return x.code === id; })[0]; return t ? (t.show ? t.show + " " : "") + t.name : id; }
  var GROUPS = [];
  function groups(xids) {
    GROUPS = T4G.map(function (g) { return { id: g.id, name: g.short, msp: g.msp, codes: g.codes }; })
      .concat([{ id: "fc", name: L("rdd.g.fc", "First contact (PFA)"), msp: "MSP 3.2", codes: ["FC"] }, { id: "x", name: L("rdd.g.x", "Recorded, no service code"), msp: "", codes: xids }]);
  }
  var P = [], SEED = null;
  function load(seed) {
    SEED = seed;
    P = seed.points.map(function (p) {
      var w = p.services ? p.services.split(", ").filter(Boolean) : [];
      var svc = uniq([].concat.apply([], w.map(function (x) { return SRC_MAP[x] || ["X:" + x]; })));
      return { org: p.org, district: p.district, palika: p.palika, code: p.code, key: p.code || ("D:" + p.district), svc: svc, last: p.last };
    });
    groups(uniq([].concat.apply([], P.map(function (p) { return p.svc.filter(function (x) { return x.indexOf("X:") === 0; }); }))).sort());
  }

  /* ---- filters ---- */
  var F = { d: "", p: "", o: "", g: "" };
  function rows() {
    var g = F.g ? GROUPS.filter(function (x) { return x.id === F.g; })[0] : null;
    return P.filter(function (p) { return (!F.d || p.district === F.d) && (!F.p || p.key === F.p) && (!F.o || p.org === F.o) && (!g || p.svc.some(function (s) { return g.codes.indexOf(s) >= 0; })); });
  }
  function opt(sel, items, all) { var cur = $(sel).value; $(sel).innerHTML = '<option value="">' + esc(all) + "</option>" + items.map(function (i) { return '<option value="' + esc(i[0]) + '">' + esc(i[1]) + "</option>"; }).join(""); if (items.some(function (i) { return i[0] === cur; })) $(sel).value = cur; }
  /* QC 6 Dec 2026: what the selectors show is what the figures count. A choice that is no longer offered is
     cleared in both, never kept on screen alone. */
  function sync() { [["#fD", "d"], ["#fP", "p"], ["#fO", "o"], ["#fG", "g"]].forEach(function (x) { var el = $(x[0]); if (!el) return; el.value = F[x[1]] || ""; if (el.value !== (F[x[1]] || "")) { F[x[1]] = ""; el.value = ""; } }); }
  function filters() {
    var all = L("ov.f.all", "All");
    opt("#fD", uniq(P.map(function (p) { return p.district; })).sort().map(function (d) { return [d, d]; }), all);
    var inD = P.filter(function (p) { return !F.d || p.district === F.d; });
    opt("#fP", uniq(inD.filter(function (p) { return p.code; }).map(function (p) { return p.key; })).map(function (k) { var x = P.filter(function (p) { return p.key === k; })[0]; return [k, x.palika]; }).sort(function (a, b) { return a[1].localeCompare(b[1]); }), all);
    opt("#fO", uniq(inD.map(function (p) { return p.org; })).sort().map(function (o) { return [o, o]; }), all);
    opt("#fG", GROUPS.map(function (g) { return [g.id, g.name + (g.msp ? " · " + g.msp : "")]; }), all);
  }

  /* ---- the palika map (OCHA COD-AB, drawn as SVG) ---- */
  var GEO = window.REFERRAL_GEO, SHAPES = null;
  function shapes() {
    if (SHAPES || !GEO) return SHAPES;
    var sx = GEO.transform.scale[0], sy = GEO.transform.scale[1], tx = GEO.transform.translate[0], ty = GEO.transform.translate[1];
    var abs = GEO.arcs.map(function (arc) { var x = 0, y = 0; return arc.map(function (d) { x += d[0]; y += d[1]; return [x * sx + tx, y * sy + ty]; }); });
    function arcPts(i) { return i >= 0 ? abs[i] : abs[~i].slice().reverse(); }
    function ring(ix) { var pts = []; ix.forEach(function (i) { var a = arcPts(i); pts = pts.length ? pts.concat(a.slice(1)) : a.slice(); }); return pts; }
    function polys(s) { return s.t === "Polygon" ? [s.a.map(ring)] : s.a.map(function (poly) { return poly.map(ring); }); }
    var all = [];
    var pal = GEO.pal.filter(function (x) { return x.r !== "pin"; }).map(function (x) { var p = polys(x); p.forEach(function (q) { q.forEach(function (r) { all = all.concat(r); }); }); return { code: x.p, name: x.n, district: x.dn, polys: p, lab: x.lab }; });
    var dist = GEO.dist.map(function (x) { return { name: x.n, polys: polys(x), lab: x.lab }; });
    var lat0 = all.reduce(function (s, p) { return s + p[1]; }, 0) / all.length, k = Math.cos(lat0 * Math.PI / 180);
    var minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity;
    all.forEach(function (p) { var x = p[0] * k, y = -p[1]; if (x < minx) minx = x; if (x > maxx) maxx = x; if (y < miny) miny = y; if (y > maxy) maxy = y; });
    var W = 1000, s = W / (maxx - minx), H = Math.round((maxy - miny) * s);
    function pt(p) { return ((p[0] * k - minx) * s).toFixed(1) + "," + ((-p[1] - miny) * s).toFixed(1); }
    function d(polysArr) { return polysArr.map(function (q) { return q.map(function (r) { return "M" + r.map(pt).join("L") + "Z"; }).join(""); }).join(""); }
    SHAPES = { W: W, H: H, pt: function (lat, lon) { return [(lon * k - minx) * s, (-lat - miny) * s]; },
      pal: pal.map(function (x) { return { code: x.code, name: x.name, district: x.district, d: d(x.polys) }; }),
      dist: dist.map(function (x) { return { name: x.name, d: d(x.polys), lab: x.lab }; }) };
    return SHAPES;
  }
  var SCALE = [[0, "#f1f5f9"], [1, "#d9e7f5"], [2, "#aecbea"], [4, "#6f9fd3"], [7, "#2f6aa8"]];
  function colour(n) { var c = SCALE[0][1]; SCALE.forEach(function (x) { if (n >= x[0]) c = x[1]; }); return c; }
  function hcls(n) { return n <= 0 ? "h0" : n === 1 ? "h1" : n <= 3 ? "h2" : n <= 6 ? "h3" : "h4"; }
  function legend(id) { $(id).innerHTML = L("ov.lg", "Organisations in the palika:") + " " + [["0", 0], ["1", 1], ["2–3", 2], ["4–6", 4], ["7+", 7]].map(function (x) { return '<span><i style="background:' + colour(x[1]) + '"></i>' + x[0] + "</span>"; }).join(""); }
  function drawMap(host, labels) {
    var S = shapes(); if (!S) { $(host).innerHTML = ""; return; }
    var l = rows(), byPal = {};
    l.forEach(function (p) { if (p.code) (byPal[p.code] = byPal[p.code] || []).push(p.org); });
    var svg = '<svg viewBox="0 0 ' + S.W + " " + S.H + '" role="img" aria-label="' + esc(L("ov.map.alt", "Map of palikas by number of organisations")) + '">';
    S.pal.forEach(function (x) { var o = uniq(byPal[x.code] || []); svg += '<path class="p' + (F.p === x.code ? " on" : "") + '" data-k="' + esc(x.code) + '" data-n="' + esc(x.name) + '" data-c="' + o.length + '" data-o="' + esc(o.join(", ")) + '" fill="' + colour(o.length) + '" d="' + x.d + '"/>'; });
    S.dist.forEach(function (x) { svg += '<path class="d" d="' + x.d + '"/>'; });
    if (labels) S.dist.forEach(function (x) { var p = S.pt(x.lab[0], x.lab[1]); svg += '<text x="' + p[0].toFixed(0) + '" y="' + p[1].toFixed(0) + '" text-anchor="middle" style="font-size:16px;font-weight:600">' + esc(x.name) + "</text>"; });
    $(host).innerHTML = svg + "</svg>";
  }
  function tipOn(host) {
    var tip = $("#tip");
    $(host).addEventListener("mousemove", function (e) {
      var t = e.target.closest && e.target.closest("path.p"); if (!t) { tip.style.display = "none"; return; }
      tip.innerHTML = "<b>" + esc(t.dataset.n) + "</b><br>" + esc(L("ov.tip", "{n} organisation(s)", { n: t.dataset.c })) + (t.dataset.o ? "<br>" + esc(t.dataset.o) : "");
      tip.style.display = "block"; tip.style.left = (e.clientX + 14) + "px"; tip.style.top = (e.clientY + 10) + "px";
    });
    $(host).addEventListener("mouseleave", function () { tip.style.display = "none"; });
    $(host).addEventListener("click", function (e) { var t = e.target.closest && e.target.closest("path.p"); if (!t || !P.some(function (p) { return p.key === t.dataset.k; })) return; F.p = F.p === t.dataset.k ? "" : t.dataset.k; filters(); sync(); paint(); });
  }

  /* ---- panes ---- */
  var GRIEF = null, TRAIN = null;
  function nm(list, l) { var c = {}; l.forEach(function (p) { if (p.confirmed) c[p.org] = 1; }); return list.map(function (o) { return c[o] ? o + " \u2713" : o; }).join(", "); }
  function paint() {
    var l = rows(), orgs = uniq(l.map(function (p) { return p.org; })), pals = uniq(l.filter(function (p) { return p.code; }).map(function (p) { return p.key; }));
    var dists = uniq(l.map(function (p) { return p.district; })), codes = uniq([].concat.apply([], l.map(function (p) { return p.svc; }))).filter(function (c) { return c.indexOf("X:") !== 0; });
    $("#whoBig").innerHTML = big([[orgs.length, L("ov.who.orgs", "organisations")], [l.length, L("ov.who.rows", "organisation–palika records")]]);
    $("#whoT").innerHTML = "<thead><tr><th>" + esc(L("ov.col.g", "Service group")) + "</th><th>" + esc(L("ov.col.orgs", "Organisations")) + "</th></tr></thead><tbody>" +
      GROUPS.map(function (g) { var o = uniq(l.filter(function (p) { return p.svc.some(function (s) { return g.codes.indexOf(s) >= 0; }); }).map(function (p) { return p.org; })).sort(); return "<tr><td>" + esc(g.name) + (g.msp ? "<br><small>" + esc(g.msp) + "</small>" : "") + "</td><td>" + (o.length ? esc(nm(o, l)) : '<span style="color:#9aa8b6">' + esc(L("ov.none", "None recorded")) + "</span>") + "</td></tr>"; }).join("") + "</tbody>";
    $("#whatBig").innerHTML = big([[codes.length, L("ov.what.n2", "types of service recorded")]]);
    var bars = uniq([].concat.apply([], l.map(function (p) { return p.svc; }))).map(function (c) { return [c, uniq(l.filter(function (p) { return p.svc.indexOf(c) >= 0; }).map(function (p) { return p.org; })).length]; }).sort(function (a, b) { return b[1] - a[1]; });
    var mx = Math.max.apply(null, [1].concat(bars.map(function (b) { return b[1]; })));
    $("#whatB").innerHTML = bars.map(function (b) { return "<li><span>" + esc(svcName(b[0])) + '</span><span class="tr"><i style="width:' + Math.max(3, 100 * b[1] / mx) + '%"></i></span><span class="v">' + b[1] + "</span></li>"; }).join("");
    $("#whereBig").innerHTML = big([[dists.length, L("ov.where.d", "districts")], [pals.length, L("ov.where.p", "palikas")]]);
    var w = [];
    if (GRIEF && !GRIEF.suppressed) w.push([people(GRIEF.totals.conversations), L("ov.whom.gr", "grief conversations")], [people(GRIEF.totals.redFlags), L("ov.whom.red", "needing follow-up (Red flag)")]);
    if (TRAIN) w.push([TRAIN, L("ov.whom.tr", "training participations")]);
    w.push([{ t: "—", s: false }, L("ov.whom.5ws", "people reached by MHPSS services")]);
    $("#whomBig").innerHTML = big(w);
    $("#whomN").textContent = L("ov.whom.note", "People reached by MHPSS services will come from the 5Ws once the common indicators are agreed and the reporting form reopens. Grief and training figures cover all districts; the filters do not apply to them.");
    $("#whenBig").innerHTML = big([[day(SEED.compiled), L("ov.when.c", "first compilation of service records")], CONF.ok ? [L("ov.when.cf", "{a} of {n}", { a: CONF.answered, n: CONF.links }), L("ov.when.cfs2", "organisations have confirmed their own rows · read {t}", { t: stamp(CONF.at) })] : ["—", L("ov.when.cfna", "Confirmation answers could not be read; the first compilation is shown")], (GRIEF || TRAIN) ? [day(Date.now()), L("ov.when.r", "grief and training totals read")] : ["—", L("ov.when.rna", "Grief and training totals could not be read")]]);
    drawMap("#miniMap", false); legend("#lg1");
    drawMap("#bigMap", true); legend("#lg2");
    /* palika table */
    var keys = uniq(l.map(function (p) { return p.key; }));
    var byD = {}; keys.forEach(function (k) { var x = l.filter(function (p) { return p.key === k; })[0]; (byD[x.district] = byD[x.district] || []).push(x); });
    $("#palT").innerHTML = "<thead><tr><th>" + esc(L("ov.f.d", "District")) + "</th><th>" + esc(L("ov.f.p", "Palika")) + '</th><th class="n">' + esc(L("ov.col.orgs", "Organisations")) + "</th></tr></thead><tbody>" +
      Object.keys(byD).sort().map(function (d) { var list = byD[d].sort(function (a, b) { return (a.code ? 0 : 1) - (b.code ? 0 : 1) || a.palika.localeCompare(b.palika); }); return list.map(function (x, i) { var n = uniq(l.filter(function (p) { return p.key === x.key; }).map(function (p) { return p.org; })).length; return "<tr>" + (i ? "" : '<td rowspan="' + list.length + '"><b>' + esc(d) + "</b></td>") + "<td>" + esc(x.code ? x.palika : L("ov.dw", "District level")) + '</td><td class="n ' + hcls(n) + '">' + n + "</td></tr>"; }).join(""); }).join("") +
      '</tbody><tfoot><tr><td colspan="2"><b>' + esc(L("ov.total", "Total organisations")) + '</b></td><td class="n"><b>' + orgs.length + "</b></td></tr></tfoot>";
    /* presence matrix */
    $("#presT").innerHTML = "<thead><tr><th>" + esc(L("ov.f.d", "District")) + "</th><th>" + esc(L("ov.f.p", "Palika")) + "</th>" + GROUPS.map(function (g) { return "<th>" + esc(g.name) + "</th>"; }).join("") + "</tr></thead><tbody>" +
      Object.keys(byD).sort().map(function (d) { return byD[d].map(function (x, i) { return "<tr>" + (i ? "" : '<td rowspan="' + byD[d].length + '"><b>' + esc(d) + "</b></td>") + "<td>" + esc(x.code ? x.palika : L("ov.dw", "District level")) + "</td>" + GROUPS.map(function (g) { var o = uniq(l.filter(function (p) { return p.key === x.key && p.svc.some(function (s) { return g.codes.indexOf(s) >= 0; }); }).map(function (p) { return p.org; })); return '<td class="' + hcls(o.length) + '" style="font-size:12px">' + (o.length ? esc(nm(o, l)) : "") + "</td>"; }).join("") + "</tr>"; }).join(""); }).join("") + "</tbody>";
  }

  async function grief() { try { var s = await AccessAPI.griefSummary(""); if (s && s.protocol === "grief-summary/1") GRIEF = s; } catch (e) { GRIEF = null; } }
  async function training() { try { var d = await TRAINING_API.create(BaselineAuth).current(true); d.check(); var part = 0, held = 0; d.rows.forEach(function (r) { if (r.payload.counts_held_by_lead) held++; else part += r.payload.trained_total; }); var p = people(part); if (held && !p.s) p.t = "≥ " + p.t; TRAIN = p; } catch (e) { TRAIN = null; } }

  /* answers of the partner confirmation cards replace that organisation's compilation rows (owner decision 5 Dec 2026) */
  /* ok: false until the confirmation answers were read; then at = when (QC 6 Dec 2026: no "0 of 0" for a failed read) */
  var CONF = { ok: false, links: 0, answered: 0, at: null };
  async function confirmed() {
    if (!window.DirectoryConfirmed) return;
    try {
      var DC = await DirectoryConfirmed.load(); CONF = { ok: true, links: DC.links, answered: DC.answered, at: new Date() };
      /* own rows first, so a district keeps the spelling of the records (Chitwan, not Chitawan) */
      var cands = P.filter(function (p) { return p.code; }).map(function (p) { return { code: p.code, name: p.palika, district: p.district }; })
        .concat(GEO ? GEO.pal.map(function (x) { return { code: x.p, name: x.n, district: x.dn }; }) : []);
      Object.keys(DC.byOrg).forEach(function (org) {
        var c = DC.byOrg[org]; P = P.filter(function (p) { return p.org !== org; });
        c.points.forEach(function (pt) {
          var m = DirectoryConfirmed.resolve(pt, cands), seedName = m.code && P.filter(function (p) { return p.code === m.code; })[0];
          P.push({ org: org, district: m.district, palika: m.code ? (seedName ? seedName.palika : m.name) : pt.place, code: m.code, key: m.code || ("D:" + m.district), svc: pt.svc.slice(), last: c.at, confirmed: true });
        });
      });
      var x = uniq([].concat.apply([], P.map(function (p) { return p.svc.filter(function (s) { return s.indexOf("X:") === 0; }); }))).sort();
      groups(x);
    } catch (e) { /* no answers can be read: the compilation stays as it is */ }
  }

  var started = false;
  async function start() {
    if (started) return; started = true;
    var me = null; try { me = await AccessAPI.me(); } catch (e) { me = null; }
    $("#loading").hidden = true;
    if (!me || me.role !== "admin") { $("#noAccess").hidden = false; return; }
    var html = await (await fetch("directory.html", { cache: "no-cache" })).text();
    var m = html.match(/const SEED=(\{[\s\S]*?\});\n/); if (!m) { $("#noAccess").hidden = false; return; }
    load(JSON.parse(m[1]));
    await confirmed();
    $("#asof").textContent = L("ov.asof", "as of {d}", { d: day(Date.now()) });
    $("#app").hidden = false; filters(); paint();
    await Promise.all([grief(), training()]); paint();
  }
  /* tabs and filters */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".pb-tabs button"); if (!b) return;
    Array.prototype.forEach.call(document.querySelectorAll(".pb-tabs button"), function (x) { x.setAttribute("aria-selected", String(x === b)); });
    Array.prototype.forEach.call(document.querySelectorAll("[data-pane]"), function (p) { p.hidden = p.getAttribute("data-pane") !== b.getAttribute("data-tab"); });
  });
  ["#fD", "#fP", "#fO", "#fG"].forEach(function (id) { var el = $(id); if (el) el.addEventListener("change", function () { F = { d: $("#fD").value, p: $("#fP").value, o: $("#fO").value, g: $("#fG").value }; if (id === "#fD") { F.p = ""; if (F.o && !P.some(function (p) { return p.org === F.o && (!F.d || p.district === F.d); })) F.o = ""; } filters(); sync(); paint(); }); });
  tipOn("#miniMap"); tipOn("#bigMap");
  function hook() {
    if (!window.BaselineAuth || !BaselineAuth.onChange) return setTimeout(hook, 50);
    BaselineAuth.onChange(function (u, st) {
      if (u) start();
      else if (st && (st.restoration === "signed-out" || st.restoration === "failed")) { $("#loading").hidden = true; $("#noAccess").hidden = false; }
    });
  }
  hook();
  document.addEventListener("i18n:changed", function () { if (SEED) { filters(); paint(); } });
})();
