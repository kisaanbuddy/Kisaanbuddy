"""Chatbot compatibility adapter isolating conversational logic from transport and DB locks."""
from __future__ import annotations

import contextvars
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session


@dataclass
class TurnCollectionContext:
    """In-memory collector populated during lock-free turn evaluation."""

    inbound_event_id: int
    phone_number: str
    phone_number_id: str
    initial_state: str
    initial_context: Dict[str, Any]
    initial_language: str
    initial_opted_in: bool
    initial_expired: bool = False
    contact_name: Optional[str] = None
    linked_user_id: Optional[int] = None
    new_state: Optional[str] = None
    language: Optional[str] = None
    opted_in_update: Optional[bool] = None
    consent_source: Optional[str] = None
    context_updates: Dict[str, Any] = field(default_factory=dict)
    responses: List[Dict[str, Any]] = field(default_factory=list)
    business_actions: List[Dict[str, Any]] = field(default_factory=list)


_V2_TURN_COLLECTOR: contextvars.ContextVar[Optional[TurnCollectionContext]] = contextvars.ContextVar(
    "_V2_TURN_COLLECTOR", default=None
)


def get_active_turn_collector() -> Optional[TurnCollectionContext]:
    return _V2_TURN_COLLECTOR.get()


class _VirtualWhatsAppUserQuery:
    """Zero-lock in-memory query stub returning the canonical snapshot as WhatsAppUser."""

    def __init__(self, virtual_user: Any) -> None:
        self._user = virtual_user

    def filter(self, *args: Any, **kwargs: Any) -> "_VirtualWhatsAppUserQuery":
        return self

    def filter_by(self, **kwargs: Any) -> "_VirtualWhatsAppUserQuery":
        return self

    def order_by(self, *args: Any, **kwargs: Any) -> "_VirtualWhatsAppUserQuery":
        return self

    def first(self) -> Any:
        return self._user

    def one_or_none(self) -> Any:
        return self._user

    def all(self) -> List[Any]:
        return [self._user] if self._user is not None else []


class _ReadOnlyTurnSessionProxy:
    """Enforces read-only DB access without savepoint write locks during long AI/Meta awaits.

    - Reads reference/domain tables without creating SQLite/PostgreSQL write locks.
    - Returns an in-memory virtual WhatsAppUser snapshot for ``query(WhatsAppUser)``.
    - Buffers any added side-effect ORM objects into declarative ``business_actions`` instead
      of writing to the DB before ``complete_turn_atomically()``.
    - Turns ``commit()`` / ``flush()`` / ``rollback()`` into safe snapshot release (never commits).
    """

    def __init__(self, real_db: Session, collector: TurnCollectionContext, virtual_user: Any) -> None:
        self._db = real_db
        self._collector = collector
        self._virtual_user = virtual_user

    def __getattr__(self, name: str) -> Any:
        return getattr(self._db, name)

    def query(self, *entities: Any, **kwargs: Any) -> Any:
        from db.models import WhatsAppUser

        if len(entities) == 1 and entities[0] is WhatsAppUser:
            return _VirtualWhatsAppUserQuery(self._virtual_user)
        return self._db.query(*entities, **kwargs)

    def add(self, instance: Any, _warn: bool = True) -> None:
        from db.models import DiseaseDetection, Notification, WhatsAppFeedback, WhatsAppUnansweredQuestion

        idx = len(self._collector.business_actions)
        if isinstance(instance, Notification):
            self._collector.business_actions.append(
                {
                    "type": "create_notification",
                    "idempotency_key": f"notif_{self._collector.inbound_event_id}_{idx}",
                    "user_id": instance.user_id,
                    "title": instance.title,
                    "message": instance.message,
                    "category": instance.category,
                }
            )
            return
        if isinstance(instance, DiseaseDetection):
            self._collector.business_actions.append(
                {
                    "type": "create_disease_detection",
                    "idempotency_key": f"diag_{self._collector.inbound_event_id}_{idx}",
                    "user_id": instance.user_id,
                    "image_url": instance.image_url,
                    "detected_disease": instance.detected_disease,
                    "crop_name": instance.crop_name,
                    "confidence": instance.confidence,
                    "remedy_suggested": instance.remedy_suggested,
                }
            )
            return
        if isinstance(instance, WhatsAppUnansweredQuestion):
            self._collector.business_actions.append(
                {
                    "type": "log_unanswered_question",
                    "idempotency_key": f"unans_{self._collector.inbound_event_id}_{idx}",
                    "language": instance.language,
                    "question_text": instance.question_text,
                    "reason": instance.reason,
                }
            )
            return
        if isinstance(instance, WhatsAppFeedback):
            self._collector.business_actions.append(
                {
                    "type": "create_feedback",
                    "idempotency_key": f"fb_{self._collector.inbound_event_id}_{idx}",
                    "rating": instance.rating,
                    "helpful": instance.helpful,
                    "comment": instance.comment,
                    "context_state": instance.context_state,
                }
            )
            return
        # Disallow raw mutations outside approved declarative actions

    def delete(self, instance: Any) -> None:
        pass

    def flush(self, objects: Any = None) -> None:
        pass

    def refresh(self, instance: Any, *args: Any, **kwargs: Any) -> None:
        pass

    def commit(self) -> None:
        # Release any read transaction snapshot cleanly without holding DB locks
        try:
            self._db.rollback()
        except Exception:
            pass

    def rollback(self) -> None:
        try:
            self._db.rollback()
        except Exception:
            pass


async def process_conversation_turn(
    event: Dict[str, Any],
    conversation_context: Dict[str, Any],
    *,
    db: Optional[Session] = None,
) -> Dict[str, Any]:
    """Compatibility contract: evaluate one inbound turn with zero DB write locks or inline HTTP sends."""
    from db.models import WhatsAppUser
    from services.whatsapp.security import normalize_phone_number
    from services.whatsapp.service import whatsapp_service

    msg = event.get("msg") or event
    raw_phone = event.get("phone_number") or msg.get("from") or conversation_context.get("normalized_phone") or ""
    phone_number = normalize_phone_number(raw_phone)
    phone_number_id = str(event.get("phone_number_id") or conversation_context.get("phone_number_id") or "default")
    contact_name = event.get("contact_name")
    inbound_event_id = int(event.get("inbound_event_id") or 0)

    initial_state = str(conversation_context.get("state") or "NEW_USER")
    ctx_raw = conversation_context.get("context") or {}
    if isinstance(ctx_raw, str):
        try:
            ctx_raw = json.loads(ctx_raw)
        except Exception:
            ctx_raw = {}
    initial_context = dict(ctx_raw)
    initial_language = str(conversation_context.get("language") or initial_context.get("language") or "en")
    initial_opted_in = bool(conversation_context.get("opted_in", False))

    expires_at = conversation_context.get("session_expires_at")
    is_expired = False
    if expires_at is not None:
        if isinstance(expires_at, str):
            try:
                expires_at = datetime.fromisoformat(expires_at)
            except Exception:
                expires_at = None
        if isinstance(expires_at, datetime) and datetime.utcnow() > expires_at:
            is_expired = True

    collector = TurnCollectionContext(
        inbound_event_id=inbound_event_id,
        phone_number=phone_number,
        phone_number_id=phone_number_id,
        initial_state=initial_state,
        initial_context=initial_context,
        initial_language=initial_language,
        initial_opted_in=initial_opted_in,
        initial_expired=is_expired,
        contact_name=contact_name,
        linked_user_id=conversation_context.get("user_id"),
    )

    if db is None:
        from db.session import SessionLocal
        if SessionLocal is None:
            raise RuntimeError("Database session unavailable for conversation turn adapter.")
        with SessionLocal() as own_db:
            return await process_conversation_turn(event, conversation_context, db=own_db)

    # Ensure no read/write transaction is open before evaluating turn & external calls
    try:
        db.rollback()
    except Exception:
        pass

    virtual_user = WhatsAppUser(
        phone_number=phone_number,
        user_id=conversation_context.get("user_id"),
        name=contact_name,
        language=initial_language,
        current_state=initial_state,
        opted_in=initial_opted_in,
        context_data_json=json.dumps(initial_context, ensure_ascii=False),
        last_active_at=datetime.utcnow() - timedelta(hours=48) if is_expired else datetime.utcnow(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    token = _V2_TURN_COLLECTOR.set(collector)
    try:
        from core.config import settings

        proxy_db = _ReadOnlyTurnSessionProxy(db, collector, virtual_user)
        engine_mode = (getattr(settings, "WHATSAPP_INTELLIGENCE_ENGINE", "v2") or "v2").strip().lower()

        if engine_mode == "v2":
            from services.whatsapp.intelligence.orchestrator import run_phase2_conversation_turn

            return await run_phase2_conversation_turn(
                raw_msg=msg,
                phone_number=phone_number,
                phone_number_id=phone_number_id,
                conversation_context=conversation_context,
                inbound_event_id=inbound_event_id,
                contact_name=contact_name,
                db=proxy_db,  # type: ignore[arg-type]
            )

        await whatsapp_service.process_message_turn(
            msg=msg,
            phone_number=phone_number,
            contact_name=contact_name,
            db=proxy_db,  # type: ignore[arg-type]
            sender_phone_number_id=phone_number_id if phone_number_id != "default" else None,
        )

        # Optional non-blocking shadow comparison when running legacy primary
        if getattr(settings, "WHATSAPP_INTELLIGENCE_SHADOW_MODE", False):
            try:
                from services.whatsapp.intelligence.orchestrator import run_phase2_conversation_turn

                shadow_out = await run_phase2_conversation_turn(
                    raw_msg=msg,
                    phone_number=phone_number,
                    phone_number_id=phone_number_id,
                    conversation_context=conversation_context,
                    inbound_event_id=inbound_event_id,
                    contact_name=contact_name,
                    db=proxy_db,  # type: ignore[arg-type]
                )
                shadow_dec = (shadow_out.get("memory_commit") or {}).get("intent_decision")
                if shadow_dec:
                    shadow_dec["shadow_mode"] = True
            except Exception:
                pass

        if virtual_user.language and virtual_user.language != initial_language and not collector.language:
            collector.language = virtual_user.language
        if virtual_user.user_id is not None and virtual_user.user_id != collector.linked_user_id:
            collector.linked_user_id = virtual_user.user_id
        if virtual_user.current_state and virtual_user.current_state != initial_state and not collector.new_state:
            collector.new_state = virtual_user.current_state

        merged_ctx = dict(initial_context)
        merged_ctx.update(collector.context_updates)
        final_lang = collector.language or initial_language
        merged_ctx["language"] = final_lang
        final_opted_in = collector.opted_in_update if collector.opted_in_update is not None else initial_opted_in
        merged_ctx["opted_in"] = final_opted_in
        final_state = collector.new_state or initial_state
        merged_ctx["state"] = final_state

        return {
            "logical_responses": collector.responses,
            "new_state": final_state,
            "context_json": json.dumps(merged_ctx, ensure_ascii=False),
            "language": final_lang,
            "opted_in_update": collector.opted_in_update,
            "consent_source": collector.consent_source,
            "linked_user_id": collector.linked_user_id,
            "contact_name": contact_name,
            "business_actions": collector.business_actions,
        }
    finally:
        _V2_TURN_COLLECTOR.reset(token)
        try:
            db.rollback()
        except Exception:
            pass
