"""MSP ToT 1 registration desk (owner decisions, 2 Dec 2026).

The page reads only the msptot_* collections, after sign-in, and never shows evaluation answers
next to a person: the evaluation is anonymous (Annex 4), so the desk shows a count only."""
import json, pathlib, re, subprocess, unittest

HERE = pathlib.Path(__file__).resolve().parent
PAGE = (HERE / "msp-tot.html").read_text(encoding="utf-8")

# Cluster/sector question at registration (owner decision, 3 Dec 2026). The same codes are written by the
# registration form (Adib-Psych/msp-treasure-hunt tot1/survey.html) and accepted by the Firestore rules (mspPerson).
CLUSTERS = [["health", "Health"], ["protection", "Protection"], ["cp", "Child Protection"],
            ["gbv", "Gender-Based Violence"], ["shelter", "Shelter / CCCM"], ["wash", "WASH"],
            ["education", "Education"], ["fsn", "Food Security / Nutrition"], ["other", "Other"]]


def run_counts(people):
    """Runs the page's own clusterCounts() in node on synthetic records (no real data)."""
    lines = [l for l in PAGE.splitlines() if re.match(r"\s*(var CLUSTERS=|var NOT_ANSWERED=|function clusterCounts\()", l)]
    js = "\n".join(lines) + "\nprocess.stdout.write(JSON.stringify(clusterCounts(JSON.parse(process.argv[1]))));"
    return json.loads(subprocess.check_output(["node", "-e", js, json.dumps(people)], text=True))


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


    def test_cluster_list_complete_and_in_order(self):
        m = re.search(r"var CLUSTERS=(\[\[.*?\]\]);", PAGE)
        self.assertIsNotNone(m)
        self.assertEqual(json.loads(m.group(1)), CLUSTERS)

    def test_cluster_summary_counts_most_first_with_not_answered(self):
        people = ([{"cluster": "protection"}] * 3 + [{"cluster": "gbv"}] * 2 + [{"cluster": "health"}] * 2
                  + [{"cluster": "other", "clusterOther": "Disability"}]
                  + [{}, {"cluster": ""}, {"cluster": "nonsense"}])   # registered before the question / unknown
        out = run_counts(people)
        self.assertEqual([x["label"] for x in out[:4]], ["Protection", "Health", "Gender-Based Violence", "Other"])
        self.assertEqual([x["n"] for x in out[:4]], [3, 2, 2, 1])       # ties keep the form order
        self.assertEqual(out[-1], {"key": "", "label": "Not answered", "n": 3})
        self.assertEqual(len(out), len(CLUSTERS) + 1)
        self.assertEqual(sum(x["n"] for x in out), len(people))
        counts = [x["n"] for x in out[:-1]]
        self.assertEqual(counts, sorted(counts, reverse=True))

    def test_cluster_summary_empty_and_old_registrations(self):
        out = run_counts([{"name": "registered before 3 Dec"}] * 2)
        self.assertEqual(out[-1]["n"], 2)
        self.assertTrue(all(x["n"] == 0 for x in out[:-1]))
        self.assertEqual(run_counts([])[-1], {"key": "", "label": "Not answered", "n": 0})

    def test_cluster_card_shown_and_in_attendance_list(self):
        self.assertIn('id="clusters"', PAGE)
        self.assertIn("Participants by cluster/sector", PAGE)
        self.assertIn("renderClusters(P);", PAGE)
        self.assertIn('"Affiliation","Cluster/sector"', PAGE)


if __name__ == "__main__":
    unittest.main()
