# 17 — Actual Test Execution Results

> **Branch:** `whatsapp-v2/phase1-integration` (`acc9510`)  
> **Execution Toolchains:**
> - **Local:** Isolated Python `3.11.9` venv (`pytest 9.2.0`, `pytest-asyncio 1.5.0`, `pytest-cov 7.1.0`, `psycopg2-binary 2.9.13`, `torch 2.15.0+cpu`), Docker Desktop `4.101.0` (`postgres:17-alpine` on `127.0.0.1:55432`), Official Node.js `v20.18.1`
> - **Remote GitHub Actions CI:** Run [47881150312](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312) (`ubuntu-latest` + `postgres:15-alpine`, Python `3.11`, Node `20`)

---

## 1. Non-Duplicated Final Verification Matrix (Commit `acc9510`)

### A. WhatsApp Phase 1, Real PostgreSQL Concurrency, Hardening & Migration 006 (`15` test modules, with `--cov`)
Command:
```powershell
$env:TEST_POSTGRES_URL="postgresql+psycopg2://kisaan_admin:kb_isolated_test@127.0.0.1:55432/krishiai_test"
pytest -q --cov=services.whatsapp --cov=api.whatsapp --cov-report=term-missing `
  tests/test_whatsapp_phase1_postgresql_concurrency.py `
  tests/test_whatsapp_phase1_workstream1b.py `
  tests/test_whatsapp_phase1_invariants_closure.py `
  tests/test_whatsapp_phase1_coverage_hardening.py `
  tests/test_whatsapp_phase1_v2_matrix.py `
  tests/test_whatsapp_phase1_failure_injection_and_benchmark.py `
  tests/test_whatsapp_unit.py tests/test_whatsapp_integration.py tests/test_whatsapp_e2e.py `
  tests/test_whatsapp_conversation_intelligence.py tests/test_whatsapp_dual_routing_and_migration.py `
  tests/test_whatsapp_production_reliability.py tests/test_whatsapp_enterprise.py `
  tests/test_whatsapp_reality_first.py tests/test_migration_006.py
```
- **Local Result:** **`278 passed, 0 failed, 0 skipped`** in **`266.26s` (`0:04:26`)**
- **GitHub Actions CI (`backend-and-postgres` [146845896287](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312/job/146845896287)):** **`278 passed, 0 failed, 0 skipped`** in **`96.38s` (`0:01:36`)**
- **Measured Coverage (`services.whatsapp` + `api.whatsapp`):** **`85%` total** (`3311` stmts, `489` missed local / `488` CI): **`98%`** `api/whatsapp.py`, **`97%`** `security.py`, **`97%`** `v2_workers.py`, **`97%`** `inbox.py`, **`96%`** local (`97%` CI) `v2_repository.py`. Breakdown in [22_FINAL_ARCHITECTURE_VERIFICATION.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/22_FINAL_ARCHITECTURE_VERIFICATION.md).

### B. Clean Shared Website Backend Suites (`25` test modules)
Command (`pytest -q` across `test_admin.py`, `test_auth.py`, `test_farmer_feedback.py`, `test_agri_support_directory.py`, `test_chatbot_advisor.py`, `test_contextual_weather.py`, `test_disease_advisory_engine.py`, `test_farmer_profile.py`, `test_founder_admin_security.py`, `test_mandi_preferences.py`, `test_mandi_price_redesign.py`, `test_mandi_release.py`, `test_otp_auth.py`, `test_pilot_otp_consent.py`, `test_pilot_security.py`, `test_pilot_storage.py`, `test_production_hardening.py`, `test_sarvam.py`, `test_satellite_intelligence.py`, `test_schemes_assistant.py`, `test_sensor.py`, `test_voice_api_endpoints.py`, `test_voice_language.py`, `test_voice_operating_system.py`, `test_worker_connect_module.py`):
- **Local Result:** **`213 passed, 0 failed`** in **`64.40s` (`0:01:04`)**
- **GitHub Actions CI subset (`test_admin`, `test_auth`, `test_farmer_feedback`, `test_contextual_weather`, `test_founder_admin_security`):** **`53 passed, 0 failed`** in **`26.28s`**

### C. Pre-Existing `origin/main` (`1c7e2fb`) Reality-First / Admin-Auth Mandi Suites (`3` test modules)
Command: `pytest -q tests/test_mandi_marketplace_suite.py tests/test_marketplace_pipeline.py tests/test_real_seller_and_price_comparison.py`
- **Local Result:** **`22 passed, 6 failed`** in **`11.29s`** (`test_mandi_marketplace_suite.py` 5 fail, `test_marketplace_pipeline.py` 1 fail; `test_real_seller_and_price_comparison.py` 7/7 pass when run after `test_marketplace_pipeline.py`). Left untouched pending owner sign-off because they assert fake seeded `MarketPriceRecord` prices or unauthenticated `POST /api/mandi/refresh` (`Reality-First` & `require_admin` preserved — see [23_SHARED_REGRESSION_CLOSURE.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/23_SHARED_REGRESSION_CLOSURE.md)).

### D. Crop Doctor PyTorch Vision Suites (`3` modules with `torch 2.15.0+cpu`)
Command: `pytest -q tests/test_disease_classifier.py tests/test_field_pilot.py tests/test_safety_audit.py`
- **Local Result:** **`11 passed, 8 failed`** in **`12.73s`** (`test_field_pilot.py` `8/8 PASS`; `test_disease_classifier.py` `2/5 PASS`; `test_safety_audit.py` `1/6 PASS`). Fail-closed behavior (`status='model_unavailable'` / HTTP `503`) caused strictly by `0` `.pth` weight checkpoints checked into git (`ml/`).

### E. Frontend Next.js & SEO Checks (`Node v20.18.1` + CI [146845896834](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312/job/146845896834))
- `npm run build` (`next build` Next.js `14.2.3`): **PASS (`50/50` static pages + dynamic SSR)**
- `tsc --noEmit`: **PASS (exit `0`)**
- `npm run lint`: **PASS (exit `0`, warnings only)**
- `node scripts/test-digital-mandi.cjs`: **PASS (`14/14`)**
- `node scripts/test-mobile-ui.cjs`: **PASS (`20/20`)**
- `node scripts/test-voice.cjs`: **PASS (`106/106` — `0` failures after fixing `routeAliases["/chatbot"]` weather mapping)**
- `python scripts/test_seo_source_invariants.py`: **PASS (`24` public routes, `14` `noindex` routes)**
- `node scripts/verify-mobile-ui.mjs`: **NOT EXECUTED** (Playwright script requires running Next.js server at `http://localhost:3000`).
