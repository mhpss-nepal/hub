"""Machine-translation notice dropped where the Nepali passed the lessons re-test (29 Nov 2026).

Owner decision, 29 Nov 2026: the Nepali version no longer says "machine-translated" where the
drafts were re-tested against the lessons of the proofreading rounds (CMC-Nepal clinical
reviewer, forms round 1, 20-21 Nov 2026; IEC Chapter 1 SAFETY rows, 15 Nov 2026). This test keeps:
- tools/nepali-lessons-check.py at 0 blocking for every key shown without the notice;
- the checked list (_meta.source.checked + staffLanding keys) equal to tools/nepali-live-keys.txt;
- no protected wording (PHQ-9 items, consent, safeguarding, clinical) in the checked list;
- the notice logic: no notice when every machine string on the page is checked, the clinical and
  PHQ-9 lines kept where they apply, the full notice kept on a page with an unchecked draft."""
import json, re, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent


def strings():
    js = ("global.window={};global.document={querySelectorAll:()=>[],querySelector:()=>null};"
          "require(%r);require(%r);const S=window.I18N_STRINGS;"
          "process.stdout.write(JSON.stringify({checked:S._meta.source.checked,machine:S._meta.source.machine}))")
    return json.loads(subprocess.check_output(["node", "-e", js % (str(ROOT / "assets/i18n-strings.js"), str(ROOT / "assets/landing-strings.js"))]))


class NepaliNoticeChecked(unittest.TestCase):
    def test_lessons_check_clean_for_checked_keys(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/nepali-lessons-check.py"), "--checked"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:])
        self.assertIn("· 0 blocking", r.stdout)

    def test_checked_list_matches_the_live_key_file(self):
        d = strings()
        live = {l.strip() for l in (ROOT / "tools/nepali-live-keys.txt").read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.startswith("#")}
        self.assertEqual(set(d["checked"]), live)
        self.assertTrue(set(d["checked"]) <= set(d["machine"]))
        # 585 since 6 Dec 2026: team.add.s1 and team.add.noEmail left the checked list when
        # "work email" became "email", and team.role.* when the six role names arrived; their new
        # Nepali is a machine edit awaiting a native reviewer.
        self.assertGreaterEqual(len(live), 585)
        for k in live:
            self.assertFalse(k.startswith(("phq9.item", "consent.", "safeguard.", "clinical.")), k)
        # the two strings the reviewer asked to re-check in English stay out
        self.assertNotIn("dirf.040", live)
        self.assertNotIn("dirf.o.groups.TG-COM", live)

    def test_notice_logic(self):
        t = (ROOT / "assets/i18n.js").read_text(encoding="utf-8")
        self.assertIn('if ((SRC.checked || []).indexOf(key) < 0) unchecked++;', t)
        self.assertIn('if (kind === "full" && !cov.unchecked) {', t)
        self.assertIn('if (!cov.kept && !cov.validated) return;', t)
        self.assertIn('checked: [[].concat((cov && cov.kept) ? ["mt.clinicalKept.ne"] : [])', t)
        # the machine sentence is not part of the checked wording
        block = t[t.find("checked: [[]"):t.find("partial: [[")]
        self.assertNotIn("mt.notice", block)


if __name__ == "__main__":
    unittest.main()
