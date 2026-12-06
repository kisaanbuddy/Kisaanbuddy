# 15 — Rollback & Operator Recovery Guide

1. **Application Rollback:**
   - Phase 1 changes are isolated on branch `whatsapp-v2/phase1-integration`.
   - `main` remains untouched at `backup/local-main-5fceaaf` (`5fceaaf`); `origin/main` remains preserved at `backup/remote-main-1c7e2fb` (`1c7e2fb`).
2. **Schema Rollback (`012 -> 011`):**
   - Tested clean roundtrip: `alembic downgrade 011_mandi_preferences` removes only the 9 `whatsapp_v2` tables introduced in `012` without affecting `001`–`011` user, crop, mandi, or legacy `whatsapp_users` / `whatsapp_messages` tables.
3. **Runtime Safety Controls:**
   - To pause background delivery without taking down web routes, stop `python worker.py` (`krishiai-whatsapp-worker`) while leaving `uvicorn main:app` ingesting durable `whatsapp_processing_jobs` in PostgreSQL.
   - To reconcile `DELIVERY_UNKNOWN` / `DEAD_LETTER` items after verifying Meta Business Manager delivery logs, use `POST /api/whatsapp/admin/v2/outbound/{job_id}/resolve` (`action=mark_delivered|discard|retry`, with `confirmed_not_delivered=true` required for `retry`).
