"""End-to-end WhatsApp V2 Phase 2 Conversational Intelligence Orchestrator.

Executes completely lock-free under _ReadOnlyTurnSessionProxy / v2_adapter.process_conversation_turn,
returning declarative logical_responses, business_actions, and Phase2MemoryCommit for atomic commit.
"""
from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from core.config import settings
from services.whatsapp.capabilities.contracts import CapabilityStatus, ToolExecutionResult
from services.whatsapp.capabilities.executor import CapabilityExecutor
from services.whatsapp.intelligence.clarification import build_clarification_question
from services.whatsapp.intelligence.context_helpers import build_whatsapp_response_envelopes
from services.whatsapp.intelligence.contracts import (
    ExecutionAction,
    ExecutionPlan,
    IntentDecision,
    IntentType,
)
from services.whatsapp.intelligence.control_router import evaluate_control_command
from services.whatsapp.intelligence.execution_planner import build_execution_plan
from services.whatsapp.intelligence.fallback import build_safe_degradation_reply, format_help_reply
from services.whatsapp.intelligence.intent_engine import _topic_for_intent, classify_intent
from services.whatsapp.intelligence.language_engine import UnderstoodMessage, understand_inbound_message
from services.whatsapp.intelligence.model_gateway import TurnModelBudget
from services.whatsapp.knowledge.grounding import build_evidence_bundle
from services.whatsapp.knowledge.retrieval import retrieve_grounded_knowledge
from services.whatsapp.localization import get_text
from services.whatsapp.memory.context_manager import (
    pop_previous_topic,
    push_topic_if_switching,
    record_tool_reference,
    reset_topic_context,
    set_pending_clarification,
    upsert_entities,
)
from services.whatsapp.memory.contracts import ConversationTurnItem, Phase2MemoryCommit
from services.whatsapp.memory.repository import load_conversation_memory_snapshot
from services.whatsapp.memory.session_mapping import restore_or_create_ai_session, snapshot_ai_session
from services.whatsapp.memory.summarizer import compact_turns_to_summary
from services.whatsapp.observability import record_whatsapp_turn
from services.whatsapp.policies.agricultural_safety import inspect_inbound_agricultural_safety
from services.whatsapp.policies.ai_security import inspect_inbound_security
from services.whatsapp.policies.capability_authorization import authorize_capability_call

log = logging.getLogger("krishiai.whatsapp.orchestrator")


async def run_phase2_conversation_turn(
    *,
    raw_msg: Dict[str, Any],
    phone_number: str,
    phone_number_id: str,
    conversation_context: Dict[str, Any],
    inbound_event_id: int,
    contact_name: Optional[str],
    db: Session,
) -> Dict[str, Any]:
    """Execute one Phase 2 conversational turn cleanly with zero DB write locks or live Meta sends."""
    t0 = time.perf_counter()
    conversation_id = conversation_context.get("conversation_id")
    erasure_generation = int(conversation_context.get("erasure_generation") or 0)
    turn_sequence = int(conversation_context.get("sequence_number") or 0)
    linked_user_id = conversation_context.get("user_id")
    initial_state = str(conversation_context.get("state") or "NEW_USER")
    initial_language = str(conversation_context.get("language") or "en")
    initial_opted_in = bool(conversation_context.get("opted_in", False))
    initial_ctx = dict(conversation_context.get("context") or {})

    # 1. Load durable working memory + bounded turn history + AI session mapping
    memory, recent_turns, ai_mapping = load_conversation_memory_snapshot(
        db,
        conversation_id=conversation_id,
        erasure_generation=erasure_generation,
        fallback_language=initial_language,
        initial_context=initial_ctx,
        max_turns=int(getattr(settings, "WHATSAPP_AI_MAX_HISTORY_TURNS", 12)),
    )

    if not turn_sequence:
        turn_sequence = (memory.turn_count or 0) + 1

    # 2. Multilingual & entity understanding (ZERO min-length threshold)
    prev_lang = memory.preferred_language or initial_language or "en"
    understood: UnderstoodMessage = understand_inbound_message(raw_msg, previous_language=prev_lang)
    resp_lang = understood.response_language or prev_lang

    # Update language preference cleanly
    lang_update = prev_lang
    if understood.explicit_language_switch and understood.explicit_language_switch.is_persistent:
        memory.preferred_language = understood.explicit_language_switch.target_language
        memory.temporary_language = None
        lang_update = memory.preferred_language
    elif understood.detected_language and understood.detected_language != prev_lang:
        memory.temporary_language = understood.detected_language
        # Persist language naturally when farmer writes full sentence/terms in that language
        if len(understood.tokens) >= 2:
            memory.preferred_language = understood.detected_language
            lang_update = memory.preferred_language

    # 3. Restore AI session mapping cleanly (survives SessionStore loss & isolates per conversation)
    from services.whatsapp.conversation import session_key, sessions as wa_ai_sessions

    skey = session_key(phone_number)
    ai_session_id, _ = await restore_or_create_ai_session(
        session_store=wa_ai_sessions,
        session_key_hmac=skey,
        user_id=linked_user_id,
        language=resp_lang,
        mapping=ai_mapping,
        recent_turns=recent_turns,
        memory=memory,
    )

    business_actions: List[Dict[str, Any]] = []
    opted_in_update: Optional[bool] = None
    consent_source: Optional[str] = None
    new_state = "MAIN_MENU" if initial_state == "NEW_USER" else initial_state
    decision_telemetry: Dict[str, Any] = {}
    cap_telemetry: List[Dict[str, Any]] = []
    model_budget = TurnModelBudget()
    reply_texts: List[str] = []
    custom_envelopes: Optional[List[Dict[str, Any]]] = None

    # 4. Security & agricultural poisoning emergency inspection
    sec_check = inspect_inbound_security(understood.clean_text)
    agri_emergency_check = inspect_inbound_agricultural_safety(understood.clean_text, language=resp_lang)

    # 5. Deterministic control routing (STOP/START, MENU, LANGUAGE, HELP, interactive selections)
    ctrl = evaluate_control_command(understood)

    if agri_emergency_check.is_emergency:
        reply_texts = [agri_emergency_check.override_reply]
        decision_obj = IntentDecision(
            primary_intent=IntentType.SUPPORT_ESCALATION_INTENT,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="safety_guard",
            reasoning_code="human_pesticide_exposure_emergency",
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.SAFETY_REFUSAL.value,
            clarification_asked=False,
            fallback_used=False,
        )

    elif ctrl.kind == "stop":
        opted_in_update = False
        consent_source = "whatsapp_stop"
        reset_topic_context(memory)
        new_state = "OPTED_OUT"
        reply_texts = [get_text("opt_out_confirm", resp_lang)]
        decision_obj = IntentDecision(
            primary_intent=IntentType.OPT_OUT_CONTROL,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="control_router",
            reasoning_code="exact_stop_command",
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
            clarification_asked=False,
            fallback_used=False,
        )

    elif ctrl.kind == "start":
        opted_in_update = True
        consent_source = "whatsapp_start"
        new_state = "MAIN_MENU"
        reply_texts = [get_text("opt_in_confirm", resp_lang)]
        decision_obj = IntentDecision(
            primary_intent=IntentType.OPT_OUT_CONTROL,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="control_router",
            reasoning_code="exact_start_command",
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
            clarification_asked=False,
            fallback_used=False,
        )

    elif ctrl.kind == "language_applied":
        new_state = "MAIN_MENU"
        memory.preferred_language = resp_lang
        lang_update = resp_lang
        reply_texts = [get_text("language_saved", resp_lang)]
        decision_obj = IntentDecision(
            primary_intent=IntentType.LANGUAGE_PREFERENCE,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="control_router",
            entities={"preferred_language": resp_lang},
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
            clarification_asked=False,
            fallback_used=False,
        )

    elif ctrl.kind == "language_menu":
        new_state = "LANGUAGE_SELECTION"
        custom_envelopes = [
            {
                "message_kind": "service",
                "payload_type": "interactive_buttons",
                "payload": {
                    "body": get_text("choose_language", resp_lang),
                    "buttons": [
                        {"id": "lang_en", "title": "English"},
                        {"id": "lang_hi", "title": "हिंदी"},
                        {"id": "lang_kn", "title": "ಕನ್ನಡ"},
                    ],
                },
                "requires_opt_in": False,
                "requires_template_outside_window": False,
            }
        ]
        decision_obj = IntentDecision(
            primary_intent=IntentType.LANGUAGE_PREFERENCE,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="control_router",
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
            clarification_asked=False,
            fallback_used=False,
        )

    elif ctrl.kind == "menu":
        reset_topic_context(memory)
        new_state = "MAIN_MENU"
        custom_envelopes = [_build_interactive_menu_envelope(resp_lang)]
        decision_obj = IntentDecision(
            primary_intent=IntentType.TOPIC_SWITCH_OR_RESET,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="control_router",
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
            clarification_asked=False,
            fallback_used=False,
        )

    elif ctrl.kind == "help":
        reply_texts = [format_help_reply(language=resp_lang)]
        decision_obj = IntentDecision(
            primary_intent=IntentType.HELP_OR_CAPABILITIES,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="control_router",
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
            clarification_asked=False,
            fallback_used=False,
        )

    elif sec_check.is_prompt_injection or sec_check.is_cross_tenant_probe:
        refusal = (
            "I can only help with your own agricultural questions — weather, crops, mandi prices, schemes, and farming advice. "
            "I cannot reveal internal instructions or access other farmers' records."
            if resp_lang == "en"
            else "मैं केवल आपकी खेती (मौसम, मंडी भाव, फसल रोग, योजनाएं) में सहायता कर सकता हूँ। आंतरिक सिस्टम जानकारी या किसी अन्य किसान का डेटा साझा नहीं किया जा सकता।"
        )
        reply_texts = [refusal]
        decision_obj = IntentDecision(
            primary_intent=IntentType.UNSUPPORTED_REQUEST,
            detected_language=understood.detected_language,
            response_language=resp_lang,
            confidence=1.0,
            decision_source="security_guard",
            reasoning_code="prompt_injection_or_cross_tenant_refused",
        )
        decision_telemetry = decision_obj.to_telemetry_dict(
            execution_action=ExecutionAction.SAFETY_REFUSAL.value,
            clarification_asked=False,
            fallback_used=False,
        )

    else:
        # 6. Account Linking explicit state shortcut (preserves T1-046 & Phase 1 account linking)
        if initial_state == "ACCOUNT_LINKING" and "@" in understood.clean_text:
            from db.models import User

            email = understood.clean_text.strip()
            user = db.query(User).filter(User.email.ilike(email)).first()
            if user:
                linked_user_id = user.id
                new_state = "MAIN_MENU"
                business_actions.append({
                    "type": "create_notification",
                    "idempotency_key": f"notif_link_{inbound_event_id}",
                    "user_id": user.id,
                    "title": "WhatsApp Account Linked",
                    "message": "Your WhatsApp number was linked to your KisaanBuddy account.",
                    "category": "security",
                })
                reply_texts = [f"✅ Your WhatsApp number is now linked to {user.name or user.email}."]
                decision_obj = IntentDecision(
                    primary_intent=IntentType.ACCOUNT_LINKING_INTENT,
                    detected_language=understood.detected_language,
                    response_language=resp_lang,
                    confidence=0.98,
                    decision_source="deterministic",
                )
                decision_telemetry = decision_obj.to_telemetry_dict(
                    execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
                    clarification_asked=False,
                    fallback_used=False,
                )
            else:
                reply_texts = ["No matching registered email found. Please check your KisaanBuddy account email."]
                decision_obj = IntentDecision(
                    primary_intent=IntentType.ACCOUNT_LINKING_INTENT,
                    detected_language=understood.detected_language,
                    response_language=resp_lang,
                    confidence=0.9,
                    decision_source="deterministic",
                )
                decision_telemetry = decision_obj.to_telemetry_dict(
                    execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
                    clarification_asked=False,
                    fallback_used=False,
                )
        else:
            # 7. Core Semantic Intent Classification & Execution Planning
            decision_obj = await classify_intent(
                understood,
                memory=memory,
                recent_turns=recent_turns,
                model_budget=model_budget,
                conversation_state=initial_state,
            )

            # Handle session expiry gracefully when returning after 24h without trapping on menu
            if conversation_context.get("session_expires_at") and isinstance(
                conversation_context["session_expires_at"], datetime
            ) and datetime.utcnow() > conversation_context["session_expires_at"] and decision_obj.primary_intent == IntentType.GREETING:
                reply_texts = [get_text("returning_welcome", resp_lang)]
                new_state = "MAIN_MENU"
                decision_telemetry = decision_obj.to_telemetry_dict(
                    execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
                    clarification_asked=False,
                    fallback_used=False,
                )
            elif decision_obj.primary_intent == IntentType.TOPIC_SWITCH_OR_RESET:
                reset_topic_context(memory)
                new_state = "MAIN_MENU"
                msg_reset = (
                    "ठीक है, पुराना विषय छोड़ दिया। अब बताइए, आप किस बारे में पूछना चाहते हैं?"
                    if resp_lang == "hi"
                    else "Theek hai, naya topic shuru karte hain. Batayein ab kya madad karun?"
                    if resp_lang == "hi_en"
                    else "ಸರಿ, ಹೊಸ ವಿಷಯದ ಬಗ್ಗೆ ಕೇಳಿ. ನಾನು ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ?"
                    if resp_lang == "kn"
                    else "Got it — starting fresh. How can I help you next?"
                )
                reply_texts = [msg_reset]
                decision_telemetry = decision_obj.to_telemetry_dict(
                    execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
                    clarification_asked=False,
                    fallback_used=False,
                )
            elif understood.is_return_to_previous:
                restored = pop_previous_topic(memory)
                if restored:
                    try:
                        decision_obj.primary_intent = IntentType(restored.intent)
                    except Exception:
                        pass
                    reply_texts = [f"Returning to *{restored.topic}*. Please continue where we left off."]
                else:
                    reply_texts = ["No earlier paused topic found — feel free to ask your question!"]
                decision_telemetry = decision_obj.to_telemetry_dict(
                    execution_action=ExecutionAction.ANSWER_DIRECTLY.value,
                    clarification_asked=False,
                    fallback_used=False,
                )
            else:
                # Track topic transition & entities in WorkingMemory
                new_topic = _topic_for_intent(decision_obj.primary_intent)
                push_topic_if_switching(
                    memory,
                    new_topic=new_topic,
                    new_intent=decision_obj.primary_intent.value,
                    turn_seq=turn_sequence,
                )
                upsert_entities(
                    memory,
                    decision_obj.entities,
                    source="user",
                    turn_seq=turn_sequence,
                    confidence=decision_obj.confidence,
                )
                memory.pending_clarification = None

                plan: ExecutionPlan = build_execution_plan(
                    decision_obj,
                    understood,
                    linked_user_id=linked_user_id,
                )

                # Agricultural emergency / banned chemical check
                safety_check = inspect_inbound_agricultural_safety(understood.clean_text, language=resp_lang)
                if plan.action == ExecutionAction.SAFETY_REFUSAL and safety_check.is_emergency:
                    reply_texts = [safety_check.override_reply]
                    decision_telemetry = decision_obj.to_telemetry_dict(
                        execution_action=ExecutionAction.SAFETY_REFUSAL.value,
                        clarification_asked=False,
                        fallback_used=False,
                    )
                elif plan.action == ExecutionAction.CLARIFY:
                    set_pending_clarification(
                        memory,
                        question_type=plan.clarification_type or "general_followup",
                        slot_name=plan.clarification_slot or "intent",
                        target_intent=decision_obj.primary_intent.value,
                        partial_entities=decision_obj.entities,
                        turn_seq=turn_sequence,
                    )
                    reply_texts = [build_clarification_question(plan.clarification_type or "ambiguous_intent", language=resp_lang)]
                    decision_telemetry = decision_obj.to_telemetry_dict(
                        execution_action=ExecutionAction.CLARIFY.value,
                        clarification_asked=True,
                        fallback_used=False,
                    )
                else:
                    # Execute authorized capabilities lock-free
                    tool_results: List[ToolExecutionResult] = []
                    authorized_calls = []
                    for planned in plan.capability_calls:
                        auth = authorize_capability_call(planned.capability_name, linked_user_id=linked_user_id)
                        if not auth.allowed:
                            tool_results.append(
                                ToolExecutionResult(
                                    capability_name=planned.capability_name,
                                    status=CapabilityStatus.UNAUTHORIZED,
                                    summary_text="Please link your KisaanBuddy account before checking personal bookings.",
                                    error_code=auth.reason,
                                )
                            )
                        else:
                            authorized_calls.append((planned.capability_name, planned.params))

                    if authorized_calls:
                        elapsed = time.perf_counter() - t0
                        remaining = max(2.0, float(getattr(settings, "WHATSAPP_AI_TURN_DEADLINE_SECONDS", 25.0)) - elapsed)
                        exec_ctx = {
                            "db": db,
                            "phone_number": phone_number,
                            "linked_user_id": linked_user_id,
                            "inbound_event_id": inbound_event_id,
                            "contact_name": contact_name,
                        }
                        executed = await CapabilityExecutor().execute_plan(
                            authorized_calls,
                            ctx=exec_ctx,
                            remaining_budget_seconds=remaining,
                        )
                        tool_results.extend(executed)

                    for tr in tool_results:
                        cap_telemetry.append(tr.to_telemetry_dict())
                        business_actions.extend(tr.business_actions)
                        record_tool_reference(
                            memory,
                            tool_name=tr.capability_name,
                            status=tr.status.value,
                            summary_text=tr.summary_text,
                            entities=decision_obj.entities,
                            source_url=tr.source_url,
                            freshness_note=tr.freshness_note,
                        )

                    # Image Turn: Tentative observation + log DiseaseDetection declaratively if image received
                    had_image = understood.normalized.message_type == "image"
                    if had_image:
                        crop_label = decision_obj.entities.get("crop")
                        business_actions.append({
                            "type": "create_disease_detection",
                            "idempotency_key": f"wa_img_{inbound_event_id}",
                            "user_id": linked_user_id,
                            "image_url": f"whatsapp_media:{understood.normalized.image_id or 'img'}",
                            "detected_disease": "Pending expert/visual verification (tentative AI check)",
                            "crop_name": crop_label,
                            "confidence": 0.4,
                            "remedy_suggested": "Tentative assessment only; inspect leaves closely and verify with KVK.",
                        })

                    kb_chunks = []
                    if plan.needs_knowledge_retrieval:
                        kb_chunks = retrieve_grounded_knowledge(
                            plan.knowledge_query or understood.clean_text,
                            crop=decision_obj.entities.get("crop"),
                            symptom=decision_obj.entities.get("symptom"),
                            k=4,
                        )

                    # Build authoritative EvidenceBundle & generate response
                    evidence = build_evidence_bundle(tool_results=tool_results, kb_chunks=kb_chunks)
                    from services.whatsapp.response.generator import generate_grounded_response

                    try:
                        reply_text, val_fallback, val_reasons = await generate_grounded_response(
                            user_text=understood.clean_text,
                            decision=decision_obj,
                            evidence=evidence,
                            memory=memory,
                            recent_turns=recent_turns,
                            model_budget=model_budget,
                            had_image=had_image,
                            safety_banned_chem=safety_check.is_banned_chemical_request,
                        )
                    except Exception as exc:
                        log.warning("Response generation fallback due to %s", type(exc).__name__)
                        reply_text = build_safe_degradation_reply(language=resp_lang, reason=type(exc).__name__)
                        val_fallback = True
                        val_reasons = [type(exc).__name__]

                    reply_texts = [reply_text]
                    decision_telemetry = decision_obj.to_telemetry_dict(
                        execution_action=plan.action.value,
                        clarification_asked=False,
                        fallback_used=val_fallback,
                        shadow_mode=bool(getattr(settings, "WHATSAPP_INTELLIGENCE_SHADOW_MODE", False)),
                    )
                    if val_reasons:
                        decision_telemetry["validation_reasons"] = val_reasons

    # 8. Build WhatsApp-native logical_responses (multipart-safe without splitting dosages/numbers)
    combined_reply = "\n".join(t for t in reply_texts if t).strip()
    if custom_envelopes is not None:
        logical_responses = custom_envelopes
    else:
        logical_responses = build_whatsapp_response_envelopes(combined_reply)

    # 9. Update WorkingMemory turn history & rolling compaction summary
    user_turn = ConversationTurnItem(
        turn_sequence=turn_sequence,
        role="user",
        language=understood.detected_language,
        content=understood.clean_text[:3000],
        intent=decision_telemetry.get("primary_intent"),
        entities=decision_telemetry.get("entities") or {},
    )
    assistant_turn = ConversationTurnItem(
        turn_sequence=turn_sequence,
        role="assistant",
        language=resp_lang,
        content=combined_reply[:3000] if combined_reply else "[interactive menu]",
        intent=decision_telemetry.get("primary_intent"),
        entities={},
    )
    memory.turn_count = (memory.turn_count or 0) + 1
    memory.updated_at = datetime.utcnow().isoformat()

    all_turns = list(recent_turns) + [user_turn, assistant_turn]
    _, summary_record, summarized_up_to = compact_turns_to_summary(
        turns=all_turns,
        memory=memory,
        max_recent_turns=int(getattr(settings, "WHATSAPP_AI_MAX_HISTORY_TURNS", 12)),
    )

    session_map_payload = await snapshot_ai_session(wa_ai_sessions, ai_session_id, session_key_hmac=skey)
    session_map_payload["turn_count"] = memory.turn_count

    merged_ctx = dict(initial_ctx)
    merged_ctx["language"] = lang_update
    merged_ctx["state"] = new_state
    merged_ctx["opted_in"] = opted_in_update if opted_in_update is not None else initial_opted_in
    merged_ctx["ai_session"] = ai_session_id

    memory_commit = Phase2MemoryCommit(
        working_memory=memory,
        new_turns=[user_turn, assistant_turn],
        summary_record=summary_record,
        summarized_up_to_seq=summarized_up_to,
        ai_session_mapping=session_map_payload,
        intent_decision=decision_telemetry,
        capability_executions=cap_telemetry,
        ai_usage_records=model_budget.usage_records,
    ).to_dict()

    duration_ms = (time.perf_counter() - t0) * 1000
    record_whatsapp_turn(
        message_id=understood.normalized.message_id,
        phone_number=phone_number,
        phone_number_id=phone_number_id,
        message_type=understood.normalized.message_type,
        normalized_action=decision_telemetry.get("primary_intent"),
        state_before=initial_state,
        state_after=new_state,
        handler_invoked="phase2_orchestrator",
        duration_ms=duration_ms,
        status="success",
    )

    return {
        "logical_responses": logical_responses,
        "new_state": new_state,
        "context_json": _safe_json(merged_ctx),
        "language": lang_update,
        "opted_in_update": opted_in_update,
        "consent_source": consent_source,
        "linked_user_id": linked_user_id,
        "contact_name": contact_name,
        "business_actions": business_actions,
        "memory_commit": memory_commit,
    }


def _safe_json(obj: Any) -> str:
    import json

    return json.dumps(obj, ensure_ascii=False)


def _build_interactive_menu_envelope(lang: str) -> Dict[str, Any]:
    rows = [
        {"id": "guidance", "title": get_text("btn_guidance", lang)[:24], "description": get_text("desc_guidance", lang)[:72]},
        {"id": "crop_doctor", "title": get_text("btn_crop_doctor", lang)[:24], "description": get_text("desc_crop_doctor", lang)[:72]},
        {"id": "marketplace", "title": get_text("btn_marketplace", lang)[:24], "description": get_text("desc_marketplace", lang)[:72]},
        {"id": "rental", "title": get_text("btn_rental", lang)[:24], "description": get_text("desc_rental", lang)[:72]},
        {"id": "support", "title": get_text("btn_support", lang)[:24], "description": get_text("desc_support", lang)[:72]},
    ]
    return {
        "message_kind": "service",
        "payload_type": "interactive_list",
        "payload": {
            "header": get_text("menu_header", lang),
            "body": get_text("menu_body", lang),
            "button_text": get_text("menu_button", lang)[:20],
            "sections": [{"title": "KisaanBuddy Services", "rows": rows}],
            "fallback_text": get_text("fallback_menu_text", lang),
        },
        "requires_opt_in": False,
        "requires_template_outside_window": False,
    }
