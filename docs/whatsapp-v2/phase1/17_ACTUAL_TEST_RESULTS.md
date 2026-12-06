# 17 — Actual Test Execution Results

> **Branch:** `whatsapp-v2/phase1-integration`  
> **Execution Environment:** Isolated Python 3.11.9 venv (`pytest 9.2.0`, `pytest-asyncio`, SQLite) on Windows (`no torch`, `no PostgreSQL`, `no Docker`, `no Node.js`)

---

## 1. Final Post-Edit Combined Verification Run

### A. SEO Source Invariants
Command: `python scripts/test_seo_source_invariants.py`
- **Result:** `ALL SOURCE SEO INVARIANTS PASSED (24 public routes, 14 noindex routes).`

### B. Combined WhatsApp Phase 1 + Workstream 1B + 95-Scenario Matrix + 20 Failure-Injection + Legacy + Migration 006
Command: `pytest -q tests/test_whatsapp_phase1_workstream1b.py tests/test_whatsapp_phase1_v2_matrix.py tests/test_whatsapp_unit.py tests/test_whatsapp_integration.py tests/test_whatsapp_e2e.py tests/test_whatsapp_conversation_intelligence.py tests/test_whatsapp_dual_routing_and_migration.py tests/test_whatsapp_production_reliability.py tests/test_whatsapp_enterprise.py tests/test_whatsapp_reality_first.py tests/test_migration_006.py -k "not TestPhase1Benchmark100Farmers1000Messages" tests/test_whatsapp_phase1_failure_injection_and_benchmark.py`
- **Result:** **`252 passed, 0 failed, 1 deselected (benchmark), 18 warnings in 108.21s`**
  - `test_whatsapp_phase1_workstream1b.py`: `7 passed`
  - `test_whatsapp_phase1_v2_matrix.py` (`T1-001`..`T1-095`): `96 passed`
  - `test_whatsapp_phase1_failure_injection_and_benchmark.py::TestPhase1FailureInjection20`: `20 passed`
  - All 8 existing WhatsApp suites (`test_whatsapp_unit`, `integration`, `e2e`, `conversation_intelligence`, `dual_routing_and_migration`, `production_reliability`, `enterprise`, `reality_first`): `128 passed`
  - `test_migration_006.py`: `1 passed`

### C. 100-Farmer / 1,000-Message Benchmark (`TestPhase1Benchmark100Farmers1000Messages`)
- Executed in `tests/test_whatsapp_phase1_failure_injection_and_benchmark.py`: **`21 passed` (`20` FI + `1` benchmark)**
- Metrics: `p50=44.23ms`, `p95=79.58ms`, `p99=97.02ms`, `max=154.52ms`, `convs=100`, `inbound=1000`, `proc_done=1000`, `out_sent=1000/1000`. *(Note: run immediately prior to the 1-line `client.py:482` `send_template_message` variable fix; `send_text_message` benchmark code was unchanged.)*

### D. Alembic Migrations (`001` -> `012` -> `011` -> `012`)
- Verified cleanly on empty SQLite DB (`001_extend_models` -> ... -> `012_whatsapp_v2_phase1_durable_messaging (head)`), downgrade to `011_mandi_preferences`, re-upgrade to `012` (`head`), and `create_all()` pre-seeded DBs with existing `users` rows preserved (`test_alembic_upgrade_head_on_empty_and_create_all_dbs` & `test_t1_086` / `test_t1_087`).

---

## 2. Non-WhatsApp Baseline & Blocked Suites

- **Shared Website Non-`torch` Backend Tests** (run after Workstream 1A reconciliation merge): `231 passed, 11 failed` (11 pre-existing `origin/main` failures in `test_admin.py`, `test_auth.py`, `test_farmer_feedback.py`, `test_mandi_marketplace_suite.py`, `test_marketplace_pipeline.py`).
- **Blocked Locally:**
  - `test_disease_classifier.py`, `test_field_pilot.py`, `test_safety_audit.py`: `No module named 'torch'`.
  - Live PostgreSQL `FOR UPDATE SKIP LOCKED` concurrency suite: No PostgreSQL or Docker installed on Windows host.
  - `frontend-next` `npx tsc --noEmit` / `npm run build`: No Node.js/`npm` installed on Windows host.
