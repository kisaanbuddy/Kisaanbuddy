# KisaanBuddy — Google Search Console & Technical SEO Audit

**Audit Date:** November 27, 2026  
**Production Domain / Property:** `https://www.kisaanbuddy.com/`  
**Frontend Stack:** Next.js `14.2.3` (App Router) on Vercel (`bom1`)  
**Backend Stack:** FastAPI on Render (`https://krishiai-api.onrender.com`)

---

## 1. Executive Summary & Confirmed Root Causes

Inspection of the codebase and live production HTTP responses (`https://www.kisaanbuddy.com/`) confirmed five systemic root causes behind the Search Console indexing, canonical, thin-content, orphan-page, and 404 findings:

### Root Cause A — `LanguageGate` Blocked SSR and Headless Crawler Rendering (Critical)
- **File:** `frontend-next/src/components/language/LanguageGate.tsx`, `frontend-next/src/lib/language.tsx`, `frontend-next/src/app/globals.css`, `frontend-next/src/app/layout.tsx`
- **Mechanism:** `RootLayout` wrapped the entire application in `<Providers>` → `<LanguageGate>`.
  - On the server (`isReady === false`), `LanguageGate` returned a minimal loading splash (`🌱 KisaanBuddy`) instead of `{children}`, `<AppNavigationShell />`, `<Breadcrumbs />`, and `<Footer />`.
  - On the client (`isReady === true`, `isLanguageSelected === false` whenever `sessionStorage` lacked `kisaanbuddy_session_confirmed === "true"`), `LanguageGate` unmounted `{children}` and replaced the entire viewport with `<FarmerLanguageWelcomeScreen />` (~98 words, 0 images, 0 `<a>` links).
- **Live Production Evidence:** Raw SSR HTML across all 21+ public routes contained only 7–18 body words, 0 `<h1>` tags, and 0 `<a>` links. Headless JS crawlers with fresh `sessionStorage` extracted the exact same ~98-word language welcome screen on every route.
- **Direct Impact:**
  - Caused the independent crawl's 21 thin-content warnings, 21 duplicate-content warnings, 21 pages without outgoing links, and 20 orphan pages (false positive for genuine content, real rendering defect caused by `LanguageGate`).
  - Prevented Googlebot from reliably seeing page content and Footer links on `/privacy` (`Discovered - currently not indexed`) and `/contact` (`URL is unknown to Google`).
  - Contributed to `Crawled - currently not indexed` notifications.

### Root Cause B — `AuthGate` Blocked Public Indexable Routes `/soil-health` and `/khet-diary`
- **File:** `frontend-next/src/components/AuthGate.tsx`
- **Mechanism:** `PROTECTED_PATHS` included `/soil-health` and `/khet-diary` even though both are public indexable tool landing pages listed in `sitemap.ts` (and their client views handle unauthenticated visitors gracefully).
- **Direct Impact:** Unauthenticated visitors and JS-executing crawlers on `/soil-health` were redirected client-side to `/login?next=%2Fsoil-health`, directly explaining why `/login?next=%2Fsoil-health` was discovered in Search Console.

### Root Cause C — `robots.txt` Blocked Crawling of `noindex` Pages & Private Routes Lacked `noindex` / Auth
- **Files:** `frontend-next/src/app/robots.ts`, `frontend-next/src/middleware.ts`, `frontend-next/src/app/{reports,crops,signup,dashboard,settings,onboarding,orders,forgot-password,reset-password,profile,farmer-profile,expert-dashboard}/page.tsx`
- **Mechanism:**
  - `robots.ts` disallowed `/profile`, `/settings`, `/reports`, `/dashboard`, `/farmer-profile`, `/expert-dashboard`, `/onboarding`, `/forgot-password`, `/reset-password`. This prevented Googlebot from crawling those routes to observe `noindex` directives (and `/profile` had already accumulated 2 clicks / 26 impressions in Search Console).
  - Client-only `page.tsx` routes (`/reports`, `/crops`, `/signup`, `/dashboard`, `/settings`, `/onboarding`, `/orders`, `/forgot-password`, `/reset-password`) exported no `metadata`, causing them to inherit `layout.tsx` default title/OG metadata and return HTTP 200 without `noindex` or self-referencing canonicals.
  - `/reports` and `/crops` were missing from `middleware.ts` `PROTECTED_PATHS`, leaving private account-oriented UI routes publicly reachable at HTTP 200.
  - No `X-Robots-Tag` headers were emitted by `middleware.ts` on private/auth routes or redirects.

### Root Cause D — Missing Metadata & Canonicals on `/fasal`, `/madad`, and `/soil-monitor` + Query Param Tab Drift
- **Files:** `frontend-next/src/app/fasal/page.tsx`, `frontend-next/src/app/madad/page.tsx`, `frontend-next/src/app/soil-monitor/page.tsx`, `frontend-next/src/app/worker-connect/WorkerConnectClient.tsx`
- **Mechanism:**
  - `/fasal` and `/madad` are genuine distinct public task-hub pages (`TaskHub kind="fasal"` and `TaskHub kind="madad"`) linked in `route-utils.ts` and `Header.tsx`, NOT legacy redirects. However, both lacked `metadata` exports, causing fallback to root `layout.tsx` metadata and omitting self-referencing canonicals and sitemap entries.
  - `/soil-monitor` had `title` and `description` but omitted `alternates.canonical`.
  - On `/worker-connect`, `?tab=find_workers`, `?tab=find_jobs`, `?tab=services`, `?tab=post_job`, `?tab=wage_benchmarks`, and `?tab=worker_portal` (and `/marketplace?tab=buyers`) are client-side UI interface states rather than distinct indexable documents; additionally `route-utils.ts` linked to `?tab=wage_benchmarks` while `WorkerConnectClient.tsx` only matched `wage_intelligence`.

### Root Cause E — Broken Internal Links, Server-Component Redirect HTTP 200, and Historical Deleted Routes
- **Files:** `frontend-next/src/components/dashboard/LiveSensorWidget.tsx`, `frontend-next/src/components/landing/MarketplaceHero.tsx`, `frontend-next/src/components/home/HeroFeatureShowcase.tsx`, `frontend-next/src/app/chat/page.tsx`, `frontend-next/next.config.mjs`
- **Findings:**
  - `LiveSensorWidget.tsx:158` linked to nonexistent `/iot` (replacement: `/soil-monitor`).
  - `MarketplaceHero.tsx:513` linked to nonexistent `/crop-doctor` (replacement: `/disease`).
  - `HeroFeatureShowcase.tsx:563` linked an NDVI Radar card to private `/crops` instead of `/satellite`.
  - `/chat` (`chat/page.tsx`) used a Server Component `redirect('/chatbot')`, which returned HTTP `200` on initial response in production instead of a permanent HTTP `308` redirect.
  - Git history also confirmed prior removal of `/blog`, `/blog/[slug]`, and `/hardware` (which return HTTP 404). The exact affected 404 URLs from Google's November 26, 2026 email notification were not supplied in the audit payload and are not fabricated here.

### Root Cause F — Oversized Titles & Meta Descriptions + Unverified Impact Claim
- **Files:** Multiple `page.tsx` files across `frontend-next/src/app/`
- **Findings:**
  - 13+ public pages exceeded concise title/description targets (e.g., `/` 86-char title / 163-char desc; `/schemes` 83-char title / 220-char desc; `/chatbot` 275-char desc; `/worker-connect` 82-char title).
  - `/impact` meta description contained an unverified `"serving over 100,000+ farmers"` claim inconsistent with `ImpactClient.tsx` and the repository's Reality-First policy.

---

## 2. Live Production Baseline Snapshot (Before Remediation)

Measured directly against `https://www.kisaanbuddy.com/` prior to code changes:
- `https://kisaanbuddy.com/about` → HTTP `308` → `https://www.kisaanbuddy.com/about` (host canonicalization already active).
- `https://www.kisaanbuddy.com/sitemap.xml` → HTTP `200`, 21 URLs (omitted `/fasal`, `/madad`, `/satellite`, `/soil-monitor`).
- `https://www.kisaanbuddy.com/robots.txt` → HTTP `200`, disallowed `/dashboard`, `/profile`, `/farmer-profile`, `/expert-dashboard`, `/settings`, `/onboarding`, `/reports`, `/forgot-password`, `/reset-password`, `/admin`, `/api`.
- Public routes (`/`, `/about`, `/contact`, `/privacy`, etc.) → HTTP `200`, self-referencing `www` canonicals present on 21 routes, **0 outgoing links, 0 `<h1>`s, 7–18 SSR words** due to `LanguageGate`.
- `/fasal`, `/madad`, `/reports`, `/signup`, `/onboarding`, `/orders`, `/forgot-password`, `/reset-password`, `/crops` → Inherited root `layout.tsx` default title, had **no canonical tag**, and had **no `noindex`** directive.
- `/profile`, `/settings`, `/dashboard`, `/farmer-profile` → HTTP `307` → `/login?next=...` (without `X-Robots-Tag: noindex`).
- `/chat` → HTTP `200` (missing permanent 308 redirect to `/chatbot`).
- `/nonexistent-seo-test-404` → HTTP `404`.
