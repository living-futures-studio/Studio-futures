"""Read-only, unauthenticated crawl-readiness sample. Not an indexing test."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from xml.etree import ElementTree as ET
from urllib.robotparser import RobotFileParser

SITES = {
    "open-minds": ("https://open-minds-bird-lab-rs.strollingcrumb5.chatgpt.site", ["/", "/space-between", "/sharing-the-range", "/the-ocean-we-cant-hear"]),
    "living-world-lab": ("https://living-world-lab-rs.strollingcrumb5.chatgpt.site", ["/"]),
    "review-window": ("https://the-review-window-rsi.strollingcrumb5.chatgpt.site", ["/", "/lab", "/week"]),
    "the-measure": ("https://the-measure-ai.strollingcrumb5.chatgpt.site", ["/"]),
}
AGENTS = ("OAI-SearchBot", "Googlebot", "GPTBot")
LIMIT = 2_000_000

class SameHostRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old, new = urlsplit(req.full_url), urlsplit(newurl)
        if new.scheme != "https" or new.netloc != old.netloc:
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(url):
    try:
        request = Request(url, headers={"User-Agent": "LivingFuturesStudio-ReadOnlyAudit/1.0", "Accept": "*/*"})
        with build_opener(SameHostRedirect()).open(request, timeout=18) as r:
            raw = r.read(LIMIT + 1)
            return {"status": r.status, "final_url": r.geturl(), "content_type": r.headers.get("Content-Type", ""), 
                    "x_robots_tag": r.headers.get_all("X-Robots-Tag", []), "truncated": len(raw) > LIMIT,
                    "body": raw[:LIMIT].decode("utf-8", "replace")}
    except HTTPError as e:
        return {"status": e.code, "final_url": e.geturl(), "error": "HTTP error"}
    except (URLError, TimeoutError, OSError) as e:
        return {"status": None, "error": type(e).__name__}

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title_parts, self.h1, self.descriptions, self.canonicals, self.robots = [], [], [], [], {}
        self.title_open, self.h1_open = False, False
        self.h1_parts = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title": self.title_open = True
        if tag == "h1": self.h1_open = True; self.h1_parts = []
        if tag == "meta":
            n = (a.get("name") or "").lower()
            if n == "description": self.descriptions.append(a.get("content") or "")
            if n in ("robots", "googlebot", "oai-searchbot", "gptbot"):
                self.robots.setdefault(n, []).append(a.get("content") or "")
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonicals.append(a.get("href") or "")
    def handle_endtag(self, tag):
        if tag == "title": self.title_open = False
        if tag == "h1" and self.h1_open:
            self.h1.append(" ".join("".join(self.h1_parts).split())); self.h1_open = False
    def handle_data(self, data):
        if self.title_open: self.title_parts.append(data)
        if self.h1_open: self.h1_parts.append(data)

def page_summary(response):
    base = {k: v for k, v in response.items() if k != "body"}
    if response.get("status") != 200 or "html" not in response.get("content_type", "").lower() or response.get("truncated"):
        return {**base, "metadata_checked": False}
    p = Metadata(); p.feed(response["body"])
    return {**base, "metadata_checked": True, "title": " ".join("".join(p.title_parts).split()),
            "h1": p.h1, "descriptions": p.descriptions, "canonicals": p.canonicals,
            "robots_meta": p.robots}

def robots_summary(response, origin, paths):
    out = {k: v for k, v in response.items() if k != "body"}
    body = response.get("body", "")
    # HTML fallback and missing/unreachable robots are unknown, not an assumed allow.
    if response.get("status") != 200 or response.get("truncated") or "html" in response.get("content_type", "").lower() or body.lstrip().startswith("<"):
        return {**out, "parsed": False, "rules_by_path": {}}
    rules = RobotFileParser(); rules.parse(body.splitlines())
    return {**out, "parsed": True, "sitemaps": rules.site_maps() or [],
            "rules_by_path": {path: {a: rules.can_fetch(a, origin + path) for a in AGENTS} for path in paths}}

def sitemap_summary(response):
    out = {k: v for k, v in response.items() if k != "body"}
    if response.get("status") != 200 or response.get("truncated"):
        return {**out, "parsed": False, "urls": []}
    try:
        root = ET.fromstring(response["body"])
    except ET.ParseError:
        return {**out, "parsed": False, "urls": []}
    namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    if root.tag != namespace + "urlset":
        return {**out, "parsed": False, "urls": [], "note": "Not a supported URL-set XML document (may be an index)."}
    return {**out, "parsed": True, "urls": [x.text for x in root.findall(namespace + "url/" + namespace + "loc") if x.text]}

def audit_site(item):
    name, (origin, paths) = item
    robots = robots_summary(fetch(origin + "/robots.txt"), origin, paths)
    sitemap = sitemap_summary(fetch(origin + "/sitemap.xml"))
    pages = []
    for path in paths:
        # This is a small owner-authorized GET sample; user-agent is not a search crawler.
        page = page_summary(fetch(origin + path))
        page.update({"requested_url": origin + path, "sitemap_exact_url": (origin + path in sitemap["urls"]) if sitemap["parsed"] else None})
        pages.append(page)
    return name, {"origin": origin, "robots": robots, "sitemap": sitemap, "pages": pages}

def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("--output", required=True); a = p.parse_args()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = dict(pool.map(audit_site, SITES.items()))
    with open(a.output, "w") as f:
        json.dump({"checked_at": datetime.now(timezone.utc).isoformat(), "scope": "HTTP and raw HTML only; no real crawler visits, indexing, rankings, citation or traffic data", "sites": results}, f, indent=2)
    print("Wrote", a.output, "for", len(results), "sites")

if __name__ == "__main__":
    main()
