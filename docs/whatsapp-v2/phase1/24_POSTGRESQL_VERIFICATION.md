# 24 — PostgreSQL Concurrency Verification & Environment Status

> **Gate Status:** **`BLOCKED`** (Local Windows Host Lacks PostgreSQL Server & Docker Engine)  
> **Prepared Deliverables:** [test_whatsapp_phase1_postgresql_concurrency.py](file:///C:/Users/hellb/Kisaanbuddy/backend/tests/test_whatsapp_phase1_postgresql_concurrency.py) + [.github/workflows/whatsapp-v2-phase1-ci.yml](file:///C:/Users/hellb/Kisaanbuddy/.github/workflows/whatsapp-v2-phase1-ci.yml)

---

## 1. Environment Investigation Summary

- **Docker Engine / `docker-compose`:** Not installed locally.
- **Local PostgreSQL Service / `psql` / `initdb`:** Not installed locally (`Get-Command psql`, service registry check negative).
- **Network Binary Probe:** Direct unattended PostgreSQL installer/archive download was non-viable/slow in the local sandbox and was aborted so zero partial system state was introduced.
- **Installed Python PG Drivers:** Both `psycopg2-binary>=2.9.9` and `psycopg[binary]>=3.1.18` are listed in `backend/requirements.txt` and available in Python 3.11.9 venv.
- **Existing Staging Definition:** [docker-compose.yml](file:///C:/Users/hellb/Kisaanbuddy/docker-compose.yml) defines `db` (`postgres:15-alpine`, database `krishiai_staging`).

Because real PostgreSQL server binaries are unavailable on the local machine, `FOR UPDATE SKIP LOCKED` multi-process contention and `pg_locks` verification **cannot** be claimed as passed locally and remain **`BLOCKED`**.

---

## 2. Prepared Executable Real-PostgreSQL Concurrency Test Suite

Authored [backend/tests/test_whatsapp_phase1_postgresql_concurrency.py](file:///C:/Users/hellb/Kisaanbuddy/backend/tests/test_whatsapp_phase1_postgresql_concurrency.py), which automatically activates whenever `TEST_POSTGRES_URL` points to a live PostgreSQL instance (and cleanly skips otherwise):

1. **`pg_engine` module fixture:** Executes full Alembic migration chain (`001` through `012_whatsapp_v2_phase1_durable_messaging`) against the live PostgreSQL instance before tests begin.
2. **`test_pg_concurrent_claim_skip_locked_and_cross_conversation`:** Spawns `4` parallel OS worker processes (`multiprocessing.get_context("spawn")`) racing via `claim_next_processing_job(db)` (`SELECT ... FOR UPDATE SKIP LOCKED`) across `6` distinct farmer conversations, asserting `4` unique non-overlapping claims.
3. **`test_pg_worker_process_termination_and_expired_lease_recovery`:** Claims a job in a subprocess, terminates the subprocess with `p.kill()`, expires `lease_expires_at`, runs `run_recovery_pass(db)`, and asserts transition to `RETRY_SCHEDULED` with incremented `fencing_token >= 2`.
4. **`test_pg_no_row_locks_held_during_slow_external_ai_await`:** Intercepts `answer_agricultural_question` during `process_conversation_turn(...)` and queries `pg_locks` joined with `pg_class` on the PostgreSQL server to assert `0` `%ExclusiveLock%` locks held on `whatsapp_*` tables while awaiting external AI calls.
5. **`test_pg_lease_renewal_fencing_per_conv_ordering_erasure_and_consent`:** Verifies real PostgreSQL per-conversation sequencing, lease renewal fencing, opt-out blocking, and `erasure_generation` invalidation.

---

## 3. Reproducible CI / Docker Execution Instructions

### Option A — GitHub Actions CI ([whatsapp-v2-phase1-ci.yml](file:///C:/Users/hellb/Kisaanbuddy/.github/workflows/whatsapp-v2-phase1-ci.yml))
Runs automatically on `pull_request` / `push` to `whatsapp-v2/phase1-integration` using `postgres:15-alpine`:
1. Runs `alembic upgrade head` against `postgresql+psycopg2://kisaan_admin:ci_test_password@localhost:5432/krishiai_test`.
2. Runs `pytest` with `TEST_POSTGRES_URL` set across `test_whatsapp_phase1_postgresql_concurrency.py` plus all 13 other Phase 1 / WhatsApp suites and measures coverage.

### Option B — Local Docker Compose
```powershell
docker compose up -d db
cd backend
$env:TEST_POSTGRES_URL="postgresql+psycopg2://kisaan_admin:staging_secure_password_replace@localhost:5432/krishiai_staging"
alembic upgrade head
pytest -vv tests/test_whatsapp_phase1_postgresql_concurrency.py
```
