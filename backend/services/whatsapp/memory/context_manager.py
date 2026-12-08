"""Context and working-memory state manager: topic transitions, clarification stacks, entity TTLs."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from services.whatsapp.memory.contracts import (
    MAX_RECENT_TOOL_REFS,
    MAX_TOPIC_STACK_DEPTH,
    EntitySlot,
    PendingClarification,
    ToolResultReference,
    TopicStackFrame,
    WorkingMemory,
)

# Transient slots expire sooner than farmer identity/crop context
ENTITY_TTL_HOURS: Dict[str, int] = {
    "date_ref": 4,
    "forecast_days": 4,
    "market": 24,
    "crop": 24 * 7,
    "state": 24 * 30,
    "district": 24 * 30,
    "location": 24 * 14,
    "soil_type": 24 * 30,
    "growth_stage": 24 * 14,
    "symptom": 24 * 3,
    "scheme_name": 24 * 7,
    "equipment_type": 24 * 3,
    "product_query": 24 * 2,
    "area_acres": 24 * 14,
}


def prune_expired_memory(memory: WorkingMemory, *, now: Optional[datetime] = None) -> WorkingMemory:
    """Remove expired entity slots, pending clarifications, and stale tool references."""
    now = now or datetime.utcnow()
    kept_entities: Dict[str, EntitySlot] = {}
    for k, slot in memory.entities.items():
        if slot.expires_at:
            try:
                if datetime.fromisoformat(slot.expires_at) < now:
                    continue
            except Exception:
                pass
        kept_entities[k] = slot
    memory.entities = kept_entities

    if memory.pending_clarification and memory.pending_clarification.expires_at:
        try:
            if datetime.fromisoformat(memory.pending_clarification.expires_at) < now:
                memory.pending_clarification = None
        except Exception:
            pass

    kept_refs: List[ToolResultReference] = []
    for ref in memory.recent_tool_refs:
        if ref.expires_at:
            try:
                if datetime.fromisoformat(ref.expires_at) < now:
                    continue
            except Exception:
                pass
        kept_refs.append(ref)
    memory.recent_tool_refs = kept_refs[-MAX_RECENT_TOOL_REFS:]
    return memory


def upsert_entities(
    memory: WorkingMemory,
    new_entities: Dict[str, Any],
    *,
    source: str = "user",
    turn_seq: int = 0,
    confidence: float = 0.95,
    now: Optional[datetime] = None,
) -> WorkingMemory:
    """Merge newly extracted entities into working memory with provenance and TTL."""
    now = now or datetime.utcnow()
    for key, val in (new_entities or {}).items():
        if val in (None, "", []):
            continue
        ttl_hours = ENTITY_TTL_HOURS.get(key, 24 * 7)
        expires_at = (now + timedelta(hours=ttl_hours)).isoformat()
        memory.entities[key] = EntitySlot(
            value=val,
            source=source,
            turn_seq=turn_seq,
            confidence=confidence,
            updated_at=now.isoformat(),
            expires_at=expires_at,
        )
    return memory


def push_topic_if_switching(
    memory: WorkingMemory,
    *,
    new_topic: str,
    new_intent: str,
    turn_seq: int,
) -> WorkingMemory:
    """Preserve paused topic & pending clarification on stack when user interrupts with an unrelated topic."""
    if not new_topic:
        return memory
    if memory.active_topic and memory.active_topic != new_topic:
        if memory.pending_clarification or memory.active_goals:
            frame = TopicStackFrame(
                topic=memory.active_topic,
                intent=memory.last_user_intent or memory.active_topic,
                entities=memory.active_entities_dict(),
                pending_clarification=(
                    memory.pending_clarification.to_dict() if memory.pending_clarification else None
                ),
                pushed_at_seq=turn_seq,
            )
            memory.topic_stack.append(frame)
            memory.topic_stack = memory.topic_stack[-MAX_TOPIC_STACK_DEPTH:]
        # Clear pending clarification from the old topic so it does not hijack the new topic
        memory.pending_clarification = None
    memory.active_topic = new_topic
    memory.last_user_intent = new_intent
    return memory


def pop_previous_topic(memory: WorkingMemory) -> Optional[TopicStackFrame]:
    """Return to previously interrupted topic if one is waiting on the stack."""
    if not memory.topic_stack:
        return None
    frame = memory.topic_stack.pop()
    memory.active_topic = frame.topic
    memory.last_user_intent = frame.intent
    if isinstance(frame.pending_clarification, dict):
        memory.pending_clarification = PendingClarification.from_dict(frame.pending_clarification)
    else:
        memory.pending_clarification = None
    return frame


def reset_topic_context(memory: WorkingMemory) -> WorkingMemory:
    """Reset active conversation focus/clarifications when farmer says 'chhodo' / 'new topic' / 'menu'."""
    memory.active_topic = None
    memory.pending_clarification = None
    memory.topic_stack = []
    memory.active_goals = []
    # Retain location & language preference; clear ephemeral query-specific entities
    for ephemeral_key in ("symptom", "date_ref", "product_query", "equipment_type", "scheme_name"):
        memory.entities.pop(ephemeral_key, None)
    return memory


def set_pending_clarification(
    memory: WorkingMemory,
    *,
    question_type: str,
    slot_name: str,
    target_intent: str,
    partial_entities: Optional[Dict[str, Any]] = None,
    prompt_hint: str = "",
    turn_seq: int = 0,
    ttl_hours: int = 6,
) -> WorkingMemory:
    now = datetime.utcnow()
    memory.pending_clarification = PendingClarification(
        question_type=question_type,
        slot_name=slot_name,
        target_intent=target_intent,
        partial_entities=dict(partial_entities or {}),
        prompt_hint=prompt_hint,
        asked_at_seq=turn_seq,
        expires_at=(now + timedelta(hours=ttl_hours)).isoformat(),
    )
    return memory


def record_tool_reference(
    memory: WorkingMemory,
    *,
    tool_name: str,
    status: str,
    summary_text: str,
    entities: Optional[Dict[str, Any]] = None,
    source_url: Optional[str] = None,
    freshness_note: Optional[str] = None,
    payload: Optional[Dict[str, Any]] = None,
    ttl_hours: int = 4,
) -> WorkingMemory:
    now = datetime.utcnow()
    ref = ToolResultReference(
        tool_name=tool_name,
        status=status,
        summary_text=summary_text,
        entities=dict(entities or {}),
        source_url=source_url,
        fetched_at=now.isoformat(),
        expires_at=(now + timedelta(hours=ttl_hours)).isoformat(),
        freshness_note=freshness_note,
        payload=dict(payload or {}),
    )
    memory.recent_tool_refs.append(ref)
    memory.recent_tool_refs = memory.recent_tool_refs[-MAX_RECENT_TOOL_REFS:]
    return memory
