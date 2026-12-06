# 04 — Architecture Decisions (Workstreams 1A–1C)

> **Date:** `2026-12-06` | **Branch:** `whatsapp-v2/phase1-integration`

---

## ADR-01: Isolated Branch Reconciliation Wrapping Remote UI in SSR SEO Metadata

- **Decision:** Merge `origin/main` (`1c7e2fb`) into an isolated integration branch `whatsapp-v2/phase1-integration` seeded from `5fceaaf`, retaining `backup/local-main-5fceaaf` and `backup/remote-main-1c7e2fb`. Remove standalone `/weather` page in favor of contextual weather intelligence and wrap `DigitalMandi`, `DashboardClient`, and `ResponsiveWelcome`/`LanguageGate` inside `5fceaaf` Server Component `metadata` wrappers.
- **Status:** Accepted and implemented (`5c9a44b`).

## ADR-02: Alembic-Only Schema Ownership in Production

- **Decision:** Make `001`–`006` idempotent via `sa.inspect(bind)` with minimal pre-001 base table bootstrapping on empty DBs, set `disable_existing_loggers=False` in `backend/alembic/env.py`, and restrict `Base.metadata.create_all()` in `backend/main.py` lifespan exclusively to development/local/test environments (`DEBUG=True` or `ENVIRONMENT in {'development', 'dev', 'local', 'test'}`).
- **Status:** Accepted and implemented (`de1c58b`).

## ADR-03: Canonical Conversation Identity & Dual-Queue Decoupling (`012`)

- **Decision:** Introduce `whatsapp_conversations` uniquely keyed by `(provider, phone_number_id, normalized_phone)` to eliminate production-number vs sandbox-number state collisions, alongside decoupled `whatsapp_inbound_events`, `whatsapp_processing_jobs`, `whatsapp_outbound_jobs`, `whatsapp_delivery_attempts`, and `whatsapp_status_events` while maintaining compatibility sync to `whatsapp_users` and `whatsapp_messages` for legacy dashboards.
- **Status:** Accepted and implemented (`42cdb50`).

## ADR-04: Savepoint-Isolated Chatbot Compatibility Adapter

- **Decision:** Isolate `process_conversation_turn(event, conversation_context)` via a `ContextVar` collector (`TurnCollectionContext`) + nested SQLAlchemy `SAVEPOINT` proxy (`_TurnSandboxSessionProxy`) so all existing conversational flows reuse tested domain routing without inline Meta HTTP sends or mid-turn partial commits, committing state transitions, idempotent actions (`whatsapp_idempotent_actions`), and ordered outbound jobs atomically in `complete_turn_atomically()`.
- **Status:** Accepted and implemented (`42cdb50`).

## ADR-05: Strict `DELIVERY_UNKNOWN` Protection Over Blind Retry

- **Decision:** Non-connect HTTP errors (e.g., `ReadTimeout`, missing provider `wamid`, worker lease expiry while `DISPATCHING`) transition outbound jobs to `DELIVERY_UNKNOWN` (`delivery_uncertain=True`) rather than blindly re-sending potentially delivered farmer messages. Only authorized operators (`POST /api/whatsapp/admin/v2/outbound/{job_id}/resolve` with `confirmed_not_delivered=true`) may release them back to `PENDING`.
- **Status:** Accepted and implemented (`42cdb50`).

## ADR-06: Dedicated Out-of-Band Worker Process Topology

- **Decision:** Provide `backend/worker.py` (`python worker.py`) to run `conversation_worker`, `delivery_worker`, and `recovery_worker` out-of-band from the FastAPI web process (`WHATSAPP_EMBEDDED_WORKERS=false` default in production `render.yaml` and `docker-compose.yml`).
- **Status:** Accepted and implemented (`42cdb50`).

*(See also [04_CRITICAL_DEFECT_REMEDIATIONS.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/04_CRITICAL_DEFECT_REMEDIATIONS.md) for the Workstream 1B remediation checkpoint.)*
