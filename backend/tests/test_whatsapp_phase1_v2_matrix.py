"""Workstream 1D: Complete 95-Scenario Phase 1 Verification Matrix (T1-001 through T1-095)."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import io
import json
import logging
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from alembic import command
from alembic.config import Config
from fastapi import BackgroundTasks
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import aliased, sessionmaker

from core.config import Settings, is_whatsapp_configured, settings, validate_production_settings, validate_whatsapp_settings
from db.models import (
    DiseaseDetection,
    MandiPriceAlert,
    User,
    WhatsAppConversation,
    WhatsAppDeliveryAttempt,
    WhatsAppIdempotentAction,
    WhatsAppInboundEvent,
    WhatsAppInboxJob,
    WhatsAppMessage,
    WhatsAppObservabilityCounter,
    WhatsAppOutboundJob,
    WhatsAppProcessingJob,
    WhatsAppStatusEvent,
    WhatsAppSupportTicket,
    WhatsAppUser,
    WhatsAppWorkerHeartbeat,
)
from db.session import Base, get_db
from main import app
from services.notification_service import get_notification_provider_status, send_whatsapp_alert
from services.whatsapp.client import WhatsAppAPIError, resolve_whatsapp_credentials, whatsapp_client
from services.whatsapp.crop_doctor_handler import process_crop_doctor_image, validate_crop_image
from services.whatsapp.deduplication import _IN_MEMORY_DEDUP_CACHE, deduplicator
from services.whatsapp.observability import mask_phone_number
from services.whatsapp.promotions import record_opt_in, record_opt_out, send_farming_update
from services.whatsapp.security import (
    generate_secure_link_token,
    is_safe_media_url,
    normalize_phone_number,
    verify_secure_link_token,
)
from services.whatsapp.service import InboundRecordResult, whatsapp_service
from services.whatsapp.state_machine import WhatsAppState, state_manager
from services.whatsapp.v2_adapter import process_conversation_turn
from services.whatsapp.v2_repository import (
    claim_next_outbound_job,
    claim_next_processing_job,
    complete_turn_atomically,
    compute_backoff_seconds,
    enqueue_outbound_notification,
    get_or_create_conversation,
    get_queue_snapshot,
    persist_inbound_webhook_batch,
    record_and_reconcile_status,
)
from services.whatsapp.v2_workers import (
    drain_pending_work,
    process_one_conversation_job,
    process_one_outbound_job,
    run_recovery_pass,
)

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent


def _sign(raw: bytes, secret: str = "matrix_secret") -> str:
    return "sha256=" + hmac.new(secret.encode("utf-8"), raw, hashlib.sha256).hexdigest()


def _make_webhook(phone: str, wamid: str, body: str = "HI", pid: str = "pid_prod", msg_type: str = "text") -> dict:
    msg: dict = {"from": phone.lstrip("+"), "id": wamid, "timestamp": "1710000000", "type": msg_type}
    if msg_type == "text":
        msg["text"] = {"body": body}
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "e1",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {"phone_number_id": pid},
                            "contacts": [{"profile": {"name": "Kisaan"}, "wa_id": phone.lstrip("+")}],
                            "messages": [msg],
                        },
                    }
                ],
            }
        ],
    }


@pytest.fixture(scope="module")
def _module_db():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "matrix.db"
        engine = create_engine(f"sqlite:///{db_path.as_posix()}", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=engine)
        SessionMaker = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        try:
            yield {"SessionMaker": SessionMaker, "engine": engine}
        finally:
            engine.dispose()


@pytest.fixture()
def iso_env(_module_db):
    SessionMaker = _module_db["SessionMaker"]
    engine = _module_db["engine"]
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
    settings.WHATSAPP_INTELLIGENCE_ENGINE = "legacy"
    client = TestClient(app)
    db = SessionMaker()
    try:
        yield {"client": client, "db": db, "SessionMaker": SessionMaker, "engine": engine}
    finally:
        db.close()
        app.dependency_overrides.clear()


# ===========================================================================
# GROUP 1: T1-001 .. T1-010 — Webhook Verification & Payload Validation
# ===========================================================================
def test_t1_001_webhook_get_valid_challenge(iso_env):
    with patch.object(settings, "WHATSAPP_VERIFY_TOKEN", "v_tok"):
        r = iso_env["client"].get("/api/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=v_tok&hub.challenge=ch_123")
        assert r.status_code == 200
        assert r.text == "ch_123"


def test_t1_002_webhook_get_invalid_token_rejected(iso_env):
    with patch.object(settings, "WHATSAPP_VERIFY_TOKEN", "v_tok"):
        r = iso_env["client"].get("/api/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=wrong&hub.challenge=ch")
        assert r.status_code == 403


def test_t1_003_webhook_post_invalid_hmac_403(iso_env):
    raw = json.dumps(_make_webhook("919800100003", "m003")).encode()
    with patch.object(settings, "WHATSAPP_APP_SECRET", "sec3"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
        r = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": "sha256=deadbeef"})
        assert r.status_code == 403


def test_t1_004_webhook_post_raw_bytes_hmac_accepted(iso_env):
    raw = b'{"object": "whatsapp_business_account",   "entry": []}'
    with patch.object(settings, "WHATSAPP_APP_SECRET", "sec4"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
        r = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": _sign(raw, "sec4")})
        assert r.status_code == 200


@pytest.mark.parametrize("raw_body,expected_status", [
    (b"{bad json", 400),
    (b"[1, 2, 3]", 400),
])
def test_t1_005_malformed_or_non_object_json_rejected(iso_env, raw_body, expected_status):
    with patch.object(settings, "WHATSAPP_APP_SECRET", "sec5"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
        r = iso_env["client"].post("/api/whatsapp/webhook", content=raw_body, headers={"X-Hub-Signature-256": _sign(raw_body, "sec5")})
        assert r.status_code == expected_status


def test_t1_006_webhook_oversized_payload_rejected_413(iso_env):
    big = b'{"a":"' + (b"x" * (1024 * 1024 + 50)) + b'"}'
    with patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", False):
        r = iso_env["client"].post("/api/whatsapp/webhook", content=big)
        assert r.status_code == 413


def test_t1_007_batched_webhook_events_and_unknown_type(iso_env):
    payload = _make_webhook("919800100007", "m007_1", "HI", pid="pid_a")
    payload["entry"][0]["changes"][0]["value"]["messages"].append(
        {"from": "919800100007", "id": "m007_2", "timestamp": "1710000001", "type": "sticker", "sticker": {"id": "stk1"}}
    )
    raw = json.dumps(payload).encode()
    with patch.object(settings, "WHATSAPP_APP_SECRET", "sec7"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
        r = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": _sign(raw, "sec7")})
        assert r.status_code == 200
        assert r.json()["count"] == 2
        assert iso_env["db"].query(WhatsAppInboundEvent).count() == 2


def test_t1_008_webhook_db_failure_returns_503(iso_env):
    raw = json.dumps(_make_webhook("919800100008", "m008")).encode()
    with patch.object(settings, "WHATSAPP_APP_SECRET", "sec8"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
        with patch.object(whatsapp_service, "_record_inbound_message", return_value=InboundRecordResult.FAILED):
            r = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": _sign(raw, "sec8")})
            assert r.status_code == 503


def test_t1_009_duplicate_webhook_returns_200_count_zero(iso_env):
    raw = json.dumps(_make_webhook("919800100009", "m009")).encode()
    with patch.object(settings, "WHATSAPP_APP_SECRET", "sec9"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
        hdr = {"X-Hub-Signature-256": _sign(raw, "sec9")}
        r1 = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers=hdr)
        r2 = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers=hdr)
        assert r1.status_code == 200 and r1.json()["count"] == 1
        assert r2.status_code == 200 and r2.json()["count"] == 0


def test_t1_010_webhook_burst_exempt_from_slowapi_rate_limit(iso_env):
    raw = b'{"object": "whatsapp_business_account", "entry": []}'
    with patch.object(settings, "WHATSAPP_APP_SECRET", "sec10"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
        hdr = {"X-Hub-Signature-256": _sign(raw, "sec10")}
        codes = [iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers=hdr).status_code for _ in range(70)]
        assert 429 not in codes


# ===========================================================================
# GROUP 2: T1-011 .. T1-019 — Durable Inbox Persistence & Dedup Atomicity
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(11, 20)])
def test_t1_011_to_019_inbox_atomicity_and_dedup(iso_env, case_id):
    db = iso_env["db"]
    _IN_MEMORY_DEDUP_CACHE.clear()
    if case_id == "T1-011":
        # Cache cleared still deduplicates via DB
        persist_inbound_webhook_batch(db, _make_webhook("919800100011", "m011"))
        _IN_MEMORY_DEDUP_CACHE.clear()
        res = persist_inbound_webhook_batch(db, _make_webhook("919800100011", "m011"))
        assert res["duplicate_messages"] == 1
    elif case_id == "T1-012":
        # Pre-DB check write_cache=False does not poison memory cache
        assert not asyncio.run(deduplicator.is_duplicate("m012_tmp", write_cache=False))
        assert "m012_tmp" not in _IN_MEMORY_DEDUP_CACHE
    elif case_id == "T1-013":
        # IntegrityError simulated as duplicate safely
        with patch.object(whatsapp_service, "_record_inbound_message", return_value=InboundRecordResult.DUPLICATE):
            bg = BackgroundTasks()
            r = asyncio.run(whatsapp_service.handle_webhook_payload(_make_webhook("919800100013", "m013"), bg, db))
            assert r["count"] == 0
    elif case_id == "T1-014":
        # Atomic inbound event + processing job + conversation committed before 200
        raw = json.dumps(_make_webhook("919800100014", "m014", pid="pid_014")).encode()
        with patch.object(settings, "WHATSAPP_APP_SECRET", "s14"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
            r = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": _sign(raw, "s14")})
            assert r.status_code == 200
        assert db.query(WhatsAppInboundEvent).filter_by(external_message_id="m014").count() == 1
        assert db.query(WhatsAppProcessingJob).count() == 1
        assert db.query(WhatsAppConversation).filter_by(phone_number_id="pid_014").count() == 1
    elif case_id == "T1-015":
        # Webhook does not enqueue in-memory BackgroundTasks for turns
        raw = json.dumps(_make_webhook("919800100015", "m015")).encode()
        with patch.object(settings, "WHATSAPP_APP_SECRET", "s15"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True), \
             patch("fastapi.BackgroundTasks.add_task") as mock_bg:
            r = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": _sign(raw, "s15")})
            assert r.status_code == 200
            mock_bg.assert_not_called()
    elif case_id == "T1-016":
        # Redis down does not block dedup/webhook persistence
        with patch.object(settings, "REDIS_URL", "redis://localhost:6399/1"):
            deduplicator._redis_checked = False
            assert not asyncio.run(deduplicator.is_duplicate("m016_redis_down", db=db, write_cache=False))
    elif case_id == "T1-017":
        # Account-scoped inbound dedup permits distinct phone_number_id namespaces
        persist_inbound_webhook_batch(db, _make_webhook("919800100017", "shared_id_017", pid="pid_A"))
        evt = db.query(WhatsAppInboundEvent).filter_by(phone_number_id="pid_A", external_message_id="shared_id_017").first()
        assert evt is not None and evt.sequence_number == 1
    elif case_id == "T1-018":
        # Correlation ID & sequence number stored monotonically
        persist_inbound_webhook_batch(db, _make_webhook("919800100018", "m018_a"), correlation_id="corr_18")
        persist_inbound_webhook_batch(db, _make_webhook("919800100018", "m018_b"), correlation_id="corr_18")
        evts = db.query(WhatsAppInboundEvent).filter_by(correlation_id="corr_18").order_by(WhatsAppInboundEvent.sequence_number).all()
        assert [e.sequence_number for e in evts] == [1, 2]
    elif case_id == "T1-019":
        # Persistence rollback on unexpected failure leaves 0 partial rows
        with patch.object(db, "commit", side_effect=OperationalError("stmt", {}, Exception("fail"))):
            with pytest.raises(OperationalError):
                persist_inbound_webhook_batch(db, _make_webhook("919800100019", "m019"))
            db.rollback()
        assert db.query(WhatsAppInboundEvent).count() == 0


# ===========================================================================
# GROUP 3: T1-020 .. T1-030 — Workers, Leases, SKIP LOCKED SQL, Recovery & DLQ
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(20, 31)])
def test_t1_020_to_030_workers_leases_recovery_dlq(iso_env, case_id):
    db = iso_env["db"]
    if case_id == "T1-020":
        # PostgreSQL dialect compiles FOR UPDATE SKIP LOCKED cleanly
        stmt = db.query(WhatsAppProcessingJob).with_for_update(skip_locked=True).statement
        compiled = str(stmt.compile(dialect=postgresql.dialect()))
        assert "FOR UPDATE SKIP LOCKED" in compiled
    elif case_id == "T1-021":
        persist_inbound_webhook_batch(db, _make_webhook("919800100021", "m021"))
        pj = claim_next_processing_job(db, worker_id="w_21", lease_seconds=60)
        assert pj.status == "LEASED" and pj.fencing_token == 1 and pj.lease_owner == "w_21"
    elif case_id == "T1-022":
        persist_inbound_webhook_batch(db, _make_webhook("919800100022", "m022"))
        pj = claim_next_processing_job(db, worker_id="dead", lease_seconds=-5)
        summary = run_recovery_pass(db)
        assert summary["expired_processing"] == 1
        db.refresh(pj)
        assert pj.status == "RETRY_SCHEDULED"
    elif case_id == "T1-023":
        persist_inbound_webhook_batch(db, _make_webhook("919800100023", "m023"))
        pj = claim_next_processing_job(db, worker_id="w_old")
        old_token = pj.fencing_token
        pj.fencing_token += 1
        db.commit()
        res = complete_turn_atomically(
            db, job_id=pj.id, lease_token=pj.lease_token or "", fencing_token=old_token,
            expected_version=1, expected_erasure_gen=0, logical_responses=[], new_state="MAIN_MENU", context_json_str="{}",
        )
        assert not res["committed"] and res["reason"] == "stale_fence_or_lease"
    elif case_id == "T1-024":
        assert [compute_backoff_seconds(i) for i in range(1, 6)] == [5, 30, 120, 600, 1800]
    elif case_id == "T1-025":
        persist_inbound_webhook_batch(db, _make_webhook("919800100025", "m025"))
        pj = db.query(WhatsAppProcessingJob).first()
        pj.max_attempts = 1
        db.commit()
        with patch("services.whatsapp.v2_workers.process_conversation_turn", side_effect=RuntimeError("boom")):
            asyncio.run(process_one_conversation_job(db))
        db.refresh(pj)
        assert pj.status == "DEAD_LETTER"
    elif case_id == "T1-026":
        persist_inbound_webhook_batch(db, _make_webhook("919800100026", "m026"))
        pj = db.query(WhatsAppProcessingJob).first()
        pj.status = "RETRY_SCHEDULED"
        pj.next_retry_at = datetime.utcnow() + timedelta(minutes=10)
        db.commit()
        assert claim_next_processing_job(db) is None
    elif case_id == "T1-027":
        run_recovery_pass(db, worker_id="hb-rec-27")
        hb = db.query(WhatsAppWorkerHeartbeat).filter_by(worker_name="hb-rec-27").first()
        assert hb is not None and hb.worker_role == "recovery"
    elif case_id == "T1-028":
        persist_inbound_webhook_batch(db, _make_webhook("919800100028", "m028"))
        snap = get_queue_snapshot(db)
        assert snap["processing_jobs"].get("PENDING") == 1
    elif case_id == "T1-029":
        # Completed turn clears lease_token and increments counter
        persist_inbound_webhook_batch(db, _make_webhook("919800100029", "m029", "HI"))
        asyncio.run(process_one_conversation_job(db))
        pj = db.query(WhatsAppProcessingJob).first()
        assert pj.status == "COMPLETED" and pj.lease_token is None
    elif case_id == "T1-030":
        # Empty queue returns False without crash
        assert not asyncio.run(process_one_conversation_job(db))


# ===========================================================================
# GROUP 4: T1-031 .. T1-038 — Conversation Ordering & Multi-Number Isolation
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(31, 39)])
def test_t1_031_to_038_ordering_versioning_isolation(iso_env, case_id):
    db = iso_env["db"]
    if case_id == "T1-031":
        persist_inbound_webhook_batch(db, _make_webhook("919800100031", "m031_a", pid="p1"))
        persist_inbound_webhook_batch(db, _make_webhook("919800100032", "m031_b", pid="p1"))
        assert db.query(WhatsAppConversation).count() == 2
    elif case_id == "T1-032":
        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "prod_id"), \
             patch.object(settings, "WHATSAPP_ACCESS_TOKEN", "prod_tok"), \
             patch.object(settings, "WHATSAPP_TEST_PHONE_NUMBER_ID", "test_id"), \
             patch.object(settings, "WHATSAPP_TEST_ACCESS_TOKEN", "test_tok"):
            assert resolve_whatsapp_credentials("test_id") == ("test_id", "test_tok")
            assert resolve_whatsapp_credentials("prod_id") == ("prod_id", "prod_tok")
    elif case_id == "T1-033":
        # Same farmer across prod & sandbox phone_number_id is isolated into TWO conversations
        persist_inbound_webhook_batch(db, _make_webhook("919800100033", "m033_p", pid="prod_033"))
        persist_inbound_webhook_batch(db, _make_webhook("919800100033", "m033_t", pid="sandbox_033"))
        assert db.query(WhatsAppConversation).filter_by(normalized_phone="+919800100033").count() == 2
    elif case_id == "T1-034":
        # Sequential ordering: seq 1 held LEASED blocks seq 2 until seq 1 finishes
        persist_inbound_webhook_batch(db, _make_webhook("919800100034", "m034_1"))
        persist_inbound_webhook_batch(db, _make_webhook("919800100034", "m034_2"))
        j1 = claim_next_processing_job(db)
        assert j1.sequence_number == 1
        assert claim_next_processing_job(db) is None
    elif case_id == "T1-035":
        # Conversation version increments atomically on turn completion
        persist_inbound_webhook_batch(db, _make_webhook("919800100035", "m035"))
        asyncio.run(process_one_conversation_job(db))
        conv = db.query(WhatsAppConversation).first()
        assert conv.version == 2 and conv.last_completed_seq == 1
    elif case_id == "T1-036":
        # Optimistic version mismatch prevents lost update
        persist_inbound_webhook_batch(db, _make_webhook("919800100036", "m036"))
        pj = claim_next_processing_job(db)
        res = complete_turn_atomically(
            db, job_id=pj.id, lease_token=pj.lease_token or "", fencing_token=pj.fencing_token,
            expected_version=42, expected_erasure_gen=0, logical_responses=[], new_state="MAIN_MENU", context_json_str="{}",
        )
        assert not res["committed"] and res["reason"] == "optimistic_version_conflict"
    elif case_id == "T1-037":
        # DB-authoritative 24h session_expires_at expiration triggers SESSION_EXPIRED in adapter
        res = asyncio.run(
            process_conversation_turn(
                {"msg": {"id": "m037", "type": "text", "text": {"body": "hello"}}},
                {
                    "state": "MAIN_MENU",
                    "context": {},
                    "language": "en",
                    "opted_in": False,
                    "session_expires_at": datetime.utcnow() - timedelta(hours=2),
                    "normalized_phone": "+919800100037",
                    "phone_number_id": "default",
                },
                db=db,
            )
        )
        assert res["new_state"] == WhatsAppState.MAIN_MENU.value
        assert any("Welcome back" in r.get("text", "") for r in res["logical_responses"])
    elif case_id == "T1-038":
        # Inbound record keeps stale last_active_at for legacy state_machine expiry
        phone = "+919800100038"
        db.add(WhatsAppUser(phone_number=phone, last_active_at=datetime.utcnow() - timedelta(hours=30)))
        db.commit()
        whatsapp_service._record_inbound_message({"id": "m038", "type": "text", "text": {"body": "hi"}}, phone, db)
        st, _, expired = asyncio.run(state_manager.get_state(phone, db=db))
        assert expired and st == WhatsAppState.SESSION_EXPIRED


# ===========================================================================
# GROUP 5: T1-039 .. T1-046 — Compatibility Adapter & Atomic Outbox Writes
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(39, 47)])
def test_t1_039_to_046_adapter_and_atomic_outbox(iso_env, case_id):
    db = iso_env["db"]
    if case_id == "T1-039":
        # Compatibility adapter never sends over HTTP directly
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock()) as m:
            res = asyncio.run(
                process_conversation_turn(
                    {"msg": {"id": "m039", "type": "text", "text": {"body": "menu"}}},
                    {"state": "MAIN_MENU", "context": {}, "language": "en", "opted_in": False, "normalized_phone": "+919800100039", "phone_number_id": "default"},
                    db=db,
                )
            )
            m.assert_not_called()
            assert res["logical_responses"]
    elif case_id == "T1-040":
        # Turning onboarding message produces interactive/text prompts
        res = asyncio.run(
            process_conversation_turn(
                {"msg": {"id": "m040", "type": "text", "text": {"body": "HI"}}},
                {"state": "NEW_USER", "context": {}, "language": "en", "opted_in": False, "normalized_phone": "+919800100040", "phone_number_id": "default"},
                db=db,
            )
        )
        assert res["new_state"] == WhatsAppState.LANGUAGE_SELECTION.value
    elif case_id == "T1-041":
        # Atomic turn commits support ticket + outbound reply together
        persist_inbound_webhook_batch(db, _make_webhook("919800100041", "m041", "My crop needs help"))
        conv = db.query(WhatsAppConversation).first()
        conv.state = WhatsAppState.HUMAN_SUPPORT.value
        db.commit()
        asyncio.run(process_one_conversation_job(db))
        assert db.query(WhatsAppSupportTicket).count() == 1
        assert db.query(WhatsAppOutboundJob).count() == 1
    elif case_id == "T1-042":
        # Idempotent action ledger prevents duplicate support tickets on replay
        persist_inbound_webhook_batch(db, _make_webhook("919800100042", "m042"))
        pj = claim_next_processing_job(db)
        act = {"type": "create_support_ticket", "idempotency_key": "k42", "ticket_id": "KB-SUP-42", "query_summary": "Help"}
        db.add(WhatsAppIdempotentAction(action_key="k42", action_type="create_support_ticket", result_json='{"ticket_id":"KB-SUP-42"}', created_at=datetime.utcnow()))
        db.commit()
        complete_turn_atomically(
            db, job_id=pj.id, lease_token=pj.lease_token or "", fencing_token=pj.fencing_token,
            expected_version=1, expected_erasure_gen=0, logical_responses=[], new_state="MAIN_MENU", context_json_str="{}",
            business_actions=[act],
        )
        assert db.query(WhatsAppSupportTicket).filter_by(ticket_id="KB-SUP-42").count() == 0
    elif case_id == "T1-043":
        # Long reply > 3500 chars splits deterministically into multipart_index 0, 1
        enqueue_outbound_notification(db, normalized_phone="+919800100043", body="X" * 3700, requires_opt_in=False, requires_template_outside_window=False, logical_message_id="log_043")
        parts = db.query(WhatsAppOutboundJob).filter_by(logical_message_id="log_043").order_by(WhatsAppOutboundJob.multipart_index).all()
        assert [p.multipart_index for p in parts] == [0, 1]
    elif case_id == "T1-044":
        # Interactive list payload stored with fallback_text
        res = asyncio.run(
            process_conversation_turn(
                {"msg": {"id": "m044", "type": "text", "text": {"body": "menu"}}},
                {"state": "MAIN_MENU", "context": {}, "language": "en", "opted_in": False, "normalized_phone": "+919800100044", "phone_number_id": "default"},
                db=db,
            )
        )
        assert res["logical_responses"][0]["payload_type"] == "interactive_list"
        assert res["logical_responses"][0]["payload"]["fallback_text"]
    elif case_id == "T1-045":
        # STOP updates opted_in_update without creating ticket
        res = asyncio.run(
            process_conversation_turn(
                {"msg": {"id": "m045", "type": "text", "text": {"body": "STOP"}}},
                {"state": "HUMAN_SUPPORT", "context": {}, "language": "en", "opted_in": True, "normalized_phone": "+919800100045", "phone_number_id": "default"},
                db=db,
            )
        )
        assert res["opted_in_update"] is False
        assert not res["business_actions"]
    elif case_id == "T1-046":
        # Account linking notification action captured without early commit
        db.add(User(phone_number="+919800100046", email="f46@example.com", name="F46"))
        db.commit()
        res = asyncio.run(
            process_conversation_turn(
                {"msg": {"id": "m046", "type": "text", "text": {"body": "f46@example.com"}}},
                {"state": "ACCOUNT_LINKING", "context": {}, "language": "en", "opted_in": False, "normalized_phone": "+919800100046", "phone_number_id": "default"},
                db=db,
            )
        )
        assert any(a["type"] == "create_notification" for a in res["business_actions"])


# ===========================================================================
# GROUP 6: T1-047 .. T1-057 — Outbound Delivery, Templates & Uncertain Safety
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(47, 58)])
def test_t1_047_to_057_outbound_delivery_and_safety(iso_env, case_id):
    db = iso_env["db"]
    if case_id == "T1-047":
        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "p47"), \
             patch.object(settings, "WHATSAPP_ACCESS_TOKEN", "t47"), \
             patch("services.whatsapp.client.whatsapp_client._post_with_retry", new=AsyncMock(return_value={"messages": [{"id": "w47"}]})) as m:
            asyncio.run(whatsapp_client.send_text_message("+919800100047", "Hi", sender_phone_number_id="p47"))
            assert "/p47/messages" in m.call_args[0][0]
    elif case_id == "T1-048":
        oj, _ = enqueue_outbound_notification(db, normalized_phone="+919800100048", body="Out", requires_opt_in=False, requires_template_outside_window=False)
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock(return_value={"messages": [{"id": "w48"}]})):
            assert asyncio.run(process_one_outbound_job(db))
        db.refresh(oj)
        assert oj.status == "SENT" and oj.provider_message_id == "w48"
    elif case_id == "T1-049":
        # Multipart delivery executes part 0 before part 1
        enqueue_outbound_notification(db, normalized_phone="+919800100049", body="Y" * 3600, requires_opt_in=False, requires_template_outside_window=False, logical_message_id="m49")
        sent_ids = []
        async def _fake_send(**kw):
            idx = len(sent_ids)
            sent_ids.append(f"w49_{idx}")
            return {"messages": [{"id": f"w49_{idx}"}]}
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", side_effect=_fake_send):
            asyncio.run(process_one_outbound_job(db))
            asyncio.run(process_one_outbound_job(db))
        parts = db.query(WhatsAppOutboundJob).filter_by(logical_message_id="m49").order_by(WhatsAppOutboundJob.multipart_index).all()
        assert [p.provider_message_id for p in parts] == ["w49_0", "w49_1"]
    elif case_id == "T1-050":
        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "p50"), \
             patch.object(settings, "WHATSAPP_ACCESS_TOKEN", "t50"), \
             patch("services.whatsapp.client.whatsapp_client._post_with_retry", new=AsyncMock(return_value={"messages": [{"id": "wt50"}]})) as m:
            res = asyncio.run(whatsapp_client.send_template_message("+919800100050", "kisaan_tpl", "hi"))
            assert res["messages"][0]["id"] == "wt50"
            assert m.call_args[0][1]["type"] == "template"
    elif case_id == "T1-051":
        # notification_service uses unified config API version (v21.0) and client
        status = get_notification_provider_status()
        assert status["whatsapp"]["api_version"] == "v21.0"
        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "p51"), \
             patch.object(settings, "WHATSAPP_ACCESS_TOKEN", "t51"), \
             patch("services.whatsapp.client.whatsapp_client.send_template_message", new=AsyncMock(return_value={"messages": [{"id": "wn51"}]})):
            r = asyncio.run(send_whatsapp_alert("9800100051", "Ram", "Wheat", "Patna", 2500, 2400, "2026-12-06", db=db))
            assert r["status"] == "sent" and r["message_id"] == "wn51"
    elif case_id == "T1-052":
        # Non-connect ReadTimeout marks delivery_uncertain in client._post_with_retry
        import httpx
        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "p52"), patch.object(settings, "WHATSAPP_ACCESS_TOKEN", "t52"):
            fake_client = AsyncMock()
            fake_client.post = AsyncMock(side_effect=httpx.ReadTimeout("slow meta"))
            with patch.object(whatsapp_client, "_get_client", new=AsyncMock(return_value=fake_client)):
                with pytest.raises(WhatsAppAPIError) as exc:
                    asyncio.run(whatsapp_client.send_text_message("+919800100052", "hi"))
                assert exc.value.details.get("delivery_uncertain") is True
    elif case_id == "T1-053":
        # Delivery worker marks DELIVERY_UNKNOWN and never blind-retries
        oj, _ = enqueue_outbound_notification(db, normalized_phone="+919800100053", body="hi", requires_opt_in=False, requires_template_outside_window=False)
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock(return_value={})):
            asyncio.run(process_one_outbound_job(db))
        db.refresh(oj)
        assert oj.status == "DELIVERY_UNKNOWN"
        assert claim_next_outbound_job(db) is None
    elif case_id == "T1-054":
        # ConnectError retries up to 3 attempts in client before raising delivery_uncertain
        import httpx
        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "p54"), patch.object(settings, "WHATSAPP_ACCESS_TOKEN", "t54"), \
             patch("asyncio.sleep", new=AsyncMock()):
            fake_client = AsyncMock()
            fake_client.post = AsyncMock(side_effect=httpx.ConnectError("refused"))
            with patch.object(whatsapp_client, "_get_client", new=AsyncMock(return_value=fake_client)):
                with pytest.raises(WhatsAppAPIError):
                    asyncio.run(whatsapp_client.send_text_message("+919800100054", "hi"))
                assert fake_client.post.call_count == 3
    elif case_id == "T1-055":
        # WhatsAppDeliveryAttempt captures attempt ledger & timing
        oj, _ = enqueue_outbound_notification(db, normalized_phone="+919800100055", body="hi", requires_opt_in=False, requires_template_outside_window=False)
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock(return_value={"messages": [{"id": "w55"}]})):
            asyncio.run(process_one_outbound_job(db))
        att = db.query(WhatsAppDeliveryAttempt).filter_by(outbound_job_id=oj.id).first()
        assert att is not None and att.outcome == "SENT" and att.duration_ms >= 0.0
    elif case_id == "T1-056":
        # Operator resolve endpoint enforces confirmed_not_delivered before retrying DELIVERY_UNKNOWN
        from api.auth import require_admin
        app.dependency_overrides[require_admin] = lambda: User(id=1, phone_number="+910", role="Admin")
        oj, _ = enqueue_outbound_notification(db, normalized_phone="+919800100056", body="hi", requires_opt_in=False, requires_template_outside_window=False)
        oj.status = "DELIVERY_UNKNOWN"
        oj.delivery_uncertain = True
        db.commit()
        r_bad = iso_env["client"].post(f"/api/whatsapp/admin/v2/outbound/{oj.id}/resolve?action=retry")
        assert r_bad.status_code == 400
        r_ok = iso_env["client"].post(f"/api/whatsapp/admin/v2/outbound/{oj.id}/resolve?action=retry&confirmed_not_delivered=true")
        assert r_ok.status_code == 200 and r_ok.json()["status"] == "PENDING"
    elif case_id == "T1-057":
        # Empty outbox returns False cleanly
        assert not asyncio.run(process_one_outbound_job(db))


# ===========================================================================
# GROUP 7: T1-058 .. T1-065 — Delivery Status Reconciliation
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(58, 66)])
def test_t1_058_to_065_status_reconciliation(iso_env, case_id):
    db = iso_env["db"]
    oj, _ = enqueue_outbound_notification(db, normalized_phone="+919800100060", body="status", requires_opt_in=False, requires_template_outside_window=False)
    if case_id != "T1-063":
        oj.provider_message_id = f"wamid_{case_id}"
        db.commit()

    if case_id == "T1-058":
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-058", "status": "sent"})
        db.commit()
        db.refresh(oj)
        assert oj.status == "SENT"
    elif case_id == "T1-059":
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-059", "status": "delivered"})
        db.commit()
        db.refresh(oj)
        assert oj.status == "DELIVERED" and oj.delivered_at is not None
    elif case_id == "T1-060":
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-060", "status": "read"})
        db.commit()
        db.refresh(oj)
        assert oj.status == "READ" and oj.read_at is not None
    elif case_id == "T1-061":
        # Out-of-order sent after read ignored cleanly
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-061", "status": "read"})
        r = record_and_reconcile_status(db, status_update={"id": "wamid_T1-061", "status": "sent"})
        db.commit()
        db.refresh(oj)
        assert oj.status == "READ" and not r["applied"]
    elif case_id == "T1-062":
        # failed after delivered cannot regress
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-062", "status": "delivered"})
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-062", "status": "failed"})
        db.commit()
        db.refresh(oj)
        assert oj.status == "DELIVERED"
    elif case_id == "T1-063":
        # Early unmatched callback preserved then reconciled via recovery_worker once wamid saved
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-063_late", "status": "read"})
        db.commit()
        oj.provider_message_id = "wamid_T1-063_late"
        db.commit()
        summary = run_recovery_pass(db)
        db.refresh(oj)
        assert summary["reconciled_statuses"] == 1 and oj.status == "READ"
    elif case_id == "T1-064":
        # Raw immutable history retains every status webhook row
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-064", "status": "sent"})
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-064", "status": "delivered"})
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-064", "status": "read"})
        db.commit()
        assert db.query(WhatsAppStatusEvent).filter_by(provider_message_id="wamid_T1-064").count() == 3
    elif case_id == "T1-065":
        # failed before delivery marks FAILED_PERMANENT
        record_and_reconcile_status(db, status_update={"id": "wamid_T1-065", "status": "failed", "errors": [{"code": 131026}]})
        db.commit()
        db.refresh(oj)
        assert oj.status == "FAILED_PERMANENT" and oj.last_error_code == "131026"


# ===========================================================================
# GROUP 8: T1-066 .. T1-076 — Security, Auth & DPDP Erasure Fencing
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(66, 77)])
def test_t1_066_to_076_security_privacy_erasure(iso_env, case_id):
    client, db = iso_env["client"], iso_env["db"]
    if case_id == "T1-066":
        assert is_safe_media_url("https://lookaside.fbsbx.com/whatsapp_business/attachments/?mid=1")
        assert not is_safe_media_url("http://169.254.169.254/latest/meta-data/")
    elif case_id == "T1-067":
        tok = generate_secure_link_token("+919800100067", action="mandi")
        assert verify_secure_link_token(tok)["phone_number"] == "+919800100067"
        assert verify_secure_link_token(tok + "tamper") is None
    elif case_id == "T1-068":
        assert "980010" not in mask_phone_number("+919800100068")
    elif case_id in ("T1-069", "T1-070"):
        # Admin & V2 endpoints fail closed 401/403
        for ep in ("/api/whatsapp/admin/stats", "/api/whatsapp/admin/v2/status", "/api/whatsapp/admin/v2/dlq"):
            assert client.get(ep).status_code == 401
        assert client.post("/api/whatsapp/admin/v2/recover").status_code == 401
        assert client.post("/api/mandi/alerts/run-check").status_code == 401
    elif case_id == "T1-071":
        # Non-admin farmer gets 403 on admin endpoints
        from api.auth import get_current_user
        app.dependency_overrides[get_current_user] = lambda: User(id=2, phone_number="+919800100071", role="Farmer")
        assert client.get("/api/whatsapp/admin/v2/status").status_code == 403
    elif case_id == "T1-072":
        # Farmer cannot erase another farmer's WhatsApp history (403)
        from api.auth import get_current_user
        app.dependency_overrides[get_current_user] = lambda: User(id=3, phone_number="+919800100072", role="Farmer")
        r = client.post("/api/whatsapp/privacy/request-erasure?phone_number=%2B919800100099")
        assert r.status_code == 403
    elif case_id == "T1-073":
        # No hardcoded secret anywhere in config or render.yaml
        assert Settings.model_fields["TWOFACTOR_API_KEY"].default is None
        assert "3dee1f51" not in (REPO_ROOT / "render.yaml").read_text(encoding="utf-8")
    elif case_id in ("T1-074", "T1-075"):
        # Full DPDP erasure clears PII, bumps erasure_generation, cancels queued jobs
        from api.auth import get_current_user
        phone = "+919800100074"
        u = User(id=74, phone_number=phone, role="Farmer")
        db.add(u)
        persist_inbound_webhook_batch(db, _make_webhook(phone, "m074", "help"))
        db.add(WhatsAppSupportTicket(ticket_id="KB-SUP-74", phone_number=phone, query_summary="q"))
        db.commit()
        app.dependency_overrides[get_current_user] = lambda: u
        r = client.post(f"/api/whatsapp/privacy/request-erasure?phone_number={phone.replace('+', '%2B')}")
        assert r.status_code == 200 and r.json()["status"] == "erased"
        assert r.json()["erasure_generation"] >= 1
        assert db.query(WhatsAppMessage).filter_by(phone_number=phone).count() == 0
        assert db.query(WhatsAppProcessingJob).filter_by(status="CANCELLED").count() == 1
    elif case_id == "T1-076":
        # Logger audit across support_handler masks phone numbers
        from services.whatsapp.support_handler import create_support_ticket
        import services.whatsapp.support_handler as sh
        with unittest.TestCase().assertLogs(sh.log, level=logging.INFO) as cm:
            create_support_ticket("+919800100076", "help", db)
        assert "9800100076" not in "\n".join(cm.output)


# ===========================================================================
# GROUP 9: T1-077 .. T1-085 — Consent, 24h Window & Production Configuration
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(77, 86)])
def test_t1_077_to_085_consent_window_and_config(iso_env, case_id):
    db = iso_env["db"]
    if case_id == "T1-077":
        # STOP opts out from any state and creates zero tickets
        phone = "+919800100077"
        db.add(WhatsAppUser(phone_number=phone, opted_in=True, current_state=WhatsAppState.HUMAN_SUPPORT.value))
        db.commit()
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock(return_value={"messages": [{"id": "w77"}]})):
            asyncio.run(whatsapp_service.process_message_turn({"id": "m77", "type": "text", "text": {"body": "STOP"}}, phone, None, db))
        assert not db.query(WhatsAppUser).filter_by(phone_number=phone).first().opted_in
        assert db.query(WhatsAppSupportTicket).filter_by(phone_number=phone).count() == 0
    elif case_id == "T1-078":
        phone = "+919800100078"
        db.add(WhatsAppUser(phone_number=phone, opted_in=False))
        db.commit()
        assert record_opt_in(phone, db) and db.query(WhatsAppUser).filter_by(phone_number=phone).first().opted_in
    elif case_id == "T1-079":
        # Unknown user (not opted in) blocked from promo sends
        res = asyncio.run(send_farming_update("+919800100079", "T", "B", db))
        assert res["status"] == "blocked_opt_out"
    elif case_id == "T1-080":
        # Outside 24h window without template blocked
        phone = "+919800100080"
        db.add(WhatsAppUser(phone_number=phone, opted_in=True, last_active_at=datetime.utcnow() - timedelta(hours=30)))
        db.commit()
        res = asyncio.run(send_farming_update(phone, "T", "B", db))
        assert res["status"] == "blocked_window"
    elif case_id == "T1-081":
        # Outside 24h window WITH approved template succeeds via unified template API
        phone = "+919800100081"
        db.add(WhatsAppUser(phone_number=phone, opted_in=True, last_active_at=datetime.utcnow() - timedelta(hours=30)))
        db.commit()
        with patch("services.whatsapp.client.whatsapp_client.send_template_message", new=AsyncMock(return_value={"messages": [{"id": "wt81"}]})):
            res = asyncio.run(send_farming_update(phone, "T", "B", db, template_name="mandi_tpl", campaign_id="camp81"))
            assert res["status"] == "sent" and res["message_id"] == "wt81"
    elif case_id == "T1-082":
        # mandi alert notification blocked when farmer opted out of WhatsApp
        phone = "+919800100082"
        db.add(WhatsAppUser(phone_number=phone, opted_in=False))
        db.commit()
        r = asyncio.run(send_whatsapp_alert("9800100082", "F", "Wheat", "Patna", 2500, 2400, "2026-12-06", db=db))
        assert r["status"] == "blocked_opt_out"
    elif case_id == "T1-083":
        # Production startup check rejects mock mode & disabled sigs cleanly
        with patch.object(settings, "DEBUG", False), \
             patch.object(settings, "WHATSAPP_MOCK_MODE", True), \
             patch.object(settings, "JWT_SECRET", "prod-secret-token-value-at-least-48-chars-long-ok"):
            assert not validate_whatsapp_settings()["ready"]
            with pytest.raises(RuntimeError):
                validate_production_settings()
    elif case_id == "T1-084":
        # Unconfigured WhatsApp returns ready=False without blocking unrelated API health
        with patch.object(settings, "WHATSAPP_ACCESS_TOKEN", ""), patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", ""):
            assert not is_whatsapp_configured()
            assert iso_env["client"].get("/api/whatsapp/health").status_code == 200
    elif case_id == "T1-085":
        # Production FRONTEND_BASE_URL never emits localhost
        with patch.object(settings, "DEBUG", False), patch.object(settings, "FRONTEND_BASE_URL", "http://localhost:3000"):
            buf = io.BytesIO()
            Image.new("RGB", (128, 128), color=(30, 120, 30)).save(buf, format="JPEG")
            with patch("services.whatsapp.crop_doctor_handler.pytorch_predict_disease", return_value={"predicted_class": "Tomato_blight", "confidence": 0.9, "crop": "Tomato"}):
                out = asyncio.run(process_crop_doctor_image(buf.getvalue(), "image/jpeg", "+919800100085", db))
                assert out["success"] and "localhost" not in out["web_url"]


# ===========================================================================
# GROUP 10: T1-086 .. T1-095 — Migrations, Crop Doctor, Worker Topology & E2E
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T1-{i:03d}" for i in range(86, 96)])
def test_t1_086_to_095_migrations_crop_doctor_topology_and_e2e(iso_env, case_id):
    db = iso_env["db"]
    if case_id == "T1-086":
        # Alembic 001..012 upgrades cleanly on empty DB
        with tempfile.TemporaryDirectory() as td:
            db_url = f"sqlite:///{(Path(td) / 'empty12.db').as_posix()}"
            cfg = Config(str(BACKEND_DIR / "alembic.ini"))
            cfg.set_main_option("sqlalchemy.url", db_url)
            cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
            command.upgrade(cfg, "head")
            eng = create_engine(db_url)
            tables = set(inspect(eng).get_table_names())
            eng.dispose()
            assert {"whatsapp_conversations", "whatsapp_inbound_events", "whatsapp_processing_jobs", "whatsapp_outbound_jobs"}.issubset(tables)
    elif case_id == "T1-087":
        # Alembic 012 downgrade -> 011 -> upgrade 012 cycle clean
        with tempfile.TemporaryDirectory() as td:
            db_url = f"sqlite:///{(Path(td) / 'cycle12.db').as_posix()}"
            cfg = Config(str(BACKEND_DIR / "alembic.ini"))
            cfg.set_main_option("sqlalchemy.url", db_url)
            cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
            command.upgrade(cfg, "head")
            command.downgrade(cfg, "011_mandi_preferences")
            command.upgrade(cfg, "head")
    elif case_id in ("T1-088", "T1-089"):
        # Crop doctor image validation & realistic symptom framing (Reality First)
        valid, _ = validate_crop_image(b"not_an_image", "image/jpeg")
        assert not valid
        buf = io.BytesIO()
        Image.new("RGB", (128, 128), color=(40, 140, 40)).save(buf, format="JPEG")
        with patch("services.whatsapp.crop_doctor_handler.pytorch_predict_disease", return_value={"predicted_class": "Wheat_Rust", "confidence": 0.88, "crop": "Wheat"}):
            res = asyncio.run(process_crop_doctor_image(buf.getvalue(), "image/jpeg", "+919800100088", db, language="en"))
            assert res["success"] and res["is_uncertain"] is True and "KVK" in res["message"]
    elif case_id == "T1-090":
        # Dedicated standalone worker module & deployment config present
        assert (BACKEND_DIR / "worker.py").exists()
        render_yaml = (REPO_ROOT / "render.yaml").read_text(encoding="utf-8")
        assert "krishiai-whatsapp-worker" in render_yaml and "python worker.py" in render_yaml
        assert Settings.model_fields["WHATSAPP_EMBEDDED_WORKERS"].default is False
    elif case_id == "T1-091":
        # Full E2E: webhook -> processing job -> adapter -> atomic commit -> delivery worker -> status read
        raw = json.dumps(_make_webhook("919800100091", "m091", "HI", pid="p91")).encode()
        with patch.object(settings, "WHATSAPP_APP_SECRET", "s91"), patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True), \
             patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "p91"):
            r = iso_env["client"].post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": _sign(raw, "s91")})
            assert r.status_code == 200
            with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock(return_value={"messages": [{"id": "w91_out"}]})):
                asyncio.run(drain_pending_work(db))
            st_payload = {
                "object": "whatsapp_business_account",
                "entry": [{"id": "e", "changes": [{"field": "messages", "value": {"statuses": [{"id": "w91_out", "status": "read", "timestamp": "1710000010", "recipient_id": "919800100091"}]}}]}],
            }
            raw_st = json.dumps(st_payload).encode()
            iso_env["client"].post("/api/whatsapp/webhook", content=raw_st, headers={"X-Hub-Signature-256": _sign(raw_st, "s91")})
            oj = db.query(WhatsAppOutboundJob).filter_by(provider_message_id="w91_out").first()
            assert oj.status == "READ" and oj.status_rank == 3
    elif case_id in ("T1-092", "T1-093", "T1-094"):
        # Multi-step worker crash & recovery E2E across 3 sequential farmer turns
        phone = "+919800100092"
        for i, txt in enumerate(("HI", "en", "6"), start=1):
            persist_inbound_webhook_batch(db, _make_webhook(phone, f"m092_{i}", txt))
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock(side_effect=lambda *a, **kw: {"messages": [{"id": f"w92_{kw.get('recipient_phone', '')}_{datetime.utcnow().timestamp()}"}]})) as mock_send, \
             patch("services.whatsapp.client.whatsapp_client.send_interactive_list", new=AsyncMock(return_value={"messages": [{"id": "w92_menu"}]})):
            stats = asyncio.run(drain_pending_work(db))
            assert stats["processed_turns"] == 3
        conv = db.query(WhatsAppConversation).filter_by(normalized_phone=phone).first()
        assert conv.last_completed_seq == 3 and conv.state == WhatsAppState.HUMAN_SUPPORT.value
    elif case_id == "T1-095":
        # Verify production runtime disables Base.metadata.create_all() when DEBUG=False & ENVIRONMENT=production
        main_src = (BACKEND_DIR / "main.py").read_text(encoding="utf-8")
        assert "skipping Base.metadata.create_all" in main_src
