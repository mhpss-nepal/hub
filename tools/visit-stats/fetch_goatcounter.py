#!/usr/bin/env python3
"""Daily visit summary from GoatCounter (added 29 Nov 2026).

Run by .github/workflows/visit-stats-daily.yml once a day. It reads the
GoatCounter statistics API of the site "mhpss-nepal" and writes ONE small JSON
file, visits-summary.json, that hub/visits.html shows. Standard library only.

What leaves GoatCounter, and nothing more:
  * visits per page per day (a "visit" is GoatCounter's own count: the first
    time someone opens a page; no cookies, no stored IP address);
  * per time window (7 days, 30 days, all): the top referring sites as bare
    host names, device sizes and countries.

Addresses are cleaned before they are written, because the summary is public
(the hub repository is public): the query part of an address is dropped,
except view= and house= on /hub/ pages (the dashboard views), and anything
that is not a plain path is folded into "(other)". Referrers are cut to the
host name, so a link that carried an email address or a sign-in code in its
path or query cannot reach the summary.

The API key comes from the environment (GOATCOUNTER_TOKEN, a repository
secret). It is sent only in the Authorization header to goatcounter.com and is
never printed.

  GOATCOUNTER_TOKEN=... python3 tools/visit-stats/fetch_goatcounter.py OUT.json
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SITE = os.environ.get("GOATCOUNTER_SITE", "mhpss-nepal")
BASE = "https://%s.goatcounter.com/api/v0" % SITE
# The visit meter went live on 29 Nov 2026 (website commit 881ef9b).
COUNTING_SINCE = dt.date(2026, 11, 29)
MAX_DAYS = 400
PAUSE = 0.35            # GoatCounter allows 4 requests a second
# 5 Dec 2026: four scheduled runs (1-5 Dec) got HTTP 404 on the FIRST page of
# /stats/hits, while the same request answered normally later the same day.
# The first page is now asked again after these pauses (seconds), then once
# more with plain dates, before the run gives up.
RETRY_WAITS = (20, 90)
HUB_KEEP = ("view", "house")
SIZE_IDS = {"phone", "largephone", "tablet", "desktop", "desktophd", "unknown"}
PATH_OK = re.compile(r"^/[A-Za-z0-9/._-]{0,160}$")
VALUE_OK = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
HOST_OK = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*$")


def group_of(path):
    if path == "/hub" or path.startswith("/hub/"):
        return "hub"
    if path == "/form" or path.startswith("/form/"):
        return "forms"
    return "site"


def clean_path(raw):
    """Plain path only; /hub/ keeps view= and house=. Anything odd -> (other)."""
    raw = (raw or "").strip()
    if not raw.startswith("/"):
        return "(other)"
    p, _, q = raw.partition("?")
    p = p.split("#", 1)[0]
    if not PATH_OK.match(p) or ".." in p:
        return "(other)"
    if group_of(p) == "hub" and q:
        kept = []
        for k, v in urllib.parse.parse_qsl(q, keep_blank_values=False):
            if k in HUB_KEEP and VALUE_OK.match(v):
                kept.append((k, v))
        kept.sort(key=lambda kv: HUB_KEEP.index(kv[0]))
        if kept:
            return p + "?" + urllib.parse.urlencode(kept)
    return p


def clean_ref(name):
    """Host name only, lower case; GoatCounter's own labels like "(unknown)" or "Google" pass as words."""
    n = (name or "").strip()
    if not n or n.lower() in ("(unknown)", "unknown"):
        return "(unknown)"
    if re.match(r"^[A-Za-z][A-Za-z ]{0,30}$", n):      # generated groups: "Google", "Yahoo"
        return n
    n = re.sub(r"^[a-z]+://", "", n.lower())
    host = re.split(r"[/?#:]", n, 1)[0]
    host = host.split("@")[-1]
    return host if HOST_OK.match(host) and "." in host else "(other)"


class GoatCounterError(Exception):
    """An HTTP error from GoatCounter: the path asked (no query), the status
    and GoatCounter's own error text. Never the request headers or the key."""
    def __init__(self, path, code, text):
        super().__init__("%s -> HTTP %d: %s" % (path, code, text))
        self.path, self.code, self.text = path, code, text


def error_text(e):
    try:
        body = e.read(400).decode("utf-8", "replace")
        msg = json.loads(body).get("error", body) if body.strip().startswith("{") else body
    except Exception:
        msg = ""
    msg = json.dumps(msg) if not isinstance(msg, str) else msg
    return re.sub(r"\s+", " ", msg)[:200] or "(no error text)"


class API:
    def __init__(self, token):
        self.token = token

    def get(self, path, **params):
        q = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None}, doseq=True)
        url = BASE + path + ("?" + q if q else "")
        for attempt in range(4):
            req = urllib.request.Request(url)
            req.add_header("Authorization", "Bearer " + self.token)
            req.add_header("Content-Type", "application/json")
            req.add_header("User-Agent", "mhpss-nepal-visit-stats")
            try:
                with urllib.request.urlopen(req, timeout=40) as r:
                    data = json.loads(r.read() or b"null")
                time.sleep(PAUSE)
                return data
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    wait = e.headers.get("X-Rate-Limit-Reset") or "2"
                    time.sleep(min(10.0, float(wait) + 0.5))
                    continue
                if e.code in (401, 403):
                    sys.exit("GoatCounter refused the API key (HTTP %d): check the key and that it may read statistics." % e.code)
                raise GoatCounterError(path, e.code, error_text(e))
        raise RuntimeError("GoatCounter kept answering 429 for " + path)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def window_lists(api, start, end):
    out = {}
    for page, key in (("toprefs", "refs"), ("sizes", "sizes"), ("locations", "locations")):
        d = api.get("/stats/" + page, start=iso(start), end=iso(end), limit=20) or {}
        rows = {}
        for s in d.get("stats") or []:
            if key == "refs":
                name = clean_ref(s.get("name"))
            elif key == "sizes":
                sid = str(s.get("id") or "").strip()
                name = sid if sid in SIZE_IDS else (s.get("name") or "(unknown)").strip()[:60]
            else:
                name = (s.get("name") or "(unknown)").strip()[:60]
            rows[name] = rows.get(name, 0) + int(s.get("count") or 0)
        out[key] = sorted(([k, v] for k, v in rows.items() if v > 0), key=lambda kv: -kv[1])[:10]
    return out


def first_page_again(api, start, end):
    """The first page of /stats/hits, asked again after a 404: after each pause in
    RETRY_WAITS, then once with plain dates (start day, end day)."""
    for wait in RETRY_WAITS:
        time.sleep(wait)
        try:
            return api.get("/stats/hits", start=iso(start), end=iso(end), limit=100) or {}
        except GoatCounterError as e:
            if e.code != 404:
                raise
    return api.get("/stats/hits", start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"), limit=100) or {}


def build(api, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    end = now.replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
    first = max(COUNTING_SINCE, (end - dt.timedelta(days=MAX_DAYS)).date())
    start = dt.datetime.combine(first, dt.time(0), tzinfo=dt.timezone.utc)

    # visits per page per day
    pages, seen, truncated = {}, [], False
    paging_note = None
    for page_no in range(20):
        try:
            d = api.get("/stats/hits", start=iso(start), end=iso(end), limit=100,
                        exclude_paths=",".join(str(i) for i in seen) or None) or {}
        except GoatCounterError as e:
            if e.code != 404:
                raise
            if page_no == 0:
                # 5 Dec 2026: see RETRY_WAITS. Raises if every try answers 404.
                d = first_page_again(api, start, end)
                paging_note = "first page of /stats/hits answered HTTP 404 and was read on a later try"
                print("GoatCounter: " + paging_note, file=sys.stderr)
            else:
                # 1 Dec 2026: a later page answered 404 (the first page and every
                # probe were fine). One retry with the ids as repeated parameters;
                # if that fails too, keep the pages already read, mark the summary
                # as truncated and say why, instead of publishing nothing.
                try:
                    d = api.get("/stats/hits", start=iso(start), end=iso(end), limit=100,
                                exclude_paths=[str(i) for i in seen]) or {}
                except GoatCounterError as e2:
                    if e2.code != 404:
                        raise
                    truncated = True
                    paging_note = "page %d of /stats/hits answered HTTP 404; %d paths read before it" % (page_no + 1, len(seen))
                    print("GoatCounter paging stopped: " + paging_note, file=sys.stderr)
                    break
        hits = d.get("hits") or []
        for h in hits:
            if h.get("event"):
                continue
            if h.get("path_id") is not None:
                seen.append(h["path_id"])
            p = clean_path(h.get("path"))
            daily = pages.setdefault(p, {})
            for s in h.get("stats") or []:
                n = int(s.get("daily") or 0)
                if n:
                    daily[s["day"]] = daily.get(s["day"], 0) + n
        if not d.get("more") or not hits:
            break
    else:
        truncated = True

    total = (api.get("/stats/total", start=iso(start), end=iso(end)) or {}).get("total")

    windows = {}
    for key, days in (("7d", 7), ("30d", 30), ("all", None)):
        ws = start if days is None else max(start, end - dt.timedelta(days=days))
        windows[key] = window_lists(api, ws, end)

    return {
        "schema": 1,
        "site": SITE,
        "generated": iso(now.replace(microsecond=0)),
        "counting_since": COUNTING_SINCE.isoformat(),
        "range": {"start": iso(start), "end": iso(end)},
        "total": total,
        "pages_truncated": truncated,
        "paging_note": paging_note,
        "pages": sorted(({"path": p, "group": group_of(p), "daily": dict(sorted(d.items()))}
                         for p, d in pages.items() if d), key=lambda r: -sum(r["daily"].values())),
        "windows": windows,
    }


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    token = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
    if not token:
        sys.exit("GOATCOUNTER_TOKEN is not set.")
    api = API(token)
    try:
        summary = build(api)
    except GoatCounterError as e:
        print("GoatCounter error: %s" % e, file=sys.stderr)
        # one probe per endpoint, statuses and error texts only, to tell a
        # range problem from an endpoint problem in the next log
        for path, q in (("/stats/total", {}), ("/stats/hits", {}), ("/stats/hits", {"limit": 5}),
                        ("/stats/toprefs", {"limit": 5})):
            try:
                api.get(path, **q)
                print("probe %s %s: OK" % (path, sorted(q)), file=sys.stderr)
            except GoatCounterError as p:
                print("probe %s %s: HTTP %d %s" % (path, sorted(q), p.code, p.text), file=sys.stderr)
        sys.exit(1)
    with open(argv[1], "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    n = sum(sum(p["daily"].values()) for p in summary["pages"])
    print("visits-summary.json written: %d paths, %d visits since %s"
          % (len(summary["pages"]), n, summary["counting_since"]))


if __name__ == "__main__":
    main(sys.argv)
