"""Chatbot compatibility adapter isolating conversational logic from transport and commits."""
from __future__ import annotations

import contextvars
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session


@dataclass
class TurnCollectionContext:
    """In-memory collector populated during collected turn evaluation."""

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


class _TurnSandboxSessionProxy:
    """Forwards DB reads cleanly while keeping commits confined to flush() inside a savepoint."""

    def __init__(self, real_db: Session, collector: TurnCollectionContext) -> None:
        self._db = real_db
        self._collector = collector

    def __getattr__(self, name: str) -> Any:
        return getattr(self._db, name)

    def add(self, instance: Any, _warn: bool = True) -> None:
        # Capture Notifications declaratively so account-link OTP alerts survive savepoint rollback.
        from db.models import Notification

        if isinstance(instance, Notification):
            idx = len(self._collector.business_actions)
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
        self._db.add(instance)

    def commit(self) -> None:
        self._db.flush()

    def rollback(self) -> None:
        # Keep outer savepoint intact unless inner code raises
        pass


async def process_conversation_turn(
    event: Dict[str, Any],
    conversation_context: Dict[str, Any],
    *,
    db: Optional[Session] = None,
) -> Dict[str, Any]:
    """Compatibility contract: evaluate one inbound turn without direct network sends or early commits.

    Parameters
    ----------
    event:
        Normalized / raw inbound event dict containing at minimum ``msg`` (or WhatsApp
        message fields), ``phone_number``, ``phone_number_id``, and optional ``contact_name`` / ``inbound_event_id``.
    conversation_context:
        Canonical conversation snapshot (``state``, ``context``, ``language``, ``opted_in``,
        ``session_expires_at``, ``user_id``).
    db:
        Active SQLAlchemy session. When supplied, evaluation runs inside an isolated savepoint
        that rolls back after collecting outputs so ``complete_turn_atomically`` owns the single commit.

    Returns
    -------
    dict with keys:
      - ``logical_responses``: ordered list of outbound message specs (text / interactive_list)
      - ``new_state``: target state string
      - ``context_json``: serialized JSON context string
      - ``language``: updated language code
      - ``opted_in_update``: Optional[bool]
      - ``consent_source``: Optional[str]
      - ``linked_user_id``: Optional[int]
      - ``business_actions``: declarative idempotent actions
    """
    from db.models import WhatsAppUser
    from services.whatsapp.service import whatsapp_service
    from services.whatsapp.security import normalize_phone_number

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

    savepoint = db.begin_nested()
    token = _V2_TURN_COLLECTOR.set(collector)
    try:
        proxy_db = _TurnSandboxSessionProxy(db, collector)
        # Ensure proxy session sees canonical state/language inside WhatsAppUser during turn evaluation
        wa_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == phone_number).first()
        if not wa_user:
            wa_user = WhatsAppUser(
                phone_number=phone_number,
                user_id=conversation_context.get("user_id"),
                name=contact_name,
                language=initial_language,
                current_state=initial_state,
                opted_in=initial_opted_in,
                last_active_at=datetime.utcnow() - timedelta(hours=48) if is_expired else datetime.utcnow(),
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            db.add(wa_user)
            db.flush()
        else:
            wa_user.current_state = initial_state
            wa_user.language = initial_language
            wa_user.opted_in = initial_opted_in
            wa_user.context_data_json = json.dumps(initial_context, ensure_ascii=False)
            if conversation_context.get("user_id") is not None:
                wa_user.user_id = conversation_context.get("user_id")
            db.flush()

        await whatsapp_service.process_message_turn(
            msg=msg,
            phone_number=phone_number,
            contact_name=contact_name,
            db=proxy_db,  # type: ignore[arg-type]
            sender_phone_number_id=phone_number_id if phone_number_id != "default" else None,
        )

        # Read any direct field updates performed on wa_user inside sandbox
        if wa_user.language and wa_user.language != initial_language and not collector.language:
            collector.language = wa_user.language
        if wa_user.user_id is not None and wa_user.user_id != collector.linked_user_id:
            collector.linked_user_id = wa_user.user_id
        if wa_user.current_state and wa_user.current_state != initial_state and not collector.new_state:
            collector.new_state = wa_user.current_state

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
            savepoint.rollback()
        except Exception:
            pass
