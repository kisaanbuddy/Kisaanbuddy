# 23 — Shared Website Regression & Reconciliation Closure

> **Branch Under Test:** `whatsapp-v2/phase1-integration`  
> **Baseline Comparison Worktree:** Isolated `git worktree` checked out at pure `backup/remote-main-1c7e2fb` (`1c7e2fb`)

---

## 1. Executive Verdict

- **Clean Non-WhatsApp Backend Suites (`22` files):** **`191 passed, 0 failed`** (`40.97s`).
- **Pre-Existing `origin/main` Backend Failures (`5` files + `1` order-dependent marketplace file):** **`11 failed, 39 passed`** (`30.61s`) when executed together; identical **`11 failed, 32 passed`** observed on untouched `backup/remote-main-1c7e2fb`.
- **Zero Regressions Introduced:** Neither repository reconciliation (`5c9a44b`) nor WhatsApp V2 Phase 1 (`de1c58b`–`c20cbd4`) caused or worsened any shared website failure.
- **Weather Capability Verification:** Standalone `/weather` route (`frontend-next/src/app/weather`) is confirmed removed; contextual weather remains verified and active (`test_contextual_weather.py` + `test_founder_admin_security.py` = `31 passed`, plus contextual frontend components in [ContextualWeatherNotice.tsx](file:///C:/Users/hellb/Kisaanbuddy/frontend-next/src/components/contextual/ContextualWeatherNotice.tsx), [WeatherRiskPanel.tsx](file:///C:/Users/hellb/Kisaanbuddy/frontend-next/src/components/dashboard/WeatherRiskPanel.tsx), [CropWeatherAdvisory.tsx](file:///C:/Users/hellb/Kisaanbuddy/frontend-next/src/components/crops/CropWeatherAdvisory.tsx), [SprayWeatherAdvisory.tsx](file:///C:/Users/hellb/Kisaanbuddy/frontend-next/src/components/disease/SprayWeatherAdvisory.tsx), and [JobWeatherAdvisory.tsx](file:///C:/Users/hellb/Kisaanbuddy/frontend-next/src/components/worker-connect/JobWeatherAdvisory.tsx)). Zero `/weather` entries remain in `sitemap.ts` or `Footer.tsx`.

---

## 2. Forensic Analysis of All 11 Pre-Existing Backend Failures

| # | Test Name | Error Message | Affected Source / Test File | Pre-existing on `origin/main`? | Caused by V2 or Reconciliation? | Root Cause & Recommended Resolution (Requires Owner Approval) |
|---|---|---|---|---|---|---|
| 1 | `tests/test_admin.py::AdminAuthorizationTests::test_owner_can_manage_published_english_content` | `AssertionError: 403 != 200` | `backend/api/auth.py` (`validate_request_origin` L124–129) / `backend/tests/test_admin.py` | **Yes** (`4366e0f` in `1c7e2fb`) | **No** | `validate_request_origin` rejects cookie-authenticated `PUT` lacking `Origin`/`Referer` when `DEBUG=False`. Update test client calls to send trusted `Origin` header (or bearer auth) rather than weakening CSRF checks. |
| 2 | `tests/test_admin.py::AdminAuthorizationTests::test_owner_can_manage_published_hindi_content` | `AssertionError: 403 != 200` | Same as #1 | **Yes** | **No** | Same CSRF `Origin`/`Referer` enforcement on cookie-authenticated mutation. |
| 3 | `tests/test_auth.py::TestAuthSystem::test_logout_success` | `AssertionError: 403 != 200` | `backend/api/auth.py` (`validate_request_origin`) / `backend/tests/test_auth.py:157` | **Yes** | **No** | Prior tests leave auth cookie on shared client without `Origin` header on `POST /api/auth/logout`. |
| 4 | `tests/test_farmer_feedback.py::FarmerFeedbackTests::test_admin_endpoints_require_admin_role` | `AssertionError: 401 != 403` | `backend/tests/test_farmer_feedback.py:80-82,200` | **Yes** (`4366e0f` in `1c7e2fb`) | **No** | `_login_as()` mints raw JWT without creating a `UserSession` row (`sid`), now required for session-revocation enforcement. |
| 5 | `tests/test_farmer_feedback.py::FarmerFeedbackTests::test_admin_workflow_list_update_stream_delete` | `AssertionError: 401 != 200` | `backend/tests/test_farmer_feedback.py:80-82,228` | **Yes** | **No** | Same missing `UserSession` row in test helper `_login_as()`. |
| 6 | `tests/test_mandi_marketplace_suite.py::TestMandiMarketplaceAggregation::test_mandi_crops_price_intelligence_endpoint` | Empty crops list on isolated DB | `backend/services/marketplace_seed.py` / `backend/tests/test_mandi_marketplace_suite.py` | **Yes** (`1c7e2fb`) | **No** | Reality-First commit `1c7e2fb` stopped seeding synthetic `MarketPriceRecord` observations in `seed_marketplace_catalogue(force=True)`. Test must insert explicit fixture observations rather than expecting synthetic seeds. |
| 7 | `tests/test_mandi_marketplace_suite.py::TestMandiMarketplaceAggregation::test_mandi_historical_prices_authentic_observations` | Empty observations | Same as #6 | **Yes** (`1c7e2fb`) | **No** | Same absence of fixture `MarketPriceRecord` rows. |
| 8 | `tests/test_mandi_marketplace_suite.py::TestMandiMarketplaceAggregation::test_mandi_historical_prices_unavailable_empty_state` | Unavailable string mismatch | `backend/api/mandi.py` / `backend/tests/test_mandi_marketplace_suite.py` | **Yes** (`1c7e2fb`) | **No** | Response copy reads `'no observations for this exact market and variety in the selected period.'` without substring `'unavailable'`. |
| 9 | `tests/test_mandi_marketplace_suite.py::TestMandiMarketplaceAggregation::test_mandi_refresh_fallback_resilience` | `AssertionError: 401 != 200` | `backend/api/mandi.py:342-343` | **Yes** (`1c7e2fb`) | **No** | `POST /api/mandi/refresh` now requires `Depends(require_admin)`; unauthenticated test receives `401`. |
| 10 | `tests/test_mandi_marketplace_suite.py::TestMandiMarketplaceAggregation::test_mandi_single_crop_and_health` | `IndexError: list index out of range` (`crops[0]`) | `backend/tests/test_mandi_marketplace_suite.py:125` | **Yes** (`1c7e2fb`) | **No** | Depends on seeded crops from `MarketPriceRecord` which are absent under Reality-First policy. |
| 11 | `tests/test_marketplace_pipeline.py::TestMarketplacePipeline::test_market_prices_benchmark_context` | `AssertionError: 0 not greater than 0` | `backend/tests/test_marketplace_pipeline.py:127` | **Yes** (`1c7e2fb`) | **No** | Queries `/api/marketplace/market-prices?commodity=Wheat` on unseeded DB without creating fixture observations. |

---

## 3. Additional Pre-Existing Order-Dependency & Frontend Voice Findings

1. **`tests/test_real_seller_and_price_comparison.py` (Global DB Order Dependency):**
   - Passes `7/7` when executed in the same pytest invocation *after* `test_marketplace_pipeline.py` (which seeds marketplace catalog/listings in the default SQLite DB), but fails `6/7` (`assert len(items) > 0` / `IndexError`) when executed without prior seeding (`git diff backup/remote-main-1c7e2fb` confirms `0` lines changed since `origin/main` `3617975`). Left untouched pending owner authorization.
2. **`frontend-next/scripts/test-voice.cjs` (11 Stale `/weather` Subtests):**
   - `95 passed, 11 failed` out of `106` subtests under isolated Node `v20.18.1` (`diff = 0` vs `backup/remote-main-1c7e2fb`). All `11` failures (`मुझे मौसम बताओ।`, `mosam kholo`, `weather kholo`, `बारिश वाला पेज दिखाओ`, `open wether`, `open weather and mandi`, `API interpreter shares flexible navigation`, `open waether`, `मौसम वाला पेज`, `open government benefits and weather`, `मौसम और सरकारी सहायता खोलो`) test `/weather` navigation removed by `origin/main` commit `b0c7c92` when `/weather` was retired from `src/lib/voice/commands.ts`.
