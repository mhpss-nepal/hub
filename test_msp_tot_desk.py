"""MSP ToT 1 registration desk (owner decisions, 2 Dec 2026).

The page reads only the msptot_* collections, after sign-in, and never shows evaluation answers
next to a person: the evaluation is anonymous (Annex 4), so the desk shows a count only."""
import pathlib, re, unittest

HERE = pathlib.Path(__file__).resolve().parent
PAGE = (HERE / "msp-tot.html").read_text(encoding="utf-8")


class MspTotDesk(unittest.TestCase):
    def test_bar_first_and_sign_in_scripts(self):
        body = PAGE[PAGE.index("<body"):]
        self.assertTrue(body.split(">", 1)[1].lstrip().startswith('<script src="assets/system-bar.js"></script>'))
        for s in ("review-current-v51/current-auth.js", "assets/access-api.js"):
            self.assertIn(s, PAGE)

    def test_reads_only_workshop_collections(self):
        cols = set(re.findall(r'all\("([a-z_]+)"\)', PAGE))
        self.assertEqual(cols, {"msptot_people", "msptot_attendance", "msptot_responses"})
        self.assertIn("Authorization:\"Bearer \"+tok", PAGE)

    def test_evaluation_is_a_count_not_linked_to_names(self):
        self.assertIn("anonymous: count only", PAGE)
        self.assertIn('x.form!=="eval"&&codes[x.pid]', PAGE)   # pre/post export only
        self.assertNotIn("p.eval", PAGE)

    def test_no_links_to_field_forms(self):
        self.assertNotIn("../form/", PAGE)
        self.assertNotIn("/form/", PAGE.replace("adib-psych.github.io/msp-treasure-hunt", ""))


if __name__ == "__main__":
    unittest.main()
