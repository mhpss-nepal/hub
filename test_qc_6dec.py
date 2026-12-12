"""QC of 6 Dec 2026 (independent check, four findings).
1. ToT desk: a registration made within 9-11 Dec (Nepal time) counts and stays listed before check-in; a test entry is
   one registered outside the window that never checked in.
2. ToT desk: the evaluation count on screen and both evaluation exports use the same window, both ends.
3. Overview: the selectors show exactly what the figures count (no organisation left on screen after a district change
   that the figures no longer apply).
4. Overview: a failed read of the confirmation answers shows "could not be read", never "0 of 0"."""
import json, pathlib, re, subprocess, unittest
ROOT = pathlib.Path(__file__).resolve().parent
OV = (ROOT / "assets/overview.js").read_text(encoding="utf-8")




class Overview(unittest.TestCase):
    def test_selectors_follow_the_figures(self):
        self.assertIn("function sync()", OV)
        self.assertIn('if (F.o && !P.some(function (p) { return p.org === F.o && (!F.d || p.district === F.d); })) F.o = ""; } filters(); sync(); paint();', OV)

    def test_unread_confirmations_are_not_zero(self):
        self.assertIn("var CONF = { ok: false, links: 0, answered: 0, at: null };", OV)
        self.assertIn('CONF.ok ? [L("ov.when.cf"', OV)
        self.assertIn('L("ov.when.cfna", "Confirmation answers could not be read; the first compilation is shown")', OV)


if __name__ == "__main__":
    unittest.main()
