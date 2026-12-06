# 01 — Repository Reconciliation (Workstream 1A)

> **Date:** `2026-12-06`  
> **Local `main` Backup:** `backup/local-main-5fceaaf` -> `5fceaafec5ca1333115f054c5dc313420c52a542` (`2026-11-27`)  
> **Remote `origin/main` Backup:** `backup/remote-main-1c7e2fb` -> `1c7e2fbeac00de182538f64c3219d37a0280b1d1` (`2026-12-04`)  
> **Common Ancestor:** `cd9bf9eaa5768bcc2e30aba1b2b2d61446a4337d` (`2026-11-12`)  
> **Integration Branch:** `whatsapp-v2/phase1-integration` (reconciled merge of `5fceaaf` + `origin/main` `1c7e2fb`)

---

## 1. Preserved Histories & Safety Controls

- `main` remains untouched at `5fceaafec5ca1333115f054c5dc313420c52a542`.
- `backup/local-main-5fceaaf` preserves the local SEO remediation snapshot.
- `backup/remote-main-1c7e2fb` preserves the remote Digital Mandi + WhatsApp + Auth snapshot.
- Untracked audit docs (`docs/whatsapp-architecture/` and `docs/whatsapp-v2/post-codex-audit/`) remain preserved in the working tree.
- All reconciliation and Phase 1 work is isolated to branch `whatsapp-v2/phase1-integration`.

---

## 2. Divergence Analysis (`git merge-base`: `cd9bf9e`)

- **Local-only (`cd9bf9e..5fceaaf`, 1 commit):**
  - `5fceaaf` (`2026-11-27`): `fix(seo): resolve Search Console indexing and canonical issues` — refactored `frontend-next/src/app/*/page.tsx` into Server Components exporting canonical Next.js `metadata` (`src/lib/seo.ts`, `robots.ts`, `sitemap.ts`) + `*Client.tsx` components; added `scripts/test_seo_source_invariants.py` and `scripts/verify_seo_remediation.py`; set default `LanguageProvider` lang to `"en"` (session-only) and converted `LanguageGate` to a non-blocking banner.
- **Remote-only (`cd9bf9e..1c7e2fb`, 26 commits):**
  - **Auth & Security (`4366e0f`):** Hardened founder admin provisioning (`ENABLE_DEV_FOUNDER_SEEDING`), CSRF, origin validation, session revocation.
  - **WhatsApp Grounded Assistant & Durable Inbox (`da9c2ee`, `0f1bee6`, `047ecce`):**
    - `009_whatsapp_durable_inbox.py`: Added `whatsapp_inbox_jobs` table (`message_id`, `phone_number`, `payload_json`, `status`, `lease_token`, `lease_until`, `error_code`).
    - `010_enterprise_whatsapp_upgrade.py`: Added `whatsapp_unanswered_questions`, `whatsapp_feedback`, `whatsapp_turn_metrics`.
    - `backend/services/whatsapp/inbox.py`: SQLAlchemy polling worker (`claim_job`, `process_one`, `run_worker`) started in `backend/main.py` lifespan.
    - `backend/api/whatsapp.py`: Added `Depends(require_admin)` on `/admin/*`, `Depends(get_current_user)` on `/privacy/request-erasure`, plus admin endpoints.
    - `backend/api/mandi.py`: Added `Depends(require_admin)` on `/alerts/run-check`.
    - `backend/services/whatsapp/client.py`: Removed `wamid.mock.*` returns; limited `httpx.RequestError` retries strictly to `ConnectError`/`ConnectTimeout` (raising `delivery_uncertain=True` on read/write failure); added `upload_media`, `send_audio_message`, `send_location_request`, `send_cta_url_button`.
  - **Contextual Weather (`b0c7c92`, `2026-11-27`):** Removed standalone `/weather` route (`weather/page.tsx`, `WeatherClient.tsx`, `MobileWeatherView.tsx`, `/components/weather/*`), replacing it with `weather_intelligence.py` + `ContextualWeatherNotice.tsx` / `WeatherRiskPanel.tsx`.
  - **Digital Mandi (`1c7e2fb`, `2026-12-04`):** Added `011_mandi_preferences.py`, `mandi_watchlist.py`, `DigitalMandi.tsx`, replacing old `MandiClient.tsx`.
  - **Mobile UI, Theme, Welcome & Hindi Default (`ab0b8cc`, `6e2d3d1`, `9e20146`, `79400c4`, `0dbf942`):** Hindi default with `FarmerLanguageBanner` + `localStorage` persistence, dark/light theme script, `ResponsiveWelcome` replacing `AnnouncementPopup`.

---

## 3. Approved Product & Merge Conflict Resolutions

All 11 conflicted frontend files (`0` backend conflicts) were resolved without discarding SEO metadata or remote features:

1. **Standalone `/weather` Page (`b0c7c92` vs `5fceaaf`) — Owner Approved Option A:**
   - Removed `frontend-next/src/app/weather/page.tsx` (matching deleted `WeatherClient.tsx`), removed `/weather` from `frontend-next/src/app/sitemap.ts`, `frontend-next/src/components/Footer.tsx`, and `scripts/test_seo_source_invariants.py`.
2. **Frontend UI, SEO Wrappers, Theme & Language (`1c7e2fb` vs `5fceaaf`) — Owner Approved Option A (Wrapped with `5fceaaf` SEO):**
   - `frontend-next/src/app/mandi/page.tsx`: Preserved `buildPublicMetadata` + JSON-LD `webAppSchema` wrapping `MandiClient` (which delegates to `DigitalMandi`).
   - `frontend-next/src/app/dashboard/page.tsx` & `DashboardClient.tsx`: Kept `5fceaaf` SSR `buildNoIndexMetadata` wrapper in `dashboard/page.tsx` and placed `origin/main`'s contextual weather dashboard in `DashboardClient.tsx`.
   - `frontend-next/src/app/page.tsx`: Kept `5fceaaf` `buildPublicMetadata` with contextual farm weather description.
   - `frontend-next/src/app/layout.tsx`: Kept `5fceaaf` `CANONICAL_ORIGIN` / metadataBase + `origin/main` `ResponsiveWelcome`, theme init script, and `preferredLang || sessionLang` init script.
   - `frontend-next/src/app/globals.css`: Kept `origin/main` `.kb-session-pending` styling.
   - `frontend-next/src/components/Footer.tsx`: Merged `origin/main` `Digital Mandi` badge, `Reported Mandi Prices`, `AgriLabour`, and `Crop Recommendation` with `5fceaaf` internal links and compliance copy (excluding `/weather`).
   - `frontend-next/src/components/navigation/AppNavigationShell.tsx`: Kept `origin/main` `CompactInternalHeader` + `MobileAppHeader` inside `5fceaaf` `<Suspense>` fallback.
   - `frontend-next/src/components/language/LanguageGate.tsx` & `frontend-next/src/lib/language.tsx`: Kept `origin/main` `"hi"` default, `localStorage` (`kisaanbuddy_preferred_lang`) persistence, `FarmerLanguageBanner`, and `LanguageSelectionModal`.

---

## 4. Reconciliation Verification Summary

- Conflict marker grep (`git grep -n "<<<<<<<\|=======\|>>>>>>>" -- backend frontend-next`): `0` matches.
- `git diff --check`: clean (`0` errors).
- `scripts/test_seo_source_invariants.py`: **PASSED** (`ALL SOURCE SEO INVARIANTS PASSED (24 public routes, 14 noindex routes)`).
- WhatsApp suite (`tests/test_whatsapp_*.py` with `pytest-asyncio` in isolated scratch venv): **128 passed**.
- Note: Node.js / `npm` / `tsc` is not installed in the local Windows environment, so Next.js TypeScript compilation / production build could not be executed locally.

**Workstream 1A Status:** `COMPLETED` (reconciliation committed on `whatsapp-v2/phase1-integration`).
