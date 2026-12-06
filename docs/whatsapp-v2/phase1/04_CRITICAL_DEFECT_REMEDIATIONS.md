# 04 — Critical Baseline Defect Remediations (Workstream 1B)

> **Date:** `2026-12-06`  
> **Branch:** `whatsapp-v2/phase1-integration`  
> **Scope:** Remediate critical baseline security, migration, transport, middleware, state, and logging defects before implementing Workstream 1C.

---

## 1. Remediated Defects

1. **Exposed `TWOFACTOR_API_KEY` Credential Purged (`backend/core/config.py`, `render.yaml`):**
   - Removed the hardcoded key literal from `Settings.TWOFACTOR_API_KEY` (now defaults to `None`) and `render.yaml` (`sync: false`).
   - Verified zero remaining occurrences across `backend/`, `frontend-next/`, `scripts/`, and `render.yaml`.
2. **Production Config & Mock Mode Guard (`backend/core/config.py`, `backend/.env.example`, `render.yaml`, `backend/api/whatsapp.py`, `backend/schemas/whatsapp.py`):**
   - Added explicit `WHATSAPP_MOCK_MODE: bool = False` setting (set `"false"` in `render.yaml` and `.env.example`).
   - Added `validate_whatsapp_settings()` and enforced inside `validate_production_settings()` that when `DEBUG=False`, `WHATSAPP_MOCK_MODE` is rejected and configured WhatsApp instances require `WHATSAPP_APP_SECRET`, `WHATSAPP_VERIFY_TOKEN`, and `WHATSAPP_SIGNATURE_VERIFICATION=True` — without breaking unrelated non-WhatsApp routes when WhatsApp is completely unconfigured.
   - Added `mock_mode` and `validation_errors` fields to `GET /api/whatsapp/health`.
3. **Alembic Baseline & Production Migration Ownership (`backend/alembic/versions/001`–`006`, `backend/alembic/env.py`, `backend/main.py`):**
   - Made `001` through `006` fully idempotent via SQLAlchemy `inspect(bind)`, with `001` bootstrapping missing pre-001 core tables cleanly on fresh empty databases while preserving all existing tables and data on pre-initialized databases.
   - Fixed `backend/alembic/env.py` `fileConfig(config.config_file_name, disable_existing_loggers=False)` so programmatic Alembic runs do not silence application loggers.
   - Restricted `Base.metadata.create_all()` in `backend/main.py` lifespan strictly to `DEBUG=True` or local/dev/test `ENVIRONMENT` values; production runs rely exclusively on Alembic migrations.
4. **SlowAPI Rate-Limit Exemption for Meta Webhooks (`backend/core/rate_limit.py`, `backend/main.py`, `backend/api/whatsapp.py`):**
   - Extracted shared `limiter` / `exempt_rate_limit` into `backend/core/rate_limit.py` and applied `@exempt_rate_limit` to `GET /api/whatsapp/webhook` and `POST /api/whatsapp/webhook` so burst Meta Cloud API webhooks do not fail with `429 Too Many Requests` under the 60/min IP middleware limit.
5. **Pre-DB Dedup Cache Poisoning Fix (`backend/services/whatsapp/deduplication.py`, `backend/services/whatsapp/service.py`):**
   - Added `write_cache: bool = True` to `Deduplicator.is_duplicate()`. `handle_webhook_payload` now checks `is_duplicate(..., write_cache=False)` before database persistence and only calls `mark_processed()` after the DB transaction commits successfully.
6. **Session Expiry `last_active_at` Ordering Fix (`backend/services/whatsapp/service.py`):**
   - Stopped `_record_inbound_message()` from overwriting an existing farmer's `WhatsAppUser.last_active_at` before `state_manager.get_state()` inspects idle duration (>24h `SESSION_TTL_SECONDS`). `last_active_at` is now updated after turn evaluation in `process_message_turn()`.
7. **24-Hour Window Enforcement & Phone PII Log Masking (`backend/services/whatsapp/promotions.py`, `crop_doctor_handler.py`, `security.py`, `state_machine.py`, `support_handler.py`, `service.py`, `api/whatsapp.py`):**
   - Tightened `send_farming_update()` to return `"blocked_opt_out"` when `wa_user` is missing or not opted in, and `"blocked_window"` (instead of falling back to plain text send) when outside the 24-hour customer care window without an approved template.
   - Replaced raw farmer phone logging across all WhatsApp modules and endpoints with `mask_phone_number(...)` and added `.webp` extension preservation in `crop_doctor_handler.py`.

---

## 2. Workstream 1B Verification Results

- `tests/test_whatsapp_phase1_workstream1b.py` (7 targeted tests) + all 8 existing `tests/test_whatsapp_*.py` suites (`128` tests) + `tests/test_migration_006.py` (`1` test): **`136 passed, 0 failed`** in isolated Python 3.11.9 venv.
- Verified `alembic upgrade head` reaches `011_mandi_preferences (head)` cleanly on both an empty SQLite database and a pre-seeded `Base.metadata.create_all()` SQLite database with existing rows preserved.
