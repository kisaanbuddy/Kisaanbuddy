"""Typed working memory, turn history, summary, and commit contracts for WhatsApp V2 Phase 2."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

MEMORY_SCHEMA_VERSION = 1
MAX_TOPIC_STACK_DEPTH = 4
MAX_RECENT_TOOL_REFS = 6
IST = timezone(timedelta(hours=5, minutes=30))


@dataclass
class EntitySlot:
    value: Any
    source: str = "user"  # user | tool | profile | inferred
    turn_seq: int = 0
    confidence: float = 1.0
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    expires_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "value": self.value,
            "source": self.source,
            "turn_seq": self.turn_seq,
            "confidence": self.confidence,
            "updated_at": self.updated_at,
            "expires_at": self.expires_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EntitySlot":
        return cls(
            value=data.get("value"),
            source=str(data.get("source") or "user"),
            turn_seq=int(data.get("turn_seq") or 0),
            confidence=float(data.get("confidence") if data.get("confidence") is not None else 1.0),
            updated_at=str(data.get("updated_at") or datetime.utcnow().isoformat()),
            expires_at=data.get("expires_at"),
        )


@dataclass
class PendingClarification:
    question_type: str  # crop | location | crop_or_symptom | confirm_tool | general_followup
    slot_name: str
    target_intent: str
    partial_entities: Dict[str, Any] = field(default_factory=dict)
    prompt_hint: str = ""
    asked_at_seq: int = 0
    expires_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "question_type": self.question_type,
            "slot_name": self.slot_name,
            "target_intent": self.target_intent,
            "partial_entities": dict(self.partial_entities),
            "prompt_hint": self.prompt_hint,
            "asked_at_seq": self.asked_at_seq,
            "expires_at": self.expires_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PendingClarification":
        return cls(
            question_type=str(data.get("question_type") or "general_followup"),
            slot_name=str(data.get("slot_name") or ""),
            target_intent=str(data.get("target_intent") or "crop_advice"),
            partial_entities=dict(data.get("partial_entities") or {}),
            prompt_hint=str(data.get("prompt_hint") or ""),
            asked_at_seq=int(data.get("asked_at_seq") or 0),
            expires_at=data.get("expires_at"),
        )


@dataclass
class TopicStackFrame:
    topic: str
    intent: str
    entities: Dict[str, Any] = field(default_factory=dict)
    pending_clarification: Optional[Dict[str, Any]] = None
    pushed_at_seq: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "topic": self.topic,
            "intent": self.intent,
            "entities": dict(self.entities),
            "pending_clarification": self.pending_clarification,
            "pushed_at_seq": self.pushed_at_seq,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TopicStackFrame":
        return cls(
            topic=str(data.get("topic") or "general"),
            intent=str(data.get("intent") or "crop_advice"),
            entities=dict(data.get("entities") or {}),
            pending_clarification=data.get("pending_clarification"),
            pushed_at_seq=int(data.get("pushed_at_seq") or 0),
        )


@dataclass
class ToolResultReference:
    tool_name: str
    status: str
    summary_text: str
    entities: Dict[str, Any] = field(default_factory=dict)
    source_url: Optional[str] = None
    fetched_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    expires_at: Optional[str] = None
    freshness_note: Optional[str] = None
    payload: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tool_name": self.tool_name,
            "status": self.status,
            "summary_text": self.summary_text[:500],
            "entities": dict(self.entities),
            "source_url": self.source_url,
            "fetched_at": self.fetched_at,
            "expires_at": self.expires_at,
            "freshness_note": self.freshness_note,
            "payload": self.payload,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ToolResultReference":
        return cls(
            tool_name=str(data.get("tool_name") or ""),
            status=str(data.get("status") or "UNKNOWN"),
            summary_text=str(data.get("summary_text") or ""),
            entities=dict(data.get("entities") or {}),
            source_url=data.get("source_url"),
            fetched_at=str(data.get("fetched_at") or datetime.utcnow().isoformat()),
            expires_at=data.get("expires_at"),
            freshness_note=data.get("freshness_note"),
            payload=dict(data.get("payload") or {}),
        )


@dataclass
class WorkingMemory:
    schema_version: int = MEMORY_SCHEMA_VERSION
    context_version: int = 1
    erasure_generation: int = 0
    active_topic: Optional[str] = None
    preferred_language: str = "en"
    temporary_language: Optional[str] = None
    entities: Dict[str, EntitySlot] = field(default_factory=dict)
    pending_clarification: Optional[PendingClarification] = None
    topic_stack: List[TopicStackFrame] = field(default_factory=list)
    recent_tool_refs: List[ToolResultReference] = field(default_factory=list)
    active_goals: List[str] = field(default_factory=list)
    last_user_intent: Optional[str] = None
    summary_text: str = ""
    turn_count: int = 0
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def get_entity(self, key: str, *, allow_expired: bool = False) -> Any:
        slot = self.entities.get(key)
        if not slot:
            return None
        if not allow_expired and slot.expires_at:
            try:
                if datetime.fromisoformat(slot.expires_at) < datetime.utcnow():
                    return None
            except Exception:
                pass
        return slot.value

    def active_entities_dict(self) -> Dict[str, Any]:
        now = datetime.utcnow()
        out: Dict[str, Any] = {}
        for k, slot in self.entities.items():
            if slot.expires_at:
                try:
                    if datetime.fromisoformat(slot.expires_at) < now:
                        continue
                except Exception:
                    pass
            if slot.value not in (None, "", []):
                out[k] = slot.value
        return out

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "context_version": self.context_version,
            "erasure_generation": self.erasure_generation,
            "active_topic": self.active_topic,
            "preferred_language": self.preferred_language,
            "temporary_language": self.temporary_language,
            "entities": {k: v.to_dict() for k, v in self.entities.items()},
            "pending_clarification": self.pending_clarification.to_dict() if self.pending_clarification else None,
            "topic_stack": [f.to_dict() for f in self.topic_stack[-MAX_TOPIC_STACK_DEPTH:]],
            "recent_tool_refs": [r.to_dict() for r in self.recent_tool_refs[-MAX_RECENT_TOOL_REFS:]],
            "active_goals": list(self.active_goals[-5:]),
            "last_user_intent": self.last_user_intent,
            "summary_text": self.summary_text,
            "turn_count": self.turn_count,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Optional[Dict[str, Any]], *, fallback_language: str = "en") -> "WorkingMemory":
        if not data or not isinstance(data, dict):
            return cls(preferred_language=fallback_language or "en")
        entities_raw = data.get("entities") or {}
        entities: Dict[str, EntitySlot] = {}
        if isinstance(entities_raw, dict):
            for k, v in entities_raw.items():
                if isinstance(v, dict):
                    entities[str(k)] = EntitySlot.from_dict(v)
                else:
                    entities[str(k)] = EntitySlot(value=v, source="migrated")
        pending_raw = data.get("pending_clarification")
        pending = PendingClarification.from_dict(pending_raw) if isinstance(pending_raw, dict) else None
        stack = [
            TopicStackFrame.from_dict(item)
            for item in (data.get("topic_stack") or [])
            if isinstance(item, dict)
        ][-MAX_TOPIC_STACK_DEPTH:]
        tool_refs = [
            ToolResultReference.from_dict(item)
            for item in (data.get("recent_tool_refs") or [])
            if isinstance(item, dict)
        ][-MAX_RECENT_TOOL_REFS:]
        return cls(
            schema_version=int(data.get("schema_version") or MEMORY_SCHEMA_VERSION),
            context_version=int(data.get("context_version") or 1),
            erasure_generation=int(data.get("erasure_generation") or 0),
            active_topic=data.get("active_topic"),
            preferred_language=str(data.get("preferred_language") or fallback_language or "en"),
            temporary_language=data.get("temporary_language"),
            entities=entities,
            pending_clarification=pending,
            topic_stack=stack,
            recent_tool_refs=tool_refs,
            active_goals=[str(g) for g in (data.get("active_goals") or [])],
            last_user_intent=data.get("last_user_intent"),
            summary_text=str(data.get("summary_text") or ""),
            turn_count=int(data.get("turn_count") or 0),
            updated_at=str(data.get("updated_at") or datetime.utcnow().isoformat()),
        )


@dataclass
class ConversationTurnItem:
    turn_sequence: int
    role: str
    language: str
    content: str
    intent: Optional[str] = None
    entities: Dict[str, Any] = field(default_factory=dict)
    summarized: bool = False


@dataclass
class Phase2MemoryCommit:
    working_memory: WorkingMemory
    new_turns: List[ConversationTurnItem] = field(default_factory=list)
    summary_record: Optional[Dict[str, Any]] = None
    summarized_up_to_seq: Optional[int] = None
    ai_session_mapping: Optional[Dict[str, Any]] = None
    intent_decision: Optional[Dict[str, Any]] = None
    capability_executions: List[Dict[str, Any]] = field(default_factory=list)
    ai_usage_records: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "working_memory": self.working_memory.to_dict(),
            "new_turns": [
                {
                    "turn_sequence": t.turn_sequence,
                    "role": t.role,
                    "language": t.language,
                    "content": t.content,
                    "intent": t.intent,
                    "entities": t.entities,
                    "summarized": t.summarized,
                }
                for t in self.new_turns
            ],
            "summary_record": self.summary_record,
            "summarized_up_to_seq": self.summarized_up_to_seq,
            "ai_session_mapping": self.ai_session_mapping,
            "intent_decision": self.intent_decision,
            "capability_executions": list(self.capability_executions),
            "ai_usage_records": list(self.ai_usage_records),
        }
