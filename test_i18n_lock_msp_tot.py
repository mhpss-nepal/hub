"""The MSP ToT kit stays English only (owner decision, 4 Dec 2026).

msp-tot.html declares <html data-i18n-lock="en">; assets/i18n.js then shows the page in English
whatever ?lang= or the remembered choice says, writes nothing to storage, mounts no language
switch and no machine-translation notice. This test pins the declaration and the four guards."""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent


class MspTotEnglishOnly(unittest.TestCase):
    def test_page_declares_the_lock(self):
        html = (ROOT / "msp-tot.html").read_text(encoding="utf-8")
        self.assertRegex(html, r'<html[^>]*\bdata-i18n-lock="en"')

    def test_engine_honours_the_lock(self):
        js = (ROOT / "assets/i18n.js").read_text(encoding="utf-8")
        self.assertIn('getAttribute("data-i18n-lock")', js)
        self.assertIn("if (LOCK && LANGS.some(function (l) { return l.code === LOCK; })) lang = LOCK;", js)
        self.assertIn("if (LOCK || next === lang) return;", js)  # no switch, no storage write
        self.assertIn("if (LOCK || LANGS.length < 2", js)       # no language buttons
        self.assertIn('if (LOCK || lang === "en" || document.getElementById("mtnote")) return;', js)  # no notice
        # the lock is set after pick() and before anything is applied
        self.assertLess(js.index("var lang = pick();"), js.index("lang = LOCK;"))
        self.assertLess(js.index("lang = LOCK;"), js.index("function apply("))


if __name__ == "__main__":
    unittest.main()
