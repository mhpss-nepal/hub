"""One frame for every Layer 2 page (QC 20 Nov 2026): the stand-alone pages wear the main
dashboard's frame, so moving between sections does not jump."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


class LayerTwoFrame(unittest.TestCase):
    def test_standalone_pages_wear_the_frame(self):
        for page, key in (("grief.html", "grief"), ("directory.html", "directory"), ("team.html", "team")):
            s = read(page)
            self.assertIn('data-l2-page="%s"' % key, s, page)
            self.assertIn('href="assets/l2-frame.css"', s, page)
            self.assertLess(s.index('src="assets/l2-frame.js"'), s.index('src="assets/codes.js"'), page)

    def test_frame_matches_the_main_dashboard(self):
        css, landing = read("assets/l2-frame.css"), read("assets/landing.css")
        self.assertIn("grid-template-columns:248px", css)
        self.assertIn(".dashlayout{display:grid;grid-template-columns:248px", landing)
        self.assertIn("background:#193d5b", css)
        self.assertIn(".sidebar{background:#193d5b", landing)
        self.assertIn("min-height:60px", css)

    def test_menus_list_the_same_sections_in_the_same_order(self):
        # 4 Dec 2026: the two hand-written lists became one registry (assets/dash-menu.js); both
        # rails draw from it. The order itself is locked in test_dash_menu.py.
        self.assertIn("window.DASH_MENU.render(", read("assets/l2-frame.js"))
        self.assertIn("root.DASH_MENU.render(", read("assets/instrument-homes.js"))
        self.assertNotRegex(read("assets/l2-frame.js"), r'\["(5ws|directory|grief|team)", "')

    def test_older_pages_wear_the_frame_too(self):
        for page, key, css, js in (("review-analytics-v48/index.html", "baseline", "../assets/l2-frame.css", "../assets/l2-frame.js"),
                                   ("legacy-dashboard.html", "sample", "assets/l2-frame.css", "assets/l2-frame.js")):
            s = read(page)
            self.assertIn('data-l2-page="%s"' % key, s, page)
            self.assertIn('href="%s"' % css, s, page)
            self.assertIn('src="%s"' % js, s, page)
        self.assertIn("<h1>Historical Baseline</h1>", read("review-analytics-v48/index.html"))
        self.assertIn("<h1>Sample Data</h1>", read("legacy-dashboard.html"))

    def test_the_page_heading_does_not_stick_over_the_content(self):
        # 4 Dec 2026: app.css makes .top sticky; the frame removes its background, so a sticky heading
        # would sit see-through on top of the tables when the page is scrolled. Inside the frame it is static.
        css = read("assets/l2-frame.css")
        rule = re.search(r"body\.l2-frame \.l2f-content header\.top\{([^}]*)\}", css)
        self.assertTrue(rule)
        for decl in ("position:static!important", "top:auto!important", "z-index:auto!important"):
            self.assertIn(decl, rule.group(1), decl)
        # no other heading inside the content area is sticky
        for page in ("directory.html", "grief.html", "directory-links.html", "msp-tot.html", "visits.html", "team.html", "legacy-dashboard.html"):
            self.assertNotRegex(read(page), r"\.(tbar|top)\{[^}]*position:sticky", page)

    def test_no_flash_of_the_wrong_state_while_signing_in(self):
        g = read("grief.html")
        # 4 Dec 2026: no sample data any more; while sign-in is restored the page shows one loading line
        self.assertIn('id="gLoading"', g)
        self.assertNotIn("gm-wait", g)
        self.assertIn('st.restoration!=="restoring"', g)
        t = read("team.html")
        self.assertIn('<div class="card hidden" id="signedOut">', t)
        self.assertNotIn("notice('Checking your approved account profile…')", read("assets/landing.js"))

    def test_scope_and_admin_items_do_not_arrive_late(self):
        f = read("assets/l2-frame.js")
        self.assertIn("sessionStorage", f)
        self.assertIn("/access/me", f)
        self.assertIn("DASH_MENU.resolve(page, location.hash)", f)      # the current item comes from the registry: page and #id
        self.assertIn("'all organisations'", read("assets/landing.js"))
        self.assertIn("BaselineAuth.onChange", f.split("var waits")[1])
        land = read("assets/landing.js")
        self.assertNotIn("$('dashNav').replaceChildren()", land)
        self.assertIn("sessionStorage.removeItem(SCOPE_KEY)", land)
        self.assertIn("#fbbar#fbbar{position:fixed", read("assets/l2-frame.css"))

    def test_team_page_offers_links_to_send(self):
        t = read("team.html")
        self.assertIn('id="shareBox"', t)
        for path in ("form/", "hub/team.html", "hub/grief.html"):
            self.assertIn('"%s"' % path, t)
        # 29 Nov 2026: the warning moved into step 2 of "Add someone to your team"
        self.assertIn("Giving access does not send anything by itself", t)

    def test_team_page_adds_people_in_three_steps(self):
        """29 Nov 2026: coordinators and focal points could not find how to give access to field staff.
        Adding someone is now the first card, in three numbered steps, and step 2 sends the sign-in
        message by email or WhatsApp to the person just added."""
        t = read("team.html")
        self.assertLess(t.index('id="addCard"'), t.index('id="peopleCard"'))
        self.assertLess(t.index('id="peopleCard"'), t.index('id="formChips"'))
        for s in ('id="inviteBox"', 'id="step2"', 'id="sendBox"', 'id="iMsg"', '"mailto:"', "https://wa.me/?text=", 'data-msg="'):
            self.assertIn(s, t)
        self.assertIn('$("#addCard").classList.add("hidden")', t)  # field staff never see it

    def test_team_page_counts_records_per_day_and_opens_on_red_flags(self):
        t = read("team.html")
        self.assertIn('id="day"', t)
        self.assertIn("r.day===day", t)
        self.assertIn('status="redflag"', t)
        self.assertIn('pending:"Received"', t)
        self.assertIn("function localDay", t)
        self.assertNotIn('when:(r.updatedAt||"").slice(0,10)', t)

    def test_routine_success_notice_is_not_shown(self):
        self.assertNotIn("Account access verified. Registration choices never change permissions.", read("assets/landing.js"))


if __name__ == "__main__":
    unittest.main()
