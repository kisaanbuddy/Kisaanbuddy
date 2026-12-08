"""Shared isolated test fixtures & helpers for WhatsApp V2 Phase 2 suites."""
from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.config import settings
from db.models import WhatsAppConversation
from db.session import Base, get_db
from main import app
from services.whatsapp.v2_repository import persist_inbound_webhook_batch
from services.whatsapp.v2_workers import process_one_conversation_job


def make_text_webhook(
    phone: str,
    wamid: str,
    body: str,
    *,
    pid: str = "pid_p2",
    contact_name: str = "Ramesh Farmer",
) -> Dict[str, Any]:
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "e_p2",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {"phone_number_id": pid},
                            "contacts": [{"profile": {"name": contact_name}, "wa_id": phone.lstrip("+")}],
                            "messages": [
                                {
                                    "from": phone.lstrip("+"),
                                    "id": wamid,
                                    "timestamp": "1710000000",
                                    "type": "text",
                                    "text": {"body": body},
                                }
                            ],
                        },
                    }
                ],
            }
        ],
    }


def make_image_webhook(
    phone: str,
    wamid: str,
    *,
    image_id: str = "media_123",
    caption: str = "",
    pid: str = "pid_p2",
) -> Dict[str, Any]:
    img_obj: Dict[str, Any] = {"id": image_id, "mime_type": "image/jpeg"}
    if caption:
        img_obj["caption"] = caption
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "e_p2",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {"phone_number_id": pid},
                            "contacts": [{"profile": {"name": "Suresh"}, "wa_id": phone.lstrip("+")}],
                            "messages": [
                                {
                                    "from": phone.lstrip("+"),
                                    "id": wamid,
                                    "timestamp": "1710000000",
                                    "type": "image",
                                    "image": img_obj,
                                }
                            ],
                        },
                    }
                ],
            }
        ],
    }


def make_location_webhook(
    phone: str,
    wamid: str,
    *,
    lat: float = 19.9975,
    lon: float = 73.7898,
    name: str = "Nashik",
    pid: str = "pid_p2",
) -> Dict[str, Any]:
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "e_p2",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {"phone_number_id": pid},
                            "contacts": [{"profile": {"name": "Suresh"}, "wa_id": phone.lstrip("+")}],
                            "messages": [
                                {
                                    "from": phone.lstrip("+"),
                                    "id": wamid,
                                    "timestamp": "1710000000",
                                    "type": "location",
                                    "location": {"latitude": lat, "longitude": lon, "name": name},
                                }
                            ],
                        },
                    }
                ],
            }
        ],
    }


def run_durable_turn(db, webhook_payload: Dict[str, Any]) -> Dict[str, Any]:
    """Persist inbound webhook event cleanly and process 1 durable conversation job synchronously in test."""
    from db.models import WhatsAppInboundEvent, WhatsAppIntentDecision, WhatsAppOutboundJob

    wamid = webhook_payload["entry"][0]["changes"][0]["value"]["messages"][0]["id"]
    persist_inbound_webhook_batch(db, webhook_payload)
    inbound_ev = (
        db.query(WhatsAppInboundEvent)
        .filter(WhatsAppInboundEvent.external_message_id == wamid)
        .first()
    )
    inbound_id = inbound_ev.id if inbound_ev else None
    processed = asyncio.run(process_one_conversation_job(db, worker_id="p2-test-worker"))
    assert processed is True
    db.expire_all()
    out_jobs = (
        db.query(WhatsAppOutboundJob)
        .filter(WhatsAppOutboundJob.inbound_event_id == inbound_id)
        .order_by(WhatsAppOutboundJob.multipart_index.asc())
        .all()
    )
    decision = (
        db.query(WhatsAppIntentDecision)
        .filter(WhatsAppIntentDecision.inbound_event_id == inbound_id)
        .first()
    )
    import json

    texts = []
    for oj in out_jobs:
        p = json.loads(oj.payload_json or "{}")
        texts.append(p.get("text") or p.get("body") or str(p))
    return {
        "inbound_event_id": inbound_id,
        "outbound_jobs": out_jobs,
        "texts": texts,
        "combined_text": "\n".join(texts),
        "decision": decision,
    }


@pytest.fixture(scope="module")
def _p2_module_db():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "phase2.db"
        engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=engine)
        SessionMaker = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        try:
            yield {"SessionMaker": SessionMaker, "engine": engine}
        finally:
            engine.dispose()


@pytest.fixture()
def p2_env(_p2_module_db):
    SessionMaker = _p2_module_db["SessionMaker"]
    engine = _p2_module_db["engine"]
    with engine.begin() as conn:
        for tbl in reversed(Base.metadata.sorted_tables):
            conn.execute(tbl.delete())

    def _override_db():
        s = SessionMaker()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_db
    settings.WHATSAPP_INTELLIGENCE_ENGINE = "v2"
    settings.WHATSAPP_INTELLIGENCE_SHADOW_MODE = False
    client = TestClient(app)
    db = SessionMaker()
    try:
        yield {"client": client, "db": db, "SessionMaker": SessionMaker, "engine": engine}
    finally:
        db.close()
        app.dependency_overrides.clear()
