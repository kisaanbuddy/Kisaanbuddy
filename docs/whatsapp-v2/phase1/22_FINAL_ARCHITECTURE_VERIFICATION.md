# 22 — Final Phase 1 Architecture & Invariant Verification

> **Branch:** `whatsapp-v2/phase1-integration`  
> **Verification Date:** `2026-12-06`  
> **Baseline Commits:** `5c9a44b` -> `de1c58b` -> `42cdb50` -> `c20cbd4` -> closure hardening edits on HEAD

---

## 1. Architectural Remediation Summary During Final Audit

Two critical architectural subtleties were identified and resolved during the final Phase 1 invariant review:

1. **Savepoint / Long-Held DB Lock Elimination (`backend/services/whatsapp/v2_adapter.py`):**
   - **Previous Behavior:** `process_conversation_turn` opened `db.begin_nested()` on the worker session and flushed `WhatsAppUser` before awaiting slow Gemini/STT/weather/mandi operations, creating risk of PostgreSQL row/table locks remaining held across external network waits.
   - **Final Implementation:** Replaced the savepoint pattern with `_ReadOnlyTurnSessionProxy` + `_VirtualWhatsAppUserQuery`, which serves an in-memory virtual `WhatsAppUser` snapshot, suppresses direct SQL writes/`commit()` calls inside legacy handlers during external I/O, releases read snapshots immediately, and captures side-effects (`Notification`, `DiseaseDetection`, `WhatsAppUnansweredQuestion`, `WhatsAppFeedback`, `WhatsAppSupportTicket`) declaratively inside `business_actions`.
   - **Repository Execution (`backend/services/whatsapp/v2_repository.py`):** Extended `complete_turn_atomically(...)` to execute `create_notification`, `create_disease_detection`, `log_unanswered_question`, and `create_feedback` inside the single fenced atomic commit transaction alongside `WhatsAppIdempotentAction` deduplication keys.

2. **Dual-Queue Overlap Guard (`backend/services/whatsapp/inbox.py`):**
   - Updated legacy `claim_job(db)` to explicitly filter out any `WhatsAppInboxJob` whose `message_id` exists in `WhatsAppInboundEvent.external_message_id`, preventing a legacy worker from co-claiming a compatibility row created for V2 processing.

3. **Fenced Lease Renewal (`backend/services/whatsapp/v2_repository.py`):**
   - Added `renew_processing_lease(...)` and `renew_outbound_lease(...)`, both enforcing `lease_token` and `fencing_token` CAS guards so only the active lease holder can extend expiry.

---

## 2. Phase 1 Invariant Verification Matrix

| # | Architectural Invariant | Enforcement Mechanism | Verification Evidence | Status |
|---|---|---|---|---|
| 1 | Webhook durability before `200 OK` | `persist_inbound_webhook_batch` commits `WhatsAppConversation`, `WhatsAppInboundEvent`, `WhatsAppProcessingJob`, and `WhatsAppStatusEvent` prior to HTTP `200`; DB errors return `503` without cache poisoning (`write_cache=False`) | `test_whatsapp_phase1_workstream1b.py`, `test_fi_01_db_commit_failure_at_webhook_returns_503_and_allows_retry`, `T1-001`..`T1-005` | **PASS** |
| 2 | Dual-queue / legacy overlap safety | `inbox.claim_job(db)` excludes `WhatsAppInboundEvent.external_message_id` | `test_invariant_3_legacy_claim_job_ignores_v2_managed_events` | **PASS** |
| 3 | Savepoint-free turn execution | `_ReadOnlyTurnSessionProxy` prevents DB writes during Gemini/STT/Meta awaits | `test_invariant_5_and_6_readonly_adapter_never_writes_db_before_fenced_commit` | **PASS (SQLite)** / `pg_locks` test authored (**BLOCKED on PG**) |
| 4 | Fenced atomic turn completion | `complete_turn_atomically()` checks `lease_token`, `fencing_token`, `version`, `erasure_generation`; commits state, side-effects, outbox, and idempotency keys together | `test_invariant_5_and_6_...`, `test_invariant_atomic_disease_detection_unanswered_and_idempotency`, `test_fi_09`..`test_fi_11` | **PASS** |
| 5 | Per-conversation strict ordering | `sequence_number` monotonic counter + claim filter restricting active work to head `last_completed_seq + 1` | `test_fi_16_same_farmer_burst_5_messages_strictly_sequential`, `test_t1_022`..`test_t1_025` | **PASS** |
| 6 | Lease renewal with fencing | `renew_processing_lease` & `renew_outbound_lease` require matching `lease_token` + `fencing_token` | `test_invariant_lease_renewal_enforces_fencing_token` | **PASS** |
| 7 | Uncertain delivery protection (`DELIVERY_UNKNOWN`) | Network timeouts/crashes while `DISPATCHING` transition to `DELIVERY_UNKNOWN`, halting blind retries & subsequent multipart chunks | `test_fi_04`, `test_fi_05`, `test_fi_15` | **PASS** |
| 8 | Monotonic status reconciliation | `status_rank` prevents out-of-order downgrade (`read` -> `delivered` -> `sent`); unmatched callbacks stored & reconciled via `provider_message_id` | `test_fi_12`, `test_fi_13` | **PASS** |
| 9 | Pre-send consent & 24h window guard | `delivery_worker` re-checks opt-in, `erasure_generation`, and session expiry immediately before dispatch | `test_fi_20_late_opt_out_blocks_already_queued_promotional_outbox_job`, `test_promotions_block_outside_24h_without_template_and_mask_phone_logs` | **PASS** |
| 10 | Rollback & crash recovery preservation | Uncommitted failures roll back cleanly without losing `PENDING` durable jobs | `test_invariant_17_rollback_preserves_durable_pending_work`, `test_fi_02`, `test_fi_03` | **PASS** |
| 11 | Multi-worker PostgreSQL `SKIP LOCKED` | `with_for_update(skip_locked=True)` on `postgresql` dialect | SQL compilation verified locally; real multi-process PG execution in `test_whatsapp_phase1_postgresql_concurrency.py` | **BLOCKED Locally (No PG Server)** |

---

## 3. Code Coverage Disclosure (Measured via `pytest-cov`)

Measured across the consolidated 14-module WhatsApp verification run (`--cov=services.whatsapp --cov=api.whatsapp`, `259 passed, 4 skipped`):

| Module | Statements | Missed | Measured Coverage |
|---|---|---|---|
| `services/whatsapp/__init__.py` | 4 | 0 | **100%** |
| `services/whatsapp/advisory_handler.py` | 1 | 0 | **100%** |
| `services/whatsapp/support_handler.py` | 30 | 0 | **100%** |
| `services/whatsapp/normalization.py` | 163 | 5 | **97%** |
| `services/whatsapp/pricing.py` | 33 | 1 | **97%** |
| `services/whatsapp/observability.py` | 42 | 3 | **93%** |
| `services/whatsapp/security.py` | 106 | 10 | **91%** |
| `services/whatsapp/crop_doctor_handler.py` | 114 | 15 | **87%** |
| `services/whatsapp/v2_repository.py` | 402 | 54 | **87%** |
| `services/whatsapp/promotions.py` | 94 | 17 | **82%** |
| `services/whatsapp/conversation.py` | 87 | 17 | **80%** |
| `services/whatsapp/v2_adapter.py` | 153 | 38 | **75%** |
| `api/whatsapp.py` | 274 | 68 | **75%** |
| `services/whatsapp/v2_workers.py` | 356 | 94 | **74%** |
| `services/whatsapp/state_machine.py` | 221 | 62 | **72%** |
| `services/whatsapp/deduplication.py` | 102 | 32 | **69%** |
| `services/whatsapp/service.py` | 656 | 207 | **68%** |
| `services/whatsapp/localization.py` | 101 | 35 | **65%** |
| `services/whatsapp/inbox.py` | 62 | 25 | **60%** |
| `services/whatsapp/client.py` | 257 | 133 | **48%** |
| `services/whatsapp/market_data.py` | 53 | 30 | **43%** |
| **Total (`services.whatsapp` + `api.whatsapp`)** | **3311** | **846** | **74%** |

> **Honest Assessment vs. Initial Targets:** The initial plan targeted `>= 85%` overall for the new subsystem and `>= 95%` for security, queue, and recovery modules. Measured coverage is **`74%`** across all `services.whatsapp` + `api.whatsapp` modules (`87%` on `v2_repository.py`, `91%` on `security.py`, `75%` on `v2_adapter.py`, `74%` on `v2_workers.py`). Additional branch unit tests (e.g., error-branch mocks on `client.py`, `v2_workers.py`, and `api/whatsapp.py` admin handlers) remain non-blocking technical debt if strict `85%`/`95%` CI thresholds are enforced later.
