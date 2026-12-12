"""Service Directory links page (owner request, 3 Dec 2026).

One page for the coordination team with every directory link: partner confirmation links read after
sign-in (coordinator role in the Firestore rules), School Health Nurse school links and their public status,
and the directory pages. "View" must open partner links in the form's coordinator preview (&look=1)
so that opening from here does not mark a link as opened."""
import os, pathlib, re, unittest

HERE = pathlib.Path(__file__).resolve().parent
PAGE = (HERE / "directory-links.html").read_text(encoding="utf-8")


class DirectoryLinks(unittest.TestCase):
    def test_bar_frame_and_sign_in(self):
        body = PAGE[PAGE.index("<body"):]
        self.assertIn('data-l2-page="dir-links"', body)
        self.assertTrue(body.split(">", 1)[1].lstrip().startswith('<script src="assets/system-bar.js"></script>'))
        for s in ("assets/l2-frame.css", "assets/l2-frame.js", "review-current-v51/current-auth.js", "assets/access-api.js"):
            self.assertIn(s, PAGE)

    def test_reads_only_directory_collections(self):
        # 8 Dec 2026: partner confirmations only; the schools (shn_status) moved to directory-schools.html
        self.assertEqual(set(re.findall(r'all\("([a-z_]+)"', PAGE)), {"directory_validation", "directory_validation_responses"})
        self.assertIn('all("directory_validation",true)', PAGE)
        self.assertIn('all("directory_validation_responses",true)', PAGE)
        self.assertIn('h.Authorization="Bearer "+', PAGE)

    def test_view_uses_coordinator_preview(self):
        self.assertIn('CONFIRM+l._id+"&look=1"', PAGE)
        self.assertIn("copy(CONFIRM+L[", PAGE)

    def test_listed_in_frame_and_directory_page(self):
        menu = (HERE / "assets" / "dash-menu.js").read_text(encoding="utf-8")   # 4 Dec 2026: the frame's menu rows live in the registry
        self.assertIn('{ key: "dir-links"', menu)
        self.assertIn('name: "Partner confirmations"', menu)
        # owner decision 8 Dec 2026: the "Links and status · Team and access" pair under the Service Directory
        # title repeated the menu and is gone; the page is reached from the menu (Partner confirmations) only.
        d = (HERE / "directory.html").read_text(encoding="utf-8")
        self.assertNotIn('data-i18n="hubDash.linksStatus"', d)
        self.assertIn('href: "directory-links.html"', menu)


    def test_only_partner_confirmations_8dec2026(self):
        # owner decision 8 Dec 2026: this page is the partner confirmations only
        self.assertIn("<h1>Partner confirmations</h1>", PAGE)
        for gone in ('id="hS"', 'id="hG"', 'id="sGroups"', "function pages(){", "Schools confirmed", "SCHOOL="):
            self.assertNotIn(gone, PAGE)


class SchoolsPage8Dec2026(unittest.TestCase):
    """School Health Nurse school links on a page of their own (owner decision, 8 Dec 2026)."""
    P = (HERE / "directory-schools.html").read_text(encoding="utf-8")
    def test_frame_sign_in_and_reads(self):
        self.assertIn('data-l2-page="dir-shn"', self.P)
        for s in ("assets/l2-frame.js", "review-current-v51/current-auth.js", "assets/access-api.js"):
            self.assertIn(s, self.P)
        # 8 Dec 2026 (owner decisions 1A/2A): the server decides access (/shn/list: the system owner and Unity in
        # Health's focal point); the coordination read of directory_validation is no longer the check. The school
        # status stays a public read.
        self.assertEqual(set(re.findall(r'all\("([a-z_]+)"', self.P)), {"shn_status"})
        self.assertIn('AccessAPI.call("/shn/list")', self.P)
    def test_schools_grouped_by_district(self):
        # Adib 3 Dec 2026: expand / collapse per district (Nuwakot, Rasuwa, ...), closed by default.
        self.assertIn('<details class="dg" data-d="', self.P)
        self.assertIn('id="sOpen">Expand all', self.P)
        self.assertIn('id="sClose">Collapse all', self.P)
        self.assertIn("isOpen=q?true:!!sOpen[d]", self.P)
    def test_no_partner_parts(self):
        for gone in ('id="pRows"', 'id="ansCard"', "directory_validation_responses", "function pages(){"):
            self.assertNotIn(gone, self.P)


class AllForms8Dec2026(unittest.TestCase):
    """Every form in one place, the "Forms" group of the menu (owner decision, 8 Dec 2026)."""
    P = (HERE / "all-forms.html").read_text(encoding="utf-8")
    def test_cards(self):
        for n in ("Field forms page", "Training & orientation report", "Grief Conversation", "Register a new service point",
                  "Partner confirmation links", "School confirmation links", "School status page", "Service Directory \u00b7 public page",
                  "Who should we contact in your district?", "Contact follow-up (ToT 1)"):
            self.assertIn(n, self.P)
        # 12 Dec 2026 (owner decision): the MSP ToT 1 forms and desk moved to msp-nepal.github.io
        for gone in ("MSP ToT 1 · 9", "adib-psych.github.io", "msp-tot.html"):
            self.assertNotIn(gone, self.P)
        for gone in ("/form/provider-register.html", "/form/service-point.html", "5ws-report.html"):  # archived 4 Dec; 5Ws parked 5 Dec
            self.assertNotIn(gone, self.P)
    def test_not_the_retired_address(self):
        self.assertFalse((HERE / "forms.html").exists())
        self.assertIn('target="_blank" rel="noopener"', self.P)


class PartnerAnswers5Dec2026(unittest.TestCase):
    """Adib 5 Dec 2026: the coordination team reads each organisation's answers here, in the words of its link."""
    def setUp(self):
        self.h = PAGE
    def test_answers_panel_and_download(self):
        self.assertIn('id="ansCard"', self.h)
        self.assertIn('id="dlA"', self.h)
        self.assertIn('Service Directory partner answers.csv', self.h)
    def test_reads_in_link_words(self):
        self.assertIn('function typeName(L,c)', self.h)
        self.assertIn('x.show!==undefined?(x.show?x.show+" · ":""):x.code+". "', self.h)
        self.assertIn('if(A._org)', self.h)
    def test_latest_answer_counts(self):
        self.assertIn('var L=linkOf(l),last=l.resp[l.resp.length-1]', self.h)
    def test_answers_csv_carries_ids_5dec2026(self):
        # Back-translation (owner, 5 Dec 2026): each answer line keeps the card's Row ID and Place ID, so it can be
        # traced to the Back-Translation Key and the partner's original records.
        self.assertIn('"Source","Row ID","Place ID","Service","Proposed type"', PAGE)
        self.assertIn("(a.places||{})[loc.id]||{},row.id,loc.id);", PAGE)


if __name__ == "__main__":
    unittest.main()


class AnswersPanel6Dec2026(unittest.TestCase):
    """Adib 6 Dec 2026: Answers opened a long card below the table, out of view. It is now a side panel with Close."""
    h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "directory-links.html"), encoding="utf-8").read()

    def test_panel_is_a_dialog_with_close(self):
        self.assertIn('id="ansCard" role="dialog" aria-modal="true"', self.h)
        self.assertIn('id="ansClose"', self.h)
        self.assertIn('id="ansBack"', self.h)
        self.assertIn("#ansCard.ans{position:fixed", self.h)

    def test_close_by_button_backdrop_and_escape(self):
        self.assertIn('$("ansClose").onclick=closeAns;$("ansBack").onclick=closeAns;', self.h)
        self.assertIn('e.key==="Escape"&&shown', self.h)

    def test_panel_names_the_organisation_and_row_is_marked(self):
        self.assertIn('$("hA").textContent="Answers · "+l.orgName;', self.h)
        self.assertIn("<tr data-id=", self.h)
        self.assertIn("tr.on td{", self.h)
