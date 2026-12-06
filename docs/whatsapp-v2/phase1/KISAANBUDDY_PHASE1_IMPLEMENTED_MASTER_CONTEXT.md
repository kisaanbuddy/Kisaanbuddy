# KisaanBuddy WhatsApp V2 — Phase 1 Implemented Master Context

> **Authoritative State as of:** `2026-12-06`  
> **Git Branch:** `whatsapp-v2/phase1-integration`  
> **Preserved Anchors:** `backup/local-main-5fceaaf` (`5fceaaf`), `backup/remote-main-1c7e2fb` (`1c7e2fb`)  
> **Latest Alembic Revision:** `012_whatsapp_v2_phase1_durable_messaging` (`down_revision = "011_mandi_preferences"`)

---

## 1. Repository & Product Baseline

1. **Product Policy (`AGENTS.md` / `GEMINI.md`):** Strict **Reality First** across backend, WhatsApp, and frontend — zero fabricated crop disease diagnoses, market prices, seller listings, or fake WhatsApp delivery receipts.
2. **Frontend & Contextual Weather Reconciliation:** Standalone `/weather` route removed cleanly in favor of contextual weather (`ContextualWeatherNotice.tsx`, `WeatherRiskPanel.tsx`, `CropWeatherAdvisory.tsx`, `SprayWeatherAdvisory.tsx`, `JobWeatherAdvisory.tsx`, `test_contextual_weather.py`); `DigitalMandi`, `FarmerLanguageBanner`, and `ResponsiveWelcome` retained inside SSR metadata wrappers (`24` public routes, `14` `noindex` routes passing `scripts/test_seo_source_invariants.py`). `next build`, `tsc --noEmit`, `npm run lint`, `test-digital-mandi.cjs` (`14/14`), and `test-mobile-ui.cjs` (`20/20`) all pass under isolated Node `v20.18.1`.

---

## 2. Architecture Summary (What Is Implemented Now)

### A. Schema (`backend/db/models.py` + Alembic `001`–`012`)
- `001`–`006` repaired for idempotent upgrades from both empty DBs and `create_all()` DBs.
- `012_whatsapp_v2_phase1_durable_messaging` creates `whatsapp_conversations`, `whatsapp_inbound_events`, `whatsapp_processing_jobs`, `whatsapp_outbound_jobs`, `whatsapp_delivery_attempts`, `whatsapp_status_events`, `whatsapp_worker_heartbeats`, `whatsapp_observability_counters`, and `whatsapp_idempotent_actions`, while preserving synchronized legacy tables (`whatsapp_users`, `whatsapp_messages`, `whatsapp_inbox_jobs`, `whatsapp_support_tickets`).

### B. Runtime Pipeline (`backend/api/whatsapp.py`, `backend/services/whatsapp/*`, `backend/worker.py`)
1. **Webhook Ingress (`GET`/`POST /api/whatsapp/webhook`):**
   - Exempt from `SlowAPIMiddleware` (`@exempt_rate_limit`), enforces `1 MB` payload cap (`413`), HMAC-SHA256 verification (`403`), and atomic ingestion (`persist_inbound_webhook_batch`) before `200`; returns `503` on DB failure without poisoning dedup cache (`write_cache=False`).
2. **Savepoint-Free Read-Only Adapter (`backend/services/whatsapp/v2_adapter.py`):**
   - `process_conversation_turn(event, conversation_context, db=db)` wraps DB access in `_ReadOnlyTurnSessionProxy` + `_VirtualWhatsAppUserQuery` (holding zero DB write locks during slow external AI/STT/HTTP awaits) and buffers side-effects into declarative `logical_responses` + `business_actions`.
3. **Independent Workers & Dual-Queue Safety (`v2_repository.py`, `v2_workers.py`, `inbox.py`, `worker.py`):**
   - `claim_next_processing_job` / `claim_next_outbound_job` enforce per-conversation `last_completed_seq` ordering, `FOR UPDATE SKIP LOCKED` on PostgreSQL, fenced `renew_*_lease()`, and atomic execution in `complete_turn_atomically(...)`. Legacy `inbox.claim_job` explicitly excludes V2-managed events.
   - `delivery_worker` validates consent, `erasure_generation`, and 24h window/template rules before dispatch via `whatsapp_client` and handles `DELIVERY_UNKNOWN` safely.
4. **Security & Privacy:**
   - All admin WhatsApp and Mandi alert trigger routes enforce `Depends(require_admin)`; `POST /api/whatsapp/privacy/request-erasure` enforces owner role check, increments `erasure_generation`, cancels in-flight jobs, scrubs PII payloads, and masks phone logs (`mask_phone_number`). Hardcoded `TWOFACTOR_API_KEY` purged from repository; production startup fails closed if `WHATSAPP_MOCK_MODE=true`.

---

## 3. Verified Closure Summary & Remaining External Gates

- **Verified Locally:** `259 passed, 0 failed, 4 skipped` across all 14 WhatsApp suites (`1,000`-msg benchmark `p50=29.31ms`, `p95=42.91ms`, `1000/1000` delivered; `pytest-cov` `74%` overall / `87%` `v2_repository` / `91%` `security`); `191 passed` on 22 clean shared website suites; `11` pre-existing `origin/main` shared website failures proved untouched via `1c7e2fb` baseline worktree; Next.js `next build` + `tsc` + `lint` + SEO pass.
- **External / Blocked Gates:**
  1. Live PostgreSQL `SKIP LOCKED` + `pg_locks` suite (`test_whatsapp_phase1_postgresql_concurrency.py` & `.github/workflows/whatsapp-v2-phase1-ci.yml`).
  2. External Crop Doctor `.pth` weights (`11/19` passing under CPU `torch`; `8` fail closed with `model_unavailable` due to absent `.pth` weights in git).
  3. 2Factor API key rotation in dashboard, live Playwright server test (`verify-mobile-ui.mjs`), and Meta Cloud API sandbox smoke verification.
