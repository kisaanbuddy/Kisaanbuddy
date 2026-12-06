"""Consent-Aware Promotional & Advisory Notification Mechanism for WhatsApp.

Enforces:
1. Explicit farmer opt-in verification (opted_in == True).
2. Immediate respect of STOP opt-outs (never sends to opted-out farmers).
3. 24-hour Meta messaging window enforcement (requires approved templates outside 24h window).
4. Idempotency and deduplication per campaign/announcement.
5. Delivery audit tracking in whatsapp_messages table.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from core.config import settings
from db.models import WhatsAppMessage, WhatsAppUser
from services.whatsapp.client import whatsapp_client
from services.whatsapp.observability import mask_phone_number
from services.whatsapp.pricing import evaluate_message_cost
from services.whatsapp.security import normalize_phone_number

log = logging.getLogger(__name__)

# Meta 24-hour customer care window duration
CUSTOMER_CARE_WINDOW_HOURS = 24


def record_opt_out(phone_number: str, db: Session, source: str = "whatsapp_stop") -> bool:
    """Records farmer opt-out of promotional notifications with timestamp and consent source."""
    from services.whatsapp.v2_adapter import get_active_turn_collector

    norm_phone = normalize_phone_number(phone_number)
    collector = get_active_turn_collector()
    if collector is not None:
        collector.opted_in_update = False
        collector.consent_source = source
        return True

    wa_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == norm_phone).first()
    if wa_user:
        wa_user.opted_in = False
        wa_user.opted_out_at = datetime.utcnow()
        wa_user.consent_source = source
        db.commit()
        log.info("Recorded promotional opt-out for %s via %s", mask_phone_number(norm_phone), source)
        return True
    return False


def record_opt_in(phone_number: str, db: Session, source: str = "whatsapp_start") -> bool:
    """Records explicit farmer opt-in to notifications with timestamp and consent source."""
    from services.whatsapp.v2_adapter import get_active_turn_collector

    norm_phone = normalize_phone_number(phone_number)
    collector = get_active_turn_collector()
    if collector is not None:
        collector.opted_in_update = True
        collector.consent_source = source
        return True

    wa_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == norm_phone).first()
    if wa_user:
        wa_user.opted_in = True
        wa_user.opted_in_at = datetime.utcnow()
        wa_user.consent_source = source
        db.commit()
        log.info("Recorded promotional opt-in for %s via %s", mask_phone_number(norm_phone), source)
        return True
    return False


async def send_farming_update(
    recipient_phone: str,
    title: str,
    body: str,
    db: Session,
    campaign_id: Optional[str] = None,
    sender_phone_number_id: Optional[str] = None,
    template_name: Optional[str] = None,
    template_language: str = "en",
    template_components: Optional[List[Dict[str, Any]]] = None,
    queue_only: bool = False,
) -> Dict[str, Any]:
    """Sends a consent-checked farming update or announcement through the unified durable outbox.

    Returns dict with status ('sent', 'queued', 'blocked_opt_out', 'blocked_window', 'duplicate', 'delivery_unknown', 'failed').
    """
    from services.whatsapp.v2_repository import enqueue_outbound_notification
    from services.whatsapp.v2_workers import process_one_outbound_job

    phone = normalize_phone_number(recipient_phone)
    wa_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == phone).first()

    # 1. Explicit Consent Check (fail closed when opted out OR unknown user without opt-in)
    if not wa_user or not wa_user.opted_in:
        log.info("Blocked announcement for %s: farmer has not opted in", mask_phone_number(phone))
        return {
            "status": "blocked_opt_out",
            "message": "Farmer has opted out of promotional notifications.",
            "phone_number": phone,
        }

    # 2. Campaign Deduplication Check (legacy + durable outbox logical ID)
    created_epoch = int(wa_user.created_at.timestamp()) if wa_user and wa_user.created_at else 0
    logical_id = f"promo:{campaign_id}:{phone}:{created_epoch}" if campaign_id else None
    if campaign_id:
        existing = (
            db.query(WhatsAppMessage)
            .filter(
                WhatsAppMessage.phone_number == phone,
                WhatsAppMessage.body.contains(f"CAMPAIGN:{campaign_id}"),
            )
            .first()
        )
        if existing:
            log.info("Blocked duplicate announcement for %s in campaign %s", mask_phone_number(phone), campaign_id)
            return {
                "status": "duplicate",
                "message": "Announcement already delivered to this recipient.",
                "phone_number": phone,
            }

    # 3. 24-Hour Messaging Window Check
    now = datetime.utcnow()
    last_active = wa_user.last_active_at if wa_user and wa_user.last_active_at else None
    within_window = bool(last_active and (now - last_active) < timedelta(hours=CUSTOMER_CARE_WINDOW_HOURS))

    if not within_window and not template_name:
        log.warning(
            "Blocked announcement for %s: outside 24h window without an approved template.",
            mask_phone_number(phone),
        )
        return {
            "status": "blocked_window",
            "message": "Recipient is outside the 24-hour customer care window and no approved template was provided.",
            "phone_number": phone,
        }

    campaign_tag = f"\n\n<!-- CAMPAIGN:{campaign_id} -->" if campaign_id else ""
    full_text = f"📢 *{title}*\n\n{body}{campaign_tag}"

    payload_type = "text" if within_window else "template"
    payload_data = (
        {"text": full_text}
        if within_window
        else {
            "template_name": template_name,
            "language_code": template_language,
            "components": template_components,
            "audit_body": full_text,
        }
    )

    job, created = enqueue_outbound_notification(
        db,
        normalized_phone=phone,
        phone_number_id=sender_phone_number_id,
        payload_type=payload_type,
        payload_data=payload_data,
        message_kind="marketing",
        requires_opt_in=True,
        requires_template_outside_window=True,
        logical_message_id=logical_id,
    )
    if not created:
        log.info("Blocked duplicate announcement for %s in campaign %s via outbox", mask_phone_number(phone), campaign_id)
        return {
            "status": "duplicate",
            "message": "Announcement already delivered or queued for this recipient.",
            "phone_number": phone,
        }

    if queue_only:
        return {"status": "queued", "outbound_job_id": job.id, "phone_number": phone}

    await process_one_outbound_job(db=db, worker_id="promotion-inline-dispatch")
    db.refresh(job)

    if job.status in ("SENT", "DELIVERED", "READ"):
        # Ensure CAMPAIGN marker appears in audit body when template was used
        if campaign_tag and payload_type == "template" and job.provider_message_id:
            msg = db.query(WhatsAppMessage).filter(WhatsAppMessage.message_id == job.provider_message_id).first()
            if msg and campaign_tag not in (msg.body or ""):
                msg.body = (msg.body or "") + campaign_tag
                db.commit()
        return {"status": "sent", "message_id": job.provider_message_id, "phone_number": phone}
    if job.last_error_code == "blocked_opt_out":
        return {"status": "blocked_opt_out", "message": "Farmer has opted out of promotional notifications.", "phone_number": phone}
    if job.last_error_code == "blocked_window":
        return {"status": "blocked_window", "message": "Recipient is outside the 24-hour customer care window.", "phone_number": phone}
    if job.status == "DELIVERY_UNKNOWN":
        return {"status": "delivery_unknown", "error": job.last_error_message, "phone_number": phone}
    return {"status": "failed", "error": job.last_error_message or job.status, "phone_number": phone}
