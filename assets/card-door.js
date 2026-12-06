/* MHPSS Nepal -- the dashboard home for people who sign in with an access card (6 Dec 2026, owner decision).
   Coordinators, focal points and field staff of a partner organisation have no staff profile, so the home page
   used to greet them with "No staff profile registered". For them the notice becomes their door: organisation,
   role and the pages their access opens. Reads /access/me only; changes nothing on the server. */
(function () {
  "use strict";
  var ROLE = { coordinator: "Field Coordinator", focal: "Org Focal Point", field: "Field Staff", viewer: "Viewer" };
  var me = null, busy = false, seenModules = [];
  function T(k, en) { try { if (window.I18N && I18N.lang() !== "en") { var v = I18N.t(k); if (v && v !== k && v.charAt(0) !== "[") return v; } } catch (e) { /* English */ } return en; }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function orgName(c) { try { var o = window.CODES && CODES.orgByCode[c]; return o ? o.name : (c || ""); } catch (e) { return c || ""; } }
  function doors() {
    var d = [];
    /* a Viewer sees figures only: Grief Mapping when the owner has opened grief to viewers, and the Directory */
    if (me.role === "viewer") {
      if (seenModules.indexOf("grief") >= 0) d.push(["grief.html", T("door.grief", "Grief Mapping")]);
      d.push(["directory.html", T("door.dir", "Directory")]);
      return d;
    }
    if (me.canReview) d.push(["team.html", T("door.team", "Team and access")]);
    if ((me.forms || []).indexOf("grief") >= 0 && me.canReview) d.push(["grief.html", T("door.grief", "Grief Mapping")]);
    if ((me.forms || []).indexOf("directory") >= 0) d.push(["directory.html", T("door.dir", "Directory")]);
    d.push(["../form/", T("door.forms", "Field forms")]);
    return d;
  }
  function apply() {
    if (!me || busy) return; busy = true;
    try {
      var who = (me.role === "viewer" && !me.org ? T("team.g.all", "All organisations") : orgName(me.org)) + " · " + T("team.role." + me.role, ROLE[me.role]);
      var n = document.getElementById("accountNotice");
      if (n && (n.getAttribute("data-door") !== me.role || !n.querySelector(".door-a"))) {
        n.setAttribute("data-door", me.role); n.hidden = false; n.classList.add("door");
        n.innerHTML = '<b>' + esc(who) + '</b> <span>' + esc(T("door.lead", "Your access opens these pages:")) + "</span> " +
          doors().map(function (x) { return '<a class="door-a" href="' + x[0] + '">' + esc(x[1]) + "</a>"; }).join(" ");
      }
      var s = document.getElementById("session");
      if (s && /unregistered/.test(s.textContent)) s.textContent = s.textContent.replace(/unregistered/, who);
    } finally { busy = false; }
  }
  async function start() {
    if (me || !window.AccessAPI) return;
    var r = null; try { r = await AccessAPI.me(); } catch (e) { r = null; }
    if (!r || !r.role || r.role === "admin" || r.source === "admin") return;
    if (r.role === "viewer") { try { var v = await AccessAPI.visibility(); seenModules = (v && v.visible) || []; } catch (e) { seenModules = []; } }
    me = r; apply();
    new MutationObserver(apply).observe(document.body, { subtree: true, childList: true, characterData: true });
    document.addEventListener("i18n:changed", function () { var n = document.getElementById("accountNotice"); if (n) n.removeAttribute("data-door"); apply(); });
  }
  var css = document.createElement("style");
  css.textContent = "#accountNotice.door{background:#eef4fa;border:1px solid #c9d9ea;color:#20313b;padding:10px 14px;border-radius:10px}" +
    "#accountNotice.door .door-a{display:inline-block;margin:4px 8px 4px 0;padding:6px 12px;border-radius:8px;background:#1f5f8b;color:#fff;font-weight:700;text-decoration:none}";
  document.head.appendChild(css);
  if (window.BaselineAuth && BaselineAuth.onChange) BaselineAuth.onChange(function (u) { if (u) start(); });
  window.addEventListener("load", function () { setTimeout(start, 400); });
})();
