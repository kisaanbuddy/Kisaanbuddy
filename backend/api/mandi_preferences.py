"""Authenticated watchlist and in-app target alerts; no caller-supplied identity."""
import hashlib
import json
from datetime import datetime
from typing import Literal, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from api.auth import get_current_user
from db.session import get_db
from db.models import User
from db.mandi_preferences import MandiWatch, MandiInboxNotification, MandiNotificationPreference
from services.mandi_watchlist import evaluate_watches

router = APIRouter()


class WatchCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    kind: Literal["crop", "mandi"] = "crop"
    commodity: Optional[str] = Field(None, max_length=100)
    variety: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    district: Optional[str] = Field(None, max_length=100)
    market_center: Optional[str] = Field(None, max_length=150)
    target_price: Optional[float] = Field(None, gt=0, le=100000000)
    alerts_enabled: bool = True

    @field_validator("commodity", "variety", "state", "district", "market_center")
    @classmethod
    def clean_scope(cls, v):
        return " ".join(v.split()) or None if v is not None else None

    @model_validator(mode="after")
    def valid_scope(self):
        if self.kind == "crop" and not self.commodity:
            raise ValueError("Select a commodity to save a crop.")
        if self.kind == "mandi" and not all([self.market_center, self.state, self.district]):
            raise ValueError("A mandi requires its market, district and state.")
        if self.target_price is not None and not all([self.commodity, self.variety]):
            raise ValueError("Target alerts require an exact commodity and variety (INR/quintal).")
        return self


class WatchPatch(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    target_price: Optional[float] = Field(None, gt=0, le=100000000)
    alerts_enabled: Optional[bool] = None


class PreferencePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool


def serialize_watch(w):
    return {k: (getattr(w, k).isoformat() + "Z" if k == "created_at" else getattr(w, k)) for k in
            ("id", "kind", "commodity", "variety", "state", "district", "market_center", "target_price", "alerts_enabled", "created_at")}


def owned_watch(db, user_id, item_id):
    watch = db.query(MandiWatch).filter_by(id=item_id, user_id=user_id).first()
    if not watch:
        raise HTTPException(404, "Watchlist item not found")
    return watch


@router.get("/watchlist")
def list_watchlist(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    pref = db.get(MandiNotificationPreference, user.id)
    return {"items": [serialize_watch(w) for w in db.query(MandiWatch).filter_by(user_id=user.id).order_by(MandiWatch.created_at.desc()).all()],
            "notifications_enabled": pref.enabled if pref else True}


@router.post("/watchlist")
def create_watch(payload: WatchCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    values = payload.model_dump()
    scope = [values[k].casefold() if isinstance(values[k], str) else values[k] for k in ("kind", "commodity", "variety", "state", "district", "market_center")]
    key = hashlib.sha256(json.dumps(scope).encode()).hexdigest()
    existing = db.query(MandiWatch).filter_by(user_id=user.id, scope_key=key).first()
    if existing:
        return serialize_watch(existing)
    if db.query(MandiWatch).filter_by(user_id=user.id).count() >= 100:
        raise HTTPException(409, "Maximum 100 saved items. Remove an item first.")
    watch = MandiWatch(user_id=user.id, scope_key=key, **values)
    db.add(watch)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        watch = db.query(MandiWatch).filter_by(user_id=user.id, scope_key=key).one()
    db.refresh(watch)
    return serialize_watch(watch)


@router.patch("/watchlist/{item_id}")
def update_watch(item_id: int, payload: WatchPatch, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    watch = owned_watch(db, user.id, item_id)
    changes = payload.model_dump(exclude_unset=True)
    if changes.get("target_price") is not None and not (watch.commodity and watch.variety):
        raise HTTPException(422, "Target alerts require an exact commodity and variety.")
    if "alerts_enabled" in changes and changes["alerts_enabled"] is None:
        raise HTTPException(422, "alerts_enabled must be true or false.")
    for key, value in changes.items():
        setattr(watch, key, value)
    db.commit()
    return serialize_watch(watch)


@router.delete("/watchlist/{item_id}")
def remove_watch(item_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    watch = owned_watch(db, user.id, item_id)
    db.query(MandiInboxNotification).filter_by(watch_id=watch.id, user_id=user.id).delete()
    db.delete(watch)
    db.commit()
    return {"deleted_id": item_id}


@router.get("/notifications")
def list_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    evaluate_watches(db, user.id)
    query = db.query(MandiInboxNotification).filter_by(user_id=user.id)
    items = []
    for row in query.order_by(MandiInboxNotification.created_at.desc()).limit(100).all():
        item = {k: getattr(row, k) for k in ("id", "watch_id", "commodity", "variety", "market_center", "state", "district", "modal_price", "target_price", "source_url")}
        item.update(arrival_date=row.arrival_date.isoformat(), read_at=row.read_at.isoformat() + "Z" if row.read_at else None,
                    created_at=row.created_at.isoformat() + "Z", unit="INR/quintal")
        items.append(item)
    return {"items": items, "unread_count": query.filter(MandiInboxNotification.read_at.is_(None)).count()}


@router.post("/notifications/{item_id}/read")
def read_notification(item_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.query(MandiInboxNotification).filter_by(id=item_id, user_id=user.id).first()
    if not row:
        raise HTTPException(404, "Notification not found")
    row.read_at = row.read_at or datetime.utcnow()
    db.commit()
    return {"id": row.id, "read_at": row.read_at.isoformat() + "Z"}


@router.patch("/notifications/preferences")
def set_preferences(payload: PreferencePatch, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.get(MandiNotificationPreference, user.id)
    if row is None:
        row = MandiNotificationPreference(user_id=user.id)
        db.add(row)
    row.enabled = payload.enabled
    db.commit()
    return {"enabled": row.enabled}
