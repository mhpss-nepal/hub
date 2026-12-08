"""School Health Nurse corrections on the dashboard (owner decisions 8 Dec 2026, 1A and 2A).
Unity in Health's focal point corrects a wrong pin here; the school's answer is kept; only the system owner
publishes; the menu item shows for a card carrying 'shn'."""
import re,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=(HERE/"directory-schools.html").read_text(encoding="utf-8")
MENU=(HERE/"assets"/"dash-menu.js").read_text(encoding="utf-8")
FRAME=(HERE/"assets"/"l2-frame.js").read_text(encoding="utf-8")


class Page(unittest.TestCase):
    def test_server_routes(self):
        for r in ('"/shn/list"','"/shn/correct"','"/shn/publish"','protocol:"shn-correct/1"','protocol:"shn-publish/1"'):
            self.assertIn(r,P)
    def test_correction_needs_reason_and_keeps_answer(self):
        self.assertIn('id="fixW"',P)
        self.assertIn("if(w.length<5)",P)
        self.assertIn("the school's own answer is kept",P)
    def test_publish_only_for_owner_and_asks_twice(self):
        self.assertIn("owner=shn&&shn.can.publish",P)
        self.assertIn('"Confirm: publish"',P)
        self.assertIn('" · "+(src.phone||row.nurse.phone)',P)            # the exact number is shown before publishing
        self.assertNotIn("confirm(",re.sub(r'"Confirm: publish"',"",P))   # no browser dialogs
    def test_leaflet_local(self):
        self.assertIn("assets/vendor/leaflet-1.9.4/leaflet.js",P)
        self.assertTrue((HERE/"assets"/"vendor"/"leaflet-1.9.4"/"leaflet.js").exists())
    def test_no_contact_of_a_person(self):
        for gone in ("nurse name","nurseName","personal phone"):
            self.assertNotIn(gone,P)


class Menu(unittest.TestCase):
    def test_card_form_opens_the_item(self):
        self.assertIn('href: "directory-schools.html", adminOnly: true, cardForm: "shn"',MENU)
        self.assertIn("if (it.adminOnly && it.cardForm && cardForms.indexOf(it.cardForm) >= 0) return true;",MENU)
        self.assertIn("forms: cardForms",FRAME)
        self.assertIn("cardForms = Array.isArray(me.forms) ? me.forms : [];",FRAME)
        self.assertIn("isAdmin = false; cardForms = []; paint();",FRAME)   # review 8 Dec: reset on sign-out


class Withdraw(unittest.TestCase):
    """8 Dec 2026 (owner decision 13:49): Unity in Health may withdraw a school and restore it."""
    def test_withdraw_and_restore(self):
        for x in ('"/shn/withdraw"','protocol:"shn-withdraw/1"','data-ws=','data-rs=','"Confirm: restore"','id="outD"','data-s="out"'):
            self.assertIn(x,P)
        self.assertIn("if(w.length<5)",P)
    def test_counts_leave_withdrawn_out(self):
        self.assertIn("act=sc.filter(function(s){return !s.out;})",P)
        self.assertIn('"Withdrawn",sc.length-act.length',P)


if __name__=="__main__":
    unittest.main()
