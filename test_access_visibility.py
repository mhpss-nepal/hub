"""Access model, UI side (owner decisions, 6 Dec 2026): Viewer cards, the owner's Access and visibility page,
role names, the door for Viewers and the Grief Mapping page for Viewers. Static checks on the source files."""
import json, pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parent
def read(p): return (ROOT / p).read_text(encoding="utf-8")
VIS, TEAM, DOOR, GRIEF, API, MENU, STR = (read(p) for p in ("visibility.html", "team.html", "assets/card-door.js", "grief.html", "assets/access-api.js", "assets/dash-menu.js", "assets/i18n-strings.js"))


class VisibilityPage(unittest.TestCase):
    def test_page_reads_and_sets_visibility_through_the_api_helper(self):
        self.assertIn("A.visibility()", VIS)
        self.assertIn("A.setVisibility(", VIS)
        self.assertIn('call("/access/visibility")', API)
        self.assertIn('call("/access/visibility/set"', API)

    def test_owner_only_with_a_neutral_message_for_everyone_else(self):
        self.assertIn('me.role==="admin"&&me.owner===true', VIS)
        self.assertIn("This page is for the system owner.", VIS)

    def test_two_tabs_with_keyboard_support(self):
        self.assertIn('role="tablist"', VIS)
        self.assertEqual(VIS.count('role="tab"'), 2)
        self.assertIn("ArrowRight", VIS)

    def test_levels_and_limits(self):
        for lv in ("hidden", "internal", "viewer", "public"):
            self.assertIn('"%s"' % lv, VIS)
        self.assertIn("i.max", VIS)          # buttons above the item's maximum are disabled
        self.assertIn("i.fixed", VIS)        # fixed items show a locked label
        self.assertIn("Recording organisation only", VIS)

    def test_no_internal_words_in_visible_text(self):
        for w in ("Claude", "Hermes", " AI ", ".md", "MM-", "FM-"):
            self.assertNotIn(w, VIS)


class Menu(unittest.TestCase):
    def test_menu_item_is_owner_only_in_manage(self):
        row = [l for l in MENU.splitlines() if 'key: "access-vis"' in l][0]
        self.assertIn('status: "manage"', row)
        self.assertIn("ownerOnly: true", row)
        self.assertIn('href: "visibility.html"', row)
        self.assertIn('data-l2-page="access-vis"', VIS)


class RoleNames(unittest.TestCase):
    NAMES = {"field": "Field Staff", "coordinator": "Field Coordinator", "focal": "Org Focal Point", "viewer": "Viewer", "admin": "System owner"}

    def test_names_in_team_page_and_dictionary(self):
        for k, v in self.NAMES.items():
            self.assertIn('%s:"%s"' % (k, v), TEAM)
            self.assertIn('"team.role.%s": "%s"' % (k, v), STR)

    def test_viewer_form_sends_no_forms_and_all_organisations_option(self):
        self.assertIn('forms:isV?[]:', TEAM)
        self.assertIn('value="ALL"', TEAM)
        self.assertIn('b.view="all"', TEAM)
        self.assertIn("me.canInvite", TEAM)

    def test_turn_off_is_not_offered_on_viewer_cards(self):
        self.assertIn('p.role!=="viewer"&&!p.view', TEAM)

    def test_every_new_key_has_english_and_nepali(self):
        used = set(re.findall(r'(?:data-i18n="|\bT\("|\bL\(")([\w.]+)"?', VIS + TEAM + GRIEF))
        keys = {k for k in used if not k.endswith(".") and re.match(r"(vis|team\.rd|team\.tag|team\.vn|team\.g\.all|team\.role\.viewer|team\.i\.viewAll|gmd\.(noPal|closed|org))", k)}
        self.assertTrue(len(keys) > 30)
        for k in keys:
            self.assertEqual(STR.count('\n    "%s": ' % k), 2, k)


class Door(unittest.TestCase):
    def test_viewer_door(self):
        self.assertIn('viewer: "Viewer"', DOOR)
        self.assertIn("AccessAPI.visibility()", DOOR)
        self.assertIn('seenModules.indexOf("grief") >= 0', DOOR)
        self.assertIn('"directory.html"', DOOR)
        self.assertIn("All organisations", DOOR)


class GriefForViewers(unittest.TestCase):
    def test_viewer_loads_a_summary_without_a_form_list(self):
        self.assertIn('me.role==="viewer"', GRIEF)
        self.assertIn('me.org||"ALL"', GRIEF)

    def test_missing_palikas_and_totals_are_handled(self):
        self.assertIn("(S.palikas||[])", GRIEF)
        self.assertIn("S.totals||{}", GRIEF)
        self.assertIn('noPal=vw&&!shown.length', GRIEF)
        self.assertIn("Figures by palika are not open to viewers.", GRIEF)
        self.assertIn("Grief figures are not open to viewers yet.", GRIEF)
        self.assertIn("filter(k=>k[0]!==undefined)", GRIEF)
        self.assertIn("gmd.lt5", GRIEF)
        self.assertIn('me.role!=="viewer"&&(k==="data"', GRIEF)  # no organisation picker at viewer level
        self.assertIn('const vw=S.tier==="viewer";const P=', GRIEF)




class TrainingOnCard(unittest.TestCase):
    """6 Dec 2026: Training & orientation can be given on the access card from the Add someone box."""
    def test_training_is_offered_when_the_inviter_holds_it(self):
        t = (ROOT / "team.html").read_text(encoding="utf-8")
        self.assertIn('me.giveForms=["grief","directory","training"]', t)
        self.assertIn('(me.giveForms||me.forms).map', t)


if __name__ == "__main__":
    unittest.main()
