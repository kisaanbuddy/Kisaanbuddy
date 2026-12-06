# 14 — Deployment & Worker Runtime Topology

## 1. Separated Web API & Worker Topology

Production and staging (`render.yaml`, `docker-compose.yml`) separate stateless HTTP webhook ingestion from stateful queue/delivery processing:

- **Web Service (`krishiai-api`):**
  - Pre-deploy: `alembic upgrade head`
  - Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
  - Env: `DEBUG=False`, `WHATSAPP_MOCK_MODE=false`, `WHATSAPP_EMBEDDED_WORKERS=false`
- **Dedicated Worker Service (`krishiai-whatsapp-worker` / `whatsapp_worker`):**
  - Command: `python worker.py` (`backend/worker.py`)
  - Validates production config via `validate_production_settings()` and runs `conversation_worker`, `delivery_worker`, and `recovery_worker` concurrently (`run_all_workers()`).
- **Database Requirement:** Production concurrency uses PostgreSQL (`DATABASE_URL=postgresql://...`) for `SELECT ... FOR UPDATE SKIP LOCKED`. SQLite is supported only for isolated local development/testing.
