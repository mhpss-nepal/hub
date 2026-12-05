"""One way back on every page (owner decision, 5 Dec 2026).
The shared bar carries a trail under it: "← Dashboard › group › page" on dashboard pages and
"← Field forms › page" on form pages; none on the two home pages. The website link in the bar has
no arrow, so "←" only ever means going back. The page's own "← Dashboard home" row and the
"All forms" header buttons are hidden wherever the trail is shown."""
import pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parent
S = (ROOT / "assets/system-bar.js").read_text(encoding="utf-8")


class Trail(unittest.TestCase):
    def test_trail_and_no_arrow_on_the_website_link(self):
        self.assertIn('var trail = el("div", "mx-trail");', S)
        self.assertNotIn('el("span", "mx-ar", "←")', S)
        self.assertIn('return [[word("nav.forms", "Field forms"), ROOT + "form/"], [name]];', S)
        self.assertIn('var first = [word("nav.coordination", "Dashboard"), ROOT + "hub/"];', S)

    def test_old_ways_back_hidden_only_with_the_trail(self):
        self.assertIn("body.mx-has-trail .l2f-bar,body.mx-has-trail #dashboard>.dashbar{display:none!important}", S)
        self.assertIn("body.mx-has-trail .spacer+a[href='index.html']", S)

    def test_baseline_has_the_bar(self):
        b = (ROOT / "review-analytics-v48/index.html").read_text(encoding="utf-8")
        self.assertIn('data-l2-page="baseline"><script src="../assets/system-bar.js"></script>', b)

    def test_trail_words_in_both_languages(self):
        t = (ROOT / "assets/i18n-strings.js").read_text(encoding="utf-8")
        for k in re.findall(r'"(nav\.t\.[a-z0-9]+)"\]', S):
            self.assertEqual(t.count('"%s":' % k), 2, k)


if __name__ == "__main__":
    unittest.main()
