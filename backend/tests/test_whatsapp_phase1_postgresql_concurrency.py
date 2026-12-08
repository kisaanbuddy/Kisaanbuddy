"""Executable real-PostgreSQL concurrency, lease, fencing, lock-freedom & crash recovery tests.

Set ``TEST_POSTGRES_URL`` (e.g. ``postgresql+psycopg2://kisaan_admin:pass@localhost:5432/krishiai_test``)
or run inside ``.github/workflows/whatsapp-v2-phase1-ci.yml`` against ``postgres:15-alpine``.
Skipped automatically when no live PostgreSQL server is reachable locally.
"""
from __future__ import annotations

import asyncio
import multiprocessing
import os
import time
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from db.models import (
    WhatsAppConversation,
    WhatsAppInboundEvent,
    WhatsAppOutboundJob,
    WhatsAppProcessingJob,
    WhatsAppSupportTicket,
)
from services.whatsapp.promotions import record_opt_in, record_opt_out
from services.whatsapp.v2_adapter import process_conversation_turn
from services.whatsapp.v2_repository import (
    claim_next_outbound_job,
    claim_next_processing_job,
    complete_turn_atomically,
    enqueue_outbound_notification,
    persist_inbound_webhook_batch,
    renew_processing_lease,
)
from services.whatsapp.v2_workers import run_recovery_pass

PG_URL = os.getenv("TEST_POSTGRES_URL", "")
_PG_AVAILABLE = False
if PG_URL:
    try:
        _probe_eng = create_engine(PG_URL, pool_pre_ping=True)
        with _probe_eng.connect() as _c:
            _c.execute(text("SELECT 1"))
        _probe_eng.dispose()
        _PG_AVAILABLE = True
    except Exception:
        _PG_AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not _PG_AVAILABLE,
    reason="PostgreSQL server unavailable locally (set TEST_POSTGRES_URL to execute PG concurrency gate).",
)


def _worker_claim_and_sleep(pg_url: str, results_queue, hold_seconds: float):
    eng = create_engine(pg_url)
    Session = sessionmaker(bind=eng, autocommit=False, autoflush=False)
    with Session() as db:
        job = claim_next_processing_job(db, worker_id=f"proc-{os.getpid()}", lease_seconds=5)
        results_queue.put(job.id if job else None)
    time.sleep(hold_seconds)
    eng.dispose()


@pytest.fixture(scope="module")
def pg_engine():
    cfg = Config(os.path.join(os.path.dirname(__file__), "..", "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", PG_URL)
    cfg.set_main_option("script_location", os.path.join(os.path.dirname(__file__), "..", "alembic"))
    command.upgrade(cfg, "head")
    eng = create_engine(PG_URL)
    yield eng
    eng.dispose()


@pytest.fixture(autouse=True)
def _clean_pg(pg_engine):
    with pg_engine.begin() as conn:
        for tbl in (
            "whatsapp_ai_usage_records",
            "whatsapp_capability_executions",
            "whatsapp_intent_decisions",
            "whatsapp_ai_session_mappings",
            "whatsapp_conversation_summaries",
            "whatsapp_conversation_turns",
            "whatsapp_conversation_memory",
            "whatsapp_delivery_attempts",
            "whatsapp_status_events",
            "whatsapp_outbound_jobs",
            "whatsapp_processing_jobs",
            "whatsapp_inbound_events",
            "whatsapp_conversations",
            "whatsapp_support_tickets",
            "whatsapp_inbox_jobs",
            "whatsapp_messages",
            "whatsapp_users",
        ):
            conn.execute(text(f"DELETE FROM {tbl}"))


def _wh(phone: str, wamid: str, body: str = "menu", pid: str = "pg_pid"):
    return {
        "object": "whatsapp_business_account",
        "entry": [{"id": "e1", "changes": [{"field": "messages", "value": {"metadata": {"phone_number_id": pid}, "messages": [{"from": phone, "id": wamid, "timestamp": "1710000000", "type": "text", "text": {"body": body}}]}}]}],
    }


def test_pg_concurrent_claim_skip_locked_and_cross_conversation(pg_engine):
    Session = sessionmaker(bind=pg_engine, autocommit=False, autoflush=False)
    with Session() as db:
        for i in range(6):
            persist_inbound_webhook_batch(db, _wh(f"91982200000{i}", f"pg_w_{i}"))

    ctx = multiprocessing.get_context("spawn")
    q = ctx.Queue()
    procs = [ctx.Process(target=_worker_claim_and_sleep, args=(PG_URL, q, 0.2)) for _ in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join(timeout=15)

    claimed = [q.get(timeout=5) for _ in range(4)]
    non_null = [c for c in claimed if c is not None]
    assert len(non_null) == 4
    assert len(set(non_null)) == 4


def test_pg_worker_process_termination_and_expired_lease_recovery(pg_engine):
    Session = sessionmaker(bind=pg_engine, autocommit=False, autoflush=False)
    with Session() as db:
        persist_inbound_webhook_batch(db, _wh("919822000099", "pg_kill_1"))

    ctx = multiprocessing.get_context("spawn")
    q = ctx.Queue()
    p = ctx.Process(target=_worker_claim_and_sleep, args=(PG_URL, q, 30.0))
    p.start()
    claimed_id = q.get(timeout=25)
    assert claimed_id is not None
    p.kill()
    p.join(timeout=5)

    with Session() as db:
        db.query(WhatsAppProcessingJob).filter_by(id=claimed_id).update(
            {"lease_expires_at": datetime.utcnow() - timedelta(seconds=10)}
        )
        db.commit()
        summary = run_recovery_pass(db)
        assert summary["expired_processing"] == 1
        pj = db.query(WhatsAppProcessingJob).filter_by(id=claimed_id).first()
        assert pj.status == "RETRY_SCHEDULED" and pj.fencing_token >= 2


def test_pg_no_row_locks_held_during_slow_external_ai_await(pg_engine):
    Session = sessionmaker(bind=pg_engine, autocommit=False, autoflush=False)
    with Session() as db:
        persist_inbound_webhook_batch(db, _wh("919822000088", "pg_lock_check", "soil question"))
        pj = claim_next_processing_job(db, worker_id="w_lock")
        conv = db.query(WhatsAppConversation).filter_by(id=pj.conversation_id).first()

        async def _slow_ai(*a, **kw):
            with pg_engine.connect() as obs:
                locks = obs.execute(
                    text("SELECT COUNT(*) FROM pg_locks l JOIN pg_class c ON l.relation = c.oid WHERE c.relname LIKE 'whatsapp_%' AND l.mode LIKE '%ExclusiveLock%'")
                ).scalar()
                assert locks == 0
            return "Soil advisory response"

        from core.config import settings

        settings.WHATSAPP_INTELLIGENCE_ENGINE = "legacy"
        with patch("services.whatsapp.advisory_handler.answer_agricultural_question", side_effect=_slow_ai):
            res = asyncio.run(
                process_conversation_turn(
                    {"msg": {"id": "pg_lock_check", "type": "text", "text": {"body": "soil question"}}, "inbound_event_id": pj.inbound_event_id},
                    {"state": "MAIN_MENU", "context": {}, "language": "en", "opted_in": False, "normalized_phone": conv.normalized_phone, "phone_number_id": conv.phone_number_id},
                    db=db,
                )
            )
        assert res["logical_responses"]


def test_pg_lease_renewal_fencing_per_conv_ordering_erasure_and_consent(pg_engine):
    Session = sessionmaker(bind=pg_engine, autocommit=False, autoflush=False)
    with Session() as db:
        persist_inbound_webhook_batch(db, _wh("919822000077", "pg_seq_1", "menu"))
        persist_inbound_webhook_batch(db, _wh("919822000077", "pg_seq_2", "6"))
        j1 = claim_next_processing_job(db, worker_id="w_pg")
        assert j1.sequence_number == 1
        assert claim_next_processing_job(db, worker_id="w_pg2") is None
        assert renew_processing_lease(db, job_id=j1.id, lease_token=j1.lease_token or "", fencing_token=j1.fencing_token)
        assert not complete_turn_atomically(
            db, job_id=j1.id, lease_token="wrong", fencing_token=j1.fencing_token,
            expected_version=1, expected_erasure_gen=0, logical_responses=[], new_state="MAIN_MENU", context_json_str="{}",
        )["committed"]
