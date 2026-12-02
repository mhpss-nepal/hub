#!/usr/bin/env python3
"""Referral Directory codebook (decided by the Coordinator, 2 Dec 2026).

Locks the 12 service codes and the 17 organisation IDs in assets/codes.js,
which the form, the confirmation links, the hub directory page and the public
finder all read. Codes 1-10 = Tool 3B (toolkit 2024); 11 and 12 = Nepal
additions; 12 is basic counselling, never MSP 3.12."""
import json, subprocess, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load():
    js = ('global.window={};eval(require("fs").readFileSync(process.argv[1],"utf8"));'
          'const C=window.CODES;console.log(JSON.stringify({s:C.DIRECTORY_SERVICES,o:C.DIRECTORY_ORGS,m:C.MSP_ACTIVITIES,g:C.DIRECTORY_GROUPS,me:C.DIRECTORY_METHODS,'
          'orgs:C.ORGS.map(x=>x.code)}))')
    return json.loads(subprocess.check_output(['node', '-e', js, str(ROOT / 'assets' / 'codes.js')], text=True))


EXPECTED = [
    ("1", "Early childhood development", ["3.5"]),
    ("2", "Group activities for children", ["3.6"]),
    ("3", "Group activities for adults and caregivers", ["3.4", "3.7"]),
    ("4", "Women and girls safe spaces", ["3.9"]),
    ("5", "Psychosocial support in education", ["3.8"]),
    ("6", "Mental health care in general health services", ["3.10"]),
    ("7", "Structured psychological interventions", ["3.12"]),
    ("8", "Specialised mental health care outside psychiatric hospitals", []),
    ("9", "Psychiatric hospitals and institutions", ["3.14"]),
    ("10", "Other", []),
    ("11", "Psychological first aid / basic psychosocial support", ["3.2"]),
    ("12", "Psychosocial counselling", []),
]


class Codebook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load()

    def test_twelve_codes_in_order(self):
        self.assertEqual([(x['code'], x['name'], x['msp']) for x in self.d['s']], EXPECTED)

    def test_additions_method_sensitive(self):
        by = {x['code']: x for x in self.d['s']}
        self.assertEqual([c for c, x in by.items() if x.get('addition')], ['11', '12'])
        self.assertEqual([c for c, x in by.items() if x.get('method')], ['7', '11', '12'])
        self.assertEqual([c for c, x in by.items() if x.get('sensitive')], ['4'])
        self.assertNotIn('3.12', by['12']['msp'])

    def test_seventeen_fixed_org_ids(self):
        ids = [o['id'] for o in self.d['o']]
        self.assertEqual(ids, ['ORG-%02d' % i for i in range(1, 18)])
        for o in self.d['o']:
            if o['fivews']:
                self.assertIn(o['fivews'], self.d['orgs'], o['id'])
            self.assertNotIn('@', json.dumps(o))   # contacts are never in the codebook


    def test_every_msp_code_has_its_title(self):
        for x in self.d['s']:
            for m in x['msp']:
                self.assertIn(m, self.d['m'], x['code'])
        self.assertTrue(self.d['m']['3.12'].startswith('Initiate or strengthen the provision of psychological interventions'))


    def test_groups_cover_every_code_once(self):
        codes = [c for g in self.d['g'] for c in g['codes']]
        self.assertEqual(sorted(codes, key=int), [str(i) for i in range(1, 13)])
        self.assertTrue(self.d['g'][2]['title'].startswith('Provide focused support for people impaired'))

    def test_methods_for_7_11_12_only(self):
        self.assertEqual(sorted(self.d['me'], key=int), ['7', '11', '12'])


if __name__ == '__main__':
    unittest.main()
