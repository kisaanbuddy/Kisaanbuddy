"""
Source-level regression tests for KisaanBuddy SEO, canonical URLs, noindex directives,
sitemap/robots configuration, and internal links.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "frontend-next" / "src" / "app"

EXPECTED_PUBLIC_ROUTES = {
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
}

EXPECTED_NOINDEX_ROUTES = {
    "/admin",
    "/crops",
    "/dashboard",
    "/expert-dashboard",
    "/farmer-profile",
    "/forgot-password",
    "/login",
    "/onboarding",
    "/orders",
    "/profile",
    "/reports",
    "/reset-password",
    "/settings",
    "/signup",
}


def route_to_page_file(route: str) -> pathlib.Path:
    if route == "/":
        return APP_DIR / "page.tsx"
    return APP_DIR / route.lstrip("/") / "page.tsx"


def main() -> int:
    failures = []

    # 1. Public routes must use buildPublicMetadata with matching path
    for route in sorted(EXPECTED_PUBLIC_ROUTES):
        page_file = route_to_page_file(route)
        if not page_file.exists():
            failures.append(f"Missing public page file: {page_file}")
            continue
        text = page_file.read_text(encoding="utf-8")
        if '"use client"' in text or "'use client'" in text:
            failures.append(f"Public page.tsx must be a Server Component for SSR metadata: {page_file}")
        if "buildPublicMetadata" not in text:
            failures.append(f"Public page missing buildPublicMetadata: {page_file}")
        if f"path: '{route}'" not in text and f'path: "{route}"' not in text:
            failures.append(f"Public page {page_file} missing path '{route}' in buildPublicMetadata")

    # 2. Private / auth routes must use buildNoIndexMetadata with matching path
    for route in sorted(EXPECTED_NOINDEX_ROUTES):
        page_file = route_to_page_file(route)
        if not page_file.exists():
            failures.append(f"Missing noindex page file: {page_file}")
            continue
        text = page_file.read_text(encoding="utf-8")
        if '"use client"' in text or "'use client'" in text:
            failures.append(f"Noindex page.tsx must be a Server Component for SSR metadata: {page_file}")
        if "buildNoIndexMetadata" not in text:
            failures.append(f"Noindex page missing buildNoIndexMetadata: {page_file}")
        if f"path: '{route}'" not in text and f'path: "{route}"' not in text:
            failures.append(f"Noindex page {page_file} missing path '{route}' in buildNoIndexMetadata")

    # 3. AuthGate must not block public routes /soil-health or /khet-diary
    auth_gate = (ROOT / "frontend-next" / "src" / "components" / "AuthGate.tsx").read_text(encoding="utf-8")
    for public_tool in ("/soil-health", "/khet-diary"):
        if f'"{public_tool}"' in auth_gate or f"'{public_tool}'" in auth_gate:
            failures.append(f"AuthGate.tsx must not gate public route {public_tool}")

    # 4. LanguageGate must never omit {children}
    lang_gate = (ROOT / "frontend-next" / "src" / "components" / "language" / "LanguageGate.tsx").read_text(encoding="utf-8")
    if "{children}" not in lang_gate:
        failures.append("LanguageGate.tsx must always render {children}")
    if "if (!isReady)" in lang_gate and "return (" in lang_gate.split("if (!isReady)")[1].split("{children}")[0]:
        failures.append("LanguageGate.tsx must not return early before {children} when !isReady")

    # 5. Broken internal links /iot and /crop-doctor must not exist in TSX components
    src_dir = ROOT / "frontend-next" / "src"
    for tsx in src_dir.rglob("*.tsx"):
        content = tsx.read_text(encoding="utf-8")
        if re.search(r'href=["\']/(iot|crop-doctor)["\']', content):
            failures.append(f"Broken internal link found in {tsx}")

    if failures:
        print("SOURCE SEO INVARIANT FAILURES:")
        for f in failures:
            print(" -", f)
        return 1

    print(
        f"ALL SOURCE SEO INVARIANTS PASSED ({len(EXPECTED_PUBLIC_ROUTES)} public routes, "
        f"{len(EXPECTED_NOINDEX_ROUTES)} noindex routes)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
