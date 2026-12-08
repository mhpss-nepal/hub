"""Reference rules of the Nepali clinical reviewer (6 Dec 2026), locked in tools/nepali-lessons-check.py:
B8 Latin full stop in Nepali (Nepali abbreviations such as वि.सं. and पृ. keep their dot), B3 series terms
(Health Talk = स्वास्थ्यसम्बन्धी छलफल, distressing experience = पीडादायी अनुभव), A3 a space before । and ?."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while not (ROOT / "tools/nepali-lessons-check.py").exists():
    ROOT = ROOT.parent

EN = {"t.stop": "Ask for help early.", "t.abbr": "Write the date in the Nepali calendar.",
      "t.talk": "Health Talk Guide for frontline workers", "t.space": "Ask for help early.",
      "t.distress": "After a distressing experience, sleep can be hard."}
NE = {"t.stop": "समयमै सहयोग माग्नुहोस्.", "t.abbr": "मिति वि.सं. मा लेख्नुहोस् ।",
      "t.talk": "अग्रपंक्तिका कार्यकर्ताका लागि स्वास्थ्य कुराकानी निर्देशिका", "t.space": "समयमै सहयोग माग्नुहोस्।",
      "t.distress": "नराम्रो घटनापछि निदाउन गाह्रो हुन सक्छ ।"}


def run(*extra):
    d = tempfile.mkdtemp()
    js = Path(d) / "i18n-strings.js"
    js.write_text("window.I18N_STRINGS=" + json.dumps({"en": EN, "ne": NE, "_meta": {"source": {"machine": list(EN)}}},
                                                       ensure_ascii=False) + ";", encoding="utf-8")
    return subprocess.run([sys.executable, str(ROOT / "tools/nepali-lessons-check.py"), "--strings", str(js), *extra],
                          capture_output=True, text=True).stdout


class ReferenceRules(unittest.TestCase):
    def test_latin_full_stop_blocks(self):
        out = run()
        self.assertIn("t.stop", out.split("B8")[1].split("\n\n")[0])

    def test_nepali_abbreviation_is_not_a_full_stop(self):
        self.assertNotIn("t.abbr", run())

    def test_series_terms_block(self):
        out = run()
        self.assertIn("t.talk", out)
        self.assertIn("t.distress", out)

    def test_space_before_danda_is_listed(self):
        out = run("--all")
        self.assertIn("A3 t.space", " ".join(out.split()))


if __name__ == "__main__":
    unittest.main()
