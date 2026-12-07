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
          'const C=window.CODES;console.log(JSON.stringify({s:C.DIRECTORY_SERVICES,o:C.DIRECTORY_ORGS,m:C.MSP_ACTIVITIES,g:C.DIRECTORY_GROUPS,me:C.DIRECTORY_METHODS,v02:C.DIRECTORY_SERVICES_V02,'
          'orgs:C.ORGS.map(x=>x.code)}))')
    return json.loads(subprocess.check_output(['node', '-e', js, str(ROOT / 'assets' / 'codes.js')], text=True))


EXPECTED = [
    ("15", "3.4", ["3.4"]), ("16", "3.5", ["3.5"]), ("17", "3.6", ["3.6"]), ("18", "3.7", ["3.7"]), ("19", "3.8", ["3.8"]),
    ("20", "3.9", ["3.9"]), ("26", "3.10", ["3.10"]), ("27", "3.11", ["3.11"]), ("25", "3.12", ["3.12"]), ("28", "3.13", ["3.13"]),
    ("32", "3.14", ["3.14"]), ("24", "", []), ("31", "", []), ("21", "", []), ("22", "", []), ("30", "", []), ("33", "", []),
]


class Codebook(unittest.TestCase):
    """5 Dec 2026: one code base (Toolkit Tool 4 keys), MSP shown; the 2 Dec list kept for schema 0.2."""
    @classmethod
    def setUpClass(cls):
        cls.d = load()

    def test_tool4_codes_in_msp_order(self):
        self.assertEqual([(x['code'], x['show'], x['msp']) for x in self.d['s']], EXPECTED)

    def test_method_sensitive_no_pfa_code(self):
        by = {x['code']: x for x in self.d['s']}
        self.assertEqual([c for c, x in by.items() if x.get('method')], ['25', '28', '24', '31'])
        self.assertEqual([c for c, x in by.items() if x.get('sensitive')], ['20'])
        self.assertNotIn('3.2', [m for x in self.d['s'] for m in x['msp']])
        self.assertEqual([x['code'] for x in self.d['v02']], [str(i) for i in range(1, 13)])

    def test_seventeen_fixed_org_ids(self):
        ids = [o['id'] for o in self.d['o']]
        self.assertEqual(ids, ['ORG-%02d' % i for i in range(1, 18)])
        for o in self.d['o']:
            if o['fivews']:
                self.assertIn(o['fivews'], self.d['orgs'], o['id'])
            self.assertNotIn('@', json.dumps(o))   # contacts are never in the codebook
        self.assertIn('118 schools', json.dumps(self.d['o']))

    def test_every_msp_code_has_its_title(self):
        for x in self.d['s']:
            for m in x['msp']:
                self.assertIn(m, self.d['m'], x['code'])
        self.assertTrue(self.d['m']['3.12'].startswith('Initiate or strengthen the provision of psychological interventions'))

    def test_groups_cover_every_code_once(self):
        codes = [c for g in self.d['g'] for c in g['codes']]
        self.assertEqual(sorted(codes), sorted(x['code'] for x in self.d['s']))
        self.assertEqual(len(codes), len(set(codes)))
        self.assertTrue(self.d['g'][1]['title'].startswith('Provide focused support for people impaired'))

    def test_methods_for_method_codes(self):
        self.assertEqual(sorted(self.d['me'], key=int), ['24', '25', '28', '31'])


if __name__ == '__main__':
    unittest.main()
