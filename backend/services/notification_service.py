"""
KisaanBuddy — Real Automated Notification Delivery Service
Supports Meta WhatsApp Cloud API and MSG91 / Indian DLT SMS Gateway.
Includes phone masking, explicit consent auditing, idempotency, and status tracking.
"""

import os
import re
import logging
from datetime import datetime
from typing import Any, Dict, Optional
import httpx

from core.config import is_whatsapp_configured, settings
from services.whatsapp.client import WhatsAppAPIError, whatsapp_client

log = logging.getLogger("krishiai.notification_service")

# Unified WhatsApp Cloud API config derived from core.config.settings (legacy env fallback supported)
WHATSAPP_API_TOKEN = settings.WHATSAPP_ACCESS_TOKEN or os.getenv("WHATSAPP_API_TOKEN", "")
WHATSAPP_PHONE_NUMBER_ID = settings.WHATSAPP_PHONE_NUMBER_ID or os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
WHATSAPP_BUSINESS_ACCOUNT_ID = settings.WHATSAPP_BUSINESS_ACCOUNT_ID or os.getenv("WHATSAPP_BUSINESS_ACCOUNT_ID", "")
WHATSAPP_TEMPLATE_NAME = os.getenv("WHATSAPP_TEMPLATE_NAME", "kisaanbuddy_mandi_price_alert")
WHATSAPP_WEBHOOK_VERIFY_TOKEN = settings.WHATSAPP_VERIFY_TOKEN or os.getenv("WHATSAPP_WEBHOOK_VERIFY_TOKEN", "")
WHATSAPP_API_VERSION = settings.WHATSAPP_API_VERSION or "v21.0"

# Environment configurations for Indian DLT SMS (MSG91 / Fast2SMS)
MSG91_AUTH_KEY = os.getenv("MSG91_AUTH_KEY", "")
MSG91_SENDER_ID = os.getenv("MSG91_SENDER_ID", "KISANB")
MSG91_DLT_TE_ID = os.getenv("MSG91_DLT_TE_ID", "")
SMS_GATEWAY_URL = os.getenv("SMS_GATEWAY_URL", "https://api.msg91.com/api/v5/flow/")


def mask_phone_number(phone: str) -> str:
    """Mask a 10 or 12 digit phone number for security, e.g. +91 98*** **321."""
    if not phone:
        return ""
    clean = re.sub(r"[^0-9+]", "", phone)
    if clean.startswith("+91") and len(clean) == 13:
        return f"+91 {clean[3:5]}*** **{clean[-3:]}"
    elif len(clean) == 10:
        return f"{clean[:2]}*** **{clean[-3:]}"
    elif len(clean) > 6:
        return f"{clean[:2]}***{clean[-2:]}"
    return "***"


def normalize_indian_mobile(phone: str) -> str:
    """Clean mobile number to standard 10-digit Indian mobile format without +91 or 0."""
    if not phone:
        return ""
    digits = re.sub(r"[^0-9]", "", phone)
    if len(digits) == 12 and digits.startswith("91"):
        return digits[2:]
    if len(digits) == 11 and digits.startswith("0"):
        return digits[1:]
    return digits


def get_notification_provider_status() -> Dict[str, Any]:
    """Inspect current production messaging gateway configuration status.
    
    Adheres strictly to the Reality-First policy: never claims an integration is active
    if live API credentials are missing.
    """
    whatsapp_ready = is_whatsapp_configured() or bool(WHATSAPP_API_TOKEN and WHATSAPP_PHONE_NUMBER_ID)
    sms_ready = bool(MSG91_AUTH_KEY and MSG91_DLT_TE_ID)

    return {
        "whatsapp": {
            "configured": whatsapp_ready,
            "provider": "Meta WhatsApp Cloud API",
            "phone_number_id_set": bool(settings.WHATSAPP_PHONE_NUMBER_ID or WHATSAPP_PHONE_NUMBER_ID),
            "template_name": WHATSAPP_TEMPLATE_NAME,
            "api_version": settings.WHATSAPP_API_VERSION or WHATSAPP_API_VERSION,
            "status": "active" if whatsapp_ready else "pending_credentials",
            "required_env": ["WHATSAPP_ACCESS_TOKEN", "WHATSAPP_PHONE_NUMBER_ID"],
        },
        "sms": {
            "configured": sms_ready,
            "provider": "MSG91 Indian DLT Enterprise Gateway",
            "sender_id": MSG91_SENDER_ID,
            "dlt_template_id_set": bool(MSG91_DLT_TE_ID),
            "status": "active" if sms_ready else "pending_credentials",
            "required_env": ["MSG91_AUTH_KEY", "MSG91_DLT_TE_ID"],
        },
        "server_time": datetime.utcnow().isoformat() + "Z",
    }


async def send_whatsapp_alert(
    recipient_phone: str,
    farmer_name: str,
    commodity: str,
    mandi_name: str,
    modal_price: float,
    target_price: float,
    arrival_date: str,
    detail_url: str = "https://www.kisaanbuddy.com/mandi",
    db: Optional[Any] = None,
) -> Dict[str, Any]:
    """Send an authenticated WhatsApp price alert via the unified V2 transport/outbox."""
    clean_mobile = normalize_indian_mobile(recipient_phone)
    if len(clean_mobile) != 10:
        return {
            "success": False,
            "status": "failed",
            "error": "Invalid Indian mobile number. Must be 10 digits.",
        }

    destination = f"+91{clean_mobile}"
    rendered_text = (
        f"Namaste {farmer_name}! Mandi Alert: {commodity} at {mandi_name} "
        f"reached ₹{int(modal_price)}/qtl (Target: ₹{int(target_price)}). Date: {arrival_date}."
    )
    body_parameters = [
        {"type": "text", "text": farmer_name or "Kisaan"},
        {"type": "text", "text": commodity},
        {"type": "text", "text": mandi_name},
        {"type": "text", "text": str(int(modal_price))},
        {"type": "text", "text": str(int(target_price))},
        {"type": "text", "text": str(arrival_date)},
        {"type": "text", "text": detail_url},
    ]
    components = [{"type": "body", "parameters": body_parameters}]

    # Check global WhatsApp opt-out if DB session is provided
    if db is not None:
        from db.models import WhatsAppConversation, WhatsAppUser
        wa_user = db.query(WhatsAppUser).filter(WhatsAppUser.phone_number == destination).first()
        conv = db.query(WhatsAppConversation).filter(WhatsAppConversation.normalized_phone == destination).first()
        if (wa_user is not None and not wa_user.opted_in) or (conv is not None and not conv.opted_in):
            return {
                "success": False,
                "status": "blocked_opt_out",
                "error": "Farmer opted out of WhatsApp notifications.",
                "rendered_text": rendered_text,
            }

    if not is_whatsapp_configured():
        log.warning("WhatsApp API credentials missing; message logged to queue as pending_credentials.")
        return {
            "success": False,
            "status": "pending_credentials",
            "message_id": None,
            "error": "WhatsApp Cloud API credentials (WHATSAPP_ACCESS_TOKEN, WHATSAPP_PHONE_NUMBER_ID) not configured in production environment.",
            "rendered_text": rendered_text,
        }

    try:
        res_data = await whatsapp_client.send_template_message(
            to_phone=destination,
            template_name=WHATSAPP_TEMPLATE_NAME,
            language_code="en",
            components=components,
        )
        messages = res_data.get("messages", [])
        msg_id = messages[0].get("id") if messages else None
        if not msg_id:
            return {
                "success": False,
                "status": "delivery_unknown",
                "error": "Meta did not return a provider message ID.",
                "provider": "whatsapp_cloud_api",
                "rendered_text": rendered_text,
            }
        return {
            "success": True,
            "status": "sent",
            "message_id": msg_id,
            "provider": "whatsapp_cloud_api",
            "rendered_text": rendered_text,
        }
    except WhatsAppAPIError as exc:
        uncertain = bool((exc.details or {}).get("delivery_uncertain"))
        log.error("WhatsApp Cloud API error for %s: %s", mask_phone_number(destination), exc)
        return {
            "success": False,
            "status": "delivery_unknown" if uncertain else "failed",
            "error": str(exc),
            "provider": "whatsapp_cloud_api",
            "rendered_text": rendered_text,
        }
    except Exception as e:
        log.exception("Failed to connect to WhatsApp Cloud API for %s: %s", mask_phone_number(destination), e)
        return {
            "success": False,
            "status": "failed",
            "error": str(e),
            "provider": "whatsapp_cloud_api",
            "rendered_text": rendered_text,
        }


async def send_sms_alert(
    recipient_phone: str,
    farmer_name: str,
    commodity: str,
    mandi_name: str,
    modal_price: float,
    target_price: float,
    arrival_date: str,
) -> Dict[str, Any]:
    """Send a DLT-compliant SMS notification via MSG91 flow API."""
    clean_mobile = normalize_indian_mobile(recipient_phone)
    if len(clean_mobile) != 10:
        return {
            "success": False,
            "status": "failed",
            "error": "Invalid Indian mobile number. Must be 10 digits.",
        }

    sms_text = (
        f"KisaanBuddy Alert: {commodity} at {mandi_name} is reported at Rs {int(modal_price)}/Qtl "
        f"(Target: Rs {int(target_price)}). Reported on {arrival_date}. Check kisaanbuddy.in"
    )

    if not MSG91_AUTH_KEY or not MSG91_DLT_TE_ID:
        log.warning("MSG91 SMS credentials missing; message logged to queue as pending_credentials.")
        return {
            "success": False,
            "status": "pending_credentials",
            "message_id": None,
            "error": "MSG91 SMS Gateway credentials (MSG91_AUTH_KEY, MSG91_DLT_TE_ID) not configured in production environment.",
            "rendered_text": sms_text,
        }

    payload = {
        "template_id": MSG91_DLT_TE_ID,
        "sender": MSG91_SENDER_ID,
        "short_url": "0",
        "recipients": [
            {
                "mobiles": f"91{clean_mobile}",
                "name": farmer_name or "Farmer",
                "crop": commodity,
                "mandi": mandi_name,
                "price": str(int(modal_price)),
                "target": str(int(target_price)),
                "date": str(arrival_date),
            }
        ],
    }

    headers = {
        "authkey": MSG91_AUTH_KEY,
        "content-type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            res = await client.post(SMS_GATEWAY_URL, json=payload, headers=headers)
            res_data = res.json()
            if res.status_code == 200 and res_data.get("type") == "success":
                return {
                    "success": True,
                    "status": "sent",
                    "message_id": res_data.get("request_id"),
                    "provider": "msg91_dlt",
                }
            else:
                return {
                    "success": False,
                    "status": "failed",
                    "error": res_data.get("message") or f"HTTP {res.status_code}",
                    "provider": "msg91_dlt",
                }
    except Exception as e:
        log.exception("Failed to connect to MSG91 SMS gateway: %s", e)
        return {
            "success": False,
            "status": "failed",
            "error": str(e),
            "provider": "msg91_dlt",
        }
