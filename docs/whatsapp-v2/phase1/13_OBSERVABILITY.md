# 13 — Observability, Heartbeats & Persistent Metrics

1. **Structured Safe Logging:**
   - Logger hierarchy uses `mask_phone_number(...)` (`+91 98*** **233`) so farmer phone numbers and tokens never appear in logs.
   - `backend/alembic/env.py` uses `fileConfig(..., disable_existing_loggers=False)` so migration runs do not mute application loggers.
2. **Persistent Database Counters (`whatsapp_observability_counters`):**
   - Surviving restarts across worker processes: `inbound_persisted`, `inbound_duplicates`, `turns_completed`, `turns_cancelled_erasure`, `processing_retries`, `processing_dead_letter`, `outbound_enqueued`, `outbound_sent`, `outbound_retries`, `outbound_dead_letter`, `outbound_delivery_unknown`, `outbound_failed_permanent`, `outbound_blocked_opt_out`, `outbound_blocked_window`, `outbound_cancelled_erasure`, `status_sent`, `status_delivered`, `status_read`, `status_failed`, `status_unmatched`, `status_ignored_stale`.
3. **Worker Liveness Heartbeats (`whatsapp_worker_heartbeats`):**
   - Every worker cycle records `worker_name`, `worker_role`, `last_heartbeat_at`, `processed_count`, `failed_count`, and recovery summary JSON.
4. **Authorized Telemetry Endpoints (`/api/whatsapp/admin/v2/*`):**
   - `GET /api/whatsapp/admin/v2/status`: Live queue depths, unmatched status backlog, persistent counters, and worker heartbeats.
   - `GET /api/whatsapp/admin/v2/dlq`: Dead-letter and `DELIVERY_UNKNOWN` review items (masked phone only).
   - `GET /api/whatsapp/health`: Configuration readiness, `mock_mode`, `validation_errors`, and 24h message count.
