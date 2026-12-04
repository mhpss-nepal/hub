#!/usr/bin/env python3
"""
MHPSS Nepal -- text-setting sweep (hub).

The rule (owner, 4 Dec 2026): text is justified only where it runs past
three lines at the width it is read at; text of three lines or fewer is
left-aligned; nothing is hyphenated. The same sentence is two lines on a
laptop and six on a phone, so the sweep measures at two widths.

It reports
  - a block of 4 lines or more that is not justified (and is not a label),
  - a block of 2 to 3 lines that is justified,
  - any block with hyphenation turned on.
One-line blocks are exempt: a last line never justifies.

Needs Playwright, so it runs before a deploy and is not one of the Mac
gates. Run it from the folder that holds hub/ (the pages are addressed as
hub/<page>).
"""
import sys, subprocess, time, json
from playwright.sync_api import sync_playwright

PORT = 9071
PAGES = ["hub/index.html", "hub/directory.html", "hub/directory-links.html",
         "hub/grief.html", "hub/msp-tot.html", "hub/team.html",
         "hub/visits.html", "hub/training.html",
         "hub/forms.html", "hub/access.html"]

# Deliberately ragged, per the rules doc: labels, numerals, monospace.
EXEMPT = ("th", ".mono", "code", "kbd", "samp", ".chip", ".badge", ".tag",
          ".num", ".eyebrow", ".blabel", ".ulab", ".pill", ".tagpill",
          ".hint", ".opt", ".n", ".rt")

JS = """() => {
  const EX = %s;
  const out = [];
  const nodes = document.querySelectorAll('p, li, td, blockquote, dd, figcaption');
  nodes.forEach(el => {
    if (!el.offsetParent && el.tagName !== 'BODY') return;      /* not rendered */
    const txt = (el.textContent || '').trim();
    if (txt.length < 2) return;
    /* Count VISUAL LINES: rects on the same top are one line. */
    const r = document.createRange(); r.selectNodeContents(el);
    const tops = new Set();
    for (const rect of r.getClientRects()) {
      if (rect.width < 0.5 && rect.height < 0.5) continue;
      tops.add(Math.round(rect.top));
    }
    const lines = tops.size;
    const cs = getComputedStyle(el);
    const justified = cs.textAlign === 'justify';
    const hy = cs.hyphens === 'auto';
    const exempt = EX.some(s => s.startsWith('.') ? el.classList.contains(s.slice(1))
                                                  : el.tagName.toLowerCase() === s);
    let why = null;
    if (hy) why = 'hyphens:auto';
    else if (lines >= 2 && lines <= 3 && justified) why = 'justified, ' + lines + ' lines';
    else if (lines >= 4 && !justified) why = 'not justified, ' + lines + ' lines';
    if (!why) return;
    out.push({ why: why, exempt: exempt, lines: lines, align: cs.textAlign,
               tag: el.tagName.toLowerCase(),
               cls: (el.className || '').toString().split(' ').filter(Boolean).slice(0,2).join('.'),
               txt: txt.slice(0, 46).replace(/\\s+/g, ' ') });
  });
  return out;
}""" % json.dumps(list(EXEMPT))

def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    bad = 0
    problems = []
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            for w in (1440, 390):
                ctx = b.new_context(viewport={"width": w, "height": 1200})
                pg = ctx.new_page()
                for path in PAGES:
                    pg.goto("http://127.0.0.1:%d/%s" % (PORT, path), wait_until="load")
                    pg.wait_for_timeout(900)
                    landed = pg.url.split(str(PORT) + "/")[-1].split("?")[0].split("#")[0]
                    if landed != path:
                        print("    NOTE  %s redirected to %s -- not a page of its own"
                              % (path, landed))
                        continue
                    for r in pg.evaluate(JS):
                        if r["exempt"] and r["why"] != "hyphens:auto":
                            continue
                        bad += 1
                        problems.append((w, path, r))
                pg.close(); ctx.close()
            b.close()
    finally:
        srv.terminate()

    print("MHPSS Nepal -- text setting (hub)")
    print("  pages: %d x 2 widths" % len(PAGES))
    if problems:
        print("  NOT SET AS THE RULE SAYS: %d" % bad)
        seen = set()
        for w, path, r in problems:
            key = (path, r["tag"], r["cls"], r["txt"], r["why"])
            if key in seen: continue
            seen.add(key)
            print("    %-26s %4dpx  %-14s %-22s %s"
                  % (path, w, (r["tag"] + "." + r["cls"]).rstrip("."), r["why"], r["txt"]))
        return 1
    print("  Every block follows the rule: justified only past three lines, no hyphens.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
