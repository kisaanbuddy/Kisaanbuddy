"""Durable PostgreSQL/SQLite + Redis repository for WhatsApp V2 Phase 2 memory."""
from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from db.models import (
    WhatsAppAISessionMapping,
    WhatsAppAIUsageRecord,
    WhatsAppCapabilityExecution,
    WhatsAppConversation,
    WhatsAppConversationMemory,
    WhatsAppConversationSummary,
    WhatsAppConversationTurn,
    WhatsAppInboundEvent,
    WhatsAppIntentDecision,
)
from services.whatsapp.memory.context_manager import prune_expired_memory
from services.whatsapp.memory.contracts import (
    ConversationTurnItem,
    Phase2MemoryCommit,
    WorkingMemory,
)

log = logging.getLogger("krishiai.whatsapp.memory")


def _redis_memory_key(conversation_id: int, erasure_generation: int) -> str:
    return f"wa:v2:mem:{conversation_id}:eg{erasure_generation}"


def _try_get_redis():
    try:
        from services.whatsapp.state_machine import _get_redis
        return _get_redis()
    except Exception:
        return None


async def cache_working_memory_redis(
    conversation_id: Optional[int],
    erasure_generation: int,
    memory: WorkingMemory,
    *,
    ttl_seconds: int = 86400,
) -> None:
    if not conversation_id:
        return
    r = _try_get_redis()
    if r is None:
        return
    try:
        key = _redis_memory_key(conversation_id, erasure_generation)
        await r.setex(key, ttl_seconds, json.dumps(memory.to_dict(), ensure_ascii=False))
    except Exception:
        pass


async def invalidate_working_memory_redis(conversation_id: Optional[int], max_erasure_gen: int = 10) -> None:
    if not conversation_id:
        return
    r = _try_get_redis()
    if r is None:
        return
    try:
        keys = [_redis_memory_key(conversation_id, g) for g in range(max(1, max_erasure_gen + 2))]
        await r.delete(*keys)
    except Exception:
        pass


def load_conversation_memory_snapshot(
    db: Session,
    *,
    conversation_id: Optional[int],
    erasure_generation: int = 0,
    fallback_language: str = "en",
    initial_context: Optional[Dict[str, Any]] = None,
    max_turns: int = 12,
) -> Tuple[WorkingMemory, List[ConversationTurnItem], Optional[Dict[str, Any]]]:
    """Read durable working memory, recent turns, and AI session mapping with zero DB write locks."""
    if not conversation_id:
        mem = WorkingMemory(
            preferred_language=fallback_language or "en",
            erasure_generation=erasure_generation,
        )
        # Hydrate minimal location/crop if already in initial_context
        if isinstance(initial_context, dict):
            saved = initial_context.get("working_memory")
            if isinstance(saved, dict) and int(saved.get("erasure_generation") or 0) == erasure_generation:
                mem = WorkingMemory.from_dict(saved, fallback_language=fallback_language)
        return prune_expired_memory(mem), [], None

    mem_row = (
        db.query(WhatsAppConversationMemory)
        .filter(WhatsAppConversationMemory.conversation_id == conversation_id)
        .first()
    )
    if mem_row and int(mem_row.erasure_generation or 0) == erasure_generation:
        try:
            raw = json.loads(mem_row.memory_json or "{}")
        except Exception:
            raw = {}
        memory = WorkingMemory.from_dict(raw, fallback_language=fallback_language)
        memory.context_version = int(mem_row.context_version or memory.context_version or 1)
        memory.erasure_generation = erasure_generation
        if mem_row.preferred_language:
            memory.preferred_language = mem_row.preferred_language
    else:
        memory = WorkingMemory(
            preferred_language=fallback_language or "en",
            erasure_generation=erasure_generation,
        )

    latest_summary = (
        db.query(WhatsAppConversationSummary)
        .filter(
            WhatsAppConversationSummary.conversation_id == conversation_id,
            WhatsAppConversationSummary.erasure_generation == erasure_generation,
        )
        .order_by(WhatsAppConversationSummary.end_seq.desc())
        .first()
    )
    if latest_summary and latest_summary.summary_text:
        memory.summary_text = latest_summary.summary_text

    turn_rows = (
        db.query(WhatsAppConversationTurn)
        .filter(
            WhatsAppConversationTurn.conversation_id == conversation_id,
            WhatsAppConversationTurn.erasure_generation == erasure_generation,
        )
        .order_by(WhatsAppConversationTurn.turn_sequence.desc(), WhatsAppConversationTurn.id.desc())
        .limit(max(2, max_turns * 2))
        .all()
    )
    turns: List[ConversationTurnItem] = []
    for tr in reversed(turn_rows):
        try:
            ents = json.loads(tr.entities_json or "{}")
        except Exception:
            ents = {}
        turns.append(
            ConversationTurnItem(
                turn_sequence=int(tr.turn_sequence),
                role=tr.role,
                language=tr.language,
                content=tr.content,
                intent=tr.intent,
                entities=ents if isinstance(ents, dict) else {},
                summarized=bool(tr.summarized),
            )
        )

    mapping_row = (
        db.query(WhatsAppAISessionMapping)
        .filter(
            WhatsAppAISessionMapping.conversation_id == conversation_id,
            WhatsAppAISessionMapping.erasure_generation == erasure_generation,
        )
        .first()
    )
    mapping_dict: Optional[Dict[str, Any]] = None
    if mapping_row:
        try:
            snap = json.loads(mapping_row.session_snapshot_json or "{}")
        except Exception:
            snap = {}
        mapping_dict = {
            "session_key_hmac": mapping_row.session_key_hmac,
            "ai_session_id": mapping_row.ai_session_id,
            "turn_count": int(mapping_row.turn_count or 0),
            "snapshot": snap if isinstance(snap, dict) else {},
        }

    return prune_expired_memory(memory), turns, mapping_dict


def apply_memory_commit_in_tx(
    db: Session,
    *,
    conv: WhatsAppConversation,
    inbound: WhatsAppInboundEvent,
    commit_payload: Optional[Dict[str, Any]],
    now: Optional[datetime] = None,
) -> None:
    """Persist Phase 2 memory, turns, summary, session mapping, decision, capabilities & usage inside atomic turn TX."""
    if not commit_payload or not isinstance(commit_payload, dict):
        return
    now = now or datetime.utcnow()
    erasure_gen = int(conv.erasure_generation or 0)

    # 1. Working Memory upsert
    wm_dict = commit_payload.get("working_memory")
    if isinstance(wm_dict, dict):
        wm_dict["erasure_generation"] = erasure_gen
        mem_row = (
            db.query(WhatsAppConversationMemory)
            .filter(WhatsAppConversationMemory.conversation_id == conv.id)
            .first()
        )
        next_ctx_ver = int((mem_row.context_version if mem_row else 0) or 0) + 1
        wm_dict["context_version"] = next_ctx_ver
        serialized_wm = json.dumps(wm_dict, ensure_ascii=False)
        entities_str = json.dumps(wm_dict.get("entities") or {}, ensure_ascii=False)
        pending_str = (
            json.dumps(wm_dict["pending_clarification"], ensure_ascii=False)
            if wm_dict.get("pending_clarification")
            else None
        )
        stack_str = json.dumps(wm_dict.get("topic_stack") or [], ensure_ascii=False)
        tool_refs_str = json.dumps(wm_dict.get("recent_tool_refs") or [], ensure_ascii=False)
        goals_str = json.dumps(wm_dict.get("active_goals") or [], ensure_ascii=False)
        pref_lang = str(wm_dict.get("preferred_language") or conv.language or "en")[:16]
        temp_lang = wm_dict.get("temporary_language")
        if mem_row is None:
            mem_row = WhatsAppConversationMemory(
                conversation_id=conv.id,
                schema_version=int(wm_dict.get("schema_version") or 1),
                context_version=next_ctx_ver,
                erasure_generation=erasure_gen,
                active_topic=wm_dict.get("active_topic"),
                preferred_language=pref_lang,
                temporary_language=temp_lang,
                entities_json=entities_str,
                pending_clarification_json=pending_str,
                topic_stack_json=stack_str,
                recent_tool_refs_json=tool_refs_str,
                active_goals_json=goals_str,
                last_user_intent=wm_dict.get("last_user_intent"),
                memory_json=serialized_wm,
                created_at=now,
                updated_at=now,
            )
            db.add(mem_row)
        else:
            mem_row.schema_version = int(wm_dict.get("schema_version") or 1)
            mem_row.context_version = next_ctx_ver
            mem_row.erasure_generation = erasure_gen
            mem_row.active_topic = wm_dict.get("active_topic")
            mem_row.preferred_language = pref_lang
            mem_row.temporary_language = temp_lang
            mem_row.entities_json = entities_str
            mem_row.pending_clarification_json = pending_str
            mem_row.topic_stack_json = stack_str
            mem_row.recent_tool_refs_json = tool_refs_str
            mem_row.active_goals_json = goals_str
            mem_row.last_user_intent = wm_dict.get("last_user_intent")
            mem_row.memory_json = serialized_wm
            mem_row.updated_at = now

    # 2. Turns upsert (idempotent per conversation_id + turn_sequence + role)
    for t in commit_payload.get("new_turns") or []:
        if not isinstance(t, dict):
            continue
        seq = int(t.get("turn_sequence") or inbound.sequence_number or 0)
        role = str(t.get("role") or "user")[:20]
        exists = (
            db.query(WhatsAppConversationTurn)
            .filter(
                WhatsAppConversationTurn.conversation_id == conv.id,
                WhatsAppConversationTurn.turn_sequence == seq,
                WhatsAppConversationTurn.role == role,
            )
            .first()
        )
        if exists is None:
            db.add(
                WhatsAppConversationTurn(
                    conversation_id=conv.id,
                    inbound_event_id=inbound.id,
                    turn_sequence=seq,
                    erasure_generation=erasure_gen,
                    role=role,
                    language=str(t.get("language") or "en")[:16],
                    content=str(t.get("content") or "")[:4000],
                    intent=t.get("intent"),
                    entities_json=json.dumps(t.get("entities") or {}, ensure_ascii=False),
                    summarized=bool(t.get("summarized", False)),
                    created_at=now,
                )
            )
        else:
            exists.erasure_generation = erasure_gen
            exists.content = str(t.get("content") or "")[:4000]
            exists.language = str(t.get("language") or "en")[:16]
            exists.intent = t.get("intent")
            exists.entities_json = json.dumps(t.get("entities") or {}, ensure_ascii=False)

    # 3. Rolling compaction summary
    summarized_up_to = commit_payload.get("summarized_up_to_seq")
    if summarized_up_to is not None:
        db.query(WhatsAppConversationTurn).filter(
            WhatsAppConversationTurn.conversation_id == conv.id,
            WhatsAppConversationTurn.turn_sequence <= int(summarized_up_to),
        ).update({"summarized": True})

    summary_rec = commit_payload.get("summary_record")
    if isinstance(summary_rec, dict) and summary_rec.get("summary_text"):
        db.add(
            WhatsAppConversationSummary(
                conversation_id=conv.id,
                erasure_generation=erasure_gen,
                start_seq=int(summary_rec.get("start_seq") or 1),
                end_seq=int(summary_rec.get("end_seq") or inbound.sequence_number),
                summary_text=str(summary_rec["summary_text"])[:4000],
                retained_facts_json=json.dumps(summary_rec.get("retained_facts") or {}, ensure_ascii=False),
                created_at=now,
            )
        )

    # 4. AI Session Mapping upsert
    mapping = commit_payload.get("ai_session_mapping")
    if isinstance(mapping, dict) and mapping.get("ai_session_id"):
        m_row = (
            db.query(WhatsAppAISessionMapping)
            .filter(WhatsAppAISessionMapping.conversation_id == conv.id)
            .first()
        )
        snap_str = json.dumps(mapping.get("snapshot") or {}, ensure_ascii=False)
        if m_row is None:
            db.add(
                WhatsAppAISessionMapping(
                    conversation_id=conv.id,
                    session_key_hmac=str(mapping.get("session_key_hmac") or "")[:128],
                    ai_session_id=str(mapping.get("ai_session_id"))[:128],
                    erasure_generation=erasure_gen,
                    session_snapshot_json=snap_str,
                    turn_count=int(mapping.get("turn_count") or 0),
                    created_at=now,
                    updated_at=now,
                )
            )
        else:
            m_row.session_key_hmac = str(mapping.get("session_key_hmac") or m_row.session_key_hmac)[:128]
            m_row.ai_session_id = str(mapping.get("ai_session_id"))[:128]
            m_row.erasure_generation = erasure_gen
            m_row.session_snapshot_json = snap_str
            m_row.turn_count = int(mapping.get("turn_count") or m_row.turn_count or 0)
            m_row.updated_at = now

    # 5. Structured Intent Decision trace (unique per inbound_event_id)
    dec = commit_payload.get("intent_decision")
    if isinstance(dec, dict) and dec.get("primary_intent"):
        existing_dec = (
            db.query(WhatsAppIntentDecision)
            .filter(WhatsAppIntentDecision.inbound_event_id == inbound.id)
            .first()
        )
        if existing_dec is None:
            db.add(
                WhatsAppIntentDecision(
                    conversation_id=conv.id,
                    inbound_event_id=inbound.id,
                    erasure_generation=erasure_gen,
                    primary_intent=str(dec["primary_intent"])[:64],
                    secondary_intents_json=json.dumps(dec.get("secondary_intents") or [], ensure_ascii=False),
                    detected_language=str(dec.get("detected_language") or "en")[:16],
                    response_language=str(dec.get("response_language") or "en")[:16],
                    confidence=float(dec.get("confidence") or 0.0),
                    decision_source=str(dec.get("decision_source") or "hybrid")[:40],
                    execution_action=str(dec.get("execution_action") or "answer_directly")[:40],
                    entities_json=json.dumps(dec.get("entities") or {}, ensure_ascii=False),
                    used_context=bool(dec.get("used_context", False)),
                    clarification_asked=bool(dec.get("clarification_asked", False)),
                    fallback_used=bool(dec.get("fallback_used", False)),
                    shadow_mode=bool(dec.get("shadow_mode", False)),
                    created_at=now,
                )
            )

    # 6. Capability executions & AI usage records
    for cap in commit_payload.get("capability_executions") or []:
        if not isinstance(cap, dict) or not cap.get("capability_name"):
            continue
        db.add(
            WhatsAppCapabilityExecution(
                conversation_id=conv.id,
                inbound_event_id=inbound.id,
                erasure_generation=erasure_gen,
                capability_name=str(cap["capability_name"])[:80],
                status=str(cap.get("status") or "UNKNOWN")[:32],
                source_url=(str(cap["source_url"])[:300] if cap.get("source_url") else None),
                duration_ms=float(cap.get("duration_ms") or 0.0),
                freshness_note=(str(cap["freshness_note"])[:200] if cap.get("freshness_note") else None),
                error_code=(str(cap["error_code"])[:80] if cap.get("error_code") else None),
                created_at=now,
            )
        )

    for usage in commit_payload.get("ai_usage_records") or []:
        if not isinstance(usage, dict):
            continue
        db.add(
            WhatsAppAIUsageRecord(
                conversation_id=conv.id,
                inbound_event_id=inbound.id,
                feature=str(usage.get("feature") or "whatsapp_v2")[:80],
                model=str(usage.get("model") or "deterministic")[:80],
                token_source=str(usage.get("token_source") or "none")[:32],
                prompt_tokens=int(usage.get("prompt_tokens") or 0),
                output_tokens=int(usage.get("output_tokens") or 0),
                total_tokens=int(usage.get("total_tokens") or 0),
                latency_ms=float(usage.get("latency_ms") or 0.0),
                status=str(usage.get("status") or "ok")[:32],
                created_at=now,
            )
        )


def purge_conversation_memory_in_tx(db: Session, *, conversation_ids: List[int]) -> Dict[str, int]:
    """Delete all Phase 2 memory, transcript, mapping, decision, capability, and AI usage rows for erased users."""
    if not conversation_ids:
        return {"memory_rows": 0, "turn_rows": 0}
    mem_deleted = (
        db.query(WhatsAppConversationMemory)
        .filter(WhatsAppConversationMemory.conversation_id.in_(conversation_ids))
        .delete(synchronize_session=False)
    )
    turns_deleted = (
        db.query(WhatsAppConversationTurn)
        .filter(WhatsAppConversationTurn.conversation_id.in_(conversation_ids))
        .delete(synchronize_session=False)
    )
    db.query(WhatsAppConversationSummary).filter(
        WhatsAppConversationSummary.conversation_id.in_(conversation_ids)
    ).delete(synchronize_session=False)
    db.query(WhatsAppAISessionMapping).filter(
        WhatsAppAISessionMapping.conversation_id.in_(conversation_ids)
    ).delete(synchronize_session=False)
    db.query(WhatsAppIntentDecision).filter(
        WhatsAppIntentDecision.conversation_id.in_(conversation_ids)
    ).delete(synchronize_session=False)
    db.query(WhatsAppCapabilityExecution).filter(
        WhatsAppCapabilityExecution.conversation_id.in_(conversation_ids)
    ).delete(synchronize_session=False)
    db.query(WhatsAppAIUsageRecord).filter(
        WhatsAppAIUsageRecord.conversation_id.in_(conversation_ids)
    ).delete(synchronize_session=False)
    return {"memory_rows": int(mem_deleted or 0), "turn_rows": int(turns_deleted or 0)}
