"""Durable PostgreSQL/SQLite repository for WhatsApp V2 Phase 1 queues and state."""
from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import asc, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, aliased

from core.config import settings
from db.models import (
    WhatsAppConversation,
    WhatsAppDeliveryAttempt,
    WhatsAppIdempotentAction,
    WhatsAppInboxJob,
    WhatsAppInboundEvent,
    WhatsAppMessage,
    WhatsAppObservabilityCounter,
    WhatsAppOutboundJob,
    WhatsAppProcessingJob,
    WhatsAppStatusEvent,
    WhatsAppSupportTicket,
    WhatsAppUser,
    WhatsAppWorkerHeartbeat,
)
from services.whatsapp.normalization import normalize_incoming_message
from services.whatsapp.observability import mask_phone_number
from services.whatsapp.security import normalize_phone_number

log = logging.getLogger("krishiai.whatsapp.v2_repo")

PROVIDER_META = "meta_cloud_api"
STATUS_RANKS: Dict[str, int] = {"sent": 1, "delivered": 2, "read": 3}
RETRY_BACKOFF_SECONDS: Tuple[int, ...] = (5, 30, 120, 600, 1800)
MAX_TEXT_CHUNK = 3500


def _is_postgres(db: Session) -> bool:
    try:
        bind = db.get_bind()
        return getattr(bind.dialect, "name", "") == "postgresql"
    except Exception:
        return False


def compute_backoff_seconds(attempt_number: int) -> int:
    idx = max(0, min(attempt_number - 1, len(RETRY_BACKOFF_SECONDS) - 1))
    return RETRY_BACKOFF_SECONDS[idx]


def increment_counter(db: Session, metric_name: str, amount: int = 1) -> None:
    """Atomically increment a durable observability counter in the database."""
    now = datetime.utcnow()
    updated = (
        db.query(WhatsAppObservabilityCounter)
        .filter(WhatsAppObservabilityCounter.metric_name == metric_name)
        .update(
            {
                "metric_value": WhatsAppObservabilityCounter.metric_value + amount,
                "updated_at": now,
            }
        )
    )
    if not updated:
        try:
            with db.begin_nested():
                db.add(
                    WhatsAppObservabilityCounter(
                        metric_name=metric_name,
                        metric_value=amount,
                        updated_at=now,
                    )
                )
        except IntegrityError:
            db.query(WhatsAppObservabilityCounter).filter(
                WhatsAppObservabilityCounter.metric_name == metric_name
            ).update(
                {
                    "metric_value": WhatsAppObservabilityCounter.metric_value + amount,
                    "updated_at": now,
                }
            )


def upsert_worker_heartbeat(
    db: Session,
    *,
    worker_name: str,
    worker_role: str,
    processed_delta: int = 0,
    failed_delta: int = 0,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    now = datetime.utcnow()
    details_json = json.dumps(details or {}, ensure_ascii=False)
    updated = (
        db.query(WhatsAppWorkerHeartbeat)
        .filter(WhatsAppWorkerHeartbeat.worker_name == worker_name)
        .update(
            {
                "worker_role": worker_role,
                "last_heartbeat_at": now,
                "processed_count": WhatsAppWorkerHeartbeat.processed_count + processed_delta,
                "failed_count": WhatsAppWorkerHeartbeat.failed_count + failed_delta,
                "details_json": details_json,
            }
        )
    )
    if not updated:
        try:
            with db.begin_nested():
                db.add(
                    WhatsAppWorkerHeartbeat(
                        worker_name=worker_name,
                        worker_role=worker_role,
                        last_heartbeat_at=now,
                        processed_count=processed_delta,
                        failed_count=failed_delta,
                        details_json=details_json,
                    )
                )
        except IntegrityError:
            pass
    db.commit()


def get_or_create_conversation(
    db: Session,
    *,
    provider: str = PROVIDER_META,
    phone_number_id: Optional[str],
    normalized_phone: str,
    contact_name: Optional[str] = None,
    default_opted_in: bool = False,
) -> WhatsAppConversation:
    """Resolve or create canonical conversation keyed by (provider, phone_number_id, normalized_phone)."""
    pid = (phone_number_id or settings.WHATSAPP_PHONE_NUMBER_ID or "default").strip() or "default"
    q = db.query(WhatsAppConversation).filter(
        WhatsAppConversation.provider == provider,
        WhatsAppConversation.phone_number_id == pid,
        WhatsAppConversation.normalized_phone == normalized_phone,
    )
    if _is_postgres(db):
        q = q.with_for_update()
    conv = q.first()
    legacy = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == normalized_phone).first()
    if conv:
        if legacy and legacy.created_at and conv.updated_at and legacy.created_at > conv.updated_at:
            conv.state = legacy.current_state or conv.state
            conv.language = legacy.language or conv.language
            conv.opted_in = bool(legacy.opted_in)
            conv.user_id = legacy.user_id
        return conv

    # Seed from existing legacy WhatsAppUser if present
    now = datetime.utcnow()
    conv = WhatsAppConversation(
        provider=provider,
        phone_number_id=pid,
        normalized_phone=normalized_phone,
        user_id=legacy.user_id if legacy else None,
        language=(legacy.language if legacy and legacy.language else "en"),
        state=(legacy.current_state if legacy and legacy.current_state else "NEW_USER"),
        context_json=(legacy.context_data_json if legacy and legacy.context_data_json else "{}"),
        version=1,
        next_inbound_seq=1,
        last_completed_seq=0,
        erasure_generation=0,
        opted_in=(bool(legacy.opted_in) if legacy is not None else default_opted_in),
        session_expires_at=(
            (legacy.last_active_at + timedelta(hours=24))
            if legacy and legacy.last_active_at
            else None
        ),
        created_at=now,
        updated_at=now,
    )
    try:
        with db.begin_nested():
            db.add(conv)
            db.flush()
        return conv
    except IntegrityError:
        conv = q.first()
        if conv is None:
            raise
        return conv


def record_and_reconcile_status(
    db: Session,
    *,
    status_update: Dict[str, Any],
    provider: str = PROVIDER_META,
    phone_number_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Persist raw status webhook and monotonically advance matching outbound job.

    Monotonic transition order: sent (1) < delivered (2) < read (3).
    Never regresses state; preserves early unmatched callbacks for recovery reconciliation.
    """
    wamid = (status_update.get("id") or "").strip()
    new_status = (status_update.get("status") or "").strip().lower()
    if not wamid or not new_status:
        return {"recorded": False, "reason": "missing_id_or_status"}

    rank = STATUS_RANKS.get(new_status, 0)
    raw_json = json.dumps(status_update, ensure_ascii=False)
    ts_str = str(status_update.get("timestamp") or "")

    evt = WhatsAppStatusEvent(
        provider=provider,
        phone_number_id=phone_number_id,
        provider_message_id=wamid,
        status=new_status,
        status_rank=rank,
        provider_timestamp=ts_str,
        raw_payload_json=raw_json,
        reconciled=False,
        applied=False,
        created_at=datetime.utcnow(),
    )
    db.add(evt)

    # Also update legacy WhatsAppMessage audit row if present
    legacy_msg = db.query(WhatsAppMessage).filter(WhatsAppMessage.message_id == wamid).first()
    if legacy_msg:
        legacy_rank = STATUS_RANKS.get((legacy_msg.status or "").lower(), 0)
        if rank > legacy_rank:
            legacy_msg.status = new_status
        elif new_status == "failed" and legacy_rank == 0:
            legacy_msg.status = "failed"
            errs = status_update.get("errors") or []
            if errs and isinstance(errs, list):
                legacy_msg.error_message = str(errs[0].get("title") or errs[0].get("message") or errs[0])[:500]

    job = db.query(WhatsAppOutboundJob).filter(WhatsAppOutboundJob.provider_message_id == wamid).first()
    if not job:
        evt.reconciled = False
        evt.applied = False
        evt.ignore_reason = "unmatched_outbound_job"
        increment_counter(db, "status_unmatched")
        return {"recorded": True, "reconciled": False, "applied": False}

    evt.matched_outbound_job_id = job.id
    evt.reconciled = True
    now = datetime.utcnow()

    if new_status in STATUS_RANKS:
        if rank > (job.status_rank or 0):
            job.status_rank = rank
            job.status = new_status.upper()
            job.delivery_uncertain = False
            if new_status == "sent" and not job.sent_at:
                job.sent_at = now
            elif new_status == "delivered" and not job.delivered_at:
                job.delivered_at = now
            elif new_status == "read" and not job.read_at:
                job.read_at = now
            job.updated_at = now
            evt.applied = True
            increment_counter(db, f"status_{new_status}")
        else:
            evt.applied = False
            evt.ignore_reason = f"non_monotonic_rank_{rank}_lte_{job.status_rank}"
            increment_counter(db, "status_ignored_stale")
    elif new_status == "failed":
        if (job.status_rank or 0) < 2 and job.status not in ("DELIVERED", "READ"):
            job.status = "FAILED_PERMANENT"
            errs = status_update.get("errors") or []
            if errs and isinstance(errs, list):
                job.last_error_code = str(errs[0].get("code") or "meta_delivery_failed")[:100]
                job.last_error_message = str(errs[0].get("title") or errs[0].get("message") or errs[0])[:500]
            job.updated_at = now
            evt.applied = True
            increment_counter(db, "status_failed")
        else:
            evt.applied = False
            evt.ignore_reason = "already_delivered_or_read"
    else:
        evt.applied = False
        evt.ignore_reason = f"unhandled_status_{new_status}"

    return {"recorded": True, "reconciled": True, "applied": evt.applied, "job_id": job.id}


def reconcile_unmatched_status_events_for_job(db: Session, job: WhatsAppOutboundJob) -> int:
    """Apply any previously stored unmatched status callbacks once provider_message_id is known."""
    if not job.provider_message_id:
        return 0
    pending_events = (
        db.query(WhatsAppStatusEvent)
        .filter(
            WhatsAppStatusEvent.provider_message_id == job.provider_message_id,
            WhatsAppStatusEvent.reconciled == False,  # noqa: E712
        )
        .order_by(asc(WhatsAppStatusEvent.id))
        .all()
    )
    applied_count = 0
    now = datetime.utcnow()
    for evt in pending_events:
        evt.matched_outbound_job_id = job.id
        evt.reconciled = True
        rank = evt.status_rank or 0
        if evt.status in STATUS_RANKS and rank > (job.status_rank or 0):
            job.status_rank = rank
            job.status = evt.status.upper()
            job.delivery_uncertain = False
            if evt.status == "sent" and not job.sent_at:
                job.sent_at = now
            elif evt.status == "delivered" and not job.delivered_at:
                job.delivered_at = now
            elif evt.status == "read" and not job.read_at:
                job.read_at = now
            evt.applied = True
            applied_count += 1
        elif evt.status == "failed" and (job.status_rank or 0) < 2 and job.status not in ("DELIVERED", "READ"):
            job.status = "FAILED_PERMANENT"
            evt.applied = True
            applied_count += 1
        else:
            evt.applied = False
            evt.ignore_reason = "reconcile_superseded"
    return applied_count


def persist_inbound_webhook_batch(
    db: Session,
    payload: Dict[str, Any],
    *,
    correlation_id: Optional[str] = None,
) -> Dict[str, int]:
    """Atomically persist all inbound messages and status callbacks before webhook 200 ACK.

    Raises Exception on DB persistence failure so the HTTP handler returns HTTP 503.
    """
    corr = correlation_id or uuid.uuid4().hex[:16]
    recorded_messages = 0
    duplicate_messages = 0
    status_updates = 0
    now = datetime.utcnow()

    for entry in payload.get("entry", []) or []:
        for change in entry.get("changes", []) or []:
            value = change.get("value", {}) or {}
            metadata = value.get("metadata", {}) or {}
            phone_number_id = (
                metadata.get("phone_number_id")
                or settings.WHATSAPP_PHONE_NUMBER_ID
                or "default"
            ).strip() or "default"

            for st in value.get("statuses", []) or []:
                res = record_and_reconcile_status(
                    db,
                    status_update=st,
                    provider=PROVIDER_META,
                    phone_number_id=phone_number_id,
                )
                if res.get("recorded"):
                    status_updates += 1

            contacts = value.get("contacts", []) or []
            contact_map = {
                c.get("wa_id"): (c.get("profile") or {}).get("name")
                for c in contacts
                if isinstance(c, dict)
            }

            for msg in value.get("messages", []) or []:
                ext_id = (msg.get("id") or "").strip()
                raw_from = msg.get("from", "")
                if not ext_id or not raw_from:
                    continue

                norm_phone = normalize_phone_number(raw_from)
                contact_name = contact_map.get(raw_from) or contact_map.get(norm_phone.lstrip("+"))

                existing_event = (
                    db.query(WhatsAppInboundEvent.id)
                    .filter(
                        WhatsAppInboundEvent.provider == PROVIDER_META,
                        WhatsAppInboundEvent.phone_number_id == phone_number_id,
                        WhatsAppInboundEvent.external_message_id == ext_id,
                    )
                    .first()
                )
                existing_legacy = (
                    db.query(WhatsAppMessage.id)
                    .filter(WhatsAppMessage.message_id == ext_id)
                    .first()
                )
                if existing_event or existing_legacy:
                    duplicate_messages += 1
                    increment_counter(db, "inbound_duplicates")
                    continue

                conv = get_or_create_conversation(
                    db,
                    provider=PROVIDER_META,
                    phone_number_id=phone_number_id,
                    normalized_phone=norm_phone,
                    contact_name=contact_name,
                )
                seq_num = conv.next_inbound_seq
                conv.next_inbound_seq = seq_num + 1
                conv.last_inbound_at = now
                conv.updated_at = now

                norm_msg = normalize_incoming_message(msg)

                inbound_event = WhatsAppInboundEvent(
                    conversation_id=conv.id,
                    provider=PROVIDER_META,
                    phone_number_id=phone_number_id,
                    external_message_id=ext_id,
                    normalized_phone=norm_phone,
                    sequence_number=seq_num,
                    correlation_id=corr,
                    message_type=norm_msg.message_type,
                    raw_payload_json=json.dumps(
                        {"msg": msg, "contact_name": contact_name, "phone_number_id": phone_number_id},
                        ensure_ascii=False,
                    ),
                    normalized_payload_json=json.dumps(
                        {
                            "message_id": norm_msg.message_id,
                            "message_type": norm_msg.message_type,
                            "text": norm_msg.text,
                            "media_id": norm_msg.media_id,
                            "image_id": norm_msg.image_id,
                            "mime_type": norm_msg.mime_type,
                            "menu_selection": norm_msg.menu_selection,
                            "global_command": norm_msg.global_command,
                            "latitude": norm_msg.latitude,
                            "longitude": norm_msg.longitude,
                            "location_name": norm_msg.location_name,
                        },
                        ensure_ascii=False,
                    ),
                    erasure_generation=conv.erasure_generation,
                    status="received",
                    received_at=now,
                )
                db.add(inbound_event)
                db.flush()

                job = WhatsAppProcessingJob(
                    inbound_event_id=inbound_event.id,
                    conversation_id=conv.id,
                    sequence_number=seq_num,
                    erasure_generation=conv.erasure_generation,
                    status="PENDING",
                    attempt_count=0,
                    max_attempts=5,
                    fencing_token=0,
                    created_at=now,
                    updated_at=now,
                )
                db.add(job)

                # Legacy compatibility records for existing admin dashboards/tests
                legacy_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == norm_phone).first()
                if not legacy_user:
                    legacy_user = WhatsAppUser(
                        phone_number=norm_phone,
                        name=contact_name,
                        language=conv.language,
                        current_state=conv.state,
                        last_active_at=now,
                        opted_in=conv.opted_in,
                        created_at=now,
                        updated_at=now,
                    )
                    db.add(legacy_user)

                db.add(
                    WhatsAppMessage(
                        message_id=ext_id,
                        phone_number=norm_phone,
                        direction="inbound",
                        message_type=norm_msg.message_type,
                        body=norm_msg.text,
                        media_id=norm_msg.media_id,
                        category="service",
                        status="received",
                        is_chargeable=False,
                        estimated_cost_inr=0.0,
                        created_at=now,
                    )
                )
                if not db.query(WhatsAppInboxJob.id).filter(WhatsAppInboxJob.message_id == ext_id).first():
                    db.add(
                        WhatsAppInboxJob(
                            message_id=ext_id,
                            phone_number=norm_phone,
                            payload_json=json.dumps(
                                {
                                    "msg": msg,
                                    "phone_number": norm_phone,
                                    "contact_name": contact_name,
                                    "sender_phone_number_id": None if phone_number_id == "default" else phone_number_id,
                                },
                                ensure_ascii=False,
                            ),
                            status="pending",
                            created_at=now,
                            updated_at=now,
                        )
                    )

                recorded_messages += 1
                increment_counter(db, "inbound_persisted")

    db.commit()
    return {
        "recorded_messages": recorded_messages,
        "duplicate_messages": duplicate_messages,
        "status_updates": status_updates,
    }


def claim_next_processing_job(
    db: Session,
    *,
    worker_id: str = "conversation-worker",
    lease_seconds: int = 120,
) -> Optional[WhatsAppProcessingJob]:
    """Claim one eligible processing job respecting per-conversation sequence order and leases.

    Uses PostgreSQL ``FOR UPDATE SKIP LOCKED`` when connected to Postgres and conditional
    compare-and-set fallback on SQLite.
    """
    now = datetime.utcnow()
    older = aliased(WhatsAppProcessingJob)
    base_query = (
        db.query(WhatsAppProcessingJob)
        .filter(
            or_(
                WhatsAppProcessingJob.status == "PENDING",
                (
                    (WhatsAppProcessingJob.status == "RETRY_SCHEDULED")
                    & (
                        or_(
                            WhatsAppProcessingJob.next_retry_at.is_(None),
                            WhatsAppProcessingJob.next_retry_at <= now,
                        )
                    )
                ),
            ),
            ~db.query(older.id)
            .filter(
                older.conversation_id == WhatsAppProcessingJob.conversation_id,
                older.sequence_number < WhatsAppProcessingJob.sequence_number,
                older.status.in_(["PENDING", "LEASED", "RETRY_SCHEDULED"]),
            )
            .exists(),
        )
        .order_by(asc(WhatsAppProcessingJob.sequence_number), asc(WhatsAppProcessingJob.id))
    )

    if _is_postgres(db):
        candidates = base_query.with_for_update(skip_locked=True).limit(1).all()
    else:
        candidates = base_query.limit(10).all()

    for job in candidates:
        lease_token = uuid.uuid4().hex
        new_fencing = (job.fencing_token or 0) + 1
        changed = (
            db.query(WhatsAppProcessingJob)
            .filter(
                WhatsAppProcessingJob.id == job.id,
                WhatsAppProcessingJob.status == job.status,
                WhatsAppProcessingJob.fencing_token == job.fencing_token,
            )
            .update(
                {
                    "status": "LEASED",
                    "attempt_count": (job.attempt_count or 0) + 1,
                    "fencing_token": new_fencing,
                    "lease_token": lease_token,
                    "lease_owner": worker_id,
                    "lease_expires_at": now + timedelta(seconds=lease_seconds),
                    "updated_at": now,
                }
            )
        )
        db.commit()
        if changed:
            return db.query(WhatsAppProcessingJob).filter(WhatsAppProcessingJob.id == job.id).first()
    return None


def renew_processing_lease(
    db: Session,
    *,
    job_id: int,
    lease_token: str,
    fencing_token: int,
    extend_seconds: int = 120,
) -> bool:
    """Extend an active processing job lease only if fencing_token and lease_token match."""
    now = datetime.utcnow()
    updated = (
        db.query(WhatsAppProcessingJob)
        .filter(
            WhatsAppProcessingJob.id == job_id,
            WhatsAppProcessingJob.status == "LEASED",
            WhatsAppProcessingJob.lease_token == lease_token,
            WhatsAppProcessingJob.fencing_token == fencing_token,
        )
        .update({"lease_expires_at": now + timedelta(seconds=extend_seconds), "updated_at": now})
    )
    db.commit()
    return bool(updated)


def renew_outbound_lease(
    db: Session,
    *,
    job_id: int,
    lease_token: str,
    fencing_token: int,
    extend_seconds: int = 90,
) -> bool:
    """Extend an active outbound job lease only if fencing_token and lease_token match."""
    now = datetime.utcnow()
    updated = (
        db.query(WhatsAppOutboundJob)
        .filter(
            WhatsAppOutboundJob.id == job_id,
            WhatsAppOutboundJob.status == "LEASED",
            WhatsAppOutboundJob.lease_token == lease_token,
            WhatsAppOutboundJob.fencing_token == fencing_token,
        )
        .update({"lease_expires_at": now + timedelta(seconds=extend_seconds), "updated_at": now})
    )
    db.commit()
    return bool(updated)


def _split_logical_response(resp: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Split oversized text responses (>3500 chars) into deterministic ordered parts."""
    kind = resp.get("payload_type", "text")
    if kind == "text":
        text = str(resp.get("text") or "")
        if len(text) <= MAX_TEXT_CHUNK:
            return [{"payload_type": "text", "payload": {"text": text}}]
        parts: List[Dict[str, Any]] = []
        for offset in range(0, len(text), MAX_TEXT_CHUNK):
            parts.append({"payload_type": "text", "payload": {"text": text[offset:offset + MAX_TEXT_CHUNK]}})
        return parts
    return [{"payload_type": kind, "payload": resp.get("payload") or {k: v for k, v in resp.items() if k != "payload_type"}}]


def complete_turn_atomically(
    db: Session,
    *,
    job_id: int,
    lease_token: str,
    fencing_token: int,
    expected_version: int,
    expected_erasure_gen: int,
    logical_responses: List[Dict[str, Any]],
    new_state: str,
    context_json_str: str,
    language: Optional[str] = None,
    opted_in_update: Optional[bool] = None,
    consent_source: Optional[str] = None,
    contact_name: Optional[str] = None,
    linked_user_id: Optional[int] = None,
    business_actions: Optional[List[Dict[str, Any]]] = None,
    memory_commit: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Atomically commit turn state, idempotent side effects, outbound jobs, and job completion.

    Fails closed if lease/fencing token was superseded, conversation version drifted,
    or DPDP erasure incremented erasure_generation.
    """
    now = datetime.utcnow()
    job = db.query(WhatsAppProcessingJob).filter(WhatsAppProcessingJob.id == job_id).first()
    if not job or job.status != "LEASED" or job.lease_token != lease_token or job.fencing_token != fencing_token:
        db.rollback()
        return {"committed": False, "reason": "stale_fence_or_lease"}

    conv = db.query(WhatsAppConversation).filter(WhatsAppConversation.id == job.conversation_id).first()
    inbound = db.query(WhatsAppInboundEvent).filter(WhatsAppInboundEvent.id == job.inbound_event_id).first()
    if not conv or not inbound:
        db.rollback()
        return {"committed": False, "reason": "missing_conversation_or_event"}

    if conv.erasure_generation != expected_erasure_gen or inbound.erasure_generation != conv.erasure_generation:
        job.status = "CANCELLED"
        job.last_error_code = "erasure_generation_mismatch"
        job.updated_at = now
        inbound.status = "cancelled_erased"
        db.commit()
        increment_counter(db, "turns_cancelled_erasure")
        return {"committed": False, "reason": "erasure_generation_mismatch"}

    if conv.version != expected_version:
        db.rollback()
        return {"committed": False, "reason": "optimistic_version_conflict"}

    # Execute declarative business actions idempotently
    action_results: List[Dict[str, Any]] = []
    for idx, act in enumerate(business_actions or []):
        action_key = str(act.get("idempotency_key") or f"turn_{inbound.id}_{idx}_{act.get('type')}")
        existing_act = db.query(WhatsAppIdempotentAction).filter(
            WhatsAppIdempotentAction.action_key == action_key
        ).first()
        if existing_act:
            action_results.append(json.loads(existing_act.result_json))
            continue

        result_payload: Dict[str, Any] = {"type": act.get("type"), "status": "applied"}
        if act.get("type") == "create_support_ticket":
            ticket_id = str(act["ticket_id"])
            existing_tkt = db.query(WhatsAppSupportTicket).filter(WhatsAppSupportTicket.ticket_id == ticket_id).first()
            if not existing_tkt:
                db.add(
                    WhatsAppSupportTicket(
                        ticket_id=ticket_id,
                        phone_number=conv.normalized_phone,
                        farmer_name=act.get("farmer_name") or contact_name,
                        user_id=conv.user_id,
                        query_summary=str(act.get("query_summary") or "Farmer requested support via WhatsApp."),
                        status="OPEN",
                        created_at=now,
                    )
                )
            result_payload["ticket_id"] = ticket_id
        elif act.get("type") == "create_notification" and act.get("user_id") is not None:
            from db.models import Notification

            db.add(
                Notification(
                    user_id=int(act["user_id"]),
                    title=str(act.get("title") or "KisaanBuddy Notification"),
                    message=str(act.get("message") or ""),
                    category=str(act.get("category") or "security"),
                )
            )
            result_payload["user_id"] = int(act["user_id"])
        elif act.get("type") == "create_disease_detection":
            from db.models import DiseaseDetection

            det = DiseaseDetection(
                user_id=act.get("user_id") or conv.user_id,
                image_url=str(act.get("image_url") or ""),
                detected_disease=act.get("detected_disease"),
                crop_name=act.get("crop_name"),
                confidence=act.get("confidence"),
                remedy_suggested=act.get("remedy_suggested"),
                detected_at=now,
            )
            db.add(det)
            db.flush()
            result_payload["detection_id"] = det.id
        elif act.get("type") == "log_unanswered_question":
            from db.models import WhatsAppUnansweredQuestion

            db.add(
                WhatsAppUnansweredQuestion(
                    phone_number=conv.normalized_phone,
                    language=str(act.get("language") or conv.language or "en"),
                    question_text=str(act.get("question_text") or "")[:1000],
                    reason=str(act.get("reason") or "no_verified_source"),
                    created_at=now,
                )
            )
        elif act.get("type") == "create_feedback":
            from db.models import WhatsAppFeedback

            db.add(
                WhatsAppFeedback(
                    phone_number=conv.normalized_phone,
                    rating=act.get("rating"),
                    helpful=act.get("helpful"),
                    comment=act.get("comment"),
                    context_state=act.get("context_state"),
                    created_at=now,
                )
            )
        db.add(
            WhatsAppIdempotentAction(
                action_key=action_key,
                action_type=str(act.get("type") or "generic"),
                result_json=json.dumps(result_payload, ensure_ascii=False),
                created_at=now,
            )
        )
        action_results.append(result_payload)

    # Update canonical conversation state cleanly via conditional compare-and-set on version
    conv_updates: Dict[str, Any] = {
        "state": new_state,
        "context_json": context_json_str,
        "version": expected_version + 1,
        "last_completed_seq": max(conv.last_completed_seq or 0, job.sequence_number),
        "session_expires_at": now + timedelta(hours=24),
        "updated_at": now,
    }
    if language:
        conv_updates["language"] = language
    if opted_in_update is not None:
        conv_updates["opted_in"] = bool(opted_in_update)
    if linked_user_id is not None:
        conv_updates["user_id"] = int(linked_user_id)

    conv_changed = (
        db.query(WhatsAppConversation)
        .filter(
            WhatsAppConversation.id == conv.id,
            WhatsAppConversation.version == expected_version,
            WhatsAppConversation.erasure_generation == expected_erasure_gen,
        )
        .update(conv_updates)
    )
    if not conv_changed:
        db.rollback()
        return {"committed": False, "reason": "optimistic_version_conflict"}

    # Persist Phase 2 conversational memory, history, decisions & usage atomically inside the same TX
    if memory_commit:
        from services.whatsapp.memory.repository import apply_memory_commit_in_tx

        apply_memory_commit_in_tx(db, conv=conv, inbound=inbound, commit_payload=memory_commit, now=now)

    # Sync legacy WhatsAppUser table
    wa_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == conv.normalized_phone).first()
    if wa_user:
        wa_user.current_state = new_state
        wa_user.context_data_json = context_json_str
        if language:
            wa_user.language = language
        if contact_name and not wa_user.name:
            wa_user.name = contact_name
        if linked_user_id is not None:
            wa_user.user_id = int(linked_user_id)
        if opted_in_update is not None:
            wa_user.opted_in = bool(opted_in_update)
            wa_user.consent_source = consent_source
            if opted_in_update:
                wa_user.opted_in_at = now
            else:
                wa_user.opted_out_at = now
        wa_user.last_active_at = now
        wa_user.updated_at = now

    # Create ordered durable outbound jobs inside the same transaction
    enqueued_jobs = 0
    for resp_idx, resp in enumerate(logical_responses):
        logical_id = f"turn_{inbound.id}_{resp_idx}"
        parts = _split_logical_response(resp)
        for part_idx, part in enumerate(parts):
            existing_out = (
                db.query(WhatsAppOutboundJob.id)
                .filter(
                    WhatsAppOutboundJob.logical_message_id == logical_id,
                    WhatsAppOutboundJob.multipart_index == part_idx,
                )
                .first()
            )
            if existing_out:
                continue
            db.add(
                WhatsAppOutboundJob(
                    conversation_id=conv.id,
                    inbound_event_id=inbound.id,
                    logical_message_id=logical_id,
                    multipart_index=part_idx,
                    provider=conv.provider,
                    phone_number_id=conv.phone_number_id,
                    normalized_phone=conv.normalized_phone,
                    correlation_id=inbound.correlation_id,
                    message_kind=resp.get("message_kind", "service"),
                    payload_type=part["payload_type"],
                    payload_json=json.dumps(part["payload"], ensure_ascii=False),
                    requires_opt_in=bool(resp.get("requires_opt_in", False)),
                    requires_template_outside_window=bool(resp.get("requires_template_outside_window", False)),
                    erasure_generation=conv.erasure_generation,
                    status="PENDING",
                    attempt_count=0,
                    max_attempts=5,
                    fencing_token=0,
                    status_rank=0,
                    delivery_uncertain=False,
                    created_at=now,
                    updated_at=now,
                )
            )
            enqueued_jobs += 1

    inbound.status = "processed"
    job.status = "COMPLETED"
    job.completed_at = now
    job.lease_token = None
    job.lease_expires_at = None
    job.updated_at = now
    db.query(WhatsAppInboxJob).filter(
        WhatsAppInboxJob.message_id == inbound.external_message_id
    ).update({"status": "completed", "updated_at": now})
    increment_counter(db, "turns_completed")
    increment_counter(db, "outbound_enqueued", enqueued_jobs)

    db.commit()
    return {"committed": True, "outbound_jobs": enqueued_jobs, "action_results": action_results}


def claim_next_outbound_job(
    db: Session,
    *,
    worker_id: str = "delivery-worker",
    lease_seconds: int = 90,
) -> Optional[WhatsAppOutboundJob]:
    """Claim one eligible outbound job preserving multipart order and never claiming DELIVERY_UNKNOWN."""
    now = datetime.utcnow()
    earlier_part = aliased(WhatsAppOutboundJob)
    base_query = (
        db.query(WhatsAppOutboundJob)
        .filter(
            or_(
                WhatsAppOutboundJob.status == "PENDING",
                (
                    (WhatsAppOutboundJob.status == "RETRY_SCHEDULED")
                    & (
                        or_(
                            WhatsAppOutboundJob.next_retry_at.is_(None),
                            WhatsAppOutboundJob.next_retry_at <= now,
                        )
                    )
                ),
            ),
            WhatsAppOutboundJob.delivery_uncertain == False,  # noqa: E712
            ~db.query(earlier_part.id)
            .filter(
                earlier_part.logical_message_id == WhatsAppOutboundJob.logical_message_id,
                earlier_part.multipart_index < WhatsAppOutboundJob.multipart_index,
                earlier_part.status.in_(["PENDING", "LEASED", "DISPATCHING", "RETRY_SCHEDULED", "DELIVERY_UNKNOWN"]),
            )
            .exists(),
        )
        .order_by(asc(WhatsAppOutboundJob.multipart_index), asc(WhatsAppOutboundJob.id))
    )

    if _is_postgres(db):
        candidates = base_query.with_for_update(skip_locked=True).limit(1).all()
    else:
        candidates = base_query.limit(10).all()

    for job in candidates:
        lease_token = uuid.uuid4().hex
        new_fencing = (job.fencing_token or 0) + 1
        changed = (
            db.query(WhatsAppOutboundJob)
            .filter(
                WhatsAppOutboundJob.id == job.id,
                WhatsAppOutboundJob.status == job.status,
                WhatsAppOutboundJob.fencing_token == job.fencing_token,
            )
            .update(
                {
                    "status": "LEASED",
                    "attempt_count": (job.attempt_count or 0) + 1,
                    "fencing_token": new_fencing,
                    "lease_token": lease_token,
                    "lease_owner": worker_id,
                    "lease_expires_at": now + timedelta(seconds=lease_seconds),
                    "updated_at": now,
                }
            )
        )
        db.commit()
        if changed:
            return db.query(WhatsAppOutboundJob).filter(WhatsAppOutboundJob.id == job.id).first()
    return None


def enqueue_outbound_notification(
    db: Session,
    *,
    normalized_phone: str,
    phone_number_id: Optional[str] = None,
    body: Optional[str] = None,
    payload_type: str = "text",
    payload_data: Optional[Dict[str, Any]] = None,
    message_kind: str = "marketing",
    requires_opt_in: bool = True,
    requires_template_outside_window: bool = True,
    logical_message_id: Optional[str] = None,
    correlation_id: Optional[str] = None,
) -> Tuple[WhatsAppOutboundJob, bool]:
    """Enqueue an explicit notification/alert into the unified durable outbox.

    Returns (outbound_job, created_new). Duplicate logical_message_id returns existing row.
    """
    norm_phone = normalize_phone_number(normalized_phone)
    conv = get_or_create_conversation(
        db,
        provider=PROVIDER_META,
        phone_number_id=phone_number_id,
        normalized_phone=norm_phone,
        default_opted_in=False,
    )
    logical_id = logical_message_id or f"notif_{uuid.uuid4().hex[:16]}"
    existing = (
        db.query(WhatsAppOutboundJob)
        .filter(
            WhatsAppOutboundJob.logical_message_id == logical_id,
            WhatsAppOutboundJob.multipart_index == 0,
        )
        .first()
    )
    if existing:
        return existing, False

    payload_dict = dict(payload_data or {})
    if payload_type == "text" and body is not None:
        payload_dict.setdefault("text", body)

    now = datetime.utcnow()
    parts = _split_logical_response({"payload_type": payload_type, **payload_dict}) if payload_type == "text" else [{"payload_type": payload_type, "payload": payload_dict}]
    first_job: Optional[WhatsAppOutboundJob] = None
    for idx, part in enumerate(parts):
        job = WhatsAppOutboundJob(
            conversation_id=conv.id,
            inbound_event_id=None,
            logical_message_id=logical_id,
            multipart_index=idx,
            provider=conv.provider,
            phone_number_id=conv.phone_number_id,
            normalized_phone=conv.normalized_phone,
            correlation_id=correlation_id or uuid.uuid4().hex[:16],
            message_kind=message_kind,
            payload_type=part["payload_type"],
            payload_json=json.dumps(part["payload"], ensure_ascii=False),
            requires_opt_in=requires_opt_in,
            requires_template_outside_window=requires_template_outside_window,
            erasure_generation=conv.erasure_generation,
            status="PENDING",
            attempt_count=0,
            max_attempts=5,
            fencing_token=0,
            status_rank=0,
            delivery_uncertain=False,
            created_at=now,
            updated_at=now,
        )
        db.add(job)
        if first_job is None:
            first_job = job
    increment_counter(db, "outbound_enqueued", len(parts))
    db.commit()
    assert first_job is not None
    db.refresh(first_job)
    return first_job, True


def get_queue_snapshot(db: Session) -> Dict[str, Any]:
    """Collect durable queue depths, worker heartbeats, and persistent counters."""
    proc_counts = {
        st: cnt
        for st, cnt in db.query(WhatsAppProcessingJob.status, func.count(WhatsAppProcessingJob.id))
        .group_by(WhatsAppProcessingJob.status)
        .all()
    }
    out_counts = {
        st: cnt
        for st, cnt in db.query(WhatsAppOutboundJob.status, func.count(WhatsAppOutboundJob.id))
        .group_by(WhatsAppOutboundJob.status)
        .all()
    }
    unmatched_statuses = (
        db.query(func.count(WhatsAppStatusEvent.id))
        .filter(WhatsAppStatusEvent.reconciled == False)  # noqa: E712
        .scalar()
        or 0
    )
    counters = {
        c.metric_name: c.metric_value
        for c in db.query(WhatsAppObservabilityCounter).all()
    }
    heartbeats = [
        {
            "worker_name": hb.worker_name,
            "worker_role": hb.worker_role,
            "last_heartbeat_at": hb.last_heartbeat_at.isoformat() if hb.last_heartbeat_at else None,
            "processed_count": hb.processed_count,
            "failed_count": hb.failed_count,
        }
        for hb in db.query(WhatsAppWorkerHeartbeat).all()
    ]
    return {
        "processing_jobs": proc_counts,
        "outbound_jobs": out_counts,
        "unmatched_status_events": unmatched_statuses,
        "counters": counters,
        "heartbeats": heartbeats,
    }
