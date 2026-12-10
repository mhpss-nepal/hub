/* =====================================================================
   MHPSS Nepal -- the dashboard menu: one registry, two rails (4 Dec 2026)
   ---------------------------------------------------------------------
   The main dashboard rail (assets/instrument-homes.js, drawn in index.html)
   and the rail of every stand-alone Layer 2 page (assets/l2-frame.js) both
   draw from the registry below. To add an item to the menu, add ONE row to
   ITEMS. Nothing else needs to change.

   status
     menu     in the main menu, under the group named in `group`
     manage   in the Manage panel at the foot of the rail
     archive  in the Manage panel, under "Archive" (admin only)
     parked   in no menu; the direct link (?house=<key>) keeps working
   adminOnly  shown to administrators only, in the menu and in the panel
   cardForm   with adminOnly: also shown to a person whose access card carries this form
   ownerOnly  shown to the system owner only (5 Dec 2026: the parked 5Ws). Not the same as adminOnly:
              administrators from WHO and EDCD will be added later and must not see these items.
              Navigation is not authority: the server refuses parked modules to everyone else.
   tab        opens a section inside index.html (a button in the main rail,
              a link to index.html?view=dashboard&house=<key> elsewhere)
   href       a page of its own (relative to the hub folder)
   hash       the part of that page the item opens (an id on the page); two items may share a page
   page       the data-l2-page of the page the item lives on, when it is not the item's own key
   tkey/skey  dictionary keys of the name and the small line, when they are not l2f.<key>.t / .s
   ===================================================================== */
(function (root) {
  "use strict";

  /* icon: a small line drawing in front of the group name (24 x 24, drawn in the text colour) */
  var GROUPS = [
    { key: "reports",   name: "Reports",           i18n: "dm.grp.reports",   icon: '<path d="M4 20V10M10 20V4M16 20v-7M21 20H3"/>' },
    { key: "directory", name: "Service Directory", i18n: "dm.grp.directory", icon: '<path d="M12 21s7-6 7-11a7 7 0 10-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>' },
    { key: "events",    name: "Events",            i18n: "dm.grp.events",    icon: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>' },
    /* 8 Dec 2026 (owner decision): every form in one place, a group of its own beside Reports, Service Directory and Events */
    { key: "forms",     name: "Forms",             i18n: "dm.grp.forms",     icon: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h4"/>' }
  ];
  /* 5 Dec 2026 (owner request): each group opens and closes, like the Wakaf dashboard. What a person
     closed is remembered on this device; the group of the page that is open is always open. */
  var SHUT_KEY = "mhpss-dm-shut";
  function shutList() { try { var v = JSON.parse(root.localStorage.getItem(SHUT_KEY) || "[]"); return Array.isArray(v) ? v : []; } catch (e) { return []; } }
  function saveShut(list) { try { root.localStorage.setItem(SHUT_KEY, JSON.stringify(list)); } catch (e) { /* storage blocked */ } }
  var STATUSES = ["menu", "manage", "archive", "parked"];

  var ITEMS = [
    /* 5 Dec 2026 (owner decision): key figures for coordination leads; administrators only until the Viewer role exists */
    { key: "overview",      group: "reports",   order: 5,  status: "menu",    name: "Overview",                  blurb: "Key figures for coordination leads", href: "overview.html", adminOnly: true, tkey: "dm.overview.t", skey: "dm.overview.s" },
    { key: "5ws",           group: "reports",   order: 10, status: "menu",    name: "5Ws Reports",               blurb: "Activities by place and type",        tab: true, ownerOnly: true },
    { key: "training",      group: "reports",   order: 20, status: "menu",    name: "Training & orientation",    blurb: "Sessions and participants",           tab: true },
    { key: "grief",         group: "reports",   order: 30, status: "menu",    name: "Grief Mapping",             blurb: "By palika · totals only",         href: "grief.html" },
    /* 8 Dec 2026 (owner decision): one menu item, one page, one subject. Before, three items opened the same
       page (directory-links.html#hP/#hS/#hG), so every item showed partner links, schools and shortcuts together. */
    { key: "directory",     group: "directory", order: 10, status: "menu",    name: "Directory",                 blurb: "Who offers what, by palika",          href: "directory.html", tkey: "dm.directory.t" },
    { key: "dir-links",     group: "directory", order: 20, status: "menu",    name: "Partner confirmations",     blurb: "Link and answers per organisation",   href: "directory-links.html", adminOnly: true, tkey: "dm.dir-links.t", skey: "dm.dir-links.s" },
    { key: "dir-shn",       group: "directory", order: 30, status: "menu",    name: "School Health Nurses",      blurb: "School links and confirmation",       href: "directory-schools.html", adminOnly: true, cardForm: "shn", tkey: "dm.dir-shn.t", skey: "dm.dir-shn.s" },
    { key: "all-forms",     group: "forms",     order: 10, status: "menu",    name: "All forms",                 blurb: "Every form and public page",          href: "all-forms.html", adminOnly: true, tkey: "dm.all-forms.t", skey: "dm.all-forms.s" },
    { key: "msp-tot",       group: "events",    order: 10, status: "menu",    name: "MSP ToT registration",      blurb: "9-11 Dec · attendance and surveys", href: "msp-tot.html", adminOnly: true },
    /* 10 Dec 2026 (owner decision): follow-up of the contacts suggested at ToT 1; a page of its own (not counted in the Directory), listed in Service Directory */
    { key: "msp-followup",  group: "directory", order: 40, status: "menu",    name: "Contact follow-up (ToT 1)", blurb: "Suggested contacts · follow-up status", href: "msp-tot-followup.html", adminOnly: true },
    { key: "team",          group: null,        order: 10, status: "manage",  name: "Team and access",           blurb: "Add field staff · check records", href: "team.html" },
    { key: "visits",        group: null,        order: 20, status: "manage",  name: "Visit statistics",          blurb: "Website, forms and dashboard",        href: "visits.html", adminOnly: true },
    /* 6 Dec 2026 (owner decision): who takes part in each module and who can see each figure; the system owner only */
    { key: "access-vis",    group: null,        order: 30, status: "manage",  name: "Access and visibility",     blurb: "Organisations · who sees what",       href: "visibility.html", ownerOnly: true },
    { key: "baseline",      group: null,        order: 10, status: "archive", name: "Historical Baseline",       blurb: "",                           href: "review-analytics-v48/?source=historical", adminOnly: true },
    /* 5 Dec 2026 (owner decision): Sample Data (synthetic demo, window ended 30 Sep 2026) left the menu; the page stays reachable by its address. */
    { key: "sample",        group: null,        order: 80, status: "parked",  name: "Sample Data",               blurb: "",                           href: "legacy-dashboard.html?source=demo", adminOnly: true },
    /* the sources of the next two forms were archived on 4 Dec 2026; the rows stay parked, in no menu */
    { key: "providers",     group: null,        order: 10, status: "parked",  name: "Provider register",         blurb: "Registrations for review",            tab: true },
    { key: "servicepoints", group: null,        order: 20, status: "parked",  name: "Service points",            blurb: "Registrations for review",            tab: true },
    { key: "contacts",      group: null,        order: 30, status: "parked",  name: "Service contacts & referrals", blurb: "",                                 tab: true },
    { key: "referrals",     group: null,        order: 40, status: "parked",  name: "Referral outcomes",         blurb: "",                                    tab: true },
    { key: "phq9",          group: null,        order: 50, status: "parked",  name: "PHQ-9",                     blurb: "",                                    tab: true },
    { key: "selfreport",    group: null,        order: 60, status: "parked",  name: "Anonymous Self-report",     blurb: "",                                    tab: true },
    { key: "gbv",           group: null,        order: 70, status: "parked",  name: "GBV",                       blurb: "",                                    tab: true }
  ];

  var NEW_KEYS = {
    "dm.grp.reports": "Reports",
    "dm.grp.directory": "Service Directory",
    "dm.grp.events": "Events",
    "dm.grp.forms": "Forms",
    "dm.manage": "Manage",
    "dm.archive": "Archive",
    "dm.directory.t": "Directory",
    "dm.dir-links.t": "Partner confirmations",
    "dm.dir-links.s": "Link and answers per organisation",
    "dm.dir-shn.t": "School Health Nurses",
    "dm.dir-shn.s": "School links and confirmation",
    "dm.all-forms.t": "All forms",
    "dm.all-forms.s": "Every form and public page",
    "dm.hidden.only": "Hidden · only you"
  };
  /* English text for the new keys. Nepali is left out on purpose: the page
     shows the English text until a Nepali line is added to the dictionary. */
  function addKeys(S) {
    if (!S) return;
    if (S.en) for (var nk in NEW_KEYS) if (Object.prototype.hasOwnProperty.call(NEW_KEYS, nk) && S.en[nk] == null) S.en[nk] = NEW_KEYS[nk];
    /* 5 Dec 2026: Nepali machine draft for the owner badge, marked as machine text for the shared engine
       and queued for the Nepali reviewer. English is authoritative. */
    if (S.ne) for (var nd in NE_DRAFT) if (Object.prototype.hasOwnProperty.call(NE_DRAFT, nd) && S.ne[nd] == null) {
      S.ne[nd] = NE_DRAFT[nd];
      var src = S._meta && S._meta.source;
      if (src && src.machine && src.machine.indexOf && src.machine.indexOf(nd) < 0) { try { src.machine.push(nd); } catch (e) { /* frozen list */ } }
    }
  }
  var NE_DRAFT = { "dm.hidden.only": "लुकाइएको · तपाईंलाई मात्र" };
  /* On the Layer 2 pages the dictionary loads after this file: the keys are added the moment it
     arrives (5 Dec 2026), so no "[dm.hidden.only]" placeholder is ever drawn. */
  if (root.I18N_STRINGS) addKeys(root.I18N_STRINGS);
  else {
    try {
      Object.defineProperty(root, "I18N_STRINGS", { configurable: true, enumerable: true,
        get: function () { return undefined; },
        set: function (v) {
          Object.defineProperty(root, "I18N_STRINGS", { value: v, writable: true, configurable: true, enumerable: true });
          try { addKeys(v); } catch (e) { /* dictionary of another shape */ }
        } });
    } catch (e) { /* cannot watch: the page shows English */ }
  }

  /* ---- the system owner (5 Dec 2026) ----------------------------------
     The owner's two sign-ins, kept in step with isOwner() in the Firestore rules and with the owner
     bindings of the server. This copy only decides what the menu shows. */
  var OWNERS = ["asroriadib@gmail.com", "adib.asrori@who.int"];
  function isOwner(mail) { return OWNERS.indexOf(String(mail || "").trim().toLowerCase()) >= 0; }
  /* ---- the last known menu (5 Dec 2026, owner request: no jump while the sign-in restores) -------
     While the browser restores the sign-in (up to two seconds), the page does not yet know who is
     there. The menu then draws what this browser saw last time: two yes/no flags, no name or email.
     A sign-out or a different account clears them. Navigation is not authority: the server still
     refuses every page and record to an account that may not see it. */
  var ROLE_KEY = "mhpss-dm-role", authKnown = false, lastRender = null;
  function lastRole() { try { var v = JSON.parse(root.localStorage.getItem(ROLE_KEY) || "null"); return v && typeof v === "object" ? v : null; } catch (e) { return null; } }
  /* h: a short fingerprint of the account, so a different account on the same browser starts clean */
  function tag(mail) { var s = String(mail || "").trim().toLowerCase(), h = 5381; for (var i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) >>> 0; return h.toString(36); }
  function keepRole(admin, owner) {
    var u = currentUser();
    try { root.localStorage.setItem(ROLE_KEY, JSON.stringify({ a: !!admin, o: !!owner, h: u ? tag(u.email) : "" })); } catch (e) { /* storage blocked */ }
  }
  function dropRole() { try { root.localStorage.removeItem(ROLE_KEY); } catch (e) { /* storage blocked */ } }
  function currentUser() { try { return root.BaselineAuth && root.BaselineAuth.currentUser && root.BaselineAuth.currentUser(); } catch (e) { return null; } }
  function signedInOwner() {
    var u = currentUser();
    if (u) return isOwner(u.email);
    if (authKnown) return false;
    var r = lastRole(); return !!(r && r.o);
  }
  /* follow the sign-in once the sign-in script is there (it loads after this file on most pages) */
  (function hook() {
    var si = root.setInterval, ci = root.clearInterval;
    if (typeof si !== "function" || typeof ci !== "function") return;
    var waits = 0, t = si(function () {
      var A = root.BaselineAuth;
      if (A && A.onChange) {
        ci(t);
        try {
          A.onChange(function (u, st) {
            var r = st && st.restoration;
            if (u || r === "signed-out" || r === "failed") authKnown = true;
            if (!u && r === "signed-out") dropRole();
            if (u) { var old = lastRole(); keepRole(old && old.h === tag(u.email) ? old.a : false, isOwner(u.email)); }
            if (lastRender && (u || r === "signed-out")) render(lastRender);
          });
        } catch (e) { /* optional */ }
      } else if (++waits > 120) ci(t);
    }, 25);
  })();
  /* the small "Hidden · only you" label, after the first heading of a section the owner alone can see */
  function badge(doc) {
    var n = (doc || root.document).createElement("span");
    n.className = "dm-hidden"; n.setAttribute("data-i18n", "dm.hidden.only");
    n.textContent = tr("dm.hidden.only", "Hidden · only you");
    return n;
  }
  function badgeHeading(host) {
    if (!host || !host.querySelector || !signedInOwner()) return;
    var h = host.querySelector("h1, h2");
    if (h && !h.querySelector(".dm-hidden")) { h.appendChild(root.document.createTextNode(" ")); h.appendChild(badge()); }
  }

  /* ---- the model: what a person sees, as plain data ------------------ */
  /* cardForm (8 Dec 2026): an admin item that is also shown to a person whose access card carries that form
     (School Health Nurses: Unity in Health's focal point). The page itself asks the server again. */
  var cardForms = [];
  function seen(it, admin, owner) {
    if (it.ownerOnly) return !!owner;
    /* a card that carries module forms only (Unity in Health: 'shn') sees its module, the directory and its team */
    if (!admin && cardForms.length && cardForms.every(function (f) { return f === "shn"; }))
      return it.cardForm === "shn" || it.key === "directory" || it.key === "team";
    if (it.adminOnly && it.cardForm && cardForms.indexOf(it.cardForm) >= 0) return true;
    return !it.adminOnly || !!admin;
  }
  function sorted(list) { return list.slice().sort(function (a, b) { return a.order - b.order; }); }
  function groupIndex(k) { for (var i = 0; i < GROUPS.length; i++) if (GROUPS[i].key === k) return i; return -1; }

  function menuGroups(admin, owner) {
    return GROUPS.map(function (g) {
      return { group: g, items: sorted(ITEMS.filter(function (it) { return it.status === "menu" && it.group === g.key && seen(it, admin, owner); })) };
    }).filter(function (g) { return g.items.length; });
  }
  function listFor(status, admin, owner) { return sorted(ITEMS.filter(function (it) { return it.status === status && seen(it, admin, owner); })); }
  /* which item is current: the page, and the part of it that is open (the #id in the address) */
  function resolve(page, hash) {
    var h = String(hash || "").replace(/^#/, "");
    var here = sorted(ITEMS.filter(function (it) { return (it.page || it.key) === page; }));
    if (!here.length) return page;
    if (h) for (var i = 0; i < here.length; i++) if (here[i].hash === h) return here[i].key;
    return here[0].key;
  }
  function hasHash(h) { return ITEMS.some(function (it) { return it.hash === h; }); }
  function find(key) { for (var i = 0; i < ITEMS.length; i++) if (ITEMS[i].key === key) return ITEMS[i]; return null; }

  /* ---- drawing -------------------------------------------------------- */
  function tr(key, en) {
    try { if (root.I18N && root.I18N.lang() !== "en") { var v = root.I18N.t(key); if (v && v !== key) return v; } } catch (e) { /* English */ }
    return en;
  }
  var GEAR = '<circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>';

  /* --dm-top: how far the sticky box sits below the top of the screen. At the top of the page the box is
     as tall as the screen minus that; once the page has scrolled it is 0 and the box fills the screen. */
  var sticks = [], queued = false, listening = false;
  function measure(st) {
    var rail = st.parentNode;
    if (!rail || !rail.style || !st.getBoundingClientRect || st.offsetParent === null) return;
    rail.style.setProperty("--dm-top", Math.max(0, Math.round(st.getBoundingClientRect().top)) + "px");
  }
  function measureAll() { queued = false; sticks.forEach(measure); }
  function later() {
    if (queued) return; queued = true;
    (root.requestAnimationFrame || function (f) { return setTimeout(f, 16); })(measureAll);
  }
  function track(st) {
    if (!st || !st.classList || !st.classList.contains("dm-stick")) return;
    if (sticks.indexOf(st) < 0) sticks.push(st);
    measure(st);
    if (!listening && root.addEventListener) {
      listening = true;
      root.addEventListener("scroll", later, { passive: true });
      root.addEventListener("resize", later);
    }
  }
  function render(o) {
    lastRender = o;
    if (Array.isArray(o.forms)) cardForms = o.forms.slice();
    var d = o.doc || root.document, base = o.base || "";
    var owner = o.owner != null ? !!o.owner : signedInOwner();
    /* admin: true or false once the page knows the account; null or undefined while it is still
       asking the server, and then the last known answer of this browser is drawn */
    var admin;
    if (o.admin === true || o.admin === false) {
      admin = o.admin;
      if (currentUser()) keepRole(admin, owner);
    } else {
      admin = root.DASH_MENU ? root.DASH_MENU.lastAdmin() : false;
    }
    function el(tag, cls, text) { var n = d.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
    function i18n(node, key) { node.setAttribute("data-i18n", key); return node; }
    function label(it) {
      var tk = it.tkey || "l2f." + it.key + ".t", sk = it.skey || "l2f." + it.key + ".s";
      return [i18n(el("span", null, tr(tk, it.name)), tk),
              it.blurb ? i18n(el("small", null, tr(sk, it.blurb)), sk) : null];
    }
    function item(it, cls, asTab) {
      var n;
      if (it.tab && asTab) {
        n = el("button"); n.type = "button";
        n.onclick = function () { o.onTab(it.key); };
      } else {
        n = el("a", cls);
        n.setAttribute("href", base + (it.tab ? "index.html?view=dashboard&house=" + it.key : it.href));
      }
      n.setAttribute("data-house", it.key);
      if (!it.blurb) n.classList.add("dm-nosub");
      label(it).forEach(function (c) {
        if (!c) return;
        n.appendChild(c);
        if (String(c.tagName).toLowerCase() === "small" && c.textContent) n.setAttribute("title", c.textContent);
      });
      if (it.ownerOnly && owner) { var b = badge(d); n.insertBefore ? n.insertBefore(b, n.children[1] || null) : n.appendChild(b); }
      if (o.current === it.key) { n.classList.add("active"); n.setAttribute("aria-current", "page"); }
      return n;
    }

    /* the main menu, in groups */
    var nav = o.nav;
    nav.classList.add("dm-nav");
    nav.replaceChildren();
    track(nav.parentNode);
    var shut = shutList();
    menuGroups(admin, owner).forEach(function (g) {
      var key = g.group.key, box = el("div", "dm-grp"), title = el("button", "dm-gt");
      title.type = "button"; title.id = "dm-g-" + key; box.id = "dm-l-" + key;
      var ic = el("span", "dm-gt-ic"); ic.setAttribute("aria-hidden", "true");
      ic.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + (g.group.icon || "") + "</svg>";
      var name = i18n(el("span", "dm-gt-name", tr(g.group.i18n, g.group.name)), g.group.i18n);
      var count = el("span", "dm-gt-n", String(g.items.length)), chev = el("span", "dm-chev");
      count.setAttribute("aria-hidden", "true"); chev.setAttribute("aria-hidden", "true");
      title.append(ic, name, count, chev);
      box.setAttribute("role", "group"); box.setAttribute("aria-labelledby", title.id);
      title.setAttribute("aria-controls", box.id);
      box.appendChild(title);
      var rows = g.items.map(function (it) { var n = item(it, o.linkClass || "", !!o.onTab); box.appendChild(n); return n; });
      var here = g.items.some(function (it) { return it.key === o.current; });
      function set(open) {
        title.setAttribute("aria-expanded", String(open));
        box.classList[open ? "remove" : "add"]("dm-shut");
        rows.forEach(function (n) { n.hidden = !open; });
      }
      set(here || shut.indexOf(key) < 0);
      title.addEventListener("click", function () {
        var open = title.getAttribute("aria-expanded") !== "true", list = shutList().filter(function (k) { return k !== key; });
        if (!open) list.push(key);
        saveShut(list); set(open);
      });
      nav.appendChild(box);
    });

    /* Manage: a small button at the foot of the rail, a panel above it */
    var host = o.host;
    if (!host) return;
    var gear = host.__dmGear, panel = host.__dmPanel;
    if (!gear) {
      gear = el("button", "dm-gear"); gear.type = "button";
      gear.setAttribute("aria-haspopup", "true"); gear.setAttribute("aria-expanded", "false"); gear.setAttribute("aria-controls", "dm-panel");
      var svg = d.createElementNS ? d.createElementNS("http://www.w3.org/2000/svg", "svg") : el("span");
      svg.setAttribute("viewBox", "0 0 24 24"); svg.setAttribute("aria-hidden", "true"); svg.setAttribute("focusable", "false");
      svg.innerHTML = GEAR;
      gear.append(svg, i18n(el("span", null, tr("dm.manage", "Manage")), "dm.manage"));
      panel = el("nav", "dm-panel"); panel.id = "dm-panel"; panel.hidden = true;
      panel.setAttribute("aria-label", "Manage");
      var slots = { list: el("div", "dm-list"), admin: el("div", "dm-admin"), arch: el("div", "dm-arch") };
      panel.append(slots.list, slots.admin, slots.arch); panel.__slots = slots;
      host.__dmGear = gear; host.__dmPanel = panel;
      var close = function (back) { panel.hidden = true; gear.setAttribute("aria-expanded", "false"); if (back) gear.focus(); };
      gear.addEventListener("click", function () {
        var open = panel.hidden; panel.hidden = !open; gear.setAttribute("aria-expanded", String(open));
      });
      host.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) { e.preventDefault(); close(true); } });
      host.addEventListener("focusout", function (e) { if (!panel.hidden && e.relatedTarget && !host.contains(e.relatedTarget)) close(false); });
      d.addEventListener("click", function (e) { if (!panel.hidden && !host.contains(e.target)) close(false); });
      host.append(gear, panel);
      host.__dmClose = close;
    }
    var s = panel.__slots;
    s.list.replaceChildren(); s.arch.replaceChildren();
    listFor("manage", admin, owner).forEach(function (it) { s.list.appendChild(item(it, ((o.linkClass || "") + " dm-link").trim(), false)); });
    if (o.adminNode && o.adminNode.parentNode !== s.admin) s.admin.appendChild(o.adminNode);
    var arch = listFor("archive", admin, owner);
    if (arch.length) {
      s.arch.appendChild(i18n(el("div", "dm-sub", tr("dm.archive", "Archive")), "dm.archive"));
      arch.forEach(function (it) { s.arch.appendChild(item(it, ((o.linkClass || "") + " dm-link").trim(), false)); });
    }
  }

  root.DASH_MENU = Object.freeze({
    GROUPS: GROUPS, STATUSES: STATUSES, ITEMS: ITEMS,
    menuGroups: menuGroups, manageList: function (a, w) { return listFor("manage", a, w); },
    archiveList: function (a, w) { return listFor("archive", a, w); },
    OWNERS: OWNERS.slice(), isOwner: isOwner, signedInOwner: signedInOwner, badgeHeading: badgeHeading,
    lastAdmin: function () { var u = currentUser(), r = authKnown && !u ? null : lastRole(); return !!(r && r.a && (!u || r.h === tag(u.email))); },
    find: find, groupIndex: groupIndex, resolve: resolve, hasHash: hasHash, render: render
  });

  /* the styles travel with the script */
  var me = root.document && root.document.currentScript && root.document.currentScript.src;
  if (me && root.document.head) {
    var l = root.document.createElement("link");
    l.rel = "stylesheet"; l.href = me.replace(/dash-menu\.js(\?.*)?$/, "dash-menu.css");
    root.document.head.appendChild(l);
  }
})(window);
