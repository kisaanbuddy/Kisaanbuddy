"""Real PostgreSQL concurrency, lock-freedom, memory persistence, and erasure fencing tests for Phase 2."""
from __future__ import annotations

import asyncio
import os
from unittest.mock import AsyncMock, patch

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from core.config import settings
from db.models import (
    WhatsAppConversation,
    WhatsAppConversationMemory,
    WhatsAppConversationTurn,
    WhatsAppIntentDecision,
)
from services.whatsapp.v2_adapter import process_conversation_turn
from services.whatsapp.v2_repository import claim_next_processing_job, complete_turn_atomically, persist_inbound_webhook_batch
from services.whatsapp.v2_workers import process_one_conversation_job

PG_URL = os.getenv("TEST_POSTGRES_URL")
if not PG_URL:
    pytest.skip("TEST_POSTGRES_URL not set; skipping PostgreSQL Phase 2 suite", allow_module_level=True)


def _wh(phone: str, wamid: str, body: str) -> dict:
    return {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "e_pg2",
            "changes": [{
                "field": "messages",
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {"phone_number_id": "pid_pg2"},
                    "contacts": [{"profile": {"name": "PG2"}, "wa_id": phone}],
                    "messages": [{"from": phone, "id": wamid, "timestamp": "1710000000", "type": "text", "text": {"body": body}}],
                },
            }],
        }],
    }


@pytest.fixture(scope="module")
def pg_engine():
    engine = create_engine(PG_URL, pool_size=8, max_overflow=4)
    prev_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = PG_URL
    try:
        cfg = Config(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "alembic.ini"))
        cfg.set_main_option("sqlalchemy.url", PG_URL)
        cfg.set_main_option("script_location", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "alembic"))
        command.upgrade(cfg, "head")
    finally:
        if prev_url is not None:
            os.environ["DATABASE_URL"] = prev_url
    yield engine
    engine.dispose()


@pytest.fixture(autouse=True)
def _clean_pg2(pg_engine):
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
            "whatsapp_idempotent_actions",
            "whatsapp_messages",
            "whatsapp_users",
        ):
            conn.execute(text(f"DELETE FROM {tbl}"))


def test_pg_phase2_zero_locks_during_slow_ai_and_atomic_memory_commit(pg_engine):
    Session = sessionmaker(bind=pg_engine, autocommit=False, autoflush=False)
    settings.WHATSAPP_INTELLIGENCE_ENGINE = "v2"
    with Session() as db:
        persist_inbound_webhook_batch(db, _wh("919822900001", "pg2_lock_1", "Wheat yellow leaves"))
        pj = claim_next_processing_job(db, worker_id="pg2_worker_1")
        conv = db.query(WhatsAppConversation).filter_by(id=pj.conversation_id).first()

        async def _slow_disease(*a, **kw):
            with pg_engine.connect() as obs:
                locks = obs.execute(
                    text("SELECT COUNT(*) FROM pg_locks l JOIN pg_class c ON l.relation = c.oid WHERE c.relname LIKE 'whatsapp_%' AND l.mode LIKE '%ExclusiveLock%'")
                ).scalar()
                assert locks == 0
            return {"found": True, "crop": "wheat", "disease_name": "Rust", "source_institution": "ICAR"}

        with patch("services.chat.tools._tool_diagnose_crop_disease", side_effect=_slow_disease):
            res = asyncio.run(
                process_conversation_turn(
                    {"msg": {"id": "pg2_lock_1", "type": "text", "text": {"body": "Wheat yellow leaves"}}, "inbound_event_id": pj.inbound_event_id},
                    {
                        "conversation_id": conv.id,
                        "erasure_generation": conv.erasure_generation,
                        "sequence_number": 1,
                        "state": conv.state,
                        "context": {},
                        "language": "en",
                        "opted_in": False,
                        "normalized_phone": conv.normalized_phone,
                        "phone_number_id": conv.phone_number_id,
                    },
                    db=db,
                )
            )
        commit_res = complete_turn_atomically(
            db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=pj.fencing_token,
            expected_version=conv.version,
            expected_erasure_gen=conv.erasure_generation,
            logical_responses=res["logical_responses"],
            new_state=res["new_state"],
            context_json_str=res["context_json"],
            memory_commit=res.get("memory_commit"),
        )
        assert commit_res["committed"] is True
        assert db.query(WhatsAppConversationMemory).filter_by(conversation_id=conv.id).count() == 1
        assert db.query(WhatsAppConversationTurn).filter_by(conversation_id=conv.id).count() == 2
        assert db.query(WhatsAppIntentDecision).filter_by(conversation_id=conv.id).count() == 1


def test_pg_phase2_stale_worker_fenced_before_memory_overwrite(pg_engine):
    Session = sessionmaker(bind=pg_engine, autocommit=False, autoflush=False)
    settings.WHATSAPP_INTELLIGENCE_ENGINE = "v2"
    with Session() as db:
        persist_inbound_webhook_batch(db, _wh("919822900002", "pg2_fence_1", "Indore wheat rate"))
        pj = claim_next_processing_job(db, worker_id="pg2_fence_w")
        bad = complete_turn_atomically(
            db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=pj.fencing_token + 999,
            expected_version=1,
            expected_erasure_gen=0,
            logical_responses=[{"payload_type": "text", "text": "stale"}],
            new_state="MAIN_MENU",
            context_json_str="{}",
            memory_commit={"working_memory": {"active_topic": "corrupt"}},
        )
        assert bad["committed"] is False and bad["reason"] == "stale_fence_or_lease"
        assert db.query(WhatsAppConversationMemory).filter_by(conversation_id=pj.conversation_id).count() == 0
