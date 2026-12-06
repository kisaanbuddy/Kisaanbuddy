"""Isolated authorization, provenance, scope and durable-notification tests."""
from datetime import datetime, timedelta
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from api.mandi_preferences import router
from api.mandi import router as legacy_router
from api.auth import get_current_user
from db.session import Base, get_db
from db.models import User, MarketPriceRecord, MandiPriceAlert
from db.mandi_preferences import MandiInboxNotification
from services.mandi_prices import AGMARKNET_URL, india_today


@pytest.fixture
def ctx():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    users = [User(phone_number="9000000001", name="Test 1"), User(phone_number="9000000002", name="Test 2")]
    session.add_all(users); session.commit()
    actor = [users[0]]
    app = FastAPI(); app.include_router(router, prefix="/api/mandi/preferences")
    app.include_router(legacy_router, prefix="/api/mandi")
    app.dependency_overrides[get_db] = lambda: session
    app.dependency_overrides[get_current_user] = lambda: actor[0]
    with TestClient(app) as client:
        yield client, session, actor, users, app
    session.close(); engine.dispose()


BASE = "/api/mandi/preferences"
SCOPE = {"kind": "crop", "commodity": "Wheat", "variety": "Sharbati", "state": "Madhya Pradesh", "district": "Sehore", "market_center": "Sehore", "target_price": 2200}


def observation(db, **changes):
    values = dict(commodity="Wheat", variety="Sharbati", state="Madhya Pradesh", district="Sehore", market_center="Sehore",
                  arrival_date=india_today(), min_price=2100, modal_price=2400, max_price=2500,
                  source_url=AGMARKNET_URL, source_name="AGMARKNET OGD API", data_retrieval_timestamp=datetime.utcnow())
    values.update(changes)
    row = MarketPriceRecord(**values); db.add(row); db.commit(); return row


def test_requires_authentication(ctx):
    c, db, actor, users, app = ctx
    del app.dependency_overrides[get_current_user]
    assert c.get(BASE+"/watchlist").status_code == 401
    assert c.get(BASE+"/notifications").status_code == 401
    assert c.post(BASE+"/watchlist", json=SCOPE).status_code == 401
    for path in ("/alerts", "/alerts/history"):
        assert c.get("/api/mandi"+path).status_code == 401
    assert c.patch("/api/mandi/alerts/1/toggle").status_code == 401
    assert c.delete("/api/mandi/alerts/1").status_code == 401
    assert c.post("/api/mandi/alerts/run-check").status_code == 401


def test_watchlist_ownership_scope_dedup_and_delete(ctx):
    c, db, actor, users, app = ctx
    saved = c.post(BASE+"/watchlist", json=SCOPE).json()
    again = c.post(BASE+"/watchlist", json={**SCOPE, "commodity": " wheat "}).json()
    assert saved["id"] == again["id"]
    actor[0] = users[1]
    assert c.get(BASE+"/watchlist").json()["items"] == []
    assert c.patch(BASE+f'/watchlist/{saved["id"]}', json={"target_price": 1}).status_code == 404
    assert c.delete(BASE+f'/watchlist/{saved["id"]}').status_code == 404
    actor[0] = users[0]
    assert c.delete(BASE+f'/watchlist/{saved["id"]}').status_code == 200
    assert c.get(BASE+"/watchlist").json()["items"] == []


@pytest.mark.parametrize("payload", [{**SCOPE, "user_id": 2}, {**SCOPE, "target_price": -1}, {**SCOPE, "variety": None}, {"kind": "mandi", "market_center": "Sehore"}, {"kind": "crop", "commodity": "   "}])
def test_rejects_ambiguous_or_spoofed_input(ctx, payload):
    assert ctx[0].post(BASE+"/watchlist", json=payload).status_code == 422


def test_notifications_are_durable_scoped_and_idempotent(ctx):
    c, db, actor, users, app = ctx
    saved = c.post(BASE+"/watchlist", json=SCOPE).json()
    observation(db)
    first = c.get(BASE+"/notifications").json()
    assert first["unread_count"] == 1
    notification = first["items"][0]
    assert notification["unit"] == "INR/quintal"
    assert notification["source_url"] == AGMARKNET_URL
    assert c.get(BASE+"/notifications").json()["unread_count"] == 1
    actor[0] = users[1]
    assert c.get(BASE+"/notifications").json()["items"] == []
    assert c.post(BASE+f'/notifications/{notification["id"]}/read').status_code == 404
    actor[0] = users[0]
    assert c.post(BASE+f'/notifications/{notification["id"]}/read').status_code == 200
    assert c.get(BASE+"/notifications").json()["unread_count"] == 0
    c.delete(BASE+f'/watchlist/{saved["id"]}')
    assert db.query(MandiInboxNotification).count() == 0


def test_stale_untrusted_foreign_variety_and_future_do_not_alert(ctx):
    c, db, *_ = ctx
    c.post(BASE+"/watchlist", json=SCOPE)
    observation(db, source_url="https://agmarknet.gov.in/")
    observation(db, variety="Other")
    observation(db, district="Other")
    observation(db, arrival_date=india_today()-timedelta(days=3))
    observation(db, arrival_date=india_today()+timedelta(days=1))
    assert c.get(BASE+"/notifications").json()["items"] == []


def test_latest_price_and_preference_controls(ctx):
    c, db, *_ = ctx
    saved = c.post(BASE+"/watchlist", json=SCOPE).json()
    observation(db, arrival_date=india_today()-timedelta(days=1))
    observation(db, modal_price=2150)
    assert c.get(BASE+"/notifications").json()["items"] == []
    c.patch(BASE+f'/watchlist/{saved["id"]}', json={"target_price": 2100})
    c.patch(BASE+"/notifications/preferences", json={"enabled": False})
    assert not c.get(BASE+"/watchlist").json()["notifications_enabled"]
    assert c.get(BASE+"/notifications").json()["items"] == []
    c.patch(BASE+"/notifications/preferences", json={"enabled": True})
    c.patch(BASE+f'/watchlist/{saved["id"]}', json={"alerts_enabled": False})
    assert c.get(BASE+"/notifications").json()["items"] == []
    c.patch(BASE+f'/watchlist/{saved["id"]}', json={"alerts_enabled": True})
    assert c.get(BASE+"/notifications").json()["unread_count"] == 1


def test_legacy_alerts_are_account_scoped_and_monitoring_is_admin_only(ctx):
    c, db, actor, users, app = ctx
    alert = MandiPriceAlert(user_id=users[0].id, phone_number=users[0].phone_number,
                           commodity="Wheat", variety="Sharbati", target_price=2200)
    db.add(alert); db.commit(); alert_id = alert.id
    actor[0] = users[1]
    assert c.get("/api/mandi/alerts", params={"phone": users[0].phone_number}).json()["alerts"] == []
    assert c.patch(f"/api/mandi/alerts/{alert_id}/toggle").status_code == 404
    assert c.delete(f"/api/mandi/alerts/{alert_id}").status_code == 404
    assert c.post("/api/mandi/alerts/run-check").status_code == 403
    actor[0] = users[0]
    assert c.patch(f"/api/mandi/alerts/{alert_id}/toggle").json()["is_active"] is False


def test_legacy_alert_cannot_target_another_phone_or_unspecified_variety(ctx):
    c, db, actor, users, app = ctx
    payload = {"crop_name": "Wheat", "variety": "Sharbati", "target_price": 2200,
               "whatsapp_consent": True, "phone_number": users[1].phone_number}
    assert c.post("/api/mandi/alerts", json=payload).status_code == 403
    payload.pop("phone_number"); payload.pop("variety")
    assert c.post("/api/mandi/alerts", json=payload).status_code == 422
