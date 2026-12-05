"""Early trial pages retired (owner decision, 5 Dec 2026).
access.html, forms.html, field-output-home.html, inbox.html and coverage.html are removed, so their
addresses answer "not found"; Sample Data is out of the menu; the
audit wording of 4 Dec that was still on screen is replaced."""
import pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parent
read = lambda p: (ROOT / p).read_text(encoding="utf-8")


class Retired(unittest.TestCase):
    def test_retired_pages_are_gone(self):
        # 5 Dec 2026 (owner decision): no notice, the old addresses answer "not found" (404)
        for p in ("access.html", "forms.html", "field-output-home.html", "inbox.html", "coverage.html"):
            with self.subTest(page=p):
                self.assertFalse((ROOT / p).exists())
        for p in ("index.html", "directory.html", "grief.html", "team.html", "legacy-dashboard.html",
                  "directory-links.html", "msp-tot.html", "overview.html", "visits.html", "assets/dash-menu.js"):
            s = read(p)
            for gone in ('href="access.html', 'href="forms.html', 'href="field-output-home.html', 'href="inbox.html', 'href="coverage.html'):
                self.assertNotIn(gone, s, p)

    def test_sample_data_out_of_the_menu(self):
        self.assertRegex(read("assets/dash-menu.js"), r'key: "sample",[^\n]*status: "parked"')

    def test_audit_wording_gone_from_screen(self):
        d, l = read("directory.html"), read("directory-links.html")
        for gone in ("The 106 schools", "Mangsir 2083", "The map appears once organisations"):
            self.assertNotIn(gone, d)
        self.assertIn('data-i18n="rdd.tab.rows">Organisation by palika<', d)
        self.assertIn("Unity in Health (UIH) runs the School Health Nurse programme in 117 schools.", d)
        self.assertNotIn("Stage 2 · service-point pins", l)
        self.assertNotIn("Partner confirmation links · Stage 1</h2>", l)
        for f in ("assets/activity-surface.js", "assets/training-surface.js"):
            self.assertNotIn("Counts held by the lead organisation", read(f))


if __name__ == "__main__":
    unittest.main()
