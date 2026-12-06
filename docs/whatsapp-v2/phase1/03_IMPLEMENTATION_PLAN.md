# 03 — Phase 1 Implementation Plan

> **Branch:** `whatsapp-v2/phase1-integration`  
> **Scope:** Phase 1 ONLY (Reliability, Security, Durable Messaging Infrastructure, Verification & Documentation)  
> **Out of Scope:** Phase 2 conversational intelligence / intent redesign, production deploys, live WhatsApp sends, exposing secrets.

---

## Workstream 1A — Safe Repository Reconciliation (`COMPLETED`)

1. Preserve `main` (`5fceaaf`) and `origin/main` (`1c7e2fb`) with `backup/*` branches and untracked audit docs.
2. Reconcile onto `whatsapp-v2/phase1-integration` per owner decisions (remove standalone `/weather`; keep `origin/main` contextual weather, `DigitalMandi`, Hindi/localStorage default wrapped in `5fceaaf` SSR SEO metadata).
3. Verify SEO invariants and merged WhatsApp baseline (`128 passed`), record baseline report, and commit cleanly.

---

## Workstream 1B — Critical Baseline Defect Remediation

1. **Secrets & Production Fail-Closed Config (`backend/core/config.py`, `render.yaml`, `backend/main.py`):**
   - Remove hardcoded `TWOFACTOR_API_KEY` default from `config.py` and `render.yaml` (`sync: false`).
   - Add explicit `WHATSAPP_MOCK_MODE: bool = False`, `validate_whatsapp_settings()` (enforcing webhook verify token, app secret, access token, phone number ID, and non-mock mode in production without crashing unrelated non-WhatsApp routes).
   - Expose clear startup/readiness config state while preventing mock sends in production.
2. **Alembic Baseline Repair (`backend/alembic/versions/001`–`006`):**
   - Inspect and guard `001`–`006` using SQLAlchemy `inspect(bind)` so `alembic upgrade head` succeeds idempotently on both empty SQLite/PostgreSQL databases and legacy `create_all()` databases without dropping data or reintroducing `Base.metadata.create_all()` into production startup.
3. **Baseline WhatsApp Handlers, Transport & Middleware Verification (`api/whatsapp.py`, `services/whatsapp/*`, `main.py`):**
   - Verify and fix `WhatsAppClient.send_template_message()`, Crop Doctor & contextual weather handling, `/api/whatsapp/webhook` `SlowAPIMiddleware` exemption, phone number PII masking across logs, `last_active_at` session expiry ordering, and pre-DB dedup cache risk (`message_id` DB dedup authority).
   - Add regression tests and commit Workstream 1B.

---

## Workstream 1C — Complete Phase 1 Durable Messaging Architecture

Target design preserves a clean migration path from `011_mandi_preferences` via `012_whatsapp_v2_phase1_durable_messaging.py`:

1. **Database Schema & Alembic `012`:**
   - `whatsapp_conversations`: unique `(provider, phone_number_id, normalized_phone)`, `state`, `context_json`, `version`, `next_inbound_seq`, `last_completed_seq`, `erasure_generation`, `session_expires_at`.
   - `whatsapp_inbound_events`: durable raw + normalized inbound store with unique `(provider, phone_number_id, external_message_id)` DB-enforced dedup, `sequence_number`, `correlation_id`.
   - `whatsapp_processing_jobs`: durable turn queue supporting PostgreSQL `FOR UPDATE SKIP LOCKED` + SQLite transactional fallback, `lease_token` + `lease_expires_at`, `fencing_token`, retry schedule, DLQ.
   - `whatsapp_outbound_jobs`: 8 explicit states (`PENDING`, `LEASED`, `DISPATCHING`, `SENT`, `DELIVERED`, `READ`, `RETRY_SCHEDULED`, `FAILED_PERMANENT`, `DEAD_LETTER`, `CANCELLED` + `DELIVERY_UNKNOWN` uncertain delivery protection), `logical_message_id`, `multipart_index`, `provider_message_id`, `lease_token`, `consent_checked_at`, `erasure_generation`.
   - `whatsapp_delivery_attempts`: per-attempt request/outcome/timing audit ledger.
   - `whatsapp_status_events`: raw callback ledger, monotonic state transitions (`sent < delivered < read`), `unmatched` retention for early/out-of-order callbacks.
   - `whatsapp_worker_heartbeats` & persistent observability/metric aggregates.
2. **Durable Webhook Ingestion (`POST /api/whatsapp/webhook`):**
   - Raw-body HMAC-SHA256 verification, 1 MB payload cap, HTTP `503` on DB failure, atomic persistence of inbound event + legacy `WhatsAppMessage` compat + processing job before `200`, duplicate handling via DB unique constraints, no `BackgroundTasks` for turns.
3. **Chatbot Compatibility Adapter & Atomic Turn Completion:**
   - Isolated `process_conversation_turn(event, conversation_context)` contract returning `LogicalResponse[]`, `new_state`, `new_context`, and declarative `BusinessAction[]` (`WhatsAppSupportTicket`, `DiseaseDetection`) executed idempotently inside the single atomic commit alongside conversation version + `last_completed_seq` increment + outbound job creation + `processing_job` completion.
4. **Independent Workers & Recovery:**
   - `conversation_worker`: per-conversation sequential ordering (`next_inbound_seq` / `last_completed_seq`), lease + fencing token checks, cancellation of superseded work on DPDP erasure.
   - `delivery_worker`: claims `PENDING`/`RETRY_SCHEDULED` outbox jobs, performs immediate pre-send consent & 24h/template checks, enforces `DELIVERY_UNKNOWN` protection on uncertain network errors (never blindly resends), splits/orders multipart payloads cleanly.
   - `recovery_worker`: reclaims expired leases cleanly, schedules bounded retries/DLQ, reconciles delayed/unmatched status webhooks, updates heartbeats, exposes authorized admin recovery/status endpoints.
5. **Unified Notifications, Privacy & Deployment Topology:**
   - Route `notification_service.py`, `mandi_alert_worker.py`, and `promotions.py` through unified transport / durable outbox; enforce immediate pre-send consent + DPDP erasure generation fencing; provide standalone worker entrypoint and update `render.yaml`, `Dockerfile`, and `docker-compose.yml`.

---

## Workstream 1D — Comprehensive Automated Verification & Final Documentation

1. Implement and execute all **95 Phase 1 test scenarios (`T1-001`..`T1-095`)** plus **20 failure-injection tests**.
2. Execute the **100-farmer / 1,000-message concurrency & latency benchmark** (`p95 <= 500ms`, zero lost messages, zero duplicate replies).
3. Re-run existing WhatsApp, SEO invariant, and shared website tests cleanly; record PostgreSQL `SKIP LOCKED` gate status honestly (`BLOCKED` if no local Postgres server is available).
4. Complete all **23 documents** under `docs/whatsapp-v2/phase1/`.
