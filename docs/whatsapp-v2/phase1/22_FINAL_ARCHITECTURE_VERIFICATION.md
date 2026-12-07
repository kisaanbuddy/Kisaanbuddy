# 22 — Final Phase 1 Architecture & Invariant Verification

> **Branch:** `whatsapp-v2/phase1-integration` (`acc9510`)  
> **Verification Date:** `2026-12-07`  
> **CI Run Evidence:** [47881150312](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312) (`conclusion: success`)

---

## 1. Architectural Remediation Summary

1. **Savepoint / Long-Held DB Lock Elimination (`backend/services/whatsapp/v2_adapter.py`):**
   - Replaced `db.begin_nested()` during turn evaluation with `_ReadOnlyTurnSessionProxy` + `_VirtualWhatsAppUserQuery`, holding zero DB write locks during external Gemini/STT/weather/mandi awaits and buffering `Notification`, `DiseaseDetection`, `WhatsAppUnansweredQuestion`, and `WhatsAppFeedback` side-effects into `business_actions` for atomic fenced execution inside `complete_turn_atomically(...)`.
   - Verified under real PostgreSQL (`pg_locks` check inside `test_pg_no_row_locks_held_during_slow_external_ai_await`): **`0` `%ExclusiveLock%` locks held on `whatsapp_*` tables** during external await!
2. **PostgreSQL `alembic_version` Truncation Fix (`backend/alembic/env.py`):**
   - Real PostgreSQL testing exposed `psycopg2.errors.StringDataRightTruncation: value too long for type character varying(32)` because `008_add_whatsapp_conversation_intelligence` (`42` chars) and `012_whatsapp_v2_phase1_durable_messaging` (`40` chars) exceed Alembic's default `VARCHAR(32)`.
   - `run_migrations_online()` now ensures `alembic_version.version_num` is `VARCHAR(128)` on `postgresql` before running migrations cleanly (`001`–`012` upgrade & downgrade verified on PostgreSQL 15 & PostgreSQL 17).
3. **Dual-Queue Overlap Guard (`backend/services/whatsapp/inbox.py`):**
   - `claim_job(db)` excludes any `WhatsAppInboxJob` whose `message_id` is in `WhatsAppInboundEvent.external_message_id`.
4. **Fenced Lease Renewal (`backend/services/whatsapp/v2_repository.py`):**
   - `renew_processing_lease(...)` and `renew_outbound_lease(...)` enforce `lease_token` and `fencing_token` CAS guards.

---

## 2. Phase 1 Invariant Verification Matrix

| # | Architectural Invariant | Verification Evidence | Status |
|---|---|---|---|
| 1 | Webhook durability before `200 OK` | `test_whatsapp_phase1_workstream1b.py`, `test_fi_01` | **PASS** |
| 2 | Dual-queue / legacy overlap safety | `test_invariant_3_legacy_claim_job_ignores_v2_managed_events`, `test_v2_repository_edges_and_legacy_inbox_fallback` | **PASS** |
| 3 | Savepoint-free turn execution | `test_invariant_5_and_6_...` (SQLite) + `test_pg_no_row_locks_held_during_slow_external_ai_await` (PostgreSQL `pg_locks`) | **PASS** |
| 4 | Fenced atomic turn completion | `test_invariant_atomic_disease_detection_unanswered_and_idempotency`, `test_fi_09`..`test_fi_11` | **PASS** |
| 5 | Per-conversation strict ordering | `test_fi_16`, `test_pg_lease_renewal_fencing_per_conv_ordering_erasure_and_consent` | **PASS** |
| 6 | Lease renewal with fencing | `test_invariant_lease_renewal_enforces_fencing_token`, `test_pg_lease_renewal_...` | **PASS** |
| 7 | Uncertain delivery protection (`DELIVERY_UNKNOWN`) | `test_fi_04`, `test_fi_05`, `test_fi_15`, `test_outbound_dispatch_payload_variants_pre_send_guards_and_errors` | **PASS** |
| 8 | Monotonic status reconciliation & recovery | `test_fi_12`, `test_fi_13`, `test_recovery_pass_dead_letters_expired_max_attempts_and_reconciles_statuses` | **PASS** |
| 9 | Pre-send consent & 24h window guard | `test_fi_20`, `test_outbound_dispatch_payload_variants_pre_send_guards_and_errors` | **PASS** |
| 10 | Rollback & OS crash recovery | `test_invariant_17_...`, `test_pg_worker_process_termination_and_expired_lease_recovery` | **PASS** |
| 11 | Multi-process PostgreSQL `FOR UPDATE SKIP LOCKED` | `test_pg_concurrent_claim_skip_locked_and_cross_conversation` (Docker PG17 + GitHub Actions PG15) | **PASS** |

---

## 3. Code Coverage Measurement (`pytest-cov`, Commit `acc9510`)

Measured across all `15` WhatsApp & Migration test suites (`278 passed, 0 failed, 0 skipped` both locally and in CI [146845896287](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312/job/146845896287)):

| Module | Statements | Missed (Local / CI) | Coverage | Target | Status |
|---|---|---|---|---|---|
| `api/whatsapp.py` | 274 | 6 | **98%** | — | Verified |
| `services/whatsapp/security.py` | 106 | 3 | **97%** | `>= 95%` | **PASS** |
| `services/whatsapp/v2_workers.py` | 356 | 12 | **97%** | `>= 95%` | **PASS** |
| `services/whatsapp/v2_repository.py` | 402 | 15 / 14 | **96% / 97%** | `>= 95%` | **PASS** |
| `services/whatsapp/inbox.py` | 62 | 2 | **97%** | `>= 95%` | **PASS** |
| `services/whatsapp/normalization.py` | 163 | 5 | **97%** | — | Verified |
| `services/whatsapp/pricing.py` | 33 | 1 | **97%** | — | Verified |
| `services/whatsapp/support_handler.py` | 30 | 0 | **100%** | — | Verified |
| `services/whatsapp/localization.py` | 101 | 6 | **94%** | — | Verified |
| `services/whatsapp/market_data.py` | 53 | 3 | **94%** | — | Verified |
| `services/whatsapp/observability.py` | 42 | 3 | **93%** | — | Verified |
| `services/whatsapp/crop_doctor_handler.py` | 114 | 15 | **87%** | — | Verified |
| `services/whatsapp/deduplication.py` | 102 | 18 | **82%** | — | Verified |
| `services/whatsapp/promotions.py` | 94 | 17 | **82%** | — | Verified |
| `services/whatsapp/conversation.py` | 87 | 17 | **80%** | — | Verified |
| `services/whatsapp/v2_adapter.py` | 153 | 34 | **78%** | — | Verified |
| `services/whatsapp/client.py` | 257 | 63 | **75%** | — | Verified |
| `services/whatsapp/state_machine.py` | 221 | 62 | **72%** | — | Verified |
| `services/whatsapp/service.py` | 656 | 207 | **68%** | — | Verified |
| `services/whatsapp/__init__.py` | 4 | 0 | **100%** | — | Verified |
| `services/whatsapp/advisory_handler.py` | 1 | 0 | **100%** | — | Verified |
| **Total (`services.whatsapp` + `api.whatsapp`)** | **3311** | **489 / 488** | **85%** | **`>= 85%`** | **PASS** |
