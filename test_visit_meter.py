#!/usr/bin/env python3
"""Visit meter guard (added 29 Nov 2026).

Locks three things:
  1. the live pages listed in METERED load the visit meter exactly once,
     and review / evidence / draft / redirect pages do not;
  2. no page loads GoatCounter's own count.js (it sends the query string
     and the referrer, and these pages carry access keys and sign-in codes
     in the address);
  3. the sender itself drops every address parameter except view/house,
     sends no referrer and no document.title -- checked by running it in
     node against an address full of secrets (skipped if node is absent).
Run from the repository root: python3 test_visit_meter.py
"""
import json, os, re, shutil, subprocess, sys, unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
# Pages that load the visit meter. Add a page here and its script tag together.
CFG = {
 "meter": "assets/visit-meter.js",
 "pages": [
  "index.html",
  "access.html",
  "directory.html",
  "field-output-home.html",
  "forms.html",
  "grief.html",
  "legacy-dashboard.html",
  "staff-5ws-shell.html",
  "team.html",
  "training.html"
 ]
}
METER = CFG["meter"]
METERED = CFG["pages"]


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def tracked_html():
    out = subprocess.run(["git", "ls-files", "*.html"], cwd=ROOT,
                         capture_output=True, text=True).stdout.split()
    return out or [p for p in METERED]


class VisitMeter(unittest.TestCase):
    def test_metered_pages_load_it_once(self):
        for page in METERED:
            rel = os.path.relpath(os.path.join(ROOT, METER), os.path.dirname(os.path.join(ROOT, page)))
            tag = '<script src="%s" defer></script>' % rel.replace(os.sep, "/")
            self.assertEqual(read(page).count(tag), 1, page)

    def test_other_pages_do_not(self):
        for page in tracked_html():
            if page in METERED:
                continue
            self.assertNotIn("visit-meter.js", read(page), page)

    def test_no_goatcounter_count_js_anywhere(self):
        for page in tracked_html():
            s = read(page)
            self.assertNotIn("gc.zgo.at", s, page)
            self.assertNotIn("data-goatcounter", s, page)

    def test_sender_rules_in_source(self):
        s = read(METER)
        self.assertIn('referrerPolicy: "no-referrer"', s)
        self.assertIn('var ALLOW = ["view", "house"];', s)
        self.assertIn("&r=&s=", s)
        self.assertNotIn("document.title", s.split("*/", 1)[1])
        self.assertNotIn("document.referrer", s)

    def test_sender_drops_secrets(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        harness = r"""
const fs = require('fs'); const sent = [];
global.location = { protocol: 'https:', hostname: 'mhpss-nepal.github.io',
  pathname: '/hub/index.html',
  search: '?view=dashboard&house=grief&k=SECRETKEY&oobCode=SECRETCODE&apiKey=SECRETAPI&lang=ne' };
global.navigator = { webdriver: false };
global.screen = { width: 390, height: 844 }; global.window = { devicePixelRatio: 3 };
global.URLSearchParams = URLSearchParams;
global.fetch = (u, o) => { sent.push([u, o]); return Promise.resolve(); };
eval(fs.readFileSync(process.argv[1], 'utf8'));
process.stdout.write(JSON.stringify(sent));
"""
        r = subprocess.run([node, "-e", harness, os.path.join(ROOT, METER)],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        sent = json.loads(r.stdout)
        self.assertEqual(len(sent), 1)
        url, opts = sent[0]
        for secret in ("SECRET", "oobCode", "apiKey", "k%3D", "lang"):
            self.assertNotIn(secret, url)
        self.assertIn("p=%2Fhub%2F%3Fview%3Ddashboard%26house%3Dgrief", url)
        self.assertIn("&r=&", url)
        self.assertEqual(opts["referrerPolicy"], "no-referrer")
        self.assertEqual(opts["credentials"], "omit")


if __name__ == "__main__":
    unittest.main(verbosity=1)
