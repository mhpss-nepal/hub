// Draws the dashboard menu from the registry into a small stand-in for the page, for
// an administrator and for anyone else, in both rails, and prints what was drawn as JSON.
// test_dash_menu.py reads the answer. No browser, no network.
const fs = require("fs"), path = require("path"), vm = require("vm");
const ROOT = path.resolve(__dirname, "..");

class N {
  constructor(tag) { this.tag = tag; this.children = []; this.attrs = {}; this.className = ""; this.hidden = false; this.parentNode = null; this.ls = {}; this.id = ""; this.textContent = ""; }
  get classList() { const s = this; return {
    add(c) { if (!s.className.split(" ").includes(c)) s.className = (s.className + " " + c).trim(); },
    contains(c) { return s.className.split(" ").includes(c); },
    remove(c) { s.className = s.className.split(" ").filter(x => x && x !== c).join(" "); } }; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return this.attrs[k] ?? null; }
  _take(n) { if (n.parentNode) n.parentNode.children = n.parentNode.children.filter(c => c !== n); n.parentNode = this; this.children.push(n); }
  appendChild(n) { this._take(n); return n; }
  append(...ns) { ns.forEach(n => this._take(n)); }
  replaceChildren(...ns) { this.children.forEach(c => c.parentNode = null); this.children = []; this.append(...ns); }
  addEventListener(t, f) { (this.ls[t] = this.ls[t] || []).push(f); }
  fire(t, e) { (this.ls[t] || []).forEach(f => f(Object.assign({ target: this }, e || {}))); }
  contains(n) { for (let x = n; x; x = x.parentNode) if (x === this) return true; return false; }
  focus() { document.activeElement = this; }
}
const document = { activeElement: null, ls: {}, createElement: t => new N(t), createElementNS: (ns, t) => new N(t),
  addEventListener(t, f) { (this.ls[t] = this.ls[t] || []).push(f); }, fire(t, e) { (this.ls[t] || []).forEach(f => f(e)); } };
const win = { document, I18N_STRINGS: { en: {} } }; win.window = win;
vm.createContext(win);
vm.runInContext(fs.readFileSync(path.join(ROOT, "assets/dash-menu.js"), "utf8"), win);
const M = win.DASH_MENU;

function walk(n, f) { f(n); n.children.forEach(c => walk(c, f)); }
function draw(admin, mode, owner) {
  const nav = new N("nav"), host = new N("div"), adminNode = new N("div"); adminNode.id = "adminNode";
  const o = { doc: document, nav, host, admin, owner: !!owner, current: "5ws", adminNode };
  if (mode === "main") Object.assign(o, { linkClass: "house-link", onTab: () => {} }); else o.base = "../";
  M.render(o);
  const head = g => g.children[0], gname = g => (head(g).children.find(c => c.className === "dm-gt-name") || head(g)).textContent;
  const groups = nav.children.map(g => ({ title: gname(g), role: g.attrs.role, items: g.children.slice(1).map(i => i.attrs["data-house"]),
    head: { tag: head(g).tag, expanded: head(g).attrs["aria-expanded"], controls: head(g).attrs["aria-controls"], boxId: g.id, count: (head(g).children.find(c => c.className === "dm-gt-n") || {}).textContent } }));
  const panel = host.__dmPanel, s = panel.__slots;
  const list = s.list.children.map(i => i.attrs["data-house"]);
  const arch = s.arch.children.slice(1).map(i => i.attrs["data-house"]);
  const archTitle = s.arch.children.length ? s.arch.children[0].textContent : null;
  const hrefs = []; walk(nav, n => { if (n.tag === "a") hrefs.push(n.attrs.href); }); walk(panel, n => { if (n.tag === "a") hrefs.push(n.attrs.href); });
  const kinds = {}; nav.children.forEach(g => g.children.slice(1).forEach(i => kinds[i.attrs["data-house"]] = i.tag));
  const adminInPanel = s.admin.children.some(c => c.id === "adminNode");
  const badges = {}; nav.children.forEach(g => g.children.slice(1).forEach(i => { const b = i.children.find(c => c.className === "dm-hidden"); if (b) badges[i.attrs["data-house"]] = b.textContent; }));
  return { groups, list, arch, archTitle, hrefs, kinds, adminInPanel, badges, host };
}
// a group opens and closes from its name; the group of the open page stays open
function collapse() {
  const nav = new N("nav"), host = new N("div");
  M.render({ doc: document, nav, host, admin: true, owner: true, current: "grief", linkClass: "house-link", onTab: () => {} });
  const g = nav.children.find(x => x.id === "dm-l-directory"), t = g.children[0];
  const before = g.children.slice(1).map(i => i.hidden);
  t.fire("click");
  const after = g.children.slice(1).map(i => i.hidden), closed = [t.attrs["aria-expanded"], g.className];
  t.fire("click");
  return { before, after, closed, reopened: t.attrs["aria-expanded"] };
}
const out = { registry: M.ITEMS, groups: M.GROUPS, statuses: M.STATUSES, frozen: Object.isFrozen(M), en: win.I18N_STRINGS.en };
for (const [who, admin, owner] of [["other", false, false], ["admin", true, true], ["delegate", true, false]]) for (const mode of ["main", "frame"]) { const r = draw(admin, mode, owner); delete r.host; out[who + "_" + mode] = r; }
out.isOwner = { gmail: M.isOwner("asroriadib@gmail.com"), who: M.isOwner("Adib.Asrori@who.int "), other: M.isOwner("laxman@cmc.example"), empty: M.isOwner("") };

// the panel: opens and closes from the button, from Escape, and from a click outside
const r = draw(true, "frame", true), host = r.host, gear = host.__dmGear, panel = host.__dmPanel, act = [];
act.push(["start", panel.hidden, gear.attrs["aria-expanded"]]);
gear.fire("click"); act.push(["open", panel.hidden, gear.attrs["aria-expanded"]]);
host.fire("keydown", { key: "Escape", preventDefault() {} }); act.push(["escape", panel.hidden, gear.attrs["aria-expanded"], document.activeElement === gear]);
gear.fire("click"); document.fire("click", { target: new N("div") }); act.push(["outside", panel.hidden, gear.attrs["aria-expanded"]]);
gear.fire("click"); document.fire("click", { target: panel.children[0] }); act.push(["inside", panel.hidden]);
out.resolve = {}; for (const [p, h] of [["dir-links", ""], ["dir-links", "#hP"], ["dir-links", "#hS"], ["dir-links", "#hG"], ["dir-links", "#unknown"], ["directory", ""], ["grief", "#hS"]]) out.resolve[p + "|" + h] = M.resolve(p, h);
out.actions = act; out.collapse = collapse(); out.gear = { type: gear.type, popup: gear.attrs["aria-haspopup"], controls: gear.attrs["aria-controls"], panelId: panel.id, label: gear.children[1].textContent };
console.log(JSON.stringify(out));
