# 02 — Verified Baseline After Reconciliation

> **Branch:** `whatsapp-v2/phase1-integration` (merge of `5fceaaf` + `origin/main` `1c7e2fb`)  
> **Verification Date:** `2026-12-06`  
> **Python Environment:** Isolated scratch venv (`Python 3.11.9`, `pytest 9.2.0`, `pytest-asyncio`, no `torch`, no PostgreSQL/Redis/Node/Docker installed locally)

---

## 1. Test Baseline on Reconciled Tree

### A. WhatsApp Backend Test Suite (with `pytest-asyncio`)

Executed across all 8 files (`test_whatsapp_unit.py`, `test_whatsapp_integration.py`, `test_whatsapp_e2e.py`, `test_whatsapp_conversation_intelligence.py`, `test_whatsapp_dual_routing_and_migration.py`, `test_whatsapp_production_reliability.py`, `test_whatsapp_enterprise.py`, `test_whatsapp_reality_first.py`):

- **Result:** `128 passed, 0 failed, 18 warnings in 32.08s`

### B. Non-WhatsApp Backend Test Suite (Excluding `torch` Suites)

Executed across all remaining `backend/tests/*.py` (excluding `test_whatsapp_*.py` and the 3 `torch` test files):

- **Result:** `231 passed, 11 failed, 22 warnings in 70.94s`
- **Pre-existing `origin/main` Failures (verified untouched from `1c7e2fb`):**
  - `test_admin.py` (2), `test_auth.py` (1), `test_farmer_feedback.py` (2): auth/CSRF/dev-founder-seeding changes introduced in remote commit `4366e0f`.
  - `test_mandi_marketplace_suite.py` (5), `test_marketplace_pipeline.py` (1): empty/unseeded live market DB & admin-protected `/api/mandi/refresh` introduced in `1c7e2fb`.

### C. SEO Source Invariant Suite

- `scripts/test_seo_source_invariants.py`: **PASS** (`24 public routes, 14 noindex routes`).

### D. Excluded / Unverified Suites Due to Missing Local Tools

- `tests/test_disease_classifier.py`, `tests/test_field_pilot.py`, `tests/test_safety_audit.py`: Collection blocked (`ModuleNotFoundError: No module named 'torch'`).
- `frontend-next` (`tsc` / `next build`): `BLOCKED` locally (`node`/`npm`/`npx` not installed).
- Live PostgreSQL (`FOR UPDATE SKIP LOCKED`) concurrency tests: `BLOCKED` locally (no PostgreSQL or Docker installed/running).

---

## 2. Database Migration Baseline (`alembic upgrade head`)

Executed against an isolated empty SQLite database (`scratch/alembic_baseline.db`):

- **Result:** **FAIL** at revision `001_extend_models` (`backend/alembic/versions/001_extend_farmer_field_and_disease.py:22`):
  `sqlite3.OperationalError: no such table: farmer_fields`
- **Alembic Head After Merge:** `011_mandi_preferences` (revisions `007` through `011` merged cleanly from `5fceaaf` + `1c7e2fb`, but `001`–`006` fail on fresh DBs).

---

## 3. Baseline Security, Infrastructure & Architecture Gaps Carrying Into Workstream 1B & 1C

Despite `origin/main` (`da9c2ee`..`1c7e2fb`) fixing several earlier audit findings (notably admin auth on `/api/whatsapp/admin/*` and `/api/mandi/alerts/run-check`, user auth on `/privacy/request-erasure`, removing `wamid.mock.*` fake sends, limiting network retries on non-connect errors, and introducing single-table `whatsapp_inbox_jobs`), a verified gap check against the merged codebase establishes that **Phase 1 V2 is incomplete**:

1. **Exposed `TWOFACTOR_API_KEY` secret**: Still hardcoded in `backend/core/config.py` and `render.yaml` (`Workstream 1B`).
2. **Alembic `001`–`006` failure**: `alembic upgrade head` fails on empty DBs (`Workstream 1B`).
3. **Production config / webhook fail-closed & `SlowAPIMiddleware` validation**: Need explicit `WHATSAPP_MOCK_MODE` and `validate_whatsapp_settings`, plus verification of `/api/whatsapp/webhook` rate-limit exemption and PII phone masking (`Workstream 1B`).
4. **No full V2 durable messaging architecture (`Workstream 1C`)**:
   - Remote `whatsapp_inbox_jobs` lacks PostgreSQL `FOR UPDATE SKIP LOCKED`, fencing tokens, `whatsapp_conversations` entity keyed by `(provider, phone_number_id, normalized_phone)` with state versioning & sequence numbers, `whatsapp_inbound_events`, `whatsapp_outbound_jobs` (8 lifecycle states), `whatsapp_delivery_attempts`, `whatsapp_status_events` (raw history + monotonic ordering + unmatched retention), `whatsapp_worker_heartbeats`, and durable metrics tables.
   - Outbound sends are still tightly coupled to request/turn execution instead of durable outbox + independent `delivery_worker`.
   - `notification_service.py` / `mandi_alert_worker.py` / `promotions.py` are not yet unified through the durable outbox with immediate pre-send consent and 24-hour/template enforcement.
   - No standalone worker entrypoint (`render.yaml` still runs web-only single process).
