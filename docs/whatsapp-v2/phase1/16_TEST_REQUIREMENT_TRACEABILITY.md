# 16 — Test Requirement Traceability Matrix (`T1-001`..`T1-095`)

> **Test File:** `backend/tests/test_whatsapp_phase1_v2_matrix.py`  
> **Companion Failure Injection & Benchmark Suite:** `backend/tests/test_whatsapp_phase1_failure_injection_and_benchmark.py`  
> **Workstream 1B Regression Suite:** `backend/tests/test_whatsapp_phase1_workstream1b.py`

---

## 1. Group-Level Verification Matrix

| Range | Group | Scenarios Covered | Automated Test Symbols |
|---|---|---|---|
| `T1-001..T1-010` | Webhook verification, HMAC, bounds, batching, 503 & SlowAPI burst exemption | 10 / 10 | `test_t1_001_webhook_get_valid_challenge` .. `test_t1_010_webhook_burst_exempt_from_slowapi_rate_limit` |
| `T1-011..T1-019` | Durable inbox persistence, DB dedup, Redis fallback, zero `BackgroundTasks` | 9 / 9 | `test_t1_011_to_019_inbox_atomicity_and_dedup[T1-011..T1-019]` |
| `T1-020..T1-030` | `SKIP LOCKED` SQL compilation, leases, fencing, backoff, recovery, DLQ, heartbeats | 11 / 11 (PG live gate documented separately) | `test_t1_020_to_030_workers_leases_recovery_dlq[T1-020..T1-030]` |
| `T1-031..T1-038` | Multi-number isolation `(provider, phone_number_id, phone)`, sequential ordering, versioning, DB expiry | 8 / 8 | `test_t1_031_to_038_ordering_versioning_isolation[T1-031..T1-038]` |
| `T1-039..T1-046` | Compatibility adapter `process_conversation_turn`, atomic turn commit, idempotent actions, multipart split | 8 / 8 | `test_t1_039_to_046_adapter_and_atomic_outbox[T1-039..T1-046]` |
| `T1-047..T1-057` | Outbox worker dispatch, `send_template_message`, unified alerts, `DELIVERY_UNKNOWN`, operator resolve | 11 / 11 | `test_t1_047_to_057_outbound_delivery_and_safety[T1-047..T1-057]` |
| `T1-058..T1-065` | Status callbacks (`sent < delivered < read`), out-of-order protection, unmatched reconciliation | 8 / 8 | `test_t1_058_to_065_status_reconciliation[T1-058..T1-065]` |
| `T1-066..T1-076` | SSRF, signed tokens, PII log masking, admin/privacy auth (401/403), `TWOFACTOR` removal, DPDP generation fencing | 11 / 11 | `test_t1_066_to_076_security_privacy_erasure[T1-066..T1-076]` |
| `T1-077..T1-085` | Consent opt-in/STOP/START, 24h window enforcement, prod mock/config validation, prod links | 9 / 9 | `test_t1_077_to_085_consent_window_and_config[T1-077..T1-085]` |
| `T1-086..T1-095` | Alembic `001..012`, Crop Doctor Reality-First, standalone worker topology, crash/recovery & benchmark | 10 / 10 | `test_t1_086_to_095_migrations_crop_doctor_topology_and_e2e[T1-086..T1-095]` + `test_benchmark_100_farmers_1000_messages` |

---

## 2. Explicit Scope Notes

- Live PostgreSQL multi-process row-lock contention (`FOR UPDATE SKIP LOCKED`) could not be executed locally due to absent PostgreSQL/Docker on this Windows machine (SQL compilation verified in `T1-020`; multi-process PG run remains mandatory in staging/CI).
- All outbound Meta Cloud API network calls in tests use deterministic mocks (`AsyncMock`); zero live WhatsApp messages were dispatched.
