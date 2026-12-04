"""Helplines on the Service Directory page (owner decision 3A, 4 Dec 2026): only numbers that have been
confirmed are shown, on the page and in the Excel download. The other numbers stay in the data, unshown."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGE = (ROOT / "directory.html").read_text(encoding="utf-8")


class DirectoryHelplines(unittest.TestCase):
    def test_one_list_of_confirmed_numbers(self):
        m = re.search(r"const HELPLINES_CHECKED=(\[[^\]]*\]);", PAGE)
        self.assertTrue(m)
        self.assertEqual(json.loads(m.group(1)), ["1166"])
        self.assertIn("WHO Nepal / UN Nepal", PAGE)

    def test_only_listed_numbers_are_drawn_and_exported(self):
        self.assertIn("const checkedHelplines=()=>SEED.helplines.filter(h=>h.number&&HELPLINES_CHECKED.indexOf(h.number)>=0);", PAGE)
        self.assertIn('$("#hl").innerHTML=checkedHelplines().map(', PAGE)
        self.assertIn("json_to_sheet(checkedHelplines().map(", PAGE)
        # nothing else reads the whole list
        self.assertEqual(PAGE.count("SEED.helplines"), 1)
        # what the filter lets through, worked out on the real data
        seed = json.loads(re.search(r"const SEED=(\{.*?\});\n", PAGE, re.S).group(1))
        shown = [h["number"] for h in seed["helplines"] if h["number"] and h["number"] in ["1166"]]
        self.assertEqual(shown, ["1166"])
        # the other numbers are still kept in the data
        self.assertGreater(len(seed["helplines"]), 1)

    def test_no_line_about_numbers_missing_from_the_source(self):
        self.assertNotIn("hlNone", PAGE)
        self.assertNotIn("rdd.hl.none", PAGE)
        self.assertNotIn('data-i18n="rdd.hl.src"', PAGE)
        self.assertIn('data-i18n="rdd.hl.checked">Only numbers confirmed by the coordination team are shown here. Other helplines are added once each number has been checked with its operator.', PAGE)


if __name__ == "__main__":
    unittest.main()
