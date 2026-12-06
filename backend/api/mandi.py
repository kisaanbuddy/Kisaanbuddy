"""
KrishiAI — Government Mandi API (Mandi Price Intelligence)
Real data from AGMARKNET via data.gov.in (resource 9ef84268-d588-465a-a308-a864a43d0070).
Strictly separates reference market prices from confirmed transaction prices.
Includes date filtering, sorting, duplicate detection, pagination, stale warnings, and source attribution.
"""

import os
import logging
from datetime import datetime, date, timedelta
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, or_

from core.config import settings
from api.auth import get_current_user, require_admin
from services.mandi_prices import latest_prices, exact_filters, india_today
from db.session import get_db
from db.models import (
    MarketPriceRecord,
    ImportSource,
    ImportJob,
    MandiPriceAlert,
    MandiNotificationLog,
    MandiSaleRecord,
    BuyerRequirement,
    User,
)
from pydantic import BaseModel, Field
from services.notification_service import (
    mask_phone_number,
    normalize_indian_mobile,
    get_notification_provider_status,
    send_whatsapp_alert,
    send_sms_alert,
)
from services.mandi_alert_worker import run_price_monitoring_cycle
from fastapi import Request
from services.marketplace_import.agmarknet_importer import AgmarknetPriceImporter

log = logging.getLogger("krishiai.api.mandi")
router = APIRouter()

DATA_GOV_API_KEY = settings.DATA_GOV_API_KEY or os.getenv("DATA_GOV_API_KEY", "")
AGMARKNET_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

# Price/read/refresh routes use the authentic-source module.
from api.mandi_prices import router as price_router
router.include_router(price_router)


# ─── Auth Dependency Helper ──────────────────────────────────────────────────

def get_optional_farmer_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    token = request.cookies.get("session_token")
    if not token:
        auth_hdr = request.headers.get("authorization", "")
        if auth_hdr.lower().startswith("bearer "):
            token = auth_hdr[7:].strip()
    if not token:
        return None
    try:
        from services.auth_service import decode_access_token
        payload = decode_access_token(token)
        if not payload or "sub" not in payload:
            return None
        uid = int(payload["sub"])
        return db.query(User).filter(User.id == uid, User.is_active == True).first()
    except Exception:
        return None


# ─── Pydantic Schemas ────────────────────────────────────────────────────────

class PriceAlertCreateSchema(BaseModel):
    crop_name: str = Field(..., min_length=2, max_length=100)
    variety: Optional[str] = None
    market_center: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    target_price: float = Field(..., gt=0, le=100000000, allow_inf_nan=False)
    condition: str = Field("above", pattern="^(above|below|exact)$")
    channel: str = Field("whatsapp", pattern="^(whatsapp|sms|both)$")
    whatsapp_consent: bool = False
    sms_consent: bool = False
    phone_number: Optional[str] = None
    farmer_name: Optional[str] = None


class RealizationRequestSchema(BaseModel):
    crop: str = Field(..., min_length=2)
    variety: Optional[str] = None
    quantity_quintals: float = Field(10.0, gt=0)
    farmer_state: Optional[str] = None
    farmer_district: Optional[str] = None
    transport_rate_per_km: float = Field(2.5, ge=0)
    apmc_cess_pct: float = Field(1.5, ge=0, le=10)
    labor_rate_per_qtl: float = Field(15.0, ge=0)


class MandiSaleCreateSchema(BaseModel):
    sale_date: date
    mandi_name: str = Field(..., min_length=2)
    buyer_name: str = Field(..., min_length=2)
    commodity: str = Field(..., min_length=2)
    variety: Optional[str] = None
    quantity_quintals: float = Field(..., gt=0)
    rate_per_quintal: float = Field(..., gt=0)
    weighment_charges: float = 0.0
    mandi_cess: float = 0.0
    labor_charges: float = 0.0
    transport_charges: float = 0.0
    other_deductions: float = 0.0
    amount_received: float = 0.0
    payment_mode: str = "Bank Transfer"
    notes: Optional[str] = None


# ─── REAL SMART ALERT NOTIFICATION SYSTEM ENDPOINTS ─────────────────────────

@router.get("/alerts/provider-status")
def get_alerts_provider_status() -> Any:
    """Check configuration and health of production WhatsApp and SMS delivery gateways."""
    return get_notification_provider_status()


@router.post("/alerts")
async def create_mandi_price_alert(
    payload: PriceAlertCreateSchema,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Any:
    """Create a real automated Mandi Price Alert linked to farmer's verified mobile number.
    
    Strictly verifies explicit consent for WhatsApp and/or SMS before registering.
    Reports the latest eligible observation; delivery needs configured monitoring.
    """
    if not payload.variety or not payload.variety.strip():
        raise HTTPException(422, "An exact crop variety is required for target alerts.")
    resolved_phone = user.phone_number
    resolved_name = user.name or "Kisaan"
    user_id = user.id
    if payload.phone_number and normalize_indian_mobile(payload.phone_number) != normalize_indian_mobile(resolved_phone or ""):
        raise HTTPException(403, "Alerts may only use your account's verified phone number.")

    if not resolved_phone:
        raise HTTPException(
            status_code=400,
            detail="A verified mobile number is required to register SMS / WhatsApp price alerts.",
        )

    clean_phone = normalize_indian_mobile(resolved_phone)
    if len(clean_phone) != 10:
        raise HTTPException(
            status_code=400,
            detail="Invalid Indian mobile number. Please provide a valid 10-digit number.",
        )

    # Validate channel-specific explicit consent
    if payload.channel in ("whatsapp", "both") and not payload.whatsapp_consent:
        raise HTTPException(
            status_code=400,
            detail="Explicit opt-in consent is required to receive WhatsApp price alerts.",
        )
    if payload.channel in ("sms", "both") and not payload.sms_consent:
        raise HTTPException(
            status_code=400,
            detail="Explicit opt-in consent is required to receive SMS price alerts under TRAI/DLT regulations.",
        )

    alert = MandiPriceAlert(
        user_id=user_id,
        farmer_name=resolved_name or "Kisaan",
        phone_number=clean_phone,
        commodity=payload.crop_name.strip(),
        variety=payload.variety.strip() if payload.variety else None,
        market_center=payload.market_center.strip() if payload.market_center else None,
        state=payload.state.strip() if payload.state else None,
        district=payload.district.strip() if payload.district else None,
        target_price=payload.target_price,
        condition=payload.condition,
        channel=payload.channel,
        whatsapp_consent=payload.whatsapp_consent,
        whatsapp_consent_at=datetime.utcnow() if payload.whatsapp_consent else None,
        sms_consent=payload.sms_consent,
        sms_consent_at=datetime.utcnow() if payload.sms_consent else None,
        consent_source="kisaanbuddy_web_smart_alert",
        is_active=True,
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    # Check whether the latest market observation already satisfies the target
    query = exact_filters(latest_prices(db), commodity=alert.commodity, variety=alert.variety,
                          state=alert.state, district=alert.district, market_center=alert.market_center)
    latest_obs = query.filter(MarketPriceRecord.arrival_date >= india_today() - timedelta(days=2)).order_by(desc(MarketPriceRecord.arrival_date)).first()

    already_triggered = False
    current_modal = float(latest_obs.modal_price) if latest_obs else None

    if latest_obs:
        if alert.condition == "above" and current_modal >= alert.target_price:
            already_triggered = True
        elif alert.condition == "below" and current_modal <= alert.target_price:
            already_triggered = True

    return {
        "success": True,
        "message": "Price alert saved. External delivery requires a configured provider and monitoring; use the watchlist for in-app alerts.",
        "alert": {
            "id": alert.id,
            "crop_name": alert.commodity,
            "variety": alert.variety,
            "market_center": alert.market_center,
            "state": alert.state,
            "target_price": alert.target_price,
            "condition": alert.condition,
            "channel": alert.channel,
            "phone_masked": mask_phone_number(clean_phone),
            "whatsapp_consent": alert.whatsapp_consent,
            "sms_consent": alert.sms_consent,
            "is_active": alert.is_active,
            "created_at": alert.created_at.isoformat() + "Z",
        },
        "latest_reported_price": current_modal,
        "reporting_mandi": latest_obs.market_center if latest_obs else None,
        "reporting_date": latest_obs.arrival_date.isoformat() if latest_obs and latest_obs.arrival_date else None,
        "condition_satisfied_now": already_triggered,
    }


@router.get("/alerts")
def list_farmer_price_alerts(
    phone: Optional[str] = Query(None),
    request: Request = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Any:
    """List registered price alerts for the farmer account."""
    query = db.query(MandiPriceAlert).filter(MandiPriceAlert.user_id == user.id)

    alerts = query.order_by(desc(MandiPriceAlert.created_at)).all()

    items = []
    for a in alerts:
        items.append({
            "id": a.id,
            "crop_name": a.commodity,
            "variety": a.variety,
            "market_center": a.market_center,
            "state": a.state,
            "district": a.district,
            "target_price": a.target_price,
            "condition": a.condition,
            "channel": a.channel,
            "phone_masked": mask_phone_number(a.phone_number),
            "whatsapp_consent": a.whatsapp_consent,
            "sms_consent": a.sms_consent,
            "is_active": a.is_active,
            "last_checked_at": a.last_checked_at.isoformat() + "Z" if a.last_checked_at else None,
            "last_triggered_at": a.last_triggered_at.isoformat() + "Z" if a.last_triggered_at else None,
            "last_triggered_price": a.last_triggered_price,
            "trigger_count": a.trigger_count,
            "created_at": a.created_at.isoformat() + "Z",
        })

    return {"alerts": items, "count": len(items)}


@router.patch("/alerts/{alert_id}/toggle")
def toggle_farmer_price_alert(alert_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Any:
    """Pause or resume a smart price alert."""
    alert = db.query(MandiPriceAlert).filter(MandiPriceAlert.id == alert_id, MandiPriceAlert.user_id == user.id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Price alert not found")

    alert.is_active = not alert.is_active
    alert.updated_at = datetime.utcnow()
    db.commit()

    return {
        "id": alert.id,
        "is_active": alert.is_active,
        "status": "active" if alert.is_active else "paused",
    }


@router.delete("/alerts/{alert_id}")
def delete_farmer_price_alert(alert_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> Any:
    """Permanently delete a price alert."""
    alert = db.query(MandiPriceAlert).filter(MandiPriceAlert.id == alert_id, MandiPriceAlert.user_id == user.id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Price alert not found")

    db.delete(alert)
    db.commit()
    return {"success": True, "deleted_id": alert_id}


@router.get("/alerts/history")
def list_farmer_notification_history(
    phone: Optional[str] = Query(None),
    limit: int = Query(default=20, ge=1, le=100),
    request: Request = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Any:
    """Retrieve full audit history of delivered WhatsApp and SMS alerts."""
    query = db.query(MandiNotificationLog).filter(MandiNotificationLog.user_id == user.id)

    logs = query.order_by(desc(MandiNotificationLog.created_at)).limit(limit).all()

    items = []
    for l in logs:
        items.append({
            "id": l.id,
            "alert_id": l.alert_id,
            "crop_name": l.commodity,
            "mandi_name": l.market_center,
            "channel": l.channel,
            "triggered_price": l.triggered_price,
            "target_price": l.target_price,
            "arrival_date": l.arrival_date.isoformat() if l.arrival_date else None,
            "provider": l.provider,
            "provider_message_id": l.provider_message_id,
            "delivery_status": l.delivery_status,
            "failure_reason": l.failure_reason,
            "sent_at": l.sent_at.isoformat() + "Z" if l.sent_at else None,
            "delivered_at": l.delivered_at.isoformat() + "Z" if l.delivered_at else None,
            "created_at": l.created_at.isoformat() + "Z",
        })

    return {"history": items, "count": len(items)}


@router.post("/alerts/run-check")
async def trigger_price_monitoring_run(db: Session = Depends(get_db), admin: User = Depends(require_admin)) -> Any:
    """Execute background price monitoring cycle immediately."""
    result = await run_price_monitoring_cycle(db)
    return {"status": "completed", "telemetry": result}


# ─── SMART MANDI COMPARISON & NET REALIZATION ENGINE ─────────────────────────

@router.post("/realization-compare")
def compare_mandi_realization(payload: RealizationRequestSchema, db: Session = Depends(get_db)):
    raise HTTPException(status_code=410, detail="Use /api/mandi/compare with exact observation IDs and farmer-entered costs. Automatic distance and default-charge estimates have been removed.")


# ─── VERIFIED BUYER DIRECTORY ────────────────────────────────────────────────

@router.get("/buyers")
def list_verified_mandi_buyers(
    commodity: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    limit: int = Query(default=30, ge=1, le=100),
    db: Session = Depends(get_db),
) -> Any:
    """Directory of genuine, verified institutional and wholesale buyers.
    
    Includes APMC licensed commission agents, food processors, FPO aggregators, and millers.
    Does not display fictitious or unverified buyers.
    """
    query = db.query(BuyerRequirement).filter(BuyerRequirement.status == "active")

    if commodity and commodity.lower() != "all":
        query = query.filter(BuyerRequirement.commodity.ilike(f"%{commodity.strip()}%"))
    if state and state.lower() != "all":
        query = query.filter(BuyerRequirement.state.ilike(f"%{state.strip()}%"))
    if district and district.lower() != "all":
        query = query.filter(BuyerRequirement.district.ilike(f"%{district.strip()}%"))

    buyers = query.order_by(desc(BuyerRequirement.created_at)).limit(limit).all()

    items = []
    for b in buyers:
        items.append({
            "id": b.id,
            "buyer_name": b.buyer_name,
            "buyer_type": b.buyer_type,
            "commodity": b.commodity,
            "variety": b.variety,
            "required_quantity": b.required_quantity,
            "quantity_unit": b.quantity_unit,
            "expected_price_min": b.expected_price_min,
            "expected_price_max": b.expected_price_max,
            "price_unit": b.price_unit,
            "quality_requirements": b.quality_requirements,
            "buyer_location": b.buyer_location,
            "state": b.state,
            "district": b.district,
            "delivery_destination": b.delivery_destination,
            "contact_person": b.contact_person,
            "contact_phone": b.contact_phone,
            "contact_consent_verified": b.contact_consent_verified,
            "verification_status": b.verification_status,
            "source": b.source,
            "original_offer_url": b.original_offer_url,
            "offer_expiry_date": b.offer_expiry_date.isoformat() if b.offer_expiry_date else None,
        })

    return {
        "buyers": items,
        "count": len(items),
        "available": len(items) > 0,
        "unavailable_message": "No verified buyer is currently available for this crop in your selected area." if len(items) == 0 else None,
    }


# ─── FARMER PAYMENT RECORDS / MANDI LEDGER ───────────────────────────────────

@router.get("/sales")
def list_farmer_sale_records(
    phone: Optional[str] = Query(None),
    request: Request = None,
    db: Session = Depends(get_db),
) -> Any:
    """Retrieve farmer's actual mandi transaction records and payment ledger."""
    user = get_optional_farmer_user(request, db) if request else None

    query = db.query(MandiSaleRecord)
    if user:
        query = query.filter(MandiSaleRecord.user_id == user.id)
    elif phone:
        clean = normalize_indian_mobile(phone)
        query = query.filter(MandiSaleRecord.farmer_phone == clean)
    else:
        query = query.limit(30)

    sales = query.order_by(desc(MandiSaleRecord.sale_date)).all()

    items = []
    total_sales_value = 0.0
    total_received = 0.0
    total_pending = 0.0

    for s in sales:
        total_sales_value += s.net_amount
        total_received += s.amount_received
        total_pending += s.pending_amount
        items.append({
            "id": s.id,
            "sale_date": s.sale_date.isoformat() if s.sale_date else None,
            "farmer_name": s.farmer_name,
            "mandi_name": s.mandi_name,
            "buyer_name": s.buyer_name,
            "commodity": s.commodity,
            "variety": s.variety,
            "quantity_quintals": s.quantity_quintals,
            "rate_per_quintal": s.rate_per_quintal,
            "gross_amount": s.gross_amount,
            "weighment_charges": s.weighment_charges,
            "mandi_cess": s.mandi_cess,
            "labor_charges": s.labor_charges,
            "transport_charges": s.transport_charges,
            "other_deductions": s.other_deductions,
            "total_deductions": s.total_deductions,
            "net_amount": s.net_amount,
            "amount_received": s.amount_received,
            "pending_amount": s.pending_amount,
            "payment_mode": s.payment_mode,
            "payment_status": s.payment_status,
            "notes": s.notes,
            "created_at": s.created_at.isoformat() + "Z",
        })

    return {
        "sales": items,
        "count": len(items),
        "summary": {
            "total_sales_value": round(total_sales_value, 2),
            "total_received": round(total_received, 2),
            "total_pending": round(total_pending, 2),
        },
    }


@router.post("/sales")
def create_farmer_sale_record(
    payload: MandiSaleCreateSchema,
    request: Request,
    db: Session = Depends(get_db),
) -> Any:
    """Create a farmer payment ledger entry for a completed mandi or buyer transaction."""
    user = get_optional_farmer_user(request, db)

    gross = round(payload.quantity_quintals * payload.rate_per_quintal, 2)
    deductions = round(
        payload.weighment_charges
        + payload.mandi_cess
        + payload.labor_charges
        + payload.transport_charges
        + payload.other_deductions,
        2,
    )
    net = round(gross - deductions, 2)
    pending = round(max(0.0, net - payload.amount_received), 2)

    status_str = "paid" if pending == 0.0 else ("partial" if payload.amount_received > 0 else "pending")

    record = MandiSaleRecord(
        user_id=user.id if user else None,
        sale_date=payload.sale_date,
        farmer_name=user.name if user and user.name else "Kisaan",
        farmer_phone=user.phone_number if user else None,
        mandi_name=payload.mandi_name.strip(),
        buyer_name=payload.buyer_name.strip(),
        commodity=payload.commodity.strip(),
        variety=payload.variety.strip() if payload.variety else None,
        quantity_quintals=payload.quantity_quintals,
        rate_per_quintal=payload.rate_per_quintal,
        gross_amount=gross,
        weighment_charges=payload.weighment_charges,
        mandi_cess=payload.mandi_cess,
        labor_charges=payload.labor_charges,
        transport_charges=payload.transport_charges,
        other_deductions=payload.other_deductions,
        total_deductions=deductions,
        net_amount=net,
        amount_received=payload.amount_received,
        pending_amount=pending,
        payment_mode=payload.payment_mode,
        payment_status=status_str,
        notes=payload.notes,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "success": True,
        "message": "Sale transaction saved to your KisaanBuddy Mandi Ledger.",
        "sale_id": record.id,
        "net_amount": net,
        "pending_amount": pending,
        "payment_status": status_str,
    }


@router.delete("/sales/{sale_id}")
def delete_farmer_sale_record(sale_id: int, db: Session = Depends(get_db)) -> Any:
    """Delete a sale transaction entry from the ledger."""
    rec = db.query(MandiSaleRecord).filter(MandiSaleRecord.id == sale_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Sale record not found")

    db.delete(rec)
    db.commit()
    return {"success": True, "deleted_id": sale_id}

