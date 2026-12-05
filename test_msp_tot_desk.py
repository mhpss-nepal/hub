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


def run_scoring(expr, payload):
    """Runs the page's own scoring block (SCORING START..END) in node on synthetic records (no real data)."""
    block = PAGE[PAGE.index("// SCORING START"):PAGE.index("// SCORING END")]
    js = block + "\nvar D=JSON.parse(process.argv[1]);process.stdout.write(JSON.stringify(" + expr + "));"
    return json.loads(subprocess.check_output(["node", "-e", js, json.dumps(payload)], text=True))


KEY = {"b1": "d", "b2": "abde", "b3": "d", "b4": "c", "b5": "c"}
A7 = {"a%d" % i: 7 for i in range(1, 9)}
A3 = {"a%d" % i: 3 for i in range(1, 9)}


def person(code, pre=None, post=None):
    p = {"code": code, "name": "Synthetic " + code}
    if pre is not None:
        p["pre"] = {"answers": pre, "at": "2026-12-09T03:00:00Z"}
    if post is not None:
        p["post"] = {"answers": post, "at": "2026-12-11T10:00:00Z"}
    return p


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

    # Live scoring (owner request, 5 Dec 2026): scores appear on the desk as each survey arrives,
    # Section B against the MSP answer key (Annex 3), and rows ready for the MSP M&E Template V2.
    def test_answer_key_is_annex_3(self):
        self.assertEqual(run_scoring("KEYB", {}), KEY)

    def test_section_b_all_correct_options_and_nothing_else(self):
        out = run_scoring("D.map(score)", [KEY, dict(KEY, b2="abcde"), dict(KEY, b2="abd"), {}, dict(KEY, b1="a", b5="")])
        self.assertEqual(out, [5, 4, 4, 0, 3])

    def test_section_a_mean_ignores_missing_and_out_of_range(self):
        out = run_scoring("D.map(meanA)", [A7, {"a1": 2, "a2": 4}, {"a1": 9, "a2": 0, "a3": "5"}, {}])
        self.assertEqual(out, [7, 3, None, None])

    def test_score_table_pairs_the_same_participant(self):
        P = [person("AAAA", dict(KEY, b2="abd", b3="a", **A3), dict(KEY, **A7)),   # 3 -> 5
             person("BBBB", dict(A3, b1="d"), dict(KEY, b4="a", **A7)),             # 1 -> 4
             person("CCCC", dict(KEY, **A3)),                                       # pre only: 5
             person("DDDD", None, dict(A7, b1="d")),                                # post only: 1
             {"code": "EEEE", "name": "No surveys"}]
        T = run_scoring("scoreTable(D)", P)
        self.assertEqual(T["n"], {"pre": 3, "post": 3, "paired": 2})
        rows = {r["code"]: r for r in T["rows"]}
        self.assertNotIn("EEEE", rows)
        self.assertEqual((rows["AAAA"]["preB"], rows["AAAA"]["postB"], rows["AAAA"]["chg"]), (3, 5, 2))
        self.assertEqual((rows["BBBB"]["preB"], rows["BBBB"]["postB"], rows["BBBB"]["chg"]), (1, 4, 3))
        self.assertIsNone(rows["CCCC"]["chg"])
        self.assertIsNone(rows["DDDD"]["preB"])
        self.assertAlmostEqual(T["preB"], 3.0)       # (3+1+5)/3
        self.assertAlmostEqual(T["postB"], 10 / 3)   # (5+4+1)/3
        self.assertAlmostEqual(T["chg"], 2.5)        # paired only
        self.assertEqual(T["preA"], 3)
        self.assertEqual(T["postA"], 7)
        b1 = T["items"][0]
        self.assertEqual((b1["k"], b1["pre"], b1["post"]), ("b1", 100, 100))
        b2 = T["items"][1]
        self.assertEqual((b2["pre"], b2["post"]), (33, 67))

    def test_me_template_pre_post_rows(self):
        P = [person("AAAA", dict(KEY, b2="abd", **A3), dict(KEY, **A7)), person("CCCC", dict(KEY, **A3))]
        rows = run_scoring("meRowsPrePost(D,'Facilitator X')", P)
        head = run_scoring("ME_PRE_HEAD", {})
        self.assertEqual(len(head), 19)
        self.assertEqual([len(r) for r in rows], [19, 19, 19])
        self.assertEqual([r[5] for r in rows], ["Pre", "Pre", "Post"])
        self.assertEqual(rows[0][:5], ["Nepal", "Nagarkot", "2026-12-09", "MSP ToT 1, Nagarkot, 9–11 December 2026", "Facilitator X"])
        self.assertEqual(rows[0][6:14], [3] * 8)
        self.assertEqual(rows[0][14:], ["Correct", "Incorrect", "Correct", "Correct", "Correct"])
        self.assertEqual(rows[2][2], "2026-12-11")
        flat = json.dumps(rows)
        self.assertNotIn("AAAA", flat)          # no ID or name goes into the files for the MSP team
        self.assertNotIn("Synthetic", flat)

    def test_me_template_evaluation_rows(self):
        E = [{"at": "2026-12-11T10:30:00Z", "answers": {"m1": 9, "m2": 10, "m3": 7, "m4": 8, "m5": 8, "m6": 9, "m7": 6, "m8": 10,
              "q1": "Group work", "q2": "More time", "q3": "PFA", "c11": 5, "c12": 4, "c13": 3, "c14": 2, "c15": 1, "q16": "Thanks"}},
             {"at": "2026-12-11T10:31:00Z", "answers": {"m1": 11, "c11": 9}}]
        rows = run_scoring("meRowsEval(D,'')", E)
        self.assertEqual(len(run_scoring("ME_EVAL_HEAD", {})), 22)
        self.assertEqual([len(r) for r in rows], [22, 22])
        self.assertEqual(rows[0][5:13], [9, 10, 7, 8, 8, 9, 6, 10])
        self.assertEqual(rows[0][13:16], ["Group work", "More time", "PFA"])
        self.assertEqual(rows[0][16:21], ["Strongly agree", "Agree", "Neutral", "Disagree", "Strongly disagree"])
        self.assertEqual(rows[0][21], "Thanks")
        self.assertEqual(rows[1][5], "")   # out of range left blank
        self.assertEqual(rows[1][16], "")

    def test_scores_card_and_downloads_present(self):
        for s in ('id="scores"', 'id="scSum"', 'id="scRows"', "renderScores(P);", 'id="dlMePre"', 'id="dlMeEval"', 'id="meFac"'):
            self.assertIn(s, PAGE)
        self.assertNotIn("m(p.eval", PAGE)


if __name__ == "__main__":
    unittest.main()
