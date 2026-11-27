"""
Automated SEO, Canonical, Noindex, Redirect, and Route Verification Suite for KisaanBuddy.

Usage:
  python scripts/verify_seo_remediation.py --base-url http://127.0.0.1:3000
  python scripts/verify_seo_remediation.py --base-url https://www.kisaanbuddy.com
"""
from __future__ import annotations

import argparse
import re
import ssl
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from typing import Dict, List, Tuple


CANONICAL_ORIGIN = "https://www.kisaanbuddy.com"

PUBLIC_ROUTES = [
    "/",
    "/about",
    "/chatbot",
    "/contact",
    "/cookie-policy",
    "/crop-predictor",
    "/disclaimer",
    "/disease",
    "/editorial-policy",
    "/fasal",
    "/features",
    "/founders",
    "/impact",
    "/khet-diary",
    "/madad",
    "/mandi",
    "/marketplace",
    "/privacy",
    "/satellite",
    "/schemes",
    "/soil-health",
    "/soil-monitor",
    "/terms",
    "/weather",
    "/worker-connect",
]

PROTECTED_NOINDEX_ROUTES = [
    "/dashboard",
    "/profile",
    "/farmer-profile",
    "/settings",
    "/reports",
    "/crops",
    "/admin",
]

PUBLIC_NOINDEX_ROUTES = [
    "/login",
    "/signup",
    "/forgot-password",
    "/reset-password",
    "/expert-dashboard",
    "/onboarding",
    "/orders",
]

PERMANENT_REDIRECTS = {
    "/chat": "/chatbot",
    "/crop-doctor": "/disease",
    "/iot": "/soil-monitor",
}

QUERY_VARIANT_CANONICALS = {
    "/worker-connect?tab=find_workers": f"{CANONICAL_ORIGIN}/worker-connect",
    "/worker-connect?tab=find_jobs": f"{CANONICAL_ORIGIN}/worker-connect",
    "/worker-connect?tab=services": f"{CANONICAL_ORIGIN}/worker-connect",
    "/worker-connect?tab=post_job": f"{CANONICAL_ORIGIN}/worker-connect",
    "/worker-connect?tab=wage_benchmarks": f"{CANONICAL_ORIGIN}/worker-connect",
    "/worker-connect?tab=worker_portal": f"{CANONICAL_ORIGIN}/worker-connect",
    "/marketplace?tab=buyers": f"{CANONICAL_ORIGIN}/marketplace",
    "/login?next=%2Fsoil-health": f"{CANONICAL_ORIGIN}/login",
}


class HtmlMetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_title = False
        self.in_skip = False
        self.title = ""
        self.descriptions: List[str] = []
        self.canonicals: List[str] = []
        self.robots: List[str] = []
        self.links: List[str] = []
        self.text_chunks: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "title":
            self.in_title = True
        elif t in ("script", "style", "noscript", "svg"):
            self.in_skip = True
        elif t == "link":
            rels = attr_map.get("rel", "").lower().split()
            if "canonical" in rels:
                self.canonicals.append(attr_map.get("href", ""))
        elif t == "meta":
            name = attr_map.get("name", "").lower()
            if name == "description":
                self.descriptions.append(attr_map.get("content", ""))
            elif name == "robots":
                self.robots.append(attr_map.get("content", ""))
        elif t == "a":
            href = attr_map.get("href", "")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t in ("script", "style", "noscript", "svg"):
            self.in_skip = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if not self.in_skip:
            stripped = data.strip()
            if stripped:
                self.text_chunks.append(stripped)


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_raw(url: str) -> Tuple[int, Dict[str, str], str]:
    ctx = ssl.create_default_context()
    opener = urllib.request.build_opener(
        NoRedirectHandler(), urllib.request.HTTPSHandler(context=ctx)
    )
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
        },
    )
    try:
        resp = opener.open(req, timeout=20)
        hdrs = {k.lower(): v for k, v in resp.headers.items()}
        return resp.status, hdrs, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        hdrs = {k.lower(): v for k, v in e.headers.items()}
        return e.code, hdrs, e.read().decode("utf-8", errors="replace")


def expected_canonical(route: str) -> str:
    if route == "/":
        return CANONICAL_ORIGIN
    return f"{CANONICAL_ORIGIN}{route}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:3000")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    failures: List[str] = []
    seen_titles: Dict[str, str] = {}
    seen_descriptions: Dict[str, str] = {}

    # 1. robots.txt checks
    st, _, robots_body = fetch_raw(f"{base}/robots.txt")
    if st != 200:
        failures.append(f"robots.txt returned HTTP {st}")
    else:
        for forbidden_disallow in ("/profile", "/settings", "/reports", "/login", "/signup"):
            if re.search(rf"^Disallow:\s*{re.escape(forbidden_disallow)}\b", robots_body, re.M | re.I):
                failures.append(f"robots.txt still disallows {forbidden_disallow}, blocking noindex discovery")
        if f"Sitemap: {CANONICAL_ORIGIN}/sitemap.xml" not in robots_body:
            failures.append("robots.txt missing canonical Sitemap directive")

    # 2. sitemap.xml checks
    st, hdrs, sitemap_body = fetch_raw(f"{base}/sitemap.xml")
    if st != 200:
        failures.append(f"sitemap.xml returned HTTP {st}")
    else:
        locs = re.findall(r"<loc>(.*?)</loc>", sitemap_body)
        expected_locs = {expected_canonical(r) for r in PUBLIC_ROUTES}
        if set(locs) != expected_locs:
            missing = sorted(expected_locs - set(locs))
            extra = sorted(set(locs) - expected_locs)
            failures.append(f"sitemap.xml mismatch: missing={missing}, extra={extra}")
        for loc in locs:
            if "?" in loc or not loc.startswith(CANONICAL_ORIGIN):
                failures.append(f"Invalid sitemap URL: {loc}")

    # 3. Public indexable routes
    for route in PUBLIC_ROUTES:
        st, hdrs, body = fetch_raw(f"{base}{route}")
        if st != 200:
            failures.append(f"Public route {route} returned HTTP {st}")
            continue
        x_robots = hdrs.get("x-robots-tag", "")
        if "noindex" in x_robots.lower():
            failures.append(f"Public route {route} unexpectedly sent X-Robots-Tag: {x_robots}")

        p = HtmlMetadataParser()
        p.feed(body)
        title = p.title.strip()
        desc = p.descriptions[0].strip() if p.descriptions else ""
        exp_canon = expected_canonical(route)
        if p.canonicals != [exp_canon]:
            failures.append(f"Public route {route} canonical={p.canonicals} expected=[{exp_canon}]")
        if any("noindex" in r.lower() for r in p.robots):
            failures.append(f"Public route {route} has meta robots noindex: {p.robots}")
        if not title:
            failures.append(f"Public route {route} missing <title>")
        elif title in seen_titles:
            failures.append(f"Duplicate title on {route} and {seen_titles[title]}: {title!r}")
        else:
            seen_titles[title] = route
        if not desc:
            failures.append(f"Public route {route} missing meta description")
        elif desc in seen_descriptions:
            failures.append(f"Duplicate description on {route} and {seen_descriptions[desc]}")
        else:
            seen_descriptions[desc] = route

        words = len(" ".join(p.text_chunks).split())
        if words < 40:
            failures.append(f"Public route {route} SSR body too thin ({words} words) — check LanguageGate/SSR")
        if route != "/chatbot" and "/contact" not in p.links:
            failures.append(f"Public route {route} missing Footer link to /contact (links={len(p.links)})")
        if route != "/chatbot" and "/privacy" not in p.links:
            failures.append(f"Public route {route} missing Footer link to /privacy")

    # 4. Protected routes (must redirect to /login?next=... with X-Robots-Tag: noindex)
    for route in PROTECTED_NOINDEX_ROUTES:
        st, hdrs, _ = fetch_raw(f"{base}{route}")
        x_robots = hdrs.get("x-robots-tag", "").lower()
        loc = hdrs.get("location", "")
        if st not in (302, 307, 308):
            failures.append(f"Protected route {route} returned HTTP {st} without auth redirect")
        if "/login" not in loc:
            failures.append(f"Protected route {route} redirect location={loc!r} does not target /login")
        if "noindex" not in x_robots:
            failures.append(f"Protected route {route} missing X-Robots-Tag: noindex (got {x_robots!r})")

    # 5. Publicly accessible noindex routes (login, signup, etc.)
    for route in PUBLIC_NOINDEX_ROUTES:
        st, hdrs, body = fetch_raw(f"{base}{route}")
        x_robots = hdrs.get("x-robots-tag", "").lower()
        if st != 200:
            failures.append(f"Noindex route {route} returned HTTP {st} (expected 200)")
            continue
        if "noindex" not in x_robots:
            failures.append(f"Noindex route {route} missing X-Robots-Tag: noindex")
        p = HtmlMetadataParser()
        p.feed(body)
        if not any("noindex" in r.lower() for r in p.robots):
            failures.append(f"Noindex route {route} missing <meta name='robots' content='noindex...'>")
        exp_canon = expected_canonical(route)
        if p.canonicals != [exp_canon]:
            failures.append(f"Noindex route {route} canonical={p.canonicals} expected=[{exp_canon}]")

    # 6. Permanent redirects
    for src, dst in PERMANENT_REDIRECTS.items():
        st, hdrs, _ = fetch_raw(f"{base}{src}")
        loc = hdrs.get("location", "")
        if st not in (301, 308) or not loc.endswith(dst):
            failures.append(f"Legacy redirect {src} -> HTTP {st} location={loc!r} (expected 301/308 to {dst})")

    # 7. Query parameter canonicalization
    for route, exp_canon in QUERY_VARIANT_CANONICALS.items():
        st, _, body = fetch_raw(f"{base}{route}")
        if st != 200:
            failures.append(f"Query variant {route} returned HTTP {st}")
            continue
        p = HtmlMetadataParser()
        p.feed(body)
        if p.canonicals != [exp_canon]:
            failures.append(f"Query variant {route} canonical={p.canonicals} expected=[{exp_canon}]")

    # 8. Unknown route 404 check
    for bad_route in ("/nonexistent-seo-test-404", "/blog", "/hardware"):
        st, _, _ = fetch_raw(f"{base}{bad_route}")
        if st != 404:
            failures.append(f"Unknown/removed route {bad_route} returned HTTP {st} (expected 404)")

    if failures:
        print("SEO VERIFICATION FAILED:")
        for f in failures:
            print(" -", f)
        return 1

    print(
        f"ALL SEO REMEDIATION CHECKS PASSED against {base}: "
        f"{len(PUBLIC_ROUTES)} public routes, {len(PROTECTED_NOINDEX_ROUTES)} protected routes, "
        f"{len(PUBLIC_NOINDEX_ROUTES)} noindex app routes, {len(PERMANENT_REDIRECTS)} redirects, "
        f"{len(QUERY_VARIANT_CANONICALS)} query variants, and 404 verification."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
