"""Service Directory links page (owner request, 3 Dec 2026).

One page for the coordination team with every directory link: partner confirmation links read after
sign-in (coordinator role in the Firestore rules), School Health Nurse school links and their public status,
and the directory pages. "View" must open partner links in the form's coordinator preview (&look=1)
so that opening from here does not mark a link as opened."""
import pathlib, re, unittest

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
        self.assertEqual(set(re.findall(r'all\("([a-z_]+)"', PAGE)), {"directory_validation", "directory_validation_responses", "shn_status"})
        self.assertIn('all("directory_validation",true)', PAGE)
        self.assertIn('all("directory_validation_responses",true)', PAGE)
        self.assertIn('h.Authorization="Bearer "+', PAGE)

    def test_view_uses_coordinator_preview(self):
        self.assertIn('CONFIRM+l._id+"&look=1"', PAGE)
        self.assertIn("copy(CONFIRM+L[", PAGE)

    def test_listed_in_frame_and_directory_page(self):
        menu = (HERE / "assets" / "dash-menu.js").read_text(encoding="utf-8")   # 4 Dec 2026: the frame's menu rows live in the registry
        self.assertIn('{ key: "dir-links"', menu)
        self.assertIn('name: "Links per organisation"', menu)
        self.assertIn('href="directory-links.html"', (HERE / "directory.html").read_text(encoding="utf-8"))


    def test_schools_grouped_by_district(self):
        # Adib 3 Dec 2026: expand / collapse per district (Nuwakot, Rasuwa, ...), closed by default.
        self.assertIn('<details class="dg" data-d="', PAGE)
        self.assertIn('id="sOpen">Expand all', PAGE)
        self.assertIn('id="sClose">Collapse all', PAGE)
        self.assertIn("isOpen=q?true:!!sOpen[d]", PAGE)


    def test_directory_pages_card_list_has_five_cards_in_order(self):
        # the two earlier forms (provider register, service point register) were archived on 4 Dec 2026,
        # so their cards were removed from the list; the five that remain keep their order
        body = PAGE[PAGE.index("function pages(){"):PAGE.index("function wire(){")]
        names = re.findall(r'\["([^"]+)","[^"]*",', body)
        self.assertEqual(names, ["Service Directory \u00b7 public page", "Service Directory \u00b7 dashboard", "Full directory form",
                                 "School status page", "Stage 2 \u00b7 service-point pins"])
        self.assertNotIn("earlier form", body)
        self.assertNotIn("/form/provider-register.html", body)
        self.assertNotIn("/form/service-point.html", body)

if __name__ == "__main__":
    unittest.main()
