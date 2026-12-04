"""Referral Directory and Grief Mapping dashboards follow the ENG/NEP switch (29 Nov 2026).

Page text comes from the shared dictionary (rdd.* and gmd.* keys); the grief page uses the
Grief Conversation form's own keys for reactions, obstacles and needs. Service and
service-group names stay in English on purpose (technical MHPSS terms are not
machine-translated). This test keeps every key the two pages use present in English and
Nepali, listed as a machine draft, and keeps the pages re-rendering when the language changes."""
import re, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
S = (ROOT / "assets/i18n-strings.js").read_text(encoding="utf-8")
EN = S[S.find("\n  en:"):S.find("\n  ne:")]
NE = S[S.find("\n  ne:"):]
MACHINE = S[S.find("source: { machine: ["):S.find("human:", S.find("source: { machine: ["))]


# Keys added on 4 Dec 2026 (QC fixes) that have English only so far. The Nepali is written by the Nepali
# worker after this change; until then the page shows the English text. Remove a key from this set when its
# Nepali line is in the dictionary.
PENDING_NEPALI = {"gmd.k.redNeed", "gmd.loading", "gmd.signin.h", "gmd.signin.p", "gmd.fail", "rdd.hl.checked"}


def keys(page, prefix):
    t = (ROOT / page).read_text(encoding="utf-8")
    return t, sorted(set(re.findall(r'(?:data-i18n="|L\(")(%s\.[\w.]+)"' % prefix, t)))


class DashboardsNepali(unittest.TestCase):
    def check(self, page, prefix, minimum):
        t, ks = keys(page, prefix)
        self.assertGreaterEqual(len(ks), minimum)
        for k in ks:
            with self.subTest(key=k):
                self.assertIn('"%s":' % k, EN)
                if k in PENDING_NEPALI:
                    continue
                self.assertIn('"%s":' % k, NE)
                self.assertIn('"%s",' % k, MACHINE)
        self.assertIn('document.addEventListener("i18n:changed"', t)

    def test_directory(self):
        self.check("directory.html", "rdd", 70)

    def test_grief(self):
        self.check("grief.html", "gmd", 35)
        t = (ROOT / "grief.html").read_text(encoding="utf-8")
        for p in ('L("grief.rx."', 'L("grief.o.obstacles."', 'L("grief.o.needs."'):
            self.assertIn(p, t)
        # the live-data banner is its own element (no sample banner is left to overwrite)
        self.assertIn('id="gLive"', t)


if __name__ == "__main__":
    unittest.main()
