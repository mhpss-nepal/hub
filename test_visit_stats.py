#!/usr/bin/env python3
"""Visit statistics page and daily summary (added 29 Nov 2026).

Locks:
  1. the summary writer cleans addresses: no query part except view/house on
     /hub/, odd paths folded into "(other)", referrers cut to a host name, so
     an access key, a sign-in code or an email address in an address can
     never reach the public summary;
  2. the writer, fed a fake GoatCounter, produces the shape the page reads;
  3. the daily job reads the key only from the secret, publishes only to the
     visit-stats branch (never main) and stops quietly while the secret is
     missing;
  4. hub/visits.html loads the shared system bar first, is noindex, carries no
     visit meter (checking the numbers must not add to them), and every key it
     uses has English in the dictionary; since 30 Nov it sits in the dashboard
     frame, its menu item shows to administrators only, and the summary is
     read only after the server confirms role admin;
  5. the page's own sums match the summary (node; skipped if node is absent).

Run from the repository root: python3 -m unittest -v test_visit_stats.py
"""
import importlib.util, json, os, re, shutil, subprocess, unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fg", os.path.join(ROOT, "tools", "visit-stats", "fetch_goatcounter.py"))
fg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fg)


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


class FakeAPI:
    """Answers like GoatCounter's /api/v0, with secrets planted in the addresses."""
    def get(self, path, **q):
        day = {"day": "2026-11-29", "daily": 0, "hourly": [0] * 24}
        def stats(n): return [dict(day, daily=n)]
        if path == "/stats/hits":
            return {"more": False, "total": 15, "hits": [
                {"path_id": 1, "path": "/", "count": 8, "stats": stats(8)},
                {"path_id": 2, "path": "/iec.html?utm_source=x&email=a@b.org", "count": 2, "stats": stats(2)},
                {"path_id": 3, "path": "/hub/?house=grief&view=dashboard&k=SECRETKEY", "count": 1, "stats": stats(1)},
                {"path_id": 4, "path": "/form/cards.html?card=SECRETCARD", "count": 2, "stats": stats(2)},
                {"path_id": 5, "path": "/hub", "count": 1, "stats": stats(1)},
                {"path_id": 6, "path": "javascript:alert(1)", "count": 1, "stats": stats(1)},
                {"path_id": 7, "path": "/x", "count": 0, "event": True, "stats": stats(5)},
            ]}
        if path == "/stats/total":
            return {"total": 15, "stats": stats(15)}
        if path == "/stats/toprefs":
            return {"stats": [{"name": "(unknown)", "count": 5},
                              {"name": "https://nam12.safelinks.protection.outlook.com/?url=x&data=user@who.int", "count": 2},
                              {"name": "Google", "count": 1}]}
        if path == "/stats/sizes":
            return {"stats": [{"id": "desktop", "name": "Computer monitors", "count": 12}, {"id": "phone", "name": "Phones", "count": 3}]}
        if path == "/stats/locations":
            return {"stats": [{"id": "NP", "name": "Nepal", "count": 15}]}
        raise AssertionError(path)


class Cleaning(unittest.TestCase):
    def test_paths(self):
        c = fg.clean_path
        self.assertEqual(c("/"), "/")
        self.assertEqual(c("/iec.html?utm_source=a&email=x@y.org"), "/iec.html")
        self.assertEqual(c("/hub/?house=grief&view=dashboard"), "/hub/?view=dashboard&house=grief")
        self.assertEqual(c("/hub/?view=dashboard&code=ABC123&key=K"), "/hub/?view=dashboard")
        self.assertEqual(c("/hub/?view=<script>"), "/hub/")
        self.assertEqual(c("/form/cards.html?card=XYZ"), "/form/cards.html")
        self.assertEqual(c("/a b.html"), "(other)")
        self.assertEqual(c("/../etc"), "(other)")
        self.assertEqual(c("https://evil.example/x"), "(other)")
        self.assertEqual(c(""), "(other)")

    def test_refs(self):
        r = fg.clean_ref
        self.assertEqual(r(""), "(unknown)")
        self.assertEqual(r("Google"), "Google")
        self.assertEqual(r("https://nam12.safelinks.protection.outlook.com/?url=x&data=a@b.org"), "nam12.safelinks.protection.outlook.com")
        self.assertEqual(r("www.facebook.com/groups/123?ref=me"), "www.facebook.com")
        self.assertEqual(r("person@example.org"), "example.org")
        self.assertEqual(r("not a host!"), "(other)")

    def test_error_text_is_short_and_plain(self):
        import io, urllib.error
        e = urllib.error.HTTPError("https://x.goatcounter.com/api/v0/stats/hits?start=a", 404, "nf", {},
                                   io.BytesIO(b'{"error":"not found"}'))
        self.assertEqual(fg.error_text(e), "not found")
        err = fg.GoatCounterError("/stats/hits", 404, "not found")
        self.assertNotIn("?", str(err))

    def test_groups(self):
        self.assertEqual(fg.group_of("/hub/grief.html"), "hub")
        self.assertEqual(fg.group_of("/form/"), "forms")
        self.assertEqual(fg.group_of("/iec.html"), "site")


class Summary(unittest.TestCase):
    def setUp(self):
        fg.PAUSE = 0
        import datetime as dt
        self.S = fg.build(FakeAPI(), now=dt.datetime(2026, 11, 30, 0, 20, tzinfo=dt.timezone.utc))

    def test_shape(self):
        S = self.S
        self.assertEqual(S["schema"], 1)
        self.assertEqual(S["counting_since"], "2026-11-29")
        self.assertEqual(set(S["windows"]), {"7d", "30d", "all"})
        for w in S["windows"].values():
            self.assertEqual(set(w), {"refs", "sizes", "locations"})
        self.assertEqual(S["total"], 15)

    def test_no_secret_reaches_the_summary(self):
        blob = json.dumps(self.S)
        for bad in ("SECRET", "@", "email", "utm_", "card=", "k=", "javascript", "data="):
            self.assertNotIn(bad, blob, bad)

    def test_events_dropped_and_odd_paths_folded(self):
        paths = {p["path"]: p for p in self.S["pages"]}
        self.assertNotIn("/x", paths)
        self.assertIn("(other)", paths)
        self.assertEqual(paths["/hub/?view=dashboard&house=grief"]["group"], "hub")
        self.assertEqual(sum(sum(p["daily"].values()) for p in self.S["pages"]), 15)


class PagingAfter404(unittest.TestCase):
    """1 Dec 2026 run failed: page 2 of /stats/hits answered 404 although page 1
    and every probe were fine. The summary must still be written, flagged
    as truncated with the reason, and a 404 on page 1 must still fail."""
    class TwoPages(FakeAPI):
        def __init__(self, fail_first=False):
            self.fail_first, self.calls = fail_first, 0
        def get(self, path, **q):
            if path == "/stats/hits":
                self.calls += 1
                if q.get("exclude_paths") or self.fail_first:
                    raise fg.GoatCounterError(path, 404, "not found")
                d = FakeAPI.get(self, path, **q); d["more"] = True; return d
            return FakeAPI.get(self, path, **q)

    def test_later_page_404_keeps_what_was_read(self):
        import datetime as dt
        fg.PAUSE = 0
        S = fg.build(self.TwoPages(), now=dt.datetime(2026, 12, 1, 16, 0, tzinfo=dt.timezone.utc))
        self.assertTrue(S["pages_truncated"])
        self.assertIn("404", S["paging_note"])
        self.assertEqual(sum(sum(p["daily"].values()) for p in S["pages"]), 15)

    def test_first_page_404_still_fails(self):
        import datetime as dt
        fg.PAUSE = 0; fg.RETRY_WAITS = (0, 0)
        with self.assertRaises(fg.GoatCounterError):
            fg.build(self.TwoPages(fail_first=True), now=dt.datetime(2026, 12, 1, 16, 0, tzinfo=dt.timezone.utc))


class FirstPage404ThenFine(unittest.TestCase):
    """1-5 Dec 2026: four scheduled runs got 404 on the FIRST page of /stats/hits;
    the same request answered normally later the same day. The first page is
    asked again (after pauses, then with plain dates) and the summary is written."""
    class Flaky(FakeAPI):
        def __init__(self, fails):
            self.fails, self.asked = fails, []
        def get(self, path, **q):
            if path == "/stats/hits":
                self.asked.append(q.get("start"))
                if self.fails > 0:
                    self.fails -= 1
                    raise fg.GoatCounterError(path, 404, "not found")
            return FakeAPI.get(self, path, **q)

    def setUp(self):
        fg.PAUSE = 0; fg.RETRY_WAITS = (0, 0)

    def test_one_404_then_read(self):
        import datetime as dt
        api = self.Flaky(1)
        S = fg.build(api, now=dt.datetime(2026, 12, 5, 8, 3, tzinfo=dt.timezone.utc))
        self.assertFalse(S["pages_truncated"])
        self.assertIn("later try", S["paging_note"])
        self.assertEqual(sum(sum(p["daily"].values()) for p in S["pages"]), 15)

    def test_plain_dates_are_the_last_try(self):
        import datetime as dt
        api = self.Flaky(3)
        S = fg.build(api, now=dt.datetime(2026, 12, 5, 8, 3, tzinfo=dt.timezone.utc))
        self.assertEqual(api.asked[-1], "2026-11-29")
        self.assertEqual(sum(sum(p["daily"].values()) for p in S["pages"]), 15)


class Workflow(unittest.TestCase):
    def setUp(self):
        self.y = read(".github/workflows/visit-stats-daily.yml")

    def test_key_only_from_the_secret(self):
        self.assertIn("GOATCOUNTER_TOKEN: ${{ secrets.GOATCOUNTER_TOKEN }}", self.y)
        self.assertNotRegex(self.y, r"echo[^\n]*\$\{?GOATCOUNTER_TOKEN")

    def test_publishes_only_to_visit_stats(self):
        self.assertIn("HEAD:visit-stats", self.y)
        self.assertNotRegex(self.y, r"HEAD:(main|\$\{?GITHUB_REF)")
        self.assertIn("uses: actions/checkout@08c6903cd8c0fde910a37f88322edcfb5dd907a8", self.y)
        self.assertRegex(self.y, r"permissions:\n  contents: write\n")

    def test_runs_twice_a_day_and_after_a_fix(self):
        self.assertIn("- cron: '20 0 * * *'", self.y)
        self.assertIn("- cron: '35 12 * * *'", self.y)
        self.assertIn("      - 'tools/visit-stats/**'", self.y)

    def test_missing_secret_is_not_a_failure(self):
        self.assertIn('if [ -z "${GOATCOUNTER_TOKEN}" ]', self.y)
        self.assertIn("steps.fetch.outputs.ready == 'yes'", self.y)


class Page(unittest.TestCase):
    def setUp(self):
        self.h = read("visits.html")
        self.js = read("assets/visits.js")

    def test_frame(self):
        body = self.h.split("<body", 1)[1]
        self.assertTrue(re.search(r'^[^>]*>\s*<script src="assets/system-bar.js"></script>', body))
        self.assertIn('<meta name="robots" content="noindex">', self.h)
        self.assertNotIn("visit-meter.js", self.h)
        self.assertNotIn("count.js", self.h)
        self.assertNotIn("goatcounter.js", self.h)

    def test_inside_the_dashboard_frame_for_admins(self):
        for src in ("assets/l2-frame.js", "assets/access-api.js", "review-current-v51/current-auth.js"):
            self.assertIn('<script src="%s"></script>' % src, self.h)
        self.assertIn('<main class="vw" id="dashboard-main">', self.h)
        # the summary is read only after the server says role admin
        self.assertIn('me.role === "admin"', self.js)
        self.assertIn('addEventListener("DOMContentLoaded", gate)', self.js)
        self.assertNotIn('addEventListener("DOMContentLoaded", start)', self.js)
        self.assertEqual(self.js.count("start();"), 1)

    def test_menu_item_is_admin_only(self):
        self.assertIn('{ key: "visits",', read("assets/dash-menu.js"))       # 4 Dec 2026: the menu rows live in the registry now
        self.assertIn('href: "visits.html", adminOnly: true', read("assets/dash-menu.js"))
        self.assertRegex(read("assets/instrument-homes.js"), r"\{key:'visits',adminOnly:true,link:'visits\.html'")

    def test_reads_only_the_published_summary(self):
        self.assertIn('"https://raw.githubusercontent.com/mhpss-nepal/hub/visit-stats/visits-summary.json"', self.js)
        self.assertNotIn("goatcounter.com/api", self.js)
        self.assertNotIn("Authorization", self.js)
        self.assertNotRegex(self.js, r"localStorage|sessionStorage|document\.cookie")

    def test_typography(self):
        self.assertIn("text-align:justify;hyphens:none", self.h)

    def test_every_key_has_english(self):
        strings = read("assets/i18n-strings.js")
        en = strings.split("\n  en:", 1)[1].split("\n  ne:", 1)[0]
        keys = set(re.findall(r'data-i18n(?:-aria)?="([^"]+)"', self.h))
        self.assertTrue(keys)
        for k in sorted(keys):
            self.assertRegex(en, r'\n\s*"%s":\s*"' % re.escape(k), k)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_page_sums_match_the_summary(self):
        S = Summary(); S.setUp()
        js = ("global.window={};global.document={readyState:'loading',addEventListener(){}};"
              "require(%s);const M=window.MHPSSVisits.model(%s,'all');"
              "console.log(JSON.stringify({all:M.all,tot:M.tot,days:M.days,hub:M.pages.filter(p=>p.group==='hub').map(p=>p.path),"
              "label:window.MHPSSVisits.label('/hub/?view=dashboard&house=grief')}))"
              % (json.dumps(os.path.join(ROOT, "assets", "visits.js")), json.dumps(S.S)))
        out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(out["all"], 15)
        self.assertEqual(out["tot"], {"site": 11, "forms": 2, "hub": 2})
        self.assertEqual(out["days"], ["2026-11-29", "2026-11-30"])
        self.assertEqual(sorted(out["hub"]), ["/hub/", "/hub/?view=dashboard&house=grief"])
        self.assertEqual(out["label"], "Dashboard home: grief, dashboard")


if __name__ == "__main__":
    unittest.main()
