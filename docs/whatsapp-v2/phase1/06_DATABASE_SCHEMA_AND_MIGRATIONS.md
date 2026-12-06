# 06 — Database Schema and Migrations

## 1. Alembic Chain (`001` -> `012`)

- `001_extend_models` through `006_add_field_pilot_fields`: Repaired in Workstream 1B with `sa.inspect(bind)` idempotency checks and missing pre-001 core table bootstrapping in `001`, allowing `alembic upgrade head` on both empty databases and pre-existing `Base.metadata.create_all()` SQLite/PostgreSQL databases without losing existing data.
- `007_add_whatsapp_tables` -> `011_mandi_preferences`: Reconciled cleanly from `main` + `origin/main`.
- `012_whatsapp_v2_phase1_durable_messaging`: Revises `011_mandi_preferences` with 9 idempotent Phase 1 durable tables and clean `downgrade()` back to `011_mandi_preferences`.

## 2. Phase 1 V2 Tables (`backend/db/models.py`)

| Table | Purpose | Key Constraints / Indexes |
|---|---|---|
| `whatsapp_conversations` | Canonical per-number farmer state & sequencing | `UNIQUE(provider, phone_number_id, normalized_phone)` (`uq_wa_conv_identity`), `version`, `next_inbound_seq`, `last_completed_seq`, `erasure_generation`, `session_expires_at` |
| `whatsapp_inbound_events` | Durable raw + normalized inbound audit & dedup | `UNIQUE(provider, phone_number_id, external_message_id)` (`uq_wa_inbound_dedup`), `sequence_number`, `correlation_id` |
| `whatsapp_processing_jobs` | Turn queue with leases, fencing, backoff, DLQ | `UNIQUE(inbound_event_id)`, `status`, `fencing_token`, `lease_token`, `lease_expires_at`, `next_retry_at` |
| `whatsapp_outbound_jobs` | Durable outbox with multipart ordering | `UNIQUE(logical_message_id, multipart_index)`, `UNIQUE(provider_message_id)`, `status`, `status_rank`, `delivery_uncertain`, `erasure_generation` |
| `whatsapp_delivery_attempts` | Immutable outbound HTTP attempt ledger | FK `outbound_job_id`, `outcome`, `http_status`, `duration_ms` |
| `whatsapp_status_events` | Raw Meta callback history & unmatched store | `provider_message_id`, `status_rank`, `reconciled`, `applied` |
| `whatsapp_worker_heartbeats` | Background worker liveness tracking | PK `worker_name`, `worker_role`, `last_heartbeat_at` |
| `whatsapp_observability_counters` | Persistent counters surviving restarts | PK `metric_name`, `metric_value` |
| `whatsapp_idempotent_actions` | Side-effect deduplication across retries | `UNIQUE(action_key)`, `action_type`, `result_json` |
