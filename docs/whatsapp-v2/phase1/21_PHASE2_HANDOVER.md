# 21 — Phase 2 Continuation Handover

> **Current Branch:** `whatsapp-v2/phase1-integration`  
> **Phase 1 Status:** Implementation & local isolated verification complete; staging PostgreSQL & Node build gates documented in [19_REMAINING_ISSUES.md](file:///C:/Users/hellb/Kisaanbuddy/docs/whatsapp-v2/phase1/19_REMAINING_ISSUES.md).

---

## 1. Safe Integration Contracts for Phase 2 Engineers

1. **Preserve the Phase 1 Adapter Seam (`services/whatsapp/v2_adapter.py`):**
   - Phase 2 conversational intelligence, intent recognition, multilingual understanding, and persistent AI memory should plug cleanly into `process_conversation_turn(event, conversation_context, db=db)`.
   - Never make direct Meta Cloud API HTTP sends inside turn business logic; emit declarative `logical_responses` (including interactive buttons/lists/templates) and `business_actions` for atomic persistence via `complete_turn_atomically(...)`.
2. **Respect Canonical Identity & Erasure Fencing:**
   - Key all conversation memory by `(provider, phone_number_id, normalized_phone)` (`WhatsAppConversation.id`) — never by raw `phone_number` alone.
   - Bind any new Phase 2 memory tables cleanly to `conversation_id` + `erasure_generation` and cascade/purge them inside `POST /api/whatsapp/privacy/request-erasure`.
3. **Preserve Reality-First & Production Controls:**
   - Strictly obey `AGENTS.md` / `GEMINI.md`: never invent prices, disease diagnoses, weather data, or seller listings.
   - Keep `main` (`backup/local-main-5fceaaf`) and `origin/main` (`backup/remote-main-1c7e2fb`) intact until `whatsapp-v2/phase1-integration` passes CI (PostgreSQL `SKIP LOCKED` test + `frontend-next` `next build` + `torch` ML tests) and is approved for merge.
