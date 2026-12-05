#!/usr/bin/env python3
"""One way between the website, the dashboard and the field forms (29 Nov 2026).

Before this change a person who went from the public website into the
dashboard or a field form could not get back to the website, and every page
named its exit differently ("Back to Home", "Dashboard →", "My Dashboard",
"← Forms"). Two things now hold, and this file keeps them true:

  1. every dashboard and field-form page loads ONE shared bar,
     assets/system-bar.js, as the first script in <body>; the bar is the first
     thing on the page, runs edge to edge, links the website (/), the
     dashboard (/hub/) and the field forms (/form/), marks where you are, and
     carries the language switch;
  2. exits are named the same everywhere: "← Dashboard home" inside the
     dashboard, "All forms" inside the forms, and no "Back to Home".

It also keeps the shared card frame (radius, padding) and the unsaved-entry
guard on the forms that keep no draft on the phone.

Static checks run on their own. The browser checks need the form repository
beside this one: set MHPSS_FORM_DIR (default ../form). They skip, never pass,
when it is missing.

    MHPSS_FORM_DIR=../form python3 -m unittest -v test_system_bar.py
"""
from __future__ import annotations

import functools
import http.server
import os
import re
import socketserver
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FORM_DIR = Path(os.environ.get("MHPSS_FORM_DIR", ROOT.parent / "form")).resolve()

HUB_PAGES = ["index.html", "access.html", "directory.html", "field-output-home.html", "forms.html",
             "grief.html", "legacy-dashboard.html", "staff-5ws-shell.html", "team.html", "training.html"]
FORM_PAGES = ["index.html", "5ws-report.html", "training-report.html", "service-point.html",
              "provider-register.html", "cards.html", "phq9.html", "selfreport.html",
              "preview/referral-directory.html", "preview/grief-early-assessment.html",
              "preview/referral-directory-workshop.html"]
# forms that keep no draft on the phone: leaving them asks first
GUARDED = ["training-report.html", "preview/referral-directory.html",
           "preview/grief-early-assessment.html"]
# 5 Dec 2026: the workshop entry page is archived and its address is a notice with no form, so it has
# nothing to guard. While the form repository still holds the old page (before its merge), it keeps the guard.
WAS_GUARDED = "preview/referral-directory-workshop.html"


def first_body_script(html: str) -> str | None:
    m = re.search(r"<body[^>]*>", html)
    rest = html[m.end():]
    rest = re.sub(r"^\s*<a class=\"(?:skip|a11y-skip)[^\"]*\"[^>]*>[^<]*</a>", "", rest)
    rest = re.sub(r"^\s*(<!--.*?-->\s*)*", "", rest, flags=re.S)
    s = re.match(r"<script src=\"([^\"]+)\"([^>]*)></script>", rest)
    return (s.group(1) + s.group(2)) if s else None


class StaticBar(unittest.TestCase):
    def test_every_hub_page_loads_the_bar_first(self):
        for p in HUB_PAGES:
            with self.subTest(page=p):
                got = first_body_script((ROOT / p).read_text(encoding="utf-8"))
                self.assertEqual(got, "assets/system-bar.js")

    def test_no_back_to_home_left_in_the_hub(self):
        for p in HUB_PAGES:
            with self.subTest(page=p):
                self.assertNotIn("Back to Home", (ROOT / p).read_text(encoding="utf-8"))
        self.assertNotIn('"← Back to Home"', (ROOT / "assets/l2-frame.js").read_text(encoding="utf-8"))
        self.assertIn("back:['← Dashboard home',", (ROOT / "assets/landing-strings.js").read_text(encoding="utf-8"))

    def test_bar_words_are_in_the_dictionary_in_both_languages(self):
        s = (ROOT / "assets/i18n-strings.js").read_text(encoding="utf-8")
        for k in ("nav.website", "nav.websiteShort", "nav.coordination", "nav.forms", "nav.formsShort", "nav.dashHome"):
            with self.subTest(key=k):
                self.assertEqual(len(re.findall(r'"%s":\s*"[^"]+"' % re.escape(k), s)), 2, k)

    def test_bar_is_presentation_only(self):
        js = (ROOT / "assets/system-bar.js").read_text(encoding="utf-8")
        for banned in ("fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "firebase", "sendBeacon"):
            self.assertNotIn(banned, js)


@unittest.skipUnless((FORM_DIR / "5ws-report.html").is_file(), "form repository not beside this one (MHPSS_FORM_DIR)")
class StaticFormPages(unittest.TestCase):
    def test_every_form_page_loads_the_shared_bar_first(self):
        for p in FORM_PAGES:
            with self.subTest(page=p):
                got = first_body_script((FORM_DIR / p).read_text(encoding="utf-8"))
                up = "../../" if p.startswith("preview/") else "../"
                html = (FORM_DIR / p).read_text(encoding="utf-8")
                guarded = p in GUARDED or (p == WAS_GUARDED and "<form" in html)
                want = up + "hub/assets/system-bar.js" + (' data-guard="#f"' if guarded else "")
                self.assertEqual(got, want)

    def test_form_headers_name_one_way_out(self):
        for p in FORM_PAGES:
            with self.subTest(page=p):
                s = (FORM_DIR / p).read_text(encoding="utf-8")
                self.assertNotIn("Back to Home", s)
                self.assertNotRegex(s, r'<a href="\.\./hub/"')  # the bar is the way to the dashboard
                self.assertNotIn('href="all-forms.html"', s)
                self.assertNotIn("&larr; Forms", s)

    def test_offline_copy_has_the_bar(self):
        sw = (FORM_DIR / "sw.js").read_text(encoding="utf-8")
        self.assertIn('"../hub/assets/system-bar.js"', sw)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@unittest.skipUnless((FORM_DIR / "5ws-report.html").is_file(), "form repository not beside this one (MHPSS_FORM_DIR)")
class BarInBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise unittest.SkipTest("playwright not installed")
        cls.tmp = tempfile.TemporaryDirectory()
        served = Path(cls.tmp.name)
        (served / "hub").symlink_to(ROOT)
        (served / "form").symlink_to(FORM_DIR)
        (served / "index.html").write_text("<!doctype html><title>site</title>", encoding="utf-8")
        handler = functools.partial(Quiet, directory=str(served))
        cls.httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
        cls.base = "http://127.0.0.1:%d/" % cls.httpd.server_address[1]
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.httpd.shutdown()
        cls.tmp.cleanup()

    def open(self, path, width):
        pg = self.browser.new_page(viewport={"width": width, "height": 900})
        pg.route("**/*", lambda r: r.abort() if not r.request.url.startswith(self.base) else r.continue_())
        pg.goto(self.base + path, wait_until="load")
        pg.wait_for_timeout(500)
        return pg

    PROBE = """() => { const b = document.getElementById('mx-sysbar'); if (!b) return null;
      const r = b.getBoundingClientRect(); const a = [...b.querySelectorAll('a')];
      return { top: Math.round(r.top), left: Math.round(r.left), w: Math.round(r.width), vw: innerWidth,
        hrefs: a.map(x => new URL(x.href).pathname), cur: a.filter(x => x.hasAttribute('aria-current')).map(x => new URL(x.href).pathname),
        txt: a.map(x => x.innerText.trim()), hscroll: document.documentElement.scrollWidth > innerWidth + 1 } }"""

    def test_bar_on_top_full_width_with_three_links(self):
        cases = [("hub/", "/hub/"), ("hub/directory.html", "/hub/"), ("hub/forms.html", "/hub/"),
                 ("hub/field-output-home.html", "/hub/"), ("hub/training.html", "/hub/"),
                 ("form/", "/form/"), ("form/5ws-report.html", "/form/"), ("form/service-point.html", "/form/"),
                 ("form/preview/referral-directory.html", "/form/"), ("form/phq9.html", "/form/")]
        for width in (390, 1440):
            for path, current in cases:
                with self.subTest(page=path, width=width):
                    pg = self.open(path, width)
                    try:
                        r = pg.evaluate(self.PROBE)
                        self.assertIsNotNone(r, "no bar")
                        self.assertEqual((r["top"], r["left"], r["w"]), (0, 0, r["vw"]))
                        self.assertEqual(r["hrefs"], ["/", "/hub/", "/form/"])
                        self.assertEqual(r["cur"], [current])
                        self.assertTrue(all(t for t in r["txt"]), r["txt"])
                        self.assertFalse(r["hscroll"])
                    finally:
                        pg.close()

    def test_language_switch_lives_in_the_bar_and_follows_it(self):
        pg = self.open("form/service-point.html", 1440)
        try:
            self.assertTrue(pg.evaluate("() => !!document.querySelector('#mx-sysbar #i18nbar')"))
            pg.click("#mx-sysbar #i18nbar button[data-lang='ne']")
            pg.wait_for_timeout(200)
            self.assertEqual(pg.evaluate("() => document.querySelector('#mx-sysbar .mx-dash').innerText.trim()"), "ड्यासबोर्ड")
            pg.click("#mx-sysbar #i18nbar button[data-lang='en']")
        finally:
            pg.close()

    def test_every_page_has_the_language_switch(self):
        """29 Nov 2026: the Referral Directory, Grief Mapping, training, field-output,
        cards and closed-form pages had no ENG/NEP switch at all."""
        pages = ["hub/", "hub/directory.html", "hub/grief.html", "hub/team.html", "hub/legacy-dashboard.html",
                 "hub/training.html", "hub/field-output-home.html", "hub/forms.html", "hub/access.html",
                 "form/", "form/5ws-report.html", "form/training-report.html", "form/service-point.html",
                 "form/provider-register.html", "form/cards.html", "form/phq9.html", "form/selfreport.html",
                 "form/preview/referral-directory.html", "form/preview/grief-early-assessment.html",
                 "form/preview/referral-directory-workshop.html"]
        for path in pages:
            with self.subTest(page=path):
                pg = self.open(path, 1440)
                try:
                    self.assertTrue(pg.evaluate("() => !!document.querySelector('#mx-sysbar #i18nbar')"))
                finally:
                    pg.close()

    def test_dashboard_frame_follows_the_language(self):
        pg = self.open("hub/directory.html", 1440)
        try:
            pg.click("#mx-sysbar #i18nbar button[data-lang='ne']")
            pg.wait_for_timeout(200)
            got = pg.evaluate("() => [document.querySelector('.l2f-back').innerText.trim(), document.querySelector('.l2f-side nav a[data-house=directory] span').innerText.trim()]")
            # new menu of 4 Dec 2026: group = सेवा निर्देशिका, item = निर्देशिका
            self.assertEqual(got, ["← ड्यासबोर्ड गृहपृष्ठ", "निर्देशिका"])
            pg.click("#mx-sysbar #i18nbar button[data-lang='en']")
        finally:
            pg.close()

    def test_no_second_bar_inside_a_framed_page(self):
        js = (ROOT / "assets/system-bar.js").read_text(encoding="utf-8")
        self.assertIn("window.self !== window.top", js)

    def test_cards_share_one_shape(self):
        # service-point.html was archived on 4 Dec 2026 (only a notice now); training-report.html is a live form with .fx .card
        pg = self.open("form/training-report.html", 1440)
        try:
            r = pg.evaluate("() => { const c = getComputedStyle(document.querySelector('.fx .card')); return [c.borderTopLeftRadius, c.paddingLeft] }")
            self.assertEqual(r, ["12px", "20px"])
        finally:
            pg.close()
        pg = self.open("form/", 1440)
        try:
            r = pg.evaluate("() => { const c = getComputedStyle(document.querySelector('.ml-card')); return [c.borderTopLeftRadius, c.paddingLeft, getComputedStyle(document.querySelector('.ml-card').parentElement).rowGap] }")
            self.assertEqual(r, ["12px", "18px", "16px"])
        finally:
            pg.close()

    def test_unsaved_entry_is_guarded_until_saved(self):
        pg = self.open("form/preview/referral-directory.html", 1440)
        try:
            self.assertFalse(pg.evaluate("() => MHPSS_SYSBAR.isDirty()"))
            field = pg.locator("#f input[type=text]:visible").first
            field.click()
            field.type("x")
            self.assertTrue(pg.evaluate("() => MHPSS_SYSBAR.isDirty()"))
            pg.evaluate("() => document.getElementById('f').reset()")
            self.assertFalse(pg.evaluate("() => MHPSS_SYSBAR.isDirty()"))
        finally:
            pg.close()

    def test_pages_that_keep_drafts_are_not_guarded(self):
        pg = self.open("form/service-point.html", 1440)
        try:
            self.assertFalse(pg.evaluate("() => 'MHPSS_SYSBAR' in window"))
        finally:
            pg.close()


if __name__ == "__main__":
    unittest.main()
