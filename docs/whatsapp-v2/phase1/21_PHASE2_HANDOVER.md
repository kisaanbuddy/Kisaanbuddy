# 21 — Phase 2 Continuation Handover

> **Current Branch:** `whatsapp-v2/phase1-integration`  
> **Phase 1 Verdict:** Phase 2 engineering **READY**; Production cutover **CONDITIONAL** on PostgreSQL CI gate, external Crop Doctor `.pth` weight deployment, 2Factor API key rotation, and Meta Sandbox smoke run (see [27_FINAL_PHASE1_CLOSURE_REPORT.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/27_FINAL_PHASE1_CLOSURE_REPORT.md)).

---

## 1. Safe Integration Contracts for Phase 2 Engineers

1. **Preserve the Savepoint-Free Read-Only Adapter Seam (`services/whatsapp/v2_adapter.py`):**
   - Phase 2 conversational intelligence, intent recognition, multilingual understanding, and persistent AI memory plug cleanly into `process_conversation_turn(event, conversation_context, db=db)`.
   - Never open DB write transactions, flush ORM state, or call Meta Cloud API endpoints during slow LLM/STT/vision awaits; emit declarative `logical_responses` (text/interactive/templates) and `business_actions` (`create_notification`, `create_disease_detection`, `log_unanswered_question`, `create_feedback`) for atomic execution in `complete_turn_atomically(...)` with idempotency keys.
2. **Use Dual-Queue Coexistence Rules Safely:**
   - Legacy `services/whatsapp/inbox.py::claim_job` excludes `WhatsAppInboundEvent.external_message_id`; never bypass `persist_inbound_webhook_batch` for new message ingestion.
3. **Respect Canonical Identity & Erasure Fencing:**
   - Key all conversation memory by `(provider, phone_number_id, normalized_phone)` (`WhatsAppConversation.id`) — never by raw `phone_number` alone.
   - Bind any new Phase 2 memory tables to `conversation_id` + `erasure_generation` and purge them inside `POST /api/whatsapp/privacy/request-erasure`.
4. **Preserve Reality-First & Production Controls:**
   - Strictly obey `AGENTS.md` / `GEMINI.md`: never invent prices, disease diagnoses, weather data, or seller listings.
   - Keep `main` (`backup/local-main-5fceaaf`) and `origin/main` (`backup/remote-main-1c7e2fb`) untouched until the CI workflow ([whatsapp-v2-phase1-ci.yml](file:///C:/Users/hellb/Kisaanbuddy/.github/workflows/whatsapp-v2-phase1-ci.yml)) passes live PostgreSQL concurrency and deployment prerequisites are completed.
