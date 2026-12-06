# 17 — Actual Test Execution Results

> **Branch:** `whatsapp-v2/phase1-integration`  
> **Execution Toolchains:** Isolated Python `3.11.9` venv (`pytest 9.2.0`, `pytest-asyncio 1.5.0`, `pytest-cov 7.1.0`, `torch 2.15.0+cpu`, SQLite) + Official Node.js `v20.18.1` (`frontend-next/node_modules`) on Windows (`No PostgreSQL Server`, `No Docker`)

---

## 1. Non-Duplicated Final Verification Matrix (Post-Closure Code State)

### A. WhatsApp Phase 1, Legacy & Migration 006 (`14` test modules, with `--cov`)
Command:
```powershell
pytest -v -s --cov=services.whatsapp --cov=api.whatsapp --cov-report=term-missing `
  tests/test_whatsapp_phase1_workstream1b.py `
  tests/test_whatsapp_phase1_invariants_closure.py `
  tests/test_whatsapp_phase1_v2_matrix.py `
  tests/test_whatsapp_phase1_failure_injection_and_benchmark.py `
  tests/test_whatsapp_phase1_postgresql_concurrency.py `
  tests/test_whatsapp_unit.py tests/test_whatsapp_integration.py tests/test_whatsapp_e2e.py `
  tests/test_whatsapp_conversation_intelligence.py tests/test_whatsapp_dual_routing_and_migration.py `
  tests/test_whatsapp_production_reliability.py tests/test_whatsapp_enterprise.py `
  tests/test_whatsapp_reality_first.py tests/test_migration_006.py
```
- **Result:** **`259 passed, 0 failed, 4 skipped`** (`263` collected) in **`219.30s`**
  - The `4 skipped` items are the executable real-PostgreSQL tests in `tests/test_whatsapp_phase1_postgresql_concurrency.py` when `TEST_POSTGRES_URL` is absent locally.
  - Measured coverage: `74%` across `services.whatsapp` + `api.whatsapp` (`3311` stmts, `846` missed); breakdown in [22_FINAL_ARCHITECTURE_VERIFICATION.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/22_FINAL_ARCHITECTURE_VERIFICATION.md).

### B. Clean Shared Website Backend Suites (`22` test modules)
Command (`pytest -q` across `test_agri_support_directory.py`, `test_chatbot_advisor.py`, `test_contextual_weather.py`, `test_disease_advisory_engine.py`, `test_farmer_profile.py`, `test_founder_admin_security.py`, `test_mandi_preferences.py`, `test_mandi_price_redesign.py`, `test_mandi_release.py`, `test_otp_auth.py`, `test_pilot_otp_consent.py`, `test_pilot_security.py`, `test_pilot_storage.py`, `test_production_hardening.py`, `test_sarvam.py`, `test_satellite_intelligence.py`, `test_schemes_assistant.py`, `test_sensor.py`, `test_voice_api_endpoints.py`, `test_voice_language.py`, `test_voice_operating_system.py`, `test_worker_connect_module.py`):
- **Result:** **`191 passed, 0 failed`** in **`40.97s`**.

### C. Pre-Existing `origin/main` Failing & DB-Order-Dependent Backend Suites (`6` test modules)
Command: `pytest -q tests/test_admin.py tests/test_auth.py tests/test_farmer_feedback.py tests/test_mandi_marketplace_suite.py tests/test_marketplace_pipeline.py tests/test_real_seller_and_price_comparison.py`
- **Result:** **`39 passed, 11 failed`** in **`30.61s`** (identical `11` failures verified in isolated `git worktree` at `backup/remote-main-1c7e2fb`; note `test_real_seller_and_price_comparison.py` passes `7/7` after `test_marketplace_pipeline.py` seeds DB, but fails `6/7` if run without prior DB seeding). Full root-cause table in [23_SHARED_REGRESSION_CLOSURE.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/23_SHARED_REGRESSION_CLOSURE.md).

### D. Crop Doctor PyTorch Vision Suites (`3` test modules with `torch 2.15.0+cpu`)
Command: `pytest -q tests/test_disease_classifier.py tests/test_field_pilot.py tests/test_safety_audit.py`
- **Result:** **`11 passed, 8 failed`** in **`13.17s`** (`test_field_pilot.py` `8/8 PASS`; `8` failures strictly caused by absent external `.pth` binary weights in `ml/`, where inference honestly returns `model_unavailable` / HTTP `503`).

### E. Frontend Next.js & SEO Checks (`Node v20.18.1` + `Python`)
- `npm run build` (`next build`, Next.js `14.2.3`): **PASS** (`50/50` static pages + dynamic routes)
- `npx tsc --noEmit`: **PASS** (exit `0`)
- `npm run lint`: **PASS** (exit `0`, warnings only)
- `python scripts/test_seo_source_invariants.py`: **PASS** (`24` public routes, `14` noindex routes)
- `node scripts/test-digital-mandi.cjs`: **PASS** (`14/14`)
- `node scripts/test-mobile-ui.cjs`: **PASS** (`20/20`)
- `node scripts/test-voice.cjs`: **FAIL (`95 passed, 11 failed`)** — `11` pre-existing stale `/weather` voice tests from `origin/main` `b0c7c92`
- `node scripts/verify-mobile-ui.mjs`: **NOT EXECUTED** (Playwright harness requires live `http://localhost:3000`)

---

## 2. Blocked Live Environment Gates

- **Live PostgreSQL Concurrency Gate:** `4` executable tests prepared in `tests/test_whatsapp_phase1_postgresql_concurrency.py` + `.github/workflows/whatsapp-v2-phase1-ci.yml`; **`BLOCKED` locally** (no PostgreSQL/Docker host).
