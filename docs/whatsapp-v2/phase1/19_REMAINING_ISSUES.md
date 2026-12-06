# 19 — Remaining Issues, External Blockers & Phase 2 Prerequisites

## 1. Environment-Blocked Verification Gates (Must Execute in Staging / CI)

1. **Live PostgreSQL `FOR UPDATE SKIP LOCKED` Concurrency Verification (`BLOCKED` Locally):**
   - No local PostgreSQL server or Docker engine is available on this Windows host.
   - Dialect SQL compilation (`SELECT ... FOR UPDATE SKIP LOCKED`) was verified in `T1-020`, and the multi-worker claim/lease/fencing/ordering suite passed under SQLite. However, genuine multi-process PostgreSQL row-lock contention (`worker A` + `worker B` concurrently polling `krishiai_staging`) **must** be executed against a live PostgreSQL instance (`docker-compose up db`) before production cutover.
2. **Next.js TypeScript & Production Build (`BLOCKED` Locally):**
   - `node` / `npm` / `npx` is not installed on the local host (`frontend-next` `npx tsc --noEmit` / `npm run build` unexecuted locally).
   - Source-level invariants passed cleanly (`scripts/test_seo_source_invariants.py`: 24 public routes, 14 noindex routes). Run `npm ci && npx tsc --noEmit && npm run build` in CI before frontend deploy.
3. **PyTorch ML Model Inference Tests (`BLOCKED` Locally Without `torch`):**
   - `tests/test_disease_classifier.py`, `tests/test_field_pilot.py`, and `tests/test_safety_audit.py` require `torch`, which is not installed in the lightweight local Python 3.11.9 venv.
4. **Live Meta Cloud API Sandbox Verification (`External Dependency`):**
   - Do not send real WhatsApp messages during this audit. Before go-live, verify real HMAC webhook delivery, `send_template_message`, media downloads, and status callbacks (`sent`/`delivered`/`read`) against Meta sandbox credentials (`WHATSAPP_TEST_PHONE_NUMBER_ID`).

---

## 2. Pre-Existing Shared-Website Test Failures Inherited from `origin/main` (`1c7e2fb`)

The merged `origin/main` branch contained `11` pre-existing non-WhatsApp test failures (verified untouched before any Phase 1 edits):
- Auth / Admin / Feedback CSRF & founder-seeding tightening from remote `4366e0f`: `test_admin.py` (2), `test_auth.py` (1), `test_farmer_feedback.py` (2).
- Empty live market DB & admin-protected refresh from remote `1c7e2fb`: `test_mandi_marketplace_suite.py` (5), `test_marketplace_pipeline.py` (1).

*(Phase 1 intentionally preserved remote `origin/main` security tightening and did not modify unrelated website routes or weaken test assertions.)*

---

## 3. Non-Blocking Tech Debt for Future Hardening

- **Aggregate Budget Check Query:** `v2_workers._record_outbound_audit_sync` currently sums `WhatsAppMessage.estimated_cost_inr` per message send; replace with `func.sum()` SQL aggregation or a rolling daily budget counter under high volume.
- **Process Metrics / Tracing Export:** Wire `whatsapp_observability_counters` to Prometheus `/metrics` or OpenTelemetry in Phase 4 hardening.
