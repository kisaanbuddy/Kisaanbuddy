# 24 — PostgreSQL Concurrency & GitHub Actions CI Verification

> **Local Docker PG Gate Status:** **`PASS`** (Docker Desktop `4.101.0`, `postgres:17-alpine` on `127.0.0.1:55432`)  
> **GitHub Actions CI Status:** **`PASS`** (Run [47881150312](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312), `ubuntu-latest` + `postgres:15-alpine`)

---

## 1. Local Docker Desktop & Isolated PostgreSQL Execution

- **Environment Discovered:** Docker Desktop `4.101.0` (`%LOCALAPPDATA%\Programs\DockerDesktop\resources\bin\docker.exe`) with WSL2 backend active alongside Project Volterra (`project-volterra-*` containers untouched).
- **Isolated Instance:** Launched ephemeral container `kisaanbuddy-pg-test` (`postgres:17-alpine`, port `127.0.0.1:55432`) with database `krishiai_test`; removed cleanly after testing (`docker rm -f kisaanbuddy-pg-test`).
- **Schema & Migration Fix (`backend/alembic/env.py`):** Initial PostgreSQL run caught `psycopg2.errors.StringDataRightTruncation` on `alembic_version.version_num VARCHAR(32)` because pre-existing revision `008_add_whatsapp_conversation_intelligence` (`42` chars) and `012_whatsapp_v2_phase1_durable_messaging` (`40` chars) exceed 32 characters. Fixed `run_migrations_online()` to ensure `alembic_version.version_num` is `VARCHAR(128)` on `postgresql`.
- **Migration Round-Trip (`PG 17`):**
  - `alembic upgrade head` (`001`–`012`): exit `0`
  - `alembic downgrade 011_mandi_preferences`: exit `0`
  - `alembic upgrade head`: exit `0`
- **Concurrency Suite (`tests/test_whatsapp_phase1_postgresql_concurrency.py`):** **`4/4 passed`** (both standalone in `18.54s` and inside the full `278`-test run):
  1. `test_pg_concurrent_claim_skip_locked_and_cross_conversation`: `4` spawned worker processes race via `SELECT ... FOR UPDATE SKIP LOCKED` across `6` farmer conversations -> `4` disjoint non-overlapping claims.
  2. `test_pg_worker_process_termination_and_expired_lease_recovery`: `p.kill()` mid-lease + `run_recovery_pass(db)` reclaims to `RETRY_SCHEDULED` with `fencing_token >= 2`.
  3. `test_pg_no_row_locks_held_during_slow_external_ai_await`: Queries `pg_locks` joined with `pg_class` during external AI await inside `process_conversation_turn` -> confirms `0` `%ExclusiveLock%` row/table locks held on `whatsapp_*` tables.
  4. `test_pg_lease_renewal_fencing_per_conv_ordering_erasure_and_consent`: Verifies strict per-conversation `sequence_number` gating, valid `renew_processing_lease`, stale `lease_token`/`fencing_token` atomic commit rejection, and opt-out/erasure fencing.

---

## 2. Remote GitHub Actions CI History & Final Passing Run

Workflow: [.github/workflows/whatsapp-v2-phase1-ci.yml](file:///C:/Users/hellb/Kisaanbuddy/.github/workflows/whatsapp-v2-phase1-ci.yml) on branch `whatsapp-v2/phase1-integration` (`main` untouched):

| Run ID & URL | Commit | Outcome | Root Cause / Resolution |
|---|---|---|---|
| [47880086870](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47880086870) | `d89b731` | `failure` | `actions/setup-python@v5` rejected pinned `3.11.9` on `ubuntu-latest` (`Ubuntu 26.04`); fixed in `93b9230` to `python-version: "3.11"`. |
| [47880277808](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47880277808) | `93b9230` | `failure` (`frontend` passed) | `test_migration_006.py` expected gitignored local `krishiai.db` (`NoSuchTableError: advisory_cases`) on clean CI checkout; fixed in `acc9510` to migrate clean DB to `005_add_farmer_feedback` when `krishiai.db` is absent. |
| **[47881150312](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312)** | **`acc9510`** | **`success` (BOTH JOBS)** | **`backend-and-postgres`** ([job log](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312/job/146845896287)): Alembic `001..012` on PG15 + **`278 passed`** (`85%` total, `97%` `security`/`v2_repository`/`v2_workers`/`inbox`, `98%` `api/whatsapp`) + **`53 passed`** shared auth/weather/regression. **`frontend-build-and-seo`** ([job log](https://github.com/kisaanbuddy/Kisaanbuddy/actions/runs/47881150312/job/146845896834)): `npm ci`, `next build`, `tsc`, `lint`, `test-digital-mandi.cjs`, `test-mobile-ui.cjs`, `test-voice.cjs`, `test_seo_source_invariants.py` all passed. |
