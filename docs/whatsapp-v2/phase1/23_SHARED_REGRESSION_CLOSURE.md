# 23 — Shared Website Regression & Reconciliation Closure

> **Branch Under Test:** `whatsapp-v2/phase1-integration` (`acc9510`)  
> **Baseline Comparison Worktree:** Isolated `git worktree` checked out at pure `backup/remote-main-1c7e2fb` (`1c7e2fb`)

---

## 1. Executive Verdict

- **Clean Non-WhatsApp Backend Suites (`25` files):** **`213 passed, 0 failed`** (`64.40s` locally; CI subset `53 passed` in `26.28s`).
- **Resolved Stale Test Setup & Voice Navigation Defects (Zero Weakening, Zero `/weather` Restoration):**
  1. **`backend/tests/test_admin.py` (`2` resolved), `test_auth.py` (`1` resolved), `test_farmer_feedback.py` (`2` resolved):** Updated stale cookie test helpers (`base_url="https://www.kisaanbuddy.com"` + `Origin` header on cookie mutations, plus genuine `UserSession` `sid` records in `test_farmer_feedback.py::_login_as`) so tests exercise real `require_admin` RBAC while preserving strict CSRF/session-revocation enforcement (`validate_request_origin` & `get_current_user` untouched). All `22/22` tests across these 3 files now pass.
  2. **`frontend-next/src/lib/voice/commands.ts` & `frontend-next/scripts/test-voice.cjs` (`11` resolved):** Commit `b0c7c92` mapped weather voice commands to `/chatbot` in `ROUTE_COMMANDS`, but omitted weather/mausam/mosam/barish aliases from `routeAliases["/chatbot"]` and left `/weather` assertions in `test-voice.cjs`. Restored complete `/chatbot` weather routing aliases and updated the 8 `/weather` route expectations to `/chatbot` (preserving all ambiguity, negation, and question guards). **`106/106` pass**.
- **Remaining Pre-Existing `origin/main` (`1c7e2fb`) Reality-First / Admin-Auth Expectations (`6` failures across `3` Mandi files):**
  - `pytest -q tests/test_mandi_marketplace_suite.py tests/test_marketplace_pipeline.py tests/test_real_seller_and_price_comparison.py`: **`22 passed, 6 failed`** (`11.29s`).

---

## 2. Forensic Disposition of Original `11` Pre-Existing Failures

| # | Test Name | Original Error | Root Cause (`origin/main`) | Final Status |
|---|---|---|---|---|
| 1 | `test_admin.py::test_owner_can_manage_published_english_content` | `403 != 200` | Cookie `PUT` sent from `testserver` without trusted `Origin` | **RESOLVED (`PASS` — updated test client `base_url` + `Origin`)** |
| 2 | `test_admin.py::test_owner_can_manage_published_hindi_content` | `403 != 200` | Same CSRF origin test helper mismatch | **RESOLVED (`PASS`)** |
| 3 | `test_auth.py::test_logout_success` | `403 != 200` | Cookie `POST /logout` missing trusted `Origin` | **RESOLVED (`PASS`)** |
| 4 | `test_farmer_feedback.py::test_admin_endpoints_require_admin_role` | `401 != 403` | `_login_as` omitted `UserSession` row (`sid`) | **RESOLVED (`PASS` — genuine `UserSession` created)** |
| 5 | `test_farmer_feedback.py::test_admin_workflow_list_update_stream_delete` | `401 != 200` | `_login_as` omitted `UserSession` + CSRF `Origin` | **RESOLVED (`PASS`)** |
| 6 | `test_mandi_marketplace_suite.py::test_mandi_crops_price_intelligence_endpoint` | `0 < 6` | Reality-First `1c7e2fb` stopped seeding synthetic `MarketPriceRecord`s | **UNTOUCHED (Pre-existing Reality-First drift)** |
| 7 | `test_mandi_marketplace_suite.py::test_mandi_historical_prices_authentic_observations` | `False != True` | Same unseeded empty live market DB | **UNTOUCHED** |
| 8 | `test_mandi_marketplace_suite.py::test_mandi_historical_prices_unavailable_empty_state` | Missing `'unavailable'` | Copy reads `'no observations for this exact market and variety in the selected period.'` | **UNTOUCHED** |
| 9 | `test_mandi_marketplace_suite.py::test_mandi_refresh_fallback_resilience` | `401 != 200` | `POST /api/mandi/refresh` enforces `Depends(require_admin)` | **UNTOUCHED (Auth preserved)** |
| 10 | `test_mandi_marketplace_suite.py::test_mandi_single_crop_and_health` | `IndexError` (`crops[0]`) | Empty unseeded `crops` list under Reality-First | **UNTOUCHED** |
| 11 | `test_marketplace_pipeline.py::test_market_prices_benchmark_context` | `0 !> 0` | Queries unseeded `/api/marketplace/market-prices?commodity=Wheat` | **UNTOUCHED** |

*(Note: `test_real_seller_and_price_comparison.py` passes `7/7` when executed after `test_marketplace_pipeline.py` seeds catalogue fixtures in default SQLite, and fails `6/7` if run without prior seeding — pre-existing from `origin/main` `3617975`.)*
