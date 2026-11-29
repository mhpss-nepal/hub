"""5Ws Reports, Training & orientation, Provider register and Service points (review 29 Nov 2026).

The four sections drawn by script now use the shared dictionary (hst.* keys) so the ENG/NEP
switch reaches their bodies, show names instead of organisation/district codes, and share one
heading, view switch and panel head. This test keeps:
- every hst.* key the sections use present in English and Nepali and listed as a machine draft;
- each section repainting when the language changes;
- the Report form choice visible on 5Ws Reports only;
- the all-registrations view offered to administrators only (only they can read it);
- the reads, counts and exports unchanged (same API calls, same file names)."""
import re, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
S = (ROOT / "assets/i18n-strings.js").read_text(encoding="utf-8")
EN = S[S.find("\n  en:"):S.find("\n  ne:")]
NE = S[S.find("\n  ne:"):]
MACHINE = S[S.find("source: { machine: ["):S.find("human:", S.find("source: { machine: ["))]
FILES = ["assets/activity-surface.js", "assets/training-surface.js", "assets/directory-surface.js", "index.html"]


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


class HouseSectionsReview(unittest.TestCase):
    def test_keys_in_both_languages_and_marked_machine(self):
        keys = set()
        for f in FILES:
            keys |= set(re.findall(r"['\"](hst\.[\w.]+)['\"]", read(f)))
        self.assertGreaterEqual(len(keys), 90)
        for k in sorted(keys):
            with self.subTest(key=k):
                self.assertIn('"%s":' % k, EN)
                self.assertIn('"%s":' % k, NE)
                self.assertIn('"%s",' % k, MACHINE)

    def test_sections_follow_the_language_switch(self):
        kit = read("assets/house-kit.js")
        self.assertIn('document.addEventListener("i18n:changed"', kit)
        for f in FILES[:3]:
            with self.subTest(file=f):
                t = read(f)
                self.assertIn("K.onLang(", t)
                self.assertIn("relabel()", t)  # the listener is removed on destroy
        idx = read("index.html")
        self.assertLess(idx.find("assets/house-kit.js"), idx.find("assets/activity-surface.js"))
        self.assertLess(idx.find("assets/house-kit.js"), idx.find("assets/training-surface.js"))
        tr = read("training.html")
        self.assertLess(tr.find("assets/house-kit.js"), tr.find("assets/training-surface.js"))

    def test_report_form_choice_on_5ws_only(self):
        self.assertIn("lab.classList.toggle('src-off',tab!=='5ws')", read("assets/landing.js"))
        self.assertIn("label.src-off{display:none!important}", read("assets/instrument-homes.css"))

    def test_all_registrations_view_for_administrators_only(self):
        d = read("assets/directory-surface.js")
        self.assertIn("if(!admin)own=true;", d)
        self.assertIn("if(admin)host.append(sw.wrap);", d)
        self.assertIn("admin:account?.role==='admin'", read("assets/instrument-homes.js"))

    def test_reads_and_exports_unchanged(self):
        a = read("assets/activity-surface.js")
        for s in ("api.entries():api.current()", "'my-received-activity010.csv':'processed-activity010.csv'", "ACTIVITY_STORE.toCSV(records)", "id='activityExport'", "id='activityReadStatus'", "id='activityRows'", "id='activityJoint'"):
            self.assertIn(s, a)
        t = read("assets/training-surface.js")
        for s in ("api.entries():api.current(options.admin===true)", "'my-received-training.csv':'authorized-processed-training.csv'", "TRAINING_API.csv(selected())"):
            self.assertIn(s, t)
        d = read("assets/directory-surface.js")
        for s in ("api.entries():api.current(true)", "'private-'+kind+'-pending-review.csv'", "DIRECTORY_API.csv(fresh.rows)", "id='directoryReviewRows'", "id='directoryExport'", "id='directoryReadStatus'"):
            self.assertIn(s, d)


if __name__ == "__main__":
    unittest.main()
