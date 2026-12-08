# KisaanBuddy WhatsApp V2 — Phase 2 Conversational Intelligence Architecture

## 1. Architecture Overview
Phase 2 transforms KisaanBuddy's WhatsApp assistant from a menu-locked chatbot into an evidence-grounded, memory-backed, multilingual agricultural intelligence engine operating cleanly behind Phase 1's lock-free durable pipeline (`v2_adapter.py::process_conversation_turn` -> `v2_repository.py::complete_turn_atomically`).

### Feature Flag & Instant Rollback
- `WHATSAPP_INTELLIGENCE_ENGINE=v2` (default) routes durable WhatsApp V2 turns through `services/whatsapp/intelligence/orchestrator.py::run_phase2_conversation_turn`.
- Setting `WHATSAPP_INTELLIGENCE_ENGINE=legacy` restores the Phase 1 state-machine path without code changes.
- Optional `WHATSAPP_INTELLIGENCE_SHADOW_MODE=true` enables non-sending shadow evaluation alongside `legacy` without modifying user responses.

## 2. Core Modules Implemented

| Package / Module | Responsibility |
| --- | --- |
| `services/whatsapp/memory/` | Durable `WorkingMemory`, turn history, rolling compaction summaries, `ChatOrchestrator` `SessionStore` recovery across worker restarts, TTL entity pruning, DPDP erasure purge & Redis read-through cache. |
| `services/whatsapp/intelligence/` | `UnderstoodMessage` language/entity parser (no minimum-char gate), hybrid deterministic + structured-Gemini `IntentDecision` (24 `IntentType` values), clarification resumption, topic stack, `ExecutionPlanner`, bounded `TurnModelBudget` gateway, `ControlRouter`, and `run_phase2_conversation_turn` orchestrator. |
| `services/whatsapp/capabilities/` | Explicit `CapabilityRegistry` reusing verified KisaanBuddy backend tools (`get_weather`, `get_forecast`, `get_mandi_prices`, `list_schemes`, `search_marketplace`, `search_rental_equipment`, `get_my_bookings`, `diagnose_crop_disease`, `get_agronomy_tool`, `create_support_ticket`) with typed `CapabilityStatus` taxonomy & declarative `business_actions`. |
| `services/whatsapp/knowledge/` | Multilingual BM25 `KnowledgeBase` expansion (`peele patte`, `keeda`, `khad`, `sinchai`, crops) and `EvidenceBundle` distinguishing verified live tools from static ICAR/KB guidance. |
| `services/whatsapp/policies/` | Agricultural poisoning emergency triage (`108` / `112` / `1800-116-117`), banned pesticide refusal (`Endosulfan`, `Monocrotophos`, `Phorate`, etc.), unverified dosage detection, prompt-injection & cross-tenant isolation guards, and capability auth checks. |
| `services/whatsapp/response/` | Grounded multilingual response synthesis (Gemini when configured + deterministic evidence-based fallback), WhatsApp formatting & chunking without number/dosage splitting, and `validate_response()` safety/URL/price guard. |

## 3. Durable Database Schema (`013_whatsapp_v2_phase2_memory`)
All Phase 2 state is normalized cleanly under `whatsapp_conversations.id` (`ondelete="CASCADE"`) and gated by `erasure_generation` and Phase 1 `fencing_token` + optimistic `version` inside `complete_turn_atomically()`:
1. `whatsapp_conversation_memory`
2. `whatsapp_conversation_turns`
3. `whatsapp_conversation_summaries`
4. `whatsapp_ai_session_mappings`
5. `whatsapp_intent_decisions`
6. `whatsapp_capability_executions`
7. `whatsapp_ai_usage_records` (`token_source` separated explicitly into `provider_reported`, `estimated`, or `none`)

## 4. Non-Negotiable Phase 1 & Reality-First Invariants Preserved
- Zero DB write locks held during external AI or weather/mandi HTTP calls (`pg_locks == 0` verified against PostgreSQL 17).
- Zero live Meta Cloud API sends from turn evaluation (`logical_responses` committed atomically to `whatsapp_outbound_jobs`).
- Stale worker fencing & DPDP `erasure_generation` abort Phase 2 memory commits atomically.
- Never fabricates prices, weather, dosages, live rental listings, or definitive photo diagnoses.
