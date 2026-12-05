/* MHPSS Nepal -- answers of the partner confirmation cards, as service points (5 Dec 2026, owner decision).
   Reads the open links (directory_validation) and their answers (directory_validation_responses) with the signed-in
   coordinator's token, as directory-links.html does; the Firestore rules decide who may read. The latest answer of
   each organisation is used. A service counts at a place when the organisation marked it "running" there.
   Codes are the Tool 4 keys the card offers; a service whose role is "first contact" also counts as FC.
   Returns { byOrg: { <orgName>: { at, points: [ { place, district, palikaName, svc:[codes] } ] } }, links, answered }.
   Read-only. */
(function (root) {
  "use strict";
  var FS = "https://firestore.googleapis.com/v1/projects/mhpss-nepal-hub/databases/(default)/documents";
  function dec(v) { if (!v) return null; if ("stringValue" in v) return v.stringValue; if ("booleanValue" in v) return v.booleanValue; if ("integerValue" in v) return +v.integerValue; if ("doubleValue" in v) return v.doubleValue; if ("timestampValue" in v) return v.timestampValue; if ("nullValue" in v) return null; if ("arrayValue" in v) return (v.arrayValue.values || []).map(dec); if ("mapValue" in v) { var o = {}, f = v.mapValue.fields || {}; Object.keys(f).forEach(function (k) { o[k] = dec(f[k]); }); return o; } return null; }
  async function all(col) {
    var tok = await root.BaselineAuth.token();
    var r = await fetch(FS + ":runQuery", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + tok }, body: JSON.stringify({ structuredQuery: { from: [{ collectionId: col }], limit: 500 } }) });
    if (!r.ok) throw new Error("HTTP " + r.status);
    return (await r.json()).filter(function (x) { return x.document; }).map(function (x) { var o = dec({ mapValue: { fields: x.document.fields || {} } }); o._id = x.document.name.split("/").pop(); return o; });
  }
  /* "Bidur, Nuwakot" -> { palikaName: "Bidur", district: "Nuwakot" } */
  function split(label) { var p = String(label || "").split(","); return { palikaName: (p[0] || "").trim(), district: (p[1] || "").trim() }; }
  function codesOf(a) { var c = []; if (a.code) c.push(String(a.code)); if (a.role === "first" && c.indexOf("FC") < 0) c.push("FC"); return c; }
  async function load() {
    var links = (await all("directory_validation")).filter(function (l) { return l.open && !l.test; });
    var resp = await all("directory_validation_responses");
    var byOrg = {}, answered = 0;
    links.forEach(function (l) {
      var mine = resp.filter(function (x) { return x.token === l._id; }).sort(function (a, b) { return String(a.at).localeCompare(String(b.at)); });
      if (!mine.length) return; answered++;
      var r = mine[mine.length - 1], A = r.answers || {}, pts = {};
      function add(label, codes) { if (!label || !codes.length) return; var k = label.trim(); var s = split(k); pts[k] = pts[k] || { place: k, palikaName: s.palikaName, district: s.district, svc: [] }; codes.forEach(function (c) { if (pts[k].svc.indexOf(c) < 0) pts[k].svc.push(c); }); }
      (l.rows || []).forEach(function (row) {
        var a = A[row.id]; if (!a) return; var codes = codesOf(a);
        (row.locations || []).forEach(function (loc) { var p = (a.places || {})[loc.id]; if (p && p.status === "running") add(loc.label, codes); });
        (a.newPlaces || []).forEach(function (p) { if (p.status === "running") add(p.place, codes); });
      });
      (r.added || []).forEach(function (s) { var codes = codesOf(s); (s.places || []).forEach(function (p) { if (p.status === "running") add(p.place, codes); }); });
      byOrg[l.orgName] = { at: r.at, points: Object.keys(pts).map(function (k) { return pts[k]; }) };
    });
    return { byOrg: byOrg, links: links.length, answered: answered };
  }
  /* finds the palika code for a place: candidates = [{ code, name, district }] */
  function norm(s) { return String(s || "").toLowerCase().replace(/\b(rural municipality|sub-metropolitan city|metropolitan city|municipality|gaunpalika|nagarpalika|rm)\b/g, " ").replace(/\s+/g, " ").trim(); }
  /* every district name of Nepal (codes.js), else the districts of the candidates */
  function districts(candidates) {
    var D = (root.CODES && root.CODES.DISTRICTS || []).map(function (d) { return d.name; });
    if (!D.length) D = candidates.map(function (c) { return String(c.district); });
    return D.filter(function (x, i, a) { return x && a.indexOf(x) === i; });
  }
  function isDistrict(x, candidates) { var n = norm(x); return districts(candidates).filter(function (d) { return d.toLowerCase() === n; })[0] || ""; }
  function match(pt, candidates) {
    var n = pt.palikaName.toLowerCase(), d = pt.district.toLowerCase();
    var hit = candidates.filter(function (c) { return (!d || String(c.district).toLowerCase() === d) && String(c.name).toLowerCase().indexOf(n) === 0; })[0];
    if (hit) return hit;
    /* places typed by partners (added services, new places) come in any order, e.g. "Nuwakot, Bidur Municipality,
       field office" (QC 5 Dec 2026): find the part that is a district, then a palika of that district among the others */
    var parts = String(pt.place || "").split(",").map(function (x) { return x.trim(); }).filter(Boolean);
    for (var i = 0; i < parts.length; i++) {
      var dist = isDistrict(parts[i], candidates); if (!dist) continue;
      for (var j = 0; j < parts.length; j++) {
        if (j === i) continue; var p = norm(parts[j]); if (p.length < 3) continue;
        hit = candidates.filter(function (c) { return String(c.district).toLowerCase() === dist.toLowerCase() && norm(c.name).indexOf(p) === 0; })[0];
        if (hit) return hit;
      }
    }
    return null;
  }
  /* a place written without "palika, district" (a hospital, "Remote (telephone)"): the first district named in it,
     else "Remote or national" */
  function resolve(pt, candidates) {
    var m = match(pt, candidates); if (m) return { district: m.district, code: m.code, name: m.name };
    var d = isDistrict(pt.district, candidates);
    if (!d) { var lab = String(pt.place || "").toLowerCase(); d = districts(candidates).filter(function (x) { return lab.indexOf(x.toLowerCase()) >= 0; })
      .sort(function (a, b) { return lab.indexOf(a.toLowerCase()) - lab.indexOf(b.toLowerCase()); })[0] || ""; }
    return { district: d || (root.I18N && I18N.t ? I18N.t("rdd.remote", "Remote or national") : "Remote or national"), code: "", name: "" };
  }
  root.DirectoryConfirmed = Object.freeze({ load: load, match: match, resolve: resolve });
})(window);
