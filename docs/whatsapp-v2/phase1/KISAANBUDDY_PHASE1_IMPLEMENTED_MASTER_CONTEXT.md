# KisaanBuddy WhatsApp V2 — Phase 1 Implemented Master Context

> **Authoritative State as of:** `2026-12-07`  
> **Git Branch:** `whatsapp-v2/phase1-integration`  
> **Verified Code Commit:** `acc9510` | **Passing GitHub Actions CI:** [47881150312](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312)  
> **Preserved Anchors:** `main` (`5fceaaf`), `backup/local-main-5fceaaf` (`5fceaaf`), `backup/remote-main-1c7e2fb` (`1c7e2fb`)  
> **Latest Alembic Revision:** `012_whatsapp_v2_phase1_durable_messaging` (`down_revision = "011_mandi_preferences"`)

---

## 1. Repository & Product Baseline

1. **Product Policy (`AGENTS.md` / `GEMINI.md`):** Strict **Reality First** across backend, WhatsApp, Crop Doctor (`model_unavailable` / `503` when `.pth` absent), Mandi (`market_data.py` fail-closed on missing key/records), and frontend.
2. **Frontend & Contextual Weather Reconciliation:** Standalone `/weather` removed in favor of contextual weather components and `/chatbot` weather voice routing (`commands.ts` `routeAliases["/chatbot"]` fixed; `test-voice.cjs` `106/106` passing). `next build` (`50/50`), `tsc --noEmit`, `npm run lint`, `test-digital-mandi.cjs` (`14/14`), `test-mobile-ui.cjs` (`20/20`), and `scripts/test_seo_source_invariants.py` (`24` public / `14` `noindex`) all pass locally and in CI.

---

## 2. Architecture Summary

1. **Schema & Migrations (`backend/db/models.py`, `backend/alembic/env.py`, `001`–`012`):** `alembic_version.version_num` widened cleanly to `VARCHAR(128)` on PostgreSQL (`001`–`012` upgrade/downgrade verified on PostgreSQL 15 & 17 + SQLite).
2. **Ingress, Savepoint-Free Adapter, Workers & Outbox (`api/whatsapp.py`, `services/whatsapp/*`, `worker.py`):**
   - `@exempt_rate_limit`, `1 MB` cap, HMAC verification, atomic ingress persistence before `200`, `503` on DB failure without poisoning dedup.
   - `_ReadOnlyTurnSessionProxy` (`v2_adapter.py`) ensures `0` DB exclusive locks (`pg_locks` verified on PostgreSQL) during external awaits, buffering `Notification`, `DiseaseDetection`, `WhatsAppUnansweredQuestion`, and `WhatsAppFeedback` for `complete_turn_atomically(...)`.
   - `claim_next_processing_job` / `claim_next_outbound_job` enforce `FOR UPDATE SKIP LOCKED` on PostgreSQL, strict `last_completed_seq` per-conversation ordering, fenced `renew_*_lease()`, `DELIVERY_UNKNOWN` uncertain-send quarantine, monotonic status reconciliation, pre-send consent/window checks, and `inbox.claim_job` dual-queue exclusion.
3. **Security & Privacy:** All `16` admin/V2 endpoints enforce `Depends(require_admin)`; `POST /api/whatsapp/privacy/request-erasure` enforces owner role + `erasure_generation` fencing + PII masking; `WHATSAPP_MOCK_MODE=false` enforced in production; hardcoded `TWOFACTOR_API_KEY` purged (external rotation required before go-live).

---

## 3. Verified Closure Status

- **Backend + PostgreSQL + Coverage (`15` suites):** **`278 passed, 0 failed, 0 skipped`** locally (Docker `postgres:17-alpine`) and in GitHub Actions CI ([47881150312](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312), `postgres:15-alpine`). Coverage: **`85%`** total, **`97%`** `security.py`, **`97%`** `v2_workers.py`, **`97%`** `inbox.py`, **`96%`/`97%`** `v2_repository.py`, **`98%`** `api/whatsapp.py`. Benchmark: `p50=20.24ms`, `p95=34.20ms <= 500ms`, `1000/1000` delivered.
- **Clean Shared Website Suites (`25` suites):** **`213 passed, 0 failed`** (`test_admin`, `test_auth`, `test_farmer_feedback` stale auth/CSRF helpers fixed cleanly without weakening security).
- **Pre-Existing Unrelated Expectations & External Blockers:** `6` pre-existing `origin/main` Reality-First / admin-auth Mandi expectations (`test_mandi_marketplace_suite.py`, `test_marketplace_pipeline.py`), Crop Doctor missing `.pth` assets (`11/19` CPU PyTorch), Playwright live server check, and external prod credentials/2Factor rotation.
