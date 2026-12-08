"""Bridge durable WhatsApp AI session state with services/chat/memory SessionStore."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from schemas.chatbot import Message, SessionState
from services.whatsapp.memory.contracts import ConversationTurnItem, WorkingMemory


async def restore_or_create_ai_session(
    *,
    session_store: Any,
    session_key_hmac: str,
    user_id: Optional[int],
    language: str,
    mapping: Optional[Dict[str, Any]],
    recent_turns: List[ConversationTurnItem],
    memory: WorkingMemory,
) -> tuple[str, Dict[str, Any]]:
    """Restore existing ChatOrchestrator session or reconstruct it cleanly after restart/eviction."""
    ai_session_id = (mapping or {}).get("ai_session_id") or f"{session_key_hmac}_{uuid.uuid4().hex[:8]}"
    try:
        existing = await session_store.get(ai_session_id) if hasattr(session_store, "get") else None
    except KeyError:
        existing = None

    # Enforce strict user/session ownership boundary if in-memory session belongs to another key
    if existing is not None and getattr(existing, "user_id", None) not in (None, user_id):
        ai_session_id = f"{session_key_hmac}_{uuid.uuid4().hex[:8]}"
        existing = None

    if existing is None:
        now = datetime.now(timezone.utc)
        valid_lang = language if language in ("auto", "en", "hi", "kn", "bn", "mr", "te", "ta", "gu", "pa", "ml", "hi_en", "bho", "mai", "or") else "en"
        state = SessionState(
            id=ai_session_id,
            user_id=user_id,
            language=valid_lang,  # type: ignore[arg-type]
            messages=[],
            summary=memory.summary_text or None,
            created_at=now,
            updated_at=now,
        )
        snapshot = (mapping or {}).get("snapshot") or {}
        if isinstance(snapshot, dict):
            if snapshot.get("summary") and not state.summary:
                state.summary = str(snapshot["summary"])
            for idx, msg_dict in enumerate(snapshot.get("messages") or []):
                if isinstance(msg_dict, dict) and msg_dict.get("content"):
                    state.messages.append(
                        Message(
                            id=f"restored_{idx}",
                            role=str(msg_dict.get("role") or "user"),  # type: ignore[arg-type]
                            content=str(msg_dict["content"]),
                            created_at=now,
                        )
                    )
        # Rehydrate from durable DB turns if in-memory snapshot was missing/empty
        if not state.messages and recent_turns:
            for idx, tr in enumerate(recent_turns[-10:]):
                state.messages.append(
                    Message(
                        id=f"turn_{tr.turn_sequence}_{idx}",
                        role=tr.role,  # type: ignore[arg-type]
                        content=tr.content,
                        created_at=now,
                    )
                )
        if hasattr(session_store, "save"):
            await session_store.save(state)
        return ai_session_id, _serialize_session_state(state)

    return ai_session_id, _serialize_session_state(existing)


async def snapshot_ai_session(session_store: Any, ai_session_id: str, *, session_key_hmac: str) -> Dict[str, Any]:
    try:
        raw = await session_store.get(ai_session_id) if hasattr(session_store, "get") else None
    except KeyError:
        raw = None
    snap = _serialize_session_state(raw) if raw is not None else {}
    return {
        "session_key_hmac": session_key_hmac,
        "ai_session_id": ai_session_id,
        "turn_count": len(snap.get("messages") or []) // 2,
        "snapshot": snap,
    }


def _serialize_session_state(state: Optional[SessionState]) -> Dict[str, Any]:
    if state is None:
        return {}
    return {
        "session_id": state.id,
        "user_id": state.user_id,
        "language": state.language,
        "summary": getattr(state, "summary", None) or "",
        "messages": [
            {"role": m.role, "content": m.content[:1500]}
            for m in (state.messages or [])[-12:]
        ],
    }
