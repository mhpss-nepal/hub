"""Team and access grouped by organisation; the dashboard home is a door for access-card users (owner decisions,
6 Dec 2026). People are listed under one heading per organisation, with counts by state; within an organisation,
those waiting for their first sign-in first, then coordinators, focal points and field staff. On the home page,
coordinators, focal points and field staff see their organisation, role and the pages their access opens instead of
"No staff profile registered"."""
import pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parent
TEAM = (ROOT / "team.html").read_text(encoding="utf-8")
DOOR = (ROOT / "assets/card-door.js").read_text(encoding="utf-8")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")


class Groups(unittest.TestCase):
    def test_sorted_by_organisation_first(self):
        self.assertIn("ppl.sort(function(a,b){return String(org(a.org)).localeCompare(String(org(b.org)))||(STO[a.state]-STO[b.state])", TEAM)
        self.assertNotIn("ppl.sort(function(a,b){var o={invited:0,active:1,disabled:2};", TEAM)

    def test_one_heading_per_organisation(self):
        self.assertIn('var head=(i===0||ppl[i-1].org!==p.org)?groupHead(p.org):"";', TEAM)
        self.assertIn('return head+"<tr><td>"', TEAM)


class Door(unittest.TestCase):
    def test_loaded_after_the_home_page(self):
        self.assertIn('<script src="assets/access-api.js"></script>\n<script src="assets/card-door.js"></script>', INDEX)

    def test_only_for_card_users_and_reads_only(self):
        self.assertIn('if (!r || !r.role || r.role === "admin" || r.source === "admin") return;', DOOR)
        self.assertIn("AccessAPI.me()", DOOR)
        for w in ("invite(", "disable(", "review(", "fetch("):
            self.assertNotIn(w, DOOR)


if __name__ == "__main__":
    unittest.main()
