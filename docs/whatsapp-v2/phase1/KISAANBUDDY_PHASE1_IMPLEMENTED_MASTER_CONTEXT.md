# KisaanBuddy WhatsApp V2 — Phase 1 Implemented Master Context

> **Authoritative State as of:** `2026-12-06`  
> **Git Branch:** `whatsapp-v2/phase1-integration`  
> **Preserved Anchors:** `backup/local-main-5fceaaf` (`5fceaaf`), `backup/remote-main-1c7e2fb` (`1c7e2fb`)  
> **Latest Alembic Revision:** `012_whatsapp_v2_phase1_durable_messaging` (`down_revision = "011_mandi_preferences"`)

---

## 1. Repository & Product Baseline

1. **Product Policy (`AGENTS.md` / `GEMINI.md`):** Strict **Reality First** across backend, WhatsApp, and frontend — zero fabricated crop disease diagnoses, market prices, seller listings, or fake WhatsApp delivery receipts.
2. **Frontend Reconciliation:** Standalone `/weather` route removed in favor of contextual weather (`DashboardClient.tsx`, `ContextualWeatherNotice.tsx`); `DigitalMandi`, `FarmerLanguageBanner`, and `ResponsiveWelcome` retained with `"hi"` default and `localStorage` persistence inside `5fceaaf` SSR `buildPublicMetadata`/`buildNoIndexMetadata` wrappers (`24` public routes, `14` `noindex` routes passing `scripts/test_seo_source_invariants.py`).

---

## 2. Architecture Summary (What Is Implemented Now)

### A. Schema (`backend/db/models.py` + Alembic `001`–`012`)
- `001`–`006` repaired for idempotent upgrades from both empty DBs and `create_all()` DBs.
- `012_whatsapp_v2_phase1_durable_messaging` creates:
  1. `whatsapp_conversations` (`UNIQUE(provider, phone_number_id, normalized_phone)`, `version`, `next_inbound_seq`, `last_completed_seq`, `erasure_generation`, `session_expires_at`)
  2. `whatsapp_inbound_events` (`UNIQUE(provider, phone_number_id, external_message_id)`, `sequence_number`, `correlation_id`)
  3. `whatsapp_processing_jobs` (`PENDING`/`LEASED`/`COMPLETED`/`RETRY_SCHEDULED`/`DEAD_LETTER`/`CANCELLED`, `fencing_token`, `lease_token`, `lease_expires_at`, `next_retry_at`)
  4. `whatsapp_outbound_jobs` (`UNIQUE(logical_message_id, multipart_index)`, `UNIQUE(provider_message_id)`, `PENDING`..`READ` + `DELIVERY_UNKNOWN`, `status_rank`, `consent_checked_at`, `erasure_generation`)
  5. `whatsapp_delivery_attempts` (immutable per-attempt HTTP audit)
  6. `whatsapp_status_events` (raw callback ledger + unmatched status storage)
  7. `whatsapp_worker_heartbeats`
  8. `whatsapp_observability_counters`
  9. `whatsapp_idempotent_actions`
- Legacy tables (`whatsapp_users`, `whatsapp_messages`, `whatsapp_inbox_jobs`, `whatsapp_support_tickets`) remain synchronized cleanly for existing dashboards and regression compatibility.

### B. Runtime Pipeline (`backend/api/whatsapp.py`, `backend/services/whatsapp/*`, `backend/worker.py`)
1. **Webhook Ingress (`GET`/`POST /api/whatsapp/webhook`):**
   - Decorated with `@exempt_rate_limit` (`backend/core/rate_limit.py`) to avoid `SlowAPIMiddleware` `429` bursts.
   - Enforces `1 MB` payload cap (`413`), raw-body HMAC-SHA256 verification (`403`), and JSON validation (`400`).
   - Persists conversation, inbound event, processing job, and status callbacks atomically BEFORE returning `200`; returns `503` on DB failure without poisoning dedup cache (`write_cache=False`).
2. **Compatibility Adapter (`backend/services/whatsapp/v2_adapter.py`):**
   - `process_conversation_turn(event, conversation_context, db=db)` runs turn evaluation inside a nested SQLAlchemy savepoint + `TurnCollectionContext` (`ContextVar`), preventing inline Meta HTTP calls or partial mid-turn commits.
3. **Independent Workers (`backend/services/whatsapp/v2_workers.py` & `backend/worker.py`):**
   - `conversation_worker`: Claims per-conversation sequenced jobs (`FOR UPDATE SKIP LOCKED` on PostgreSQL / CAS on SQLite), verifies `fencing_token` + `erasure_generation`, runs adapter, commits `complete_turn_atomically(...)`.
   - `delivery_worker`: Re-validates immediate pre-send consent, `erasure_generation`, and 24-hour window / template rules; dispatches via unified `whatsapp_client`; protects uncertain network outcomes as `DELIVERY_UNKNOWN`; maintains multipart ordering and records `WhatsAppDeliveryAttempt`.
   - `recovery_worker`: Reclaims expired leases (`LEASED` -> retry/DLQ; `DISPATCHING` -> `DELIVERY_UNKNOWN`), reconciles delayed/unmatched `WhatsAppStatusEvent` callbacks, writes `WhatsAppWorkerHeartbeat`.
4. **Unified Notifications & Security (`notification_service.py`, `promotions.py`, `mandi_alert_worker.py`, `core/config.py`, `api/whatsapp.py`):**
   - Removed hardcoded `TWOFACTOR_API_KEY`; enforced `WHATSAPP_MOCK_MODE=false` & production config validation; fixed `WhatsAppClient.send_template_message()` (`resolved_phone_id`); routed promotions and alerts through unified transport/outbox + consent checks; gated all admin endpoints (`require_admin`) and owner-checked DPDP erasure (`erasure_generation` fencing + PII purge + log masking).

---

## 3. Verified Local Test Results & Remaining External Gates

- **Passing Locally:** `252 passed` (`test_whatsapp_phase1_workstream1b`, `test_whatsapp_phase1_v2_matrix` `T1-001`..`T1-095`, `TestPhase1FailureInjection20`, all 8 existing `test_whatsapp_*.py` suites, `test_migration_006`), plus `21 passed` in benchmark run (`100` farmers / `1,000` msgs: `p50=44.23ms`, `p95=79.58ms`, `1000/1000` processed & delivered), plus `ALL SOURCE SEO INVARIANTS PASSED (24 public routes, 14 noindex routes)`, plus empty/`create_all()` Alembic `001`–`012` roundtrip.
- **Blocked Locally (Run in Staging/CI Before Production Cutover):** Live PostgreSQL `FOR UPDATE SKIP LOCKED` multi-worker test, `frontend-next` `tsc` / `next build` (`node`/`npm` absent locally), `torch` Crop Doctor model tests, and live Meta Cloud API sandbox verification.
