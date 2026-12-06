# 08 — Processing Queue and Workers

- **Queue Selection (`v2_repository.py::claim_next_processing_job`):**
  - Uses `SELECT ... FOR UPDATE SKIP LOCKED` when bound to PostgreSQL (`postgresql` dialect verified by SQL compilation check) and conditional compare-and-set updates on SQLite.
  - Excludes jobs where an earlier `sequence_number` in the same `conversation_id` is still in `('PENDING', 'LEASED', 'RETRY_SCHEDULED')`.
  - Sets `status='LEASED'`, increments `attempt_count += 1` and `fencing_token += 1`, and writes `lease_token`, `lease_owner`, and `lease_expires_at`.
- **Execution & Retry Backoff (`v2_workers.py::process_one_conversation_job`):**
  - Re-validates `erasure_generation` before executing `process_conversation_turn(event, conversation_context, db=db)`.
  - Calls `complete_turn_atomically(...)` verifying `lease_token`, `fencing_token`, `version`, and `erasure_generation` before committing state updates, idempotent side effects, outbound jobs, and `COMPLETED` status.
  - On failure, schedules exponential backoff (`5s, 30s, 120s, 600s, 1800s`) under `RETRY_SCHEDULED` until `attempt_count >= max_attempts` (`DEAD_LETTER`).
- **Lease Recovery (`run_recovery_pass`):**
  - Reclaims expired `LEASED` processing jobs (`lease_expires_at < now`), bumps `fencing_token`, and schedules retry or `DEAD_LETTER`.
