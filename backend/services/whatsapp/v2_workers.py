"""Independent durable Phase 1 workers: conversation, outbound delivery, and recovery."""
from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from sqlalchemy import asc, or_
from sqlalchemy.orm import Session

from core.config import settings
from db.models import (
    WhatsAppConversation,
    WhatsAppDeliveryAttempt,
    WhatsAppInboundEvent,
    WhatsAppMessage,
    WhatsAppOutboundJob,
    WhatsAppProcessingJob,
    WhatsAppStatusEvent,
    WhatsAppUser,
)
from db.session import SessionLocal
from services.whatsapp.client import WhatsAppAPIError, WhatsAppRoutingError, whatsapp_client
from services.whatsapp.observability import mask_phone_number
from services.whatsapp.pricing import check_budget_limit, evaluate_message_cost
from services.whatsapp.v2_adapter import process_conversation_turn
from services.whatsapp.v2_repository import (
    claim_next_outbound_job,
    claim_next_processing_job,
    complete_turn_atomically,
    compute_backoff_seconds,
    increment_counter,
    reconcile_unmatched_status_events_for_job,
    upsert_worker_heartbeat,
)

log = logging.getLogger("krishiai.whatsapp.v2_workers")


def _schedule_processing_retry_or_dlq(
    db: Session,
    *,
    job_id: int,
    fencing_token: int,
    error_code: str,
    error_message: str,
) -> str:
    now = datetime.utcnow()
    job = db.query(WhatsAppProcessingJob).filter(WhatsAppProcessingJob.id == job_id).first()
    if not job or job.fencing_token != fencing_token:
        return "stale"

    if (job.attempt_count or 1) >= (job.max_attempts or 5):
        job.status = "DEAD_LETTER"
        job.next_retry_at = None
        increment_counter(db, "processing_dead_letter")
    else:
        delay_s = compute_backoff_seconds(job.attempt_count or 1)
        job.status = "RETRY_SCHEDULED"
        job.next_retry_at = now + timedelta(seconds=delay_s)
        increment_counter(db, "processing_retries")

    job.lease_token = None
    job.lease_expires_at = None
    job.last_error_code = error_code[:100]
    job.last_error_message = error_message[:1000]
    job.updated_at = now
    db.commit()
    return job.status


async def process_one_conversation_job(
    db: Optional[Session] = None,
    *,
    worker_id: str = "conversation-worker-1",
) -> bool:
    """Claim and process a single durable conversation job atomically."""
    if db is None:
        if SessionLocal is None:
            return False
        with SessionLocal() as own_db:
            return await process_one_conversation_job(own_db, worker_id=worker_id)

    job = claim_next_processing_job(db, worker_id=worker_id)
    if not job:
        return False

    lease_token = job.lease_token or ""
    fencing_token = int(job.fencing_token or 0)
    inbound = db.query(WhatsAppInboundEvent).filter(WhatsAppInboundEvent.id == job.inbound_event_id).first()
    conv = db.query(WhatsAppConversation).filter(WhatsAppConversation.id == job.conversation_id).first()
    if not inbound or not conv:
        _schedule_processing_retry_or_dlq(
            db,
            job_id=job.id,
            fencing_token=fencing_token,
            error_code="missing_records",
            error_message="Inbound event or conversation missing for processing job.",
        )
        return True

    if conv.erasure_generation != job.erasure_generation or inbound.erasure_generation != conv.erasure_generation:
        now = datetime.utcnow()
        job.status = "CANCELLED"
        job.last_error_code = "erasure_generation_mismatch"
        job.lease_token = None
        job.lease_expires_at = None
        job.updated_at = now
        inbound.status = "cancelled_erased"
        increment_counter(db, "turns_cancelled_erasure")
        db.commit()
        upsert_worker_heartbeat(db, worker_name=worker_id, worker_role="conversation", processed_delta=1)
        return True

    expected_version = int(conv.version or 1)
    expected_erasure_gen = int(conv.erasure_generation or 0)
    raw_event = json.loads(inbound.raw_payload_json)
    raw_event["inbound_event_id"] = inbound.id
    raw_event["phone_number"] = conv.normalized_phone
    raw_event["phone_number_id"] = conv.phone_number_id

    conv_snapshot = {
        "conversation_id": conv.id,
        "erasure_generation": expected_erasure_gen,
        "sequence_number": inbound.sequence_number,
        "state": conv.state,
        "context": json.loads(conv.context_json or "{}"),
        "language": conv.language,
        "opted_in": conv.opted_in,
        "session_expires_at": conv.session_expires_at,
        "user_id": conv.user_id,
        "normalized_phone": conv.normalized_phone,
        "phone_number_id": conv.phone_number_id,
    }

    try:
        turn_result = await asyncio.wait_for(
            process_conversation_turn(raw_event, conv_snapshot, db=db),
            timeout=120,
        )
        commit_res = complete_turn_atomically(
            db,
            job_id=job.id,
            lease_token=lease_token,
            fencing_token=fencing_token,
            expected_version=expected_version,
            expected_erasure_gen=expected_erasure_gen,
            logical_responses=turn_result["logical_responses"],
            new_state=turn_result["new_state"],
            context_json_str=turn_result["context_json"],
            language=turn_result.get("language"),
            opted_in_update=turn_result.get("opted_in_update"),
            consent_source=turn_result.get("consent_source"),
            contact_name=turn_result.get("contact_name"),
            linked_user_id=turn_result.get("linked_user_id"),
            business_actions=turn_result.get("business_actions"),
            memory_commit=turn_result.get("memory_commit"),
        )
        if commit_res.get("committed") and turn_result.get("memory_commit"):
            try:
                from services.whatsapp.memory.contracts import WorkingMemory
                from services.whatsapp.memory.repository import cache_working_memory_redis

                wm_data = (turn_result.get("memory_commit") or {}).get("working_memory")
                if isinstance(wm_data, dict):
                    await cache_working_memory_redis(
                        conv.id,
                        expected_erasure_gen,
                        WorkingMemory.from_dict(wm_data),
                    )
            except Exception:
                pass
        if not commit_res.get("committed"):
            reason = str(commit_res.get("reason") or "commit_aborted")
            if reason == "optimistic_version_conflict":
                _schedule_processing_retry_or_dlq(
                    db,
                    job_id=job.id,
                    fencing_token=fencing_token,
                    error_code=reason,
                    error_message="Conversation version conflict; retrying.",
                )
        else:
            upsert_worker_heartbeat(db, worker_name=worker_id, worker_role="conversation", processed_delta=1)
        return True
    except asyncio.CancelledError:
        _schedule_processing_retry_or_dlq(
            db,
            job_id=job.id,
            fencing_token=fencing_token,
            error_code="worker_cancelled",
            error_message="Worker shutdown interrupted turn execution.",
        )
        raise
    except Exception as exc:
        log.warning("Processing job %s failed (%s): %s", job.id, type(exc).__name__, exc)
        _schedule_processing_retry_or_dlq(
            db,
            job_id=job.id,
            fencing_token=fencing_token,
            error_code=type(exc).__name__,
            error_message=str(exc),
        )
        upsert_worker_heartbeat(db, worker_name=worker_id, worker_role="conversation", failed_delta=1)
        return True


def _record_outbound_audit_sync(db: Session, job: WhatsAppOutboundJob, body: str, wamid: Optional[str], status: str, error: Optional[str] = None) -> None:
    cost_eval = evaluate_message_cost(direction="outbound", category=job.message_kind or "service")
    if wamid:
        existing = db.query(WhatsAppMessage).filter(WhatsAppMessage.message_id == wamid).first()
        if existing:
            return
    db.add(
        WhatsAppMessage(
            message_id=wamid,
            phone_number=job.normalized_phone,
            direction="outbound",
            message_type=job.payload_type,
            body=body,
            category=cost_eval.category,
            status=status,
            is_chargeable=cost_eval.is_chargeable,
            estimated_cost_inr=cost_eval.estimated_cost_inr,
            error_message=error,
            created_at=datetime.utcnow(),
        )
    )
    total_spent = db.query(WhatsAppMessage.estimated_cost_inr).all()
    check_budget_limit(sum(r[0] or 0.0 for r in total_spent))


async def _dispatch_to_meta(job: WhatsAppOutboundJob, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], str]:
    """Dispatch one outbound job via the unified Meta Cloud API client."""
    pid = None if job.phone_number_id == "default" else job.phone_number_id
    ptype = job.payload_type

    if ptype == "text":
        text = str(payload.get("text") or "")
        res = await whatsapp_client.send_text_message(
            recipient_phone=job.normalized_phone,
            body=text,
            sender_phone_number_id=pid,
        )
        return res, text

    if ptype == "interactive_list":
        body_text = str(payload.get("body_text") or "")
        try:
            res = await whatsapp_client.send_interactive_list(
                recipient_phone=job.normalized_phone,
                body_text=body_text,
                button_label=str(payload.get("button_label") or "Options"),
                sections=list(payload.get("sections") or []),
                header_text=payload.get("header_text"),
                footer_text=payload.get("footer_text"),
                sender_phone_number_id=pid,
            )
            return res, body_text
        except WhatsAppAPIError as err:
            if err.status_code == 400 and payload.get("fallback_text"):
                fb = str(payload["fallback_text"])
                res = await whatsapp_client.send_text_message(
                    recipient_phone=job.normalized_phone,
                    body=fb,
                    sender_phone_number_id=pid,
                )
                return res, fb
            raise

    if ptype == "interactive_buttons":
        body_text = str(payload.get("body_text") or "")
        res = await whatsapp_client.send_interactive_buttons(
            recipient_phone=job.normalized_phone,
            body_text=body_text,
            buttons=list(payload.get("buttons") or []),
            header_text=payload.get("header_text"),
            footer_text=payload.get("footer_text"),
            sender_phone_number_id=pid,
        )
        return res, body_text

    if ptype == "template":
        tname = str(payload.get("template_name") or "")
        res = await whatsapp_client.send_template_message(
            to_phone=job.normalized_phone,
            template_name=tname,
            language_code=str(payload.get("language_code") or "en"),
            components=payload.get("components"),
            sender_phone_number_id=pid,
        )
        return res, str(payload.get("audit_body") or f"[TEMPLATE:{tname}]")

    raise WhatsAppAPIError(f"Unsupported outbound payload_type: {ptype}", status_code=400)


async def process_one_outbound_job(
    db: Optional[Session] = None,
    *,
    worker_id: str = "delivery-worker-1",
) -> bool:
    """Claim and deliver one outbound outbox item with immediate pre-send consent/window checks."""
    if db is None:
        if SessionLocal is None:
            return False
        with SessionLocal() as own_db:
            return await process_one_outbound_job(own_db, worker_id=worker_id)

    job = claim_next_outbound_job(db, worker_id=worker_id)
    if not job:
        return False

    fencing_token = int(job.fencing_token or 0)
    lease_token = job.lease_token or ""
    started = time.time()
    now = datetime.utcnow()

    # Immediate pre-send erasure, consent, and 24-hour window revalidation
    conv = db.query(WhatsAppConversation).filter(WhatsAppConversation.id == job.conversation_id).first() if job.conversation_id else None
    wa_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == job.normalized_phone).first()

    if conv is None or conv.erasure_generation != job.erasure_generation:
        job.status = "CANCELLED"
        job.last_error_code = "erasure_generation_mismatch"
        job.lease_token = None
        job.lease_expires_at = None
        job.updated_at = now
        db.add(
            WhatsAppDeliveryAttempt(
                outbound_job_id=job.id,
                attempt_number=job.attempt_count,
                fencing_token=fencing_token,
                worker_id=worker_id,
                outcome="CANCELLED_ERASURE",
                duration_ms=(time.time() - started) * 1000,
                created_at=now,
            )
        )
        increment_counter(db, "outbound_cancelled_erasure")
        db.commit()
        return True

    job.consent_checked_at = now
    if job.requires_opt_in:
        opted_in = bool(conv.opted_in) and (wa_user.opted_in if wa_user is not None else False)
        if not opted_in:
            job.status = "CANCELLED"
            job.last_error_code = "blocked_opt_out"
            job.lease_token = None
            job.lease_expires_at = None
            job.updated_at = now
            db.add(
                WhatsAppDeliveryAttempt(
                    outbound_job_id=job.id,
                    attempt_number=job.attempt_count,
                    fencing_token=fencing_token,
                    worker_id=worker_id,
                    outcome="BLOCKED_OPT_OUT",
                    duration_ms=(time.time() - started) * 1000,
                    created_at=now,
                )
            )
            increment_counter(db, "outbound_blocked_opt_out")
            db.commit()
            return True

    if job.requires_template_outside_window and job.payload_type != "template":
        last_activity = conv.last_inbound_at or (wa_user.last_active_at if wa_user else None)
        within_window = bool(last_activity and (now - last_activity) < timedelta(hours=24))
        if not within_window:
            job.status = "CANCELLED"
            job.last_error_code = "blocked_window"
            job.lease_token = None
            job.lease_expires_at = None
            job.updated_at = now
            db.add(
                WhatsAppDeliveryAttempt(
                    outbound_job_id=job.id,
                    attempt_number=job.attempt_count,
                    fencing_token=fencing_token,
                    worker_id=worker_id,
                    outcome="BLOCKED_WINDOW",
                    duration_ms=(time.time() - started) * 1000,
                    created_at=now,
                )
            )
            increment_counter(db, "outbound_blocked_window")
            db.commit()
            return True

    # Transition atomically to DISPATCHING before external network call
    transitioned = (
        db.query(WhatsAppOutboundJob)
        .filter(
            WhatsAppOutboundJob.id == job.id,
            WhatsAppOutboundJob.status == "LEASED",
            WhatsAppOutboundJob.lease_token == lease_token,
            WhatsAppOutboundJob.fencing_token == fencing_token,
        )
        .update({"status": "DISPATCHING", "updated_at": now})
    )
    db.commit()
    if not transitioned:
        return True

    payload = json.loads(job.payload_json or "{}")
    body_preview = str(payload.get("text") or payload.get("body_text") or payload.get("template_name") or "")

    try:
        res, audit_body = await _dispatch_to_meta(job, payload)
        wamid = None
        if isinstance(res, dict):
            msgs = res.get("messages")
            if msgs and isinstance(msgs, list) and len(msgs) > 0:
                wamid = msgs[0].get("id")
        if not wamid:
            raise WhatsAppAPIError(
                "Meta did not return a provider message ID",
                details={"delivery_uncertain": True},
            )

        done_at = datetime.utcnow()
        job = db.query(WhatsAppOutboundJob).filter(WhatsAppOutboundJob.id == job.id).first()
        if not job or job.fencing_token != fencing_token:
            return True

        job.provider_message_id = wamid
        job.sent_at = done_at
        job.delivery_uncertain = False
        job.lease_token = None
        job.lease_expires_at = None
        if (job.status_rank or 0) < 1:
            job.status_rank = 1
            job.status = "SENT"
        job.updated_at = done_at

        db.add(
            WhatsAppDeliveryAttempt(
                outbound_job_id=job.id,
                attempt_number=job.attempt_count,
                fencing_token=fencing_token,
                worker_id=worker_id,
                outcome="SENT",
                http_status=200,
                provider_message_id=wamid,
                duration_ms=(time.time() - started) * 1000,
                created_at=done_at,
            )
        )
        if conv:
            conv.last_outbound_at = done_at
        _record_outbound_audit_sync(db, job, audit_body, wamid, "sent")
        reconcile_unmatched_status_events_for_job(db, job)
        increment_counter(db, "outbound_sent")
        db.commit()
        upsert_worker_heartbeat(db, worker_name=worker_id, worker_role="delivery", processed_delta=1)
        return True

    except (WhatsAppAPIError, WhatsAppRoutingError, Exception) as exc:
        err_at = datetime.utcnow()
        details = getattr(exc, "details", {}) or {}
        http_status = getattr(exc, "status_code", None)
        is_uncertain = bool(details.get("delivery_uncertain"))
        is_permanent = (
            isinstance(exc, WhatsAppRoutingError)
            or (http_status is not None and 400 <= int(http_status) < 500 and int(http_status) != 429)
        )

        job = db.query(WhatsAppOutboundJob).filter(WhatsAppOutboundJob.id == job.id).first()
        if not job or job.fencing_token != fencing_token:
            return True

        if is_uncertain:
            outcome = "DELIVERY_UNKNOWN"
            job.status = "DELIVERY_UNKNOWN"
            job.delivery_uncertain = True
            job.next_retry_at = None
            increment_counter(db, "outbound_delivery_unknown")
        elif is_permanent:
            outcome = "PERMANENT_ERROR"
            job.status = "FAILED_PERMANENT"
            job.next_retry_at = None
            increment_counter(db, "outbound_failed_permanent")
        elif (job.attempt_count or 1) >= (job.max_attempts or 5):
            outcome = "DEAD_LETTER"
            job.status = "DEAD_LETTER"
            job.next_retry_at = None
            increment_counter(db, "outbound_dead_letter")
        else:
            outcome = "TRANSIENT_ERROR"
            job.status = "RETRY_SCHEDULED"
            job.next_retry_at = err_at + timedelta(seconds=compute_backoff_seconds(job.attempt_count or 1))
            increment_counter(db, "outbound_retries")

        job.lease_token = None
        job.lease_expires_at = None
        job.last_error_code = outcome
        job.last_error_message = str(exc)[:1000]
        job.updated_at = err_at

        db.add(
            WhatsAppDeliveryAttempt(
                outbound_job_id=job.id,
                attempt_number=job.attempt_count,
                fencing_token=fencing_token,
                worker_id=worker_id,
                outcome=outcome,
                http_status=int(http_status) if http_status is not None else None,
                error_code=outcome,
                error_message=str(exc)[:1000],
                duration_ms=(time.time() - started) * 1000,
                created_at=err_at,
            )
        )
        if outcome in ("DELIVERY_UNKNOWN", "FAILED_PERMANENT", "DEAD_LETTER"):
            _record_outbound_audit_sync(db, job, body_preview, None, "failed", error=str(exc)[:500])
        db.commit()
        upsert_worker_heartbeat(db, worker_name=worker_id, worker_role="delivery", failed_delta=1)
        log.warning(
            "Outbound job %s for %s ended with %s: %s",
            job.id,
            mask_phone_number(job.normalized_phone),
            outcome,
            exc,
        )
        return True


def run_recovery_pass(
    db: Optional[Session] = None,
    *,
    worker_id: str = "recovery-worker-1",
) -> Dict[str, int]:
    """Reclaim expired leases safely and reconcile unmatched status callbacks."""
    if db is None:
        if SessionLocal is None:
            return {"expired_processing": 0, "expired_outbound_leased": 0, "expired_outbound_dispatching": 0, "reconciled_statuses": 0}
        with SessionLocal() as own_db:
            return run_recovery_pass(own_db, worker_id=worker_id)

    now = datetime.utcnow()
    summary = {
        "expired_processing": 0,
        "expired_outbound_leased": 0,
        "expired_outbound_dispatching": 0,
        "reconciled_statuses": 0,
    }

    # 1. Expired processing leases -> retry or DLQ (with fencing_token increment)
    expired_proc = (
        db.query(WhatsAppProcessingJob)
        .filter(
            WhatsAppProcessingJob.status == "LEASED",
            WhatsAppProcessingJob.lease_expires_at.isnot(None),
            WhatsAppProcessingJob.lease_expires_at < now,
        )
        .all()
    )
    for pj in expired_proc:
        pj.fencing_token = (pj.fencing_token or 0) + 1
        pj.lease_token = None
        pj.lease_expires_at = None
        pj.last_error_code = "lease_expired"
        if (pj.attempt_count or 1) >= (pj.max_attempts or 5):
            pj.status = "DEAD_LETTER"
            pj.next_retry_at = None
            increment_counter(db, "processing_dead_letter")
        else:
            pj.status = "RETRY_SCHEDULED"
            pj.next_retry_at = now + timedelta(seconds=compute_backoff_seconds(pj.attempt_count or 1))
        pj.updated_at = now
        summary["expired_processing"] += 1

    # 2. Expired outbound LEASED (crash BEFORE HTTP call) -> safe retry/DLQ
    expired_leased_out = (
        db.query(WhatsAppOutboundJob)
        .filter(
            WhatsAppOutboundJob.status == "LEASED",
            WhatsAppOutboundJob.lease_expires_at.isnot(None),
            WhatsAppOutboundJob.lease_expires_at < now,
        )
        .all()
    )
    for oj in expired_leased_out:
        oj.fencing_token = (oj.fencing_token or 0) + 1
        oj.lease_token = None
        oj.lease_expires_at = None
        oj.last_error_code = "lease_expired_before_dispatch"
        if (oj.attempt_count or 1) >= (oj.max_attempts or 5):
            oj.status = "DEAD_LETTER"
            oj.next_retry_at = None
            increment_counter(db, "outbound_dead_letter")
        else:
            oj.status = "RETRY_SCHEDULED"
            oj.next_retry_at = now + timedelta(seconds=compute_backoff_seconds(oj.attempt_count or 1))
        oj.updated_at = now
        summary["expired_outbound_leased"] += 1

    # 3. Expired outbound DISPATCHING (crash DURING HTTP call) -> HOLD as DELIVERY_UNKNOWN
    expired_disp_out = (
        db.query(WhatsAppOutboundJob)
        .filter(
            WhatsAppOutboundJob.status == "DISPATCHING",
            WhatsAppOutboundJob.lease_expires_at.isnot(None),
            WhatsAppOutboundJob.lease_expires_at < now,
        )
        .all()
    )
    for oj in expired_disp_out:
        oj.fencing_token = (oj.fencing_token or 0) + 1
        oj.lease_token = None
        oj.lease_expires_at = None
        oj.status = "DELIVERY_UNKNOWN"
        oj.delivery_uncertain = True
        oj.next_retry_at = None
        oj.last_error_code = "lease_expired_during_dispatch"
        oj.updated_at = now
        increment_counter(db, "outbound_delivery_unknown")
        summary["expired_outbound_dispatching"] += 1

    # 4. Reconcile any unmatched status callbacks whose outbound job now has provider_message_id
    unmatched = (
        db.query(WhatsAppStatusEvent.provider_message_id)
        .filter(WhatsAppStatusEvent.reconciled == False)  # noqa: E712
        .distinct()
        .all()
    )
    for (wamid,) in unmatched:
        matched_job = (
            db.query(WhatsAppOutboundJob)
            .filter(WhatsAppOutboundJob.provider_message_id == wamid)
            .first()
        )
        if matched_job:
            summary["reconciled_statuses"] += reconcile_unmatched_status_events_for_job(db, matched_job)

    db.commit()
    upsert_worker_heartbeat(
        db,
        worker_name=worker_id,
        worker_role="recovery",
        processed_delta=sum(summary.values()),
        details=summary,
    )
    return summary


async def drain_pending_work(db: Optional[Session] = None, max_cycles: int = 200) -> Dict[str, int]:
    """Deterministically drain conversation, delivery, and recovery queues (useful for tests/CLI)."""
    processed_turns = 0
    delivered_msgs = 0
    for _ in range(max_cycles):
        did_conv = await process_one_conversation_job(db=db)
        did_out = await process_one_outbound_job(db=db)
        if did_conv:
            processed_turns += 1
        if did_out:
            delivered_msgs += 1
        if not did_conv and not did_out:
            break
    recovery = run_recovery_pass(db=db)
    return {
        "processed_turns": processed_turns,
        "delivered_msgs": delivered_msgs,
        **recovery,
    }


async def run_conversation_worker_loop(poll_idle: float = 0.25) -> None:
    while True:
        try:
            worked = await process_one_conversation_job()
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("Conversation worker iteration failed")
            worked = False
        await asyncio.sleep(0.02 if worked else poll_idle)


async def run_delivery_worker_loop(poll_idle: float = 0.25) -> None:
    while True:
        try:
            worked = await process_one_outbound_job()
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("Delivery worker iteration failed")
            worked = False
        await asyncio.sleep(0.02 if worked else poll_idle)


async def run_recovery_worker_loop(interval_seconds: float = 10.0) -> None:
    while True:
        try:
            run_recovery_pass()
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("Recovery worker iteration failed")
        await asyncio.sleep(interval_seconds)


async def run_all_workers() -> None:
    """Run conversation, delivery, and recovery workers concurrently in a standalone process."""
    await asyncio.gather(
        run_conversation_worker_loop(),
        run_delivery_worker_loop(),
        run_recovery_worker_loop(),
    )
