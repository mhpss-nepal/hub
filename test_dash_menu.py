"""The dashboard menu has one registry and two rails (4 Dec 2026).

The main dashboard rail (assets/instrument-homes.js) and the rail of the stand-alone
Layer 2 pages (assets/l2-frame.js) both draw from assets/dash-menu.js. Adding an item
means adding one row there. These tests keep a new row from breaking the menu:
  a. both rails draw from the same registry, in the same order
  b. every row has a valid group and status
  c. archive, parked and manage items never appear in the main menu
  d. administrator-only items never appear for anyone else, panel included
  e. the direct links of parked and archive items still resolve
They need node (the same one the repository's other .cjs tests use).
"""
import json, re, shutil, subprocess, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def read(p): return (ROOT / p).read_text(encoding="utf-8")


class DashMenu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("node is not installed")
        cls.d = json.loads(subprocess.run([node, str(ROOT / "tests/dash-menu-check.cjs")], capture_output=True, text=True, check=True).stdout)
        cls.items = {i["key"]: i for i in cls.d["registry"]}

    def test_a_both_rails_draw_from_the_registry_in_the_same_order(self):
        d = self.d
        for admin in ("other", "admin"):
            main, frame = d[admin + "_main"], d[admin + "_frame"]
            self.assertEqual(main["groups"], frame["groups"], admin)
            self.assertEqual(main["list"], frame["list"], admin)
            self.assertEqual(main["arch"], frame["arch"], admin)
        # neither rail keeps a list of its own
        homes, frame = read("assets/instrument-homes.js"), read("assets/l2-frame.js")
        self.assertIn("root.DASH_MENU.render(", homes)
        self.assertIn("window.DASH_MENU.render(", frame)
        self.assertNotIn("ITEMS", frame)
        self.assertNotRegex(frame, r'\["(5ws|directory|grief|team)", "')
        # and every page that wears the frame loads the registry first
        for page in list(ROOT.glob("*.html")) + [ROOT / "review-analytics-v48/index.html"]:
            s = page.read_text(encoding="utf-8")
            m = re.search(r'<script src="([^"]*)assets/l2-frame\.js"', s)
            if m:
                self.assertIn('<script src="%sassets/dash-menu.js"></script>' % m.group(1), s, page.name)
                self.assertLess(s.index("assets/dash-menu.js"), s.index("assets/l2-frame.js"), page.name)
        idx = read("index.html")
        self.assertLess(idx.index("assets/dash-menu.js"), idx.index("assets/instrument-homes.js"))

    def test_a_menu_order_is_the_agreed_one(self):
        groups = [(g["title"], g["items"]) for g in self.d["admin_main"]["groups"]]
        # 5 Dec 2026 (owner decision): Overview for coordination leads first in Reports
        # 8 Dec 2026 (owner decision): Service Directory = Directory, Partner confirmations, School Health Nurses,
        # one page each; every form sits in a "Forms" group of its own beside Reports, Service Directory and Events
        self.assertEqual(groups, [("Reports", ["overview", "5ws", "training", "grief"]),
                                  ("Service Directory", ["directory", "dir-links", "dir-shn", "msp-followup"]),  # 10 Dec 2026 (owner decision)
                                  ("Events", ["msp-tot"]),
                                  ("Forms", ["all-forms"])])
        self.assertEqual(self.d["admin_main"]["list"], ["team", "visits", "access-vis"])
        # 5 Dec 2026 (owner decision): Sample Data left the menu
        self.assertEqual(self.d["admin_main"]["arch"], ["baseline"])
        self.assertEqual(self.items["sample"]["status"], "parked")

    def test_b_every_row_has_a_valid_group_and_status(self):
        d = self.d
        gkeys = [g["key"] for g in d["groups"]]
        self.assertEqual(len(gkeys), len(set(gkeys)))
        keys = [i["key"] for i in d["registry"]]
        self.assertEqual(len(keys), len(set(keys)), "duplicate key")
        for i in d["registry"]:
            self.assertIn(i["status"], d["statuses"], i["key"])
            if i["status"] == "menu":
                self.assertIn(i["group"], gkeys, i["key"])
            else:
                self.assertIsNone(i["group"], "%s is not in the main menu, so it has no group" % i["key"])
            self.assertTrue(bool(i.get("tab")) ^ bool(i.get("href")), "%s needs a tab or an href, not both" % i["key"])
            self.assertTrue(i["name"], i["key"])
        # order inside a group is unambiguous
        for g in gkeys:
            o = [i["order"] for i in d["registry"] if i["group"] == g]
            self.assertEqual(len(o), len(set(o)), g)
        # the groups of the menu are named by dictionary keys that exist in English
        for g in d["groups"]:
            self.assertIn(g["i18n"], re.findall(r'"(dm\.[a-z.]+)": "', read("assets/i18n-strings.js")))
        self.assertTrue(d["frozen"])

    def test_c_only_menu_items_reach_the_main_menu(self):
        for admin in ("other", "admin"):
            for mode in ("main", "frame"):
                r = self.d["%s_%s" % (admin, mode)]
                shown = [k for g in r["groups"] for k in g["items"]]
                for k in shown:
                    self.assertEqual(self.items[k]["status"], "menu", "%s in the %s menu" % (k, mode))
                for k, it in self.items.items():
                    if it["status"] == "menu" and (admin == "admin" or not (it.get("adminOnly") or it.get("ownerOnly"))):
                        self.assertIn(k, shown, k)
                    if it["status"] == "parked":
                        self.assertNotIn(k, shown + r["list"] + r["arch"], k)
                self.assertFalse(set(r["list"]) & set(r["arch"]))
                self.assertTrue(all(self.items[k]["status"] == "manage" for k in r["list"]))
                self.assertTrue(all(self.items[k]["status"] == "archive" for k in r["arch"]))
        # tabs are buttons in the main rail and links elsewhere
        self.assertEqual(self.d["admin_main"]["kinds"]["5ws"], "button")
        self.assertEqual(self.d["admin_frame"]["kinds"]["5ws"], "a")

    def test_d_admin_only_items_are_for_administrators_only(self):
        for mode in ("main", "frame"):
            r = self.d["other_" + mode]
            seen = [k for g in r["groups"] for k in g["items"]] + r["list"] + r["arch"]
            self.assertEqual([k for k in seen if self.items[k].get("adminOnly")], [], mode)
            self.assertNotIn("Events", [g["title"] for g in r["groups"]])      # a group nobody can see is not drawn
            self.assertIsNone(r["archTitle"])                                  # no Archive heading either
            self.assertEqual(r["list"], ["team"])                              # Team and access is for everyone
            self.assertTrue(r["adminInPanel"])                                  # the Administration node sits in the panel; the page hides it
        self.assertEqual(self.d["admin_main"]["archTitle"], "Archive")

    def test_d_the_administration_node_keeps_its_own_hide_switch(self):
        land = read("assets/landing.js")
        self.assertIn("$('adminNav').hidden=account?.role!=='admin'", land)
        idx = read("index.html")
        self.assertRegex(idx, r'<div class="dm-manage" id="dmManage"><div class="adminnav" id="adminNav" hidden><button id="openAdmin">')
        frame = read("assets/l2-frame.js")
        self.assertIn("adminNode:parent.ownerDocument.getElementById('adminNav')", read("assets/instrument-homes.js"))
        self.assertIn("adm.hidden = !isAdmin;", frame)
        self.assertIn("isAdmin = false; cardForms = []; paint(); adm.hidden = true;", frame)   # 8 Dec 2026: card forms reset on sign-out

    def test_e_direct_links_of_parked_and_archive_items_still_resolve(self):
        homes = read("assets/instrument-homes.js")
        data_keys = re.findall(r"\{key:'([a-z0-9-]+)'", homes.split("function nav(")[0])
        landing = read("assets/landing.js")
        self.assertIn("if(!ALL_HOMES.houses.some(h=>h.key===tab))tab=ALL_HOMES.firstTab()", landing)
        for k, it in self.items.items():
            if it.get("tab"):
                self.assertIn(k, data_keys, "%s has no home to open in the main dashboard" % k)
            else:
                target = it["href"].split("#")[0].split("?")[0]
                self.assertTrue((ROOT / target).exists() or (ROOT / target / "index.html").exists(), "%s -> %s" % (k, target))
        # the old per-house flags stay as they were: the registry and the houses agree
        for k in re.findall(r"\{key:'([a-z0-9-]+)',adminOnly:true", homes):
            self.assertTrue(self.items[k].get("adminOnly"), k)
        for k in re.findall(r"\{key:'([a-z0-9-]+)',hidden:true", homes):
            self.assertEqual(self.items[k]["status"], "parked", k)
        # names in the registry are the names the houses show
        for k, name in re.findall(r"\{key:'([a-z0-9-]+)'(?:[^{}]|\{[^{}]*\})*?name:'([^']+)'", homes.split("function nav(")[0]):
            if k in self.items and k != "directory":  # the menu says "Directory"; the page title is unchanged
                self.assertEqual(self.items[k]["name"], name, k)

    def test_service_directory_group_and_its_anchors(self):
        # 8 Dec 2026 (owner decision): one menu item, one page. Before, three items opened directory-links.html
        # at #hP / #hS / #hG, so every item showed partner links, schools and shortcuts together.
        items = [i for i in self.d["registry"] if i["group"] == "directory"]
        self.assertEqual([(i["key"], i["order"]) for i in sorted(items, key=lambda i: i["order"])],
                         [("directory", 10), ("dir-links", 20), ("dir-shn", 30), ("msp-followup", 40)])  # 10 Dec 2026 (owner decision)
        hrefs = {"directory": "directory.html", "dir-links": "directory-links.html", "dir-shn": "directory-schools.html",
                 "msp-followup": "msp-tot-followup.html"}
        for k, h in hrefs.items():
            self.assertEqual(self.items[k]["href"], h, k)
            self.assertFalse(self.items[k].get("hash"), k)
            self.assertFalse(self.items[k].get("page"), k)
            self.assertIn('data-l2-page="%s"' % k, read(h), h)
        self.assertEqual(self.items["dir-links"]["name"], "Partner confirmations")
        self.assertNotIn("dir-pages", self.items)
        self.assertTrue(self.items["dir-links"]["adminOnly"])
        self.assertTrue(self.items["dir-shn"]["adminOnly"])
        self.assertTrue(self.items["msp-followup"]["adminOnly"])
        self.assertFalse(self.items["directory"].get("adminOnly"))
        for admin, want in (("other", ["directory"]), ("admin", ["directory", "dir-links", "dir-shn", "msp-followup"])):
            for mode in ("main", "frame"):
                got = [g["items"] for g in self.d["%s_%s" % (admin, mode)]["groups"] if g["title"] == "Service Directory"]
                self.assertEqual(got, [want], (admin, mode))
        # the Forms group: one page, administrators only
        self.assertEqual((self.items["all-forms"]["group"], self.items["all-forms"]["href"]), ("forms", "all-forms.html"))
        self.assertTrue(self.items["all-forms"]["adminOnly"])
        self.assertIn('data-l2-page="all-forms"', read("all-forms.html"))
        # old addresses of the shared page still land on the right page
        page = read("directory-links.html")
        self.assertIn('if(location.hash==="#hS"){location.replace("directory-schools.html");return;}', page)
        self.assertIn('if(location.hash==="#hG"){location.replace("all-forms.html");return;}', page)
        r = self.d["resolve"]
        self.assertEqual(r["dir-links|"], "dir-links")
        self.assertEqual(r["directory|"], "directory")
        self.assertEqual(r["grief|#hS"], "grief")
        frame = read("assets/l2-frame.js")
        self.assertIn('addEventListener("hashchange"', frame)
        # names: the renamed item drops its old Nepali line (English shows until a reviewed line is added);
        # School Health Nurses and Directory keep one English and one Nepali entry
        t = read("assets/i18n-strings.js")
        self.assertIn('"dm.dir-links.t": "Partner confirmations"', t)
        self.assertEqual(len(re.findall(r'"dm\.dir-links\.t":', t)), 1)
        self.assertEqual(len(re.findall(r'"dm\.dir-pages\.', t)), 0)
        self.assertEqual(len(re.findall(r'"dm\.dir-shn\.t":', t)), 2)
        self.assertEqual(len(re.findall(r'"dm\.directory\.t":', t)), 2)

    def test_a_row_without_a_small_line_is_not_tall(self):
        self.assertIn("dm-nosub", read("assets/dash-menu.js"))
        self.assertRegex(read("assets/dash-menu.css"), r"a\.dm-nosub\{min-height:0")

    def test_the_rail_keeps_its_column_and_the_sticky_box_is_as_tall_as_the_screen(self):
        css = read("assets/dash-menu.css")
        self.assertRegex(css, r"\.dm-stick\{position:sticky;top:0;flex:none;[^}]*height:calc\(100vh - var\(--dm-top,0px\)\);height:calc\(100dvh - var\(--dm-top,0px\)\)\}")
        self.assertIn("--dm-top:135px", css)
        self.assertIn("--dm-top:114px", css)
        # the rail itself has no height of its own, so its colour runs the full column
        self.assertNotRegex(css, r"\.sidebar,\s*body\.l2-frame \.l2f-side\{[^}]*height:")
        self.assertRegex(css, r"\.dm-nav\{flex:1 1 auto;min-height:0;overflow-y:auto")
        self.assertRegex(css, r"\.dm-manage\{[^}]*flex:none")
        # on a phone the box does not stick: the open menu scrolls inside the rail
        self.assertRegex(css, r"max-width:760px\)\{\s*#dashboard \.sidebar\.open \.dm-stick")
        # compact items: the small line is hidden in the menu and kept as the item's title
        self.assertRegex(css, r"nav\.dm-nav a small[^{]*\{display:none!important\}")
        self.assertIn("min-height:42px", css)
        self.assertIn("min-height:44px", css)
        js = read("assets/dash-menu.js")
        self.assertIn('setAttribute("title", c.textContent)', js)
        for needle in ('setProperty("--dm-top"', 'getBoundingClientRect().top', '"scroll", later, { passive: true }', '"resize", later', "requestAnimationFrame"):
            self.assertIn(needle, js, needle)
        self.assertIn('class="dm-stick"', read("index.html"))
        self.assertIn('el("div", "dm-stick")', read("assets/l2-frame.js"))

    def test_the_sticky_box_the_manage_strip_and_the_panel_are_opaque(self):
        css = read("assets/dash-menu.css")
        for sel in (".dm-stick", ".dm-manage", ".dm-manage .dm-panel"):
            rules = re.findall(r"(?:^|[}/])\s*" + re.escape(sel) + r"\{([^}]*)\}", css)
            self.assertTrue(rules, sel)
            joined = ";".join(rules)
            self.assertRegex(joined, r"background:inherit", sel)
            self.assertNotRegex(joined, r"background:\s*transparent", sel)

    def test_the_manage_button(self):
        a = {x[0]: x[1:] for x in self.d["actions"]}
        self.assertEqual(a["start"], [True, "false"])
        self.assertEqual(a["open"], [False, "true"])
        self.assertEqual(a["escape"], [True, "false", True])      # Escape closes and the focus returns to the button
        self.assertEqual(a["outside"], [True, "false"])           # a click outside closes
        self.assertEqual(a["inside"], [False])                    # a click inside does not
        g = self.d["gear"]
        self.assertEqual((g["type"], g["popup"], g["controls"], g["panelId"], g["label"]), ("button", "true", "dm-panel", "dm-panel", "Manage"))
        css = read("assets/dash-menu.css")
        self.assertIn("position:sticky;bottom:0", css)            # pinned at the foot of the rail
        self.assertIn(":focus-visible", css)
        self.assertNotRegex(css, r"uppercase|letter-spacing:[.1-9]|box-shadow|gradient")
        # no colour of its own: every colour comes from the rail (assets/palet-bingkai.css), so no hex value here
        self.assertNotRegex(css, r"#[0-9a-fA-F]{3,8}\b")
        self.assertIn("margin-top:auto", css)                     # Manage sits at the foot of the rail
        self.assertIn("overflow-y:auto", css)                     # the menu scrolls inside the rail, above Manage
        self.assertIn("margin-bottom:6px", css)                   # the panel stands 6 px above the button

    def test_one_label_over_the_groups_and_plain_archive_rows(self):
        self.assertNotIn('nav.coordination', read("assets/l2-frame.js"))
        self.assertNotRegex(read("index.html"), r'<div class="navgroup"')
        self.assertIn('<span data-i18n="l2f.admin.t">Administration</span><small', read("index.html"))
        for k in ("baseline",):
            self.assertEqual(self.items[k]["blurb"], "", k)
        self.assertIn('el("nav", "dm-panel")', read("assets/dash-menu.js"))   # panel links wear the rail's own link style

    def test_new_keys_are_in_the_dictionary_in_english_and_nepali(self):
        # since 4 Dec 2026 (nepali-menu-4des2026) each has one English entry and one Nepali
        # machine draft, declared in _meta.source.machine
        t = read("assets/i18n-strings.js")
        machine = t[t.index("source: { machine: ["):t.index("human: [", t.index("source: { machine: ["))]
        for k in ("dm.grp.reports", "dm.grp.directory", "dm.grp.events", "dm.manage", "dm.archive"):
            self.assertEqual(len(re.findall(r'"%s":' % re.escape(k), t)), 2, k)
            self.assertIn('"%s",' % k, machine)


class FiveWsParked(unittest.TestCase):
    """5 Dec 2026 (owner decision): the 5Ws are parked. Only the system owner sees them, in every rail;
    a future administrator from WHO or EDCD does not. The server refuses the data to everyone else."""
    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        if not node:
            raise unittest.SkipTest("node is not installed")
        cls.d = json.loads(subprocess.run([node, str(ROOT / "tests/dash-menu-check.cjs")], capture_output=True, text=True, check=True).stdout)

    def shown(self, who, mode):
        r = self.d["%s_%s" % (who, mode)]
        return [k for g in r["groups"] for k in g["items"]] + r["list"] + r["arch"]

    def test_only_the_owner_sees_the_5ws(self):
        for mode in ("main", "frame"):
            self.assertIn("5ws", self.shown("admin", mode))
            self.assertNotIn("5ws", self.shown("other", mode))
            self.assertNotIn("5ws", self.shown("delegate", mode))
            self.assertEqual(self.d["admin_%s" % mode]["badges"], {"5ws": "Hidden · only you"})
            self.assertEqual(self.d["other_%s" % mode]["badges"], {})
        reports = [g["items"] for g in self.d["other_main"]["groups"] if g["title"] == "Reports"]
        self.assertEqual(reports, [["training", "grief"]])

    def test_owner_list_matches_the_rules(self):
        self.assertEqual(self.d["isOwner"], {"gmail": True, "who": True, "other": False, "empty": False})
        rules = sorted((ROOT / "assets" / "fb.js").read_text(encoding="utf-8").split("var OWNERS = [OWNER, ")[1:2])
        self.assertIn('"adib.asrori@who.int"', rules[0])
        self.assertIn('var OWNER = "asroriadib@gmail.com";', read("assets/fb.js"))

    def test_the_5ws_item_is_owner_only_not_admin_only(self):
        it = [i for i in self.d["registry"] if i["key"] == "5ws"][0]
        self.assertTrue(it.get("ownerOnly"))
        self.assertFalse(it.get("adminOnly"))
        self.assertIn("{key:'5ws',ownerOnly:true,", read("assets/instrument-homes.js"))

    def test_home_page_and_dashboard_do_not_open_the_5ws_for_others(self):
        idx = read("index.html")
        home = idx[idx.index('<section id="landing">'):]
        home = home[:home.index("</section>")]
        self.assertNotIn("5Ws", home)                                  # no 5Ws on the home page
        self.assertNotIn("5ws", home.lower().replace("hh-", ""))
        land = read("assets/landing.js")
        self.assertTrue("async function loadDashboard(){if(!ALL_HOMES.visible(tab))tab=ALL_HOMES.firstTab();" in land, "loadDashboard guard missing")
        self.assertTrue("ALL_HOMES.houses.filter(h=>h.source&&!h.ownerOnly)" in land, "form list filter missing")
        # only the first value of the variable may still say '5ws'; it is replaced before anything is drawn
        self.assertEqual(land.count("tab='5ws'"), 1, "tab='5ws' assigned again in landing.js")
        self.assertTrue("||'5ws'" not in land, "a fallback to the 5Ws house is back in landing.js")
        self.assertNotIn("house=5ws", read("assets/l2-frame.js"))
        for f in ("grief.html", "directory.html"):
            self.assertNotIn("house=5ws", read(f), f)

    def test_home_page_is_the_coordination_hub(self):
        """5 Dec 2026 (owner decision): six cards by area of work in the Sadar Hati look; every card is
        visible to everyone; a card that needs an account asks for sign-in when tapped; filtering by
        access happens after sign-in, never by hiding cards at the door."""
        idx = read("index.html")
        home = idx[idx.index('<section id="landing">'):]
        home = home[:home.index("</section>")]
        cards = re.findall(r'class="hh-card hh-c-([a-z]+)', home)
        self.assertEqual(cards, ["start", "start", "forms", "rep", "serv", "proj", "desk"])   # Start here + My account share a place
        self.assertEqual(len(re.findall(r'class="hh-card[^"]*"[^>]* hidden', home)), 1)        # only My account waits for sign-in
        for k in ("hh.start.h", "hh.forms.h", "hh.rep.h", "hh.serv.h", "hh.proj.h", "hh.desk.h"):
            self.assertIn('data-i18n="%s"' % k, home)
        for need in ("hh-c-rep", "hh-c-serv", "hh-c-proj", "hh-c-desk"):
            self.assertRegex(home, r'class="hh-card %s[^"]*"[^>]*data-needs="sign-in"' % need)
        self.assertNotRegex(home, r'class="hh-card hh-c-forms[^"]*"[^>]*data-needs')           # field forms open without an account
        for keep in ('id="session"', 'id="signOut"', 'data-view="login"', 'data-view="register"', 'data-view="dashboard"'):
            self.assertIn(keep, home)                                                           # landing.js still finds what it drives
        js = read("assets/hub-home.js")
        self.assertIn("e.stopPropagation(); ask(card)", js)
        self.assertIn('mine.hidden = !isOwner(u)', js)                                          # My entries (5Ws) for the owner only
        strings = read("assets/hub-home-strings.js")
        en = re.findall(r'"(hh\.[a-z.]+)": "', strings.split("var ne")[0])
        ne = re.findall(r'"(hh\.[a-z.]+)": "', strings.split("var ne")[1])
        self.assertEqual(sorted(en), sorted(ne))                                               # every line has a Nepali draft
        self.assertIn("src.machine.push(k)", strings)
        self.assertLess(idx.index("assets/hub-home-strings.js"), idx.index("assets/i18n.js"))
        self.assertLess(idx.index("assets/landing.js"), idx.index("assets/hub-home.js"))
        css = read("assets/hub-home.css")
        self.assertNotRegex(css.lower(), r"#(ffd700|ffc107|daa520|d4af37|c9a227|f5c542|e6b800|ffeb3b|fbc02d)\b")  # no gold or yellow

    def test_groups_open_and_close_and_the_name_is_the_parent(self):
        """5 Dec 2026 (owner request): the group name is the larger line with an open/close arrow, as on
        the Wakaf dashboard; the pages under it are smaller and set in."""
        for g in self.d["admin_main"]["groups"]:
            self.assertEqual(g["head"]["tag"], "button")
            self.assertEqual(g["head"]["expanded"], "true")
            self.assertEqual(g["head"]["controls"], g["head"]["boxId"])
            self.assertEqual(g["head"]["count"], str(len(g["items"])))
        c = self.d["collapse"]
        self.assertEqual(c["before"], [False] * len(c["before"]))
        self.assertEqual(c["after"], [True] * len(c["after"]))
        self.assertEqual(c["closed"][0], "false"); self.assertIn("dm-shut", c["closed"][1])
        self.assertEqual(c["reopened"], "true")
        css = read("assets/dash-menu.css")
        size = lambda sel: float(re.search(sel + r"\{[^}]*font-size:([0-9.]+)px", css).group(1))
        self.assertGreater(size(r"\.dm-gt"), size(r"body\.l2-frame \.l2f-side nav\.dm-nav \.dm-grp > a"))
        self.assertIn("mhpss-dm-shut", read("assets/dash-menu.js"))

    def test_tot_answer_key_is_for_the_owner_only(self):
        m = read("msp-tot.html")
        # 5 Dec 2026 (owner decision): closed even for the owner until "Show answer key" is pressed,
        # so the page can stand on the registration-desk screen
        self.assertIn('<span id="keyText" data-key-reveal hidden>Section B answer key (MSP team, Annex 3)', m)
        self.assertIn("<span data-key-reveal hidden>; question 2 counts only when", m)
        self.assertIn('id="keyBtn" data-owner-only hidden aria-expanded="false"', m)
        self.assertIn("DASH_MENU.isOwner(u.email)", m)
        self.assertIn('if(!own)Array.prototype.forEach.call(document.querySelectorAll("[data-key-reveal]")', m)
        self.assertNotIn("data-owner-only hidden>Section B", m)


if __name__ == "__main__":
    unittest.main()
