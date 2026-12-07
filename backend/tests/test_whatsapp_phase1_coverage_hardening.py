"""Focused Phase 1 failure-path, recovery, transport retry, and admin/privacy endpoint tests.

Exercises untested error/edge branches across security, repository, workers, inbox,
deduplication, Meta Cloud API transport retries, and administrative/privacy endpoints.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.config import settings
from db.models import (
    DiseaseDetection,
    Notification,
    User,
    UserSession,
    WhatsAppConversation,
    WhatsAppDeliveryAttempt,
    WhatsAppFeedback,
    WhatsAppInboundEvent,
    WhatsAppInboxJob,
    WhatsAppMessage,
    WhatsAppOutboundJob,
    WhatsAppProcessingJob,
    WhatsAppStatusEvent,
    WhatsAppSupportTicket,
    WhatsAppTurnMetric,
    WhatsAppUnansweredQuestion,
    WhatsAppUser,
)
from db.session import Base, get_db
from main import app
from services.auth_service import create_access_token
from services.whatsapp.client import WhatsAppAPIError, WhatsAppClient
from services.whatsapp.deduplication import _IN_MEMORY_DEDUP_CACHE, Deduplicator
from services.whatsapp.inbox import process_one as legacy_inbox_process_one, run_worker as legacy_inbox_run_worker
from services.whatsapp.promotions import record_opt_in, record_opt_out
from services.whatsapp.security import (
    generate_secure_link_token,
    is_safe_media_url,
    normalize_phone_number,
    verify_secure_link_token,
    verify_webhook_signature,
)
from services.whatsapp.v2_adapter import TurnCollectionContext, _ReadOnlyTurnSessionProxy
from services.whatsapp.v2_repository import (
    claim_next_outbound_job,
    claim_next_processing_job,
    complete_turn_atomically,
    enqueue_outbound_notification,
    get_queue_snapshot,
    persist_inbound_webhook_batch,
    record_and_reconcile_status,
)
from services.whatsapp.v2_workers import (
    _schedule_processing_retry_or_dlq,
    process_one_conversation_job,
    process_one_outbound_job,
    run_conversation_worker_loop,
    run_delivery_worker_loop,
    run_recovery_pass,
    run_recovery_worker_loop,
)


def _wh(phone: str, wamid: str, text_body: str = "menu", pid: str = "pid_hard"):
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "e1",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "metadata": {"phone_number_id": pid},
                            "contacts": [{"profile": {"name": "Kisan"}, "wa_id": phone}],
                            "messages": [
                                {
                                    "from": phone,
                                    "id": wamid,
                                    "timestamp": "1710000000",
                                    "type": "text",
                                    "text": {"body": text_body},
                                }
                            ],
                        },
                    }
                ],
            }
        ],
    }


class TestPhase1SecurityAndValidationPaths(unittest.TestCase):
    def test_webhook_signature_missing_prefix_missing_secret_and_bad_mac(self):
        with patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True), \
             patch.object(settings, "WHATSAPP_APP_SECRET", ""):
            self.assertFalse(verify_webhook_signature(b"{}", "sha256=" + "a" * 64))
        with patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True), \
             patch.object(settings, "WHATSAPP_APP_SECRET", "sec-1"):
            self.assertFalse(verify_webhook_signature(b"{}", ""))
            self.assertFalse(verify_webhook_signature(b"{}", "md5=1234"))
            self.assertFalse(verify_webhook_signature(b"{}", "sha256=" + "0" * 64))

    def test_phone_normalization_trunk_zero_intl_and_empty(self):
        self.assertEqual(normalize_phone_number(""), "")
        self.assertEqual(normalize_phone_number("abc---"), "")
        self.assertEqual(normalize_phone_number("09876543210"), "+919876543210")
        self.assertEqual(normalize_phone_number("919876543210"), "+919876543210")
        self.assertEqual(normalize_phone_number("+14155550199"), "+14155550199")

    def test_ssrf_media_url_blocks_credentials_ports_and_malformed_urls(self):
        self.assertFalse(is_safe_media_url(""))
        self.assertFalse(is_safe_media_url("http://lookaside.fbsbx.com/a.jpg"))
        self.assertFalse(is_safe_media_url("https://user:pass@lookaside.fbsbx.com/a.jpg"))
        self.assertFalse(is_safe_media_url("https://lookaside.fbsbx.com:8443/a.jpg"))
        self.assertFalse(is_safe_media_url("https://evil.example.org/a.jpg"))
        self.assertFalse(is_safe_media_url("https://[::1/bad"))
        self.assertTrue(is_safe_media_url("https://lookaside.fbsbx.com/whatsapp/m/1"))
        self.assertTrue(is_safe_media_url("https://scontent.xx.fbcdn.net/v/1.jpg"))

    def test_secure_link_token_expiry_tampering_and_malformed_inputs(self):
        with patch.object(settings, "JWT_SECRET", "link-secret-xyz"):
            tok = generate_secure_link_token("9876543210", "reset", target_id="t1", expires_seconds=60)
            verified = verify_secure_link_token(tok)
            self.assertEqual(verified["phone_number"], "+919876543210")
            self.assertEqual(verified["target_id"], "t1")

            parts = tok.split(".")
            parts[-1] = "deadbeef" * 4
            self.assertIsNone(verify_secure_link_token(".".join(parts)))
            self.assertIsNone(verify_secure_link_token("too.short"))
            self.assertIsNone(verify_secure_link_token("not-base64!.act.t.notint.sig"))

            expired = generate_secure_link_token("9876543210", "reset", expires_seconds=-5)
            self.assertIsNone(verify_secure_link_token(expired))


class TestPhase1WorkersRecoveryAndRepoFailurePaths(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "hardening.db"
        self.engine = create_engine(
            f"sqlite:///{self.db_path.as_posix()}",
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        self.db = self.SessionLocal()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()
        self.tmpdir.cleanup()

    def test_processing_retry_dlq_missing_records_erasure_and_cancellation(self):
        # Empty queue returns False
        self.assertFalse(asyncio.run(process_one_conversation_job(self.db)))

        # Stale fence on retry/DLQ returns 'stale'
        persist_inbound_webhook_batch(self.db, _wh("919833000001", "cov_w_1", "menu"))
        pj = claim_next_processing_job(self.db, worker_id="w1")
        self.assertEqual(
            _schedule_processing_retry_or_dlq(
                self.db, job_id=pj.id, fencing_token=999, error_code="err", error_message="msg"
            ),
            "stale",
        )

        # Max attempts exhausted -> DEAD_LETTER
        pj.attempt_count = pj.max_attempts
        self.db.commit()
        status = _schedule_processing_retry_or_dlq(
            self.db, job_id=pj.id, fencing_token=pj.fencing_token, error_code="boom", error_message="maxed"
        )
        self.assertEqual(status, "DEAD_LETTER")

        # Erasure generation mismatch before turn execution cancels job cleanly
        persist_inbound_webhook_batch(self.db, _wh("919833000002", "cov_w_2", "menu"))
        conv2 = self.db.query(WhatsAppConversation).filter_by(normalized_phone="+919833000002").first()
        conv2.erasure_generation += 1
        self.db.commit()
        self.assertTrue(asyncio.run(process_one_conversation_job(self.db)))
        pj2 = self.db.query(WhatsAppProcessingJob).filter_by(conversation_id=conv2.id).first()
        self.assertEqual(pj2.status, "CANCELLED")
        self.assertEqual(pj2.last_error_code, "erasure_generation_mismatch")

        # Optimistic version conflict during commit schedules retry; CancelledError re-raises cleanly
        persist_inbound_webhook_batch(self.db, _wh("919833000004", "cov_w_4", "menu"))
        conv4 = self.db.query(WhatsAppConversation).filter_by(normalized_phone="+919833000004").first()
        pj4 = self.db.query(WhatsAppProcessingJob).filter_by(conversation_id=conv4.id).first()

        async def _bump_version_during_turn(*args, **kwargs):
            with self.SessionLocal() as s2:
                s2.query(WhatsAppConversation).filter_by(id=conv4.id).update({"version": 99})
                s2.commit()
            return {
                "logical_responses": [{"payload_type": "text", "text": "ok"}],
                "new_state": "MAIN_MENU",
                "context_json": "{}",
            }

        with patch("services.whatsapp.v2_workers.process_conversation_turn", side_effect=_bump_version_during_turn):
            self.assertTrue(asyncio.run(process_one_conversation_job(self.db)))
        self.db.refresh(pj4)
        self.assertEqual(pj4.status, "RETRY_SCHEDULED")
        self.assertEqual(pj4.last_error_code, "optimistic_version_conflict")
        pj4.status = "CANCELLED"
        self.db.commit()

        # Cancel path
        persist_inbound_webhook_batch(self.db, _wh("919833000005", "cov_w_5", "menu"))
        conv5 = self.db.query(WhatsAppConversation).filter_by(normalized_phone="+919833000005").first()
        pj5 = self.db.query(WhatsAppProcessingJob).filter_by(conversation_id=conv5.id).first()
        with patch("services.whatsapp.v2_workers.process_conversation_turn", side_effect=asyncio.CancelledError()):
            with self.assertRaises(asyncio.CancelledError):
                asyncio.run(process_one_conversation_job(self.db))
        pj5.status = "CANCELLED"
        self.db.commit()

        # Missing inbound record schedules retry/DLQ safely (run after other jobs to avoid SQLite rowid reuse)
        persist_inbound_webhook_batch(self.db, _wh("919833000003", "cov_w_3", "menu"))
        conv3 = self.db.query(WhatsAppConversation).filter_by(normalized_phone="+919833000003").first()
        pj3 = self.db.query(WhatsAppProcessingJob).filter_by(conversation_id=conv3.id).first()
        self.db.query(WhatsAppInboundEvent).filter_by(id=pj3.inbound_event_id).delete()
        self.db.commit()
        self.assertTrue(asyncio.run(process_one_conversation_job(self.db)))
        self.db.refresh(pj3)
        self.assertEqual(pj3.status, "RETRY_SCHEDULED")
        self.assertEqual(pj3.last_error_code, "missing_records")

    def test_outbound_dispatch_payload_variants_pre_send_guards_and_errors(self):
        self.assertFalse(asyncio.run(process_one_outbound_job(self.db)))
        phone = "+919833000010"

        # 1. interactive_buttons + template + unsupported payload type
        enqueue_outbound_notification(
            self.db,
            normalized_phone=phone,
            payload_type="interactive_buttons",
            payload_data={"body_text": "Pick one", "buttons": [{"id": "b1", "title": "Yes"}]},
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        enqueue_outbound_notification(
            self.db,
            normalized_phone=phone,
            payload_type="template",
            payload_data={"template_name": "hello_world", "language_code": "hi"},
            requires_opt_in=False,
            requires_template_outside_window=True,
        )
        enqueue_outbound_notification(
            self.db,
            normalized_phone=phone,
            payload_type="unsupported_custom",
            payload_data={},
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        with patch(
            "services.whatsapp.client.whatsapp_client.send_interactive_buttons",
            new=AsyncMock(return_value={"messages": [{"id": "wamid.btn.1"}]}),
        ), patch(
            "services.whatsapp.client.whatsapp_client.send_template_message",
            new=AsyncMock(return_value={"messages": [{"id": "wamid.tpl.1"}]}),
        ):
            self.assertTrue(asyncio.run(process_one_outbound_job(self.db)))
            self.assertTrue(asyncio.run(process_one_outbound_job(self.db)))
            self.assertTrue(asyncio.run(process_one_outbound_job(self.db)))

        jobs = self.db.query(WhatsAppOutboundJob).order_by(WhatsAppOutboundJob.id).all()
        self.assertEqual([j.status for j in jobs], ["SENT", "SENT", "FAILED_PERMANENT"])

        # 2. Missing wamid -> DELIVERY_UNKNOWN
        oj_nomid, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone=phone,
            body="no wamid",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        with patch(
            "services.whatsapp.client.whatsapp_client.send_text_message",
            new=AsyncMock(return_value={"messages": []}),
        ):
            asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj_nomid)
        self.assertEqual(oj_nomid.status, "DELIVERY_UNKNOWN")
        oj_nomid.status = "CANCELLED"
        oj_nomid.delivery_uncertain = False
        self.db.commit()

        # 3. Pre-send expired 24h window blocks non-template promotional send -> BLOCKED_WINDOW
        oj_win, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919833000011",
            body="window expired",
            requires_opt_in=False,
            requires_template_outside_window=True,
        )
        asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj_win)
        self.assertEqual(oj_win.status, "CANCELLED")
        self.assertEqual(oj_win.last_error_code, "blocked_window")

        # 4. Pre-send erasure generation mismatch -> CANCELLED_ERASURE
        oj_er, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919833000012",
            body="erased mid queue",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        self.db.query(WhatsAppConversation).filter_by(id=oj_er.conversation_id).update({"erasure_generation": 9})
        self.db.commit()
        asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj_er)
        self.assertEqual(oj_er.status, "CANCELLED")
        self.assertEqual(oj_er.last_error_code, "erasure_generation_mismatch")

    def test_recovery_pass_dead_letters_expired_max_attempts_and_reconciles_statuses(self):
        persist_inbound_webhook_batch(self.db, _wh("919833000020", "cov_rec_1", "menu"))
        pj = claim_next_processing_job(self.db, worker_id="w_crash")
        pj.attempt_count = pj.max_attempts
        pj.lease_expires_at = datetime.utcnow() - timedelta(seconds=30)

        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919833000020",
            body="dlq out",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        oj_claimed = claim_next_outbound_job(self.db, worker_id="w_out_crash")
        oj_claimed.attempt_count = oj_claimed.max_attempts
        oj_claimed.lease_expires_at = datetime.utcnow() - timedelta(seconds=30)

        oj_retry, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919833000021",
            body="retry out",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        oj_retry_claimed = claim_next_outbound_job(self.db, worker_id="w_out_crash2")
        oj_retry_claimed.lease_expires_at = datetime.utcnow() - timedelta(seconds=30)

        # Create early unmatched status callback, then attach provider_message_id so recovery reconciles it
        record_and_reconcile_status(
            self.db,
            status_update={"id": "wamid.late.match", "status": "read", "timestamp": "1710000100"},
        )
        record_and_reconcile_status(self.db, status_update={})  # missing_id_or_status path
        oj_sent, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919833000022",
            body="late status",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        oj_sent.status = "SENT"
        oj_sent.status_rank = 1
        oj_sent.provider_message_id = "wamid.late.match"
        self.db.commit()

        summary = run_recovery_pass(self.db, worker_id="rec-test")
        self.assertEqual(summary["expired_processing"], 1)
        self.assertEqual(summary["expired_outbound_leased"], 2)
        self.assertEqual(summary["reconciled_statuses"], 1)

        self.db.refresh(pj)
        self.db.refresh(oj_claimed)
        self.db.refresh(oj_retry_claimed)
        self.db.refresh(oj_sent)
        self.assertEqual(pj.status, "DEAD_LETTER")
        self.assertEqual(oj_claimed.status, "DEAD_LETTER")
        self.assertEqual(oj_retry_claimed.status, "RETRY_SCHEDULED")
        self.assertEqual(oj_sent.status, "READ")

        snap = get_queue_snapshot(self.db)
        self.assertGreaterEqual(snap["processing_jobs"]["DEAD_LETTER"], 1)
        self.assertGreaterEqual(snap["outbound_jobs"]["DEAD_LETTER"], 1)

    def test_worker_loops_survive_transient_exception_and_exit_on_cancel(self):
        async def _run_loops():
            with patch(
                "services.whatsapp.v2_workers.process_one_conversation_job",
                new=AsyncMock(side_effect=[RuntimeError("transient"), asyncio.CancelledError()]),
            ), patch("services.whatsapp.v2_workers.asyncio.sleep", new=AsyncMock()):
                with self.assertRaises(asyncio.CancelledError):
                    await run_conversation_worker_loop(poll_idle=0.0)

            with patch(
                "services.whatsapp.v2_workers.process_one_outbound_job",
                new=AsyncMock(side_effect=[RuntimeError("transient"), asyncio.CancelledError()]),
            ), patch("services.whatsapp.v2_workers.asyncio.sleep", new=AsyncMock()):
                with self.assertRaises(asyncio.CancelledError):
                    await run_delivery_worker_loop(poll_idle=0.0)

            with patch(
                "services.whatsapp.v2_workers.run_recovery_pass",
                side_effect=[RuntimeError("transient"), asyncio.CancelledError()],
            ), patch("services.whatsapp.v2_workers.asyncio.sleep", new=AsyncMock()):
                with self.assertRaises(asyncio.CancelledError):
                    await run_recovery_worker_loop(interval_seconds=0.0)

        asyncio.run(_run_loops())

    def test_repository_idempotency_feedback_and_legacy_inbox_delegation(self):
        persist_inbound_webhook_batch(self.db, _wh("919833000030", "cov_repo_1", "menu"))
        conv = self.db.query(WhatsAppConversation).filter_by(normalized_phone="+919833000030").first()
        self.assertIsNotNone(self.db.query(WhatsAppUser).filter_by(phone_number="+919833000030").first())

        pj = claim_next_processing_job(self.db, worker_id="w_repo")
        actions = [
            {
                "type": "create_feedback",
                "idempotency_key": f"fb:{pj.id}",
                "rating": 5,
                "helpful": True,
                "comment": "Very helpful!",
                "context_state": "MAIN_MENU",
            }
        ]
        res1 = complete_turn_atomically(
            self.db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=pj.fencing_token,
            expected_version=conv.version,
            expected_erasure_gen=conv.erasure_generation,
            logical_responses=[{"payload_type": "text", "text": "Thanks!"}],
            new_state="MAIN_MENU",
            context_json_str="{}",
            opted_in_update=True,
            consent_source="whatsapp_button",
            business_actions=actions,
        )
        self.assertTrue(res1["committed"])

        # Adapter buffers approved side-effects & blocks unapproved direct ORM mutations
        ctx = TurnCollectionContext(
            inbound_event_id=999,
            phone_number="+919833000030",
            phone_number_id="pid_hard",
            initial_state="MAIN_MENU",
            initial_context={},
            initial_language="en",
            initial_opted_in=True,
        )
        proxy = _ReadOnlyTurnSessionProxy(self.db, ctx, None)
        proxy.add(WhatsAppFeedback(phone_number="+919833000030", rating=4, helpful=True))
        proxy.add(WhatsAppUnansweredQuestion(phone_number="+919833000030", language="en", question_text="q?", reason="r"))
        proxy.add(DiseaseDetection(user_id=None, image_url="whatsapp://m/1", detected_disease="Rust", crop_name="Wheat", confidence=0.8, remedy_suggested="none"))
        proxy.add(WhatsAppSupportTicket(ticket_id="TKT-1", phone_number="+919833000030", query_summary="issue"))
        proxy.commit()
        self.assertEqual(self.db.query(WhatsAppSupportTicket).count(), 0)
        self.assertTrue(any(a["type"] == "create_feedback" for a in ctx.business_actions))
        self.assertTrue(any(a["type"] == "log_unanswered_question" for a in ctx.business_actions))
        self.assertTrue(any(a["type"] == "create_disease_detection" for a in ctx.business_actions))

        # Legacy inbox.process_one delegates V2 work first cleanly
        with patch("services.whatsapp.inbox.SessionLocal", side_effect=lambda: self.SessionLocal()), \
             patch("services.whatsapp.v2_workers.SessionLocal", side_effect=lambda: self.SessionLocal()), \
             patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock(return_value={"messages": [{"id": "wamid.leg.1"}]})):
            self.assertTrue(asyncio.run(legacy_inbox_process_one()))

        # Failed status webhook updates legacy message error_message and marks job failed
        self.db.add(WhatsAppMessage(message_id="wamid.leg.fail", phone_number="+919833000030", direction="outbound", message_type="text", body="x", status="queued"))
        self.db.commit()
        record_and_reconcile_status(
            self.db,
            status_update={"id": "wamid.leg.fail", "status": "failed", "errors": [{"title": "Undeliverable"}]},
        )
        self.db.commit()
        msg = self.db.query(WhatsAppMessage).filter_by(message_id="wamid.leg.fail").first()
        self.assertEqual(msg.status, "failed")
        self.assertIn("Undeliverable", msg.error_message)


class TestPhase1DeduplicationAndClientTransport(unittest.TestCase):
    def test_deduplicator_redis_fallback_db_and_release(self):
        dedup = Deduplicator()
        _IN_MEMORY_DEDUP_CACHE.clear()
        with tempfile.TemporaryDirectory() as td:
            eng = create_engine(f"sqlite:///{(Path(td)/'d.db').as_posix()}", connect_args={"check_same_thread": False})
            Base.metadata.create_all(bind=eng)
            S = sessionmaker(bind=eng, autocommit=False, autoflush=False)
            with S() as db:
                db.add(WhatsAppMessage(message_id="wamid.db.seen", phone_number="+919800000001", direction="inbound", message_type="text", body="hi"))
                db.commit()
                fake_redis = MagicMock()
                fake_redis.set = AsyncMock(side_effect=RuntimeError("redis down"))
                fake_redis.exists = AsyncMock(side_effect=RuntimeError("redis down"))
                fake_redis.delete = AsyncMock(side_effect=RuntimeError("redis down"))
                with patch.object(dedup, "_get_redis", new=AsyncMock(return_value=fake_redis)):
                    self.assertTrue(asyncio.run(dedup.is_duplicate("wamid.db.seen", db=db)))
                    asyncio.run(dedup.mark_processed("wamid.mark.1"))
                    self.assertTrue(asyncio.run(dedup.is_duplicate("wamid.mark.1", db=db)))
                    asyncio.run(dedup.release("wamid.mark.1"))
                    self.assertNotIn("wamid.mark.1", _IN_MEMORY_DEDUP_CACHE)
            eng.dispose()

    def test_whatsapp_client_retry_uncertainty_and_message_helpers(self):
        client = WhatsAppClient()

        class _FakeResp:
            def __init__(self, code, data, text=""):
                self.status_code = code
                self._data = data
                self.text = text or json.dumps(data)

            def json(self):
                return self._data

        fake_http = MagicMock()
        fake_http.is_closed = False
        # 429 retry then 200 OK
        fake_http.post = AsyncMock(
            side_effect=[
                _FakeResp(429, {"error": "rate limit"}),
                _FakeResp(200, {"messages": [{"id": "wamid.ok.1"}]}),
            ]
        )

        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "pid_client"), \
             patch.object(settings, "WHATSAPP_ACCESS_TOKEN", "tok_client"), \
             patch.object(settings, "WHATSAPP_MOCK_MODE", False), \
             patch("services.whatsapp.client.asyncio.sleep", new=AsyncMock()), \
             patch.object(client, "_get_client", new=AsyncMock(return_value=fake_http)):
            r1 = asyncio.run(client.send_interactive_buttons("+919800000002", "Choose", [{"id": "1", "title": "Yes"}], header_text="Hdr", footer_text="Ftr"))
            self.assertEqual(r1["messages"][0]["id"], "wamid.ok.1")

            fake_http.post = AsyncMock(return_value=_FakeResp(200, {"id": "media_123"}))
            mid = asyncio.run(client.upload_media(b"audio", mime_type="audio/mpeg"))
            self.assertEqual(mid, "media_123")

            fake_http.post = AsyncMock(return_value=_FakeResp(200, {"messages": [{"id": "wamid.img.1"}]}))
            asyncio.run(client.send_image_message("+919800000002", "https://example.com/a.jpg", caption="cap"))
            asyncio.run(client.send_audio_message("+919800000002", "media_123"))
            asyncio.run(client.send_location_request("+919800000002", "Share loc"))
            asyncio.run(client.send_cta_url_button("+919800000002", "Open", "Go", "https://kisaanbuddy.com", header_text="H"))

            # HTTP 400 raises WhatsAppAPIError immediately without uncertainty
            fake_http.post = AsyncMock(return_value=_FakeResp(400, {"error": "bad payload"}))
            with self.assertRaises(WhatsAppAPIError) as ctx400:
                asyncio.run(client.send_text_message("+919800000002", "hi"))
            self.assertEqual(ctx400.exception.status_code, 400)

            # ReadTimeout marks delivery_uncertain=True
            fake_http.post = AsyncMock(side_effect=httpx.ReadTimeout("timed out"))
            with self.assertRaises(WhatsAppAPIError) as ctx_to:
                asyncio.run(client.send_text_message("+919800000002", "hi"))
            self.assertTrue(ctx_to.exception.details.get("delivery_uncertain"))


class TestPhase1AllAdminAndPrivacyEndpoints(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        db_file = Path(self.tmpdir.name) / "api.db"
        self.engine = create_engine(
            f"sqlite:///{db_file.as_posix()}",
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        self.db = self.SessionLocal()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()
        self.tmpdir.cleanup()

    def _auth_header(self, u: User, seed: str) -> dict:
        hashed_sid = hashlib.sha256(seed.encode()).hexdigest()
        self.db.add(
            UserSession(
                user_id=u.id,
                session_token=hashed_sid,
                expires_at=datetime.utcnow() + timedelta(days=1),
                is_revoked=False,
                phone_number=u.phone_number,
            )
        )
        self.db.commit()
        tok = create_access_token(
            data={"sub": str(u.id), "role": u.role, "sid": hashed_sid, "phone": u.phone_number},
            expires_delta=timedelta(minutes=15),
        )
        return {"Authorization": f"Bearer {tok}"}

    def test_all_remaining_admin_and_privacy_endpoints_rbac_and_actions(self):
        farmer = User(phone_number="+919844000001", name="F", role="Farmer")
        admin = User(phone_number="+919844000002", name="A", role="Admin")
        self.db.add_all([farmer, admin])
        self.db.commit()

        farmer_hdr = self._auth_header(farmer, "api-f-1")
        admin_hdr = self._auth_header(admin, "api-a-1")

        # Seed tickets, unanswered question, errors, inbox job, outbound job
        tkt = WhatsAppSupportTicket(ticket_id="TKT-900", phone_number="+919844000001", query_summary="help", status="OPEN")
        uq = WhatsAppUnansweredQuestion(phone_number="+919844000001", language="hi", question_text="Unknown query?", reason="no_verified_source", resolved=False)
        ij = WhatsAppInboxJob(message_id="ij_1", phone_number="+919844000001", payload_json="{}", status="needs_review")
        self.db.add(WhatsAppMessage(message_id="err_m_1", phone_number="+919844000001", direction="outbound", message_type="text", body="x", status="failed", error_message="timeout"))
        self.db.add(WhatsAppTurnMetric(phone_hash="hash_9844", language="hi", intent="other", latency_ms=10.0, success=False, error_code="E_TEST"))
        self.db.add_all([tkt, uq, ij])
        self.db.commit()

        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919844000001",
            body="stuck",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        oj.status = "DELIVERY_UNKNOWN"
        self.db.commit()

        def override_db():
            s = self.SessionLocal()
            try:
                yield s
            finally:
                s.close()

        app.dependency_overrides[get_db] = override_db
        try:
            client = TestClient(app)
            # Every additional admin route must return 401 anon & 403 farmer
            admin_routes = [
                ("GET", "/api/whatsapp/admin/stats"),
                ("GET", "/api/whatsapp/admin/tickets"),
                ("PATCH", f"/api/whatsapp/admin/tickets/{tkt.ticket_id}"),
                ("POST", "/api/whatsapp/admin/send-test"),
                ("PATCH", f"/api/whatsapp/admin/unanswered/{uq.id}"),
                ("GET", "/api/whatsapp/admin/errors"),
                ("GET", "/api/whatsapp/admin/knowledge"),
                ("POST", f"/api/whatsapp/admin/v2/outbound/{oj.id}/resolve?action=mark_delivered"),
            ]
            for method, path in admin_routes:
                r_anon = client.request(method, path)
                self.assertIn(r_anon.status_code, (401, 403, 422), f"{method} {path} -> {r_anon.status_code}")
                if r_anon.status_code == 422:
                    # Verify even with JSON payload anon is still 401/403
                    self.assertIn(client.request(method, path, json={}).status_code, (401, 403))
                r_farm = client.request(method, path, headers=farmer_hdr, json={})
                self.assertEqual(r_farm.status_code, 403, f"Farmer on {method} {path} returned {r_farm.status_code}")

            # Admin operations succeed cleanly
            self.assertEqual(client.get("/api/whatsapp/admin/stats", headers=admin_hdr).status_code, 200)
            self.assertEqual(client.get("/api/whatsapp/admin/tickets?status=OPEN", headers=admin_hdr).status_code, 200)
            r_patch_t = client.patch(
                f"/api/whatsapp/admin/tickets/{tkt.ticket_id}",
                headers=admin_hdr,
                json={"status": "RESOLVED", "assigned_to": "ops", "resolution_notes": "fixed"},
            )
            self.assertEqual(r_patch_t.status_code, 200)
            self.assertEqual(client.patch("/api/whatsapp/admin/tickets/MISSING", headers=admin_hdr, json={"status": "RESOLVED"}).status_code, 404)

            # Unanswered & Errors & Knowledge
            self.assertEqual(client.get("/api/whatsapp/admin/unanswered?resolved=false", headers=admin_hdr).status_code, 200)
            self.assertEqual(
                client.patch(f"/api/whatsapp/admin/unanswered/{uq.id}?resolution_note=done", headers=admin_hdr).status_code,
                200,
            )
            self.assertEqual(client.patch("/api/whatsapp/admin/unanswered/99999", headers=admin_hdr).status_code, 404)
            r_err = client.get("/api/whatsapp/admin/errors", headers=admin_hdr)
            self.assertEqual(r_err.status_code, 200)
            self.assertNotIn("9844000001", r_err.text)
            self.assertEqual(client.get("/api/whatsapp/admin/knowledge", headers=admin_hdr).status_code, 200)

            # Inbox & V2 Outbound Resolve guards
            self.assertEqual(client.post(f"/api/whatsapp/admin/inbox/{ij.id}/resolve?action=retry", headers=admin_hdr).status_code, 400)
            self.assertEqual(client.post(f"/api/whatsapp/admin/inbox/{ij.id}/resolve?action=delivered", headers=admin_hdr).status_code, 200)
            self.assertEqual(client.post(f"/api/whatsapp/admin/inbox/{ij.id}/resolve?action=delivered", headers=admin_hdr).status_code, 409)

            self.assertEqual(client.post(f"/api/whatsapp/admin/v2/outbound/{oj.id}/resolve?action=retry", headers=admin_hdr).status_code, 400)
            self.assertEqual(
                client.post(f"/api/whatsapp/admin/v2/outbound/{oj.id}/resolve?action=retry&confirmed_not_delivered=true", headers=admin_hdr).status_code,
                200,
            )
            self.assertEqual(client.post(f"/api/whatsapp/admin/v2/outbound/{oj.id}/resolve?action=discard", headers=admin_hdr).status_code, 409)

            # send-test validation + mocked send + error handling
            self.assertEqual(
                client.post("/api/whatsapp/admin/send-test", headers=admin_hdr, json={"recipient_phone": "bad", "message": "hi"}).status_code,
                400,
            )
            with patch("api.whatsapp.whatsapp_client.send_text_message", new=AsyncMock(return_value={"messages": [{"id": "wamid.t.1"}]})):
                r_st = client.post(
                    "/api/whatsapp/admin/send-test",
                    headers=admin_hdr,
                    json={"recipient_phone": "+919844000001", "message": "hello"},
                )
                self.assertEqual(r_st.status_code, 200)
                self.assertEqual(r_st.json()["wamid"], "wamid.t.1")
            with patch("api.whatsapp.whatsapp_client.send_text_message", new=AsyncMock(side_effect=RuntimeError("meta down"))):
                self.assertEqual(
                    client.post(
                        "/api/whatsapp/admin/send-test",
                        headers=admin_hdr,
                        json={"recipient_phone": "+919844000001", "message": "hello"},
                    ).status_code,
                    500,
                )

            # DPDP erasure 409 when legacy job is mid-processing, then 200 when idle, then not_found
            ij_proc = WhatsAppInboxJob(message_id="ij_proc", phone_number="+919844000001", payload_json="{}", status="processing")
            self.db.add(ij_proc)
            self.db.commit()
            self.assertEqual(
                client.post("/api/whatsapp/privacy/request-erasure", params={"phone_number": "+919844000001"}, headers=admin_hdr).status_code,
                409,
            )
            ij_proc.status = "completed"
            self.db.commit()
            r_er = client.post("/api/whatsapp/privacy/request-erasure", params={"phone_number": "+919844000001"}, headers=admin_hdr)
            self.assertEqual(r_er.status_code, 200)
            self.assertEqual(r_er.json()["status"], "erased")
            r_nf = client.post("/api/whatsapp/privacy/request-erasure", params={"phone_number": "+919844000099"}, headers=admin_hdr)
            self.assertEqual(r_nf.json()["status"], "not_found")
        finally:
            app.dependency_overrides.clear()


class TestPhase1MarketDataLocalizationInboxAndRepoEdges(unittest.TestCase):
    def test_market_data_reality_first_and_agmarknet_filtering(self):
        from datetime import timezone
        from services.whatsapp.market_data import get_market_observations, normalize_observation

        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        valid_row = {
            "commodity": "Wheat",
            "market": "Azadpur",
            "state": "Delhi",
            "district": "North Delhi",
            "variety": "Dara",
            "arrival_date": "06/12/2026",
            "min_price": "2200",
            "modal_price": "2400",
            "max_price": "2550",
        }
        norm = normalize_observation(valid_row, now=now)
        self.assertIsNotNone(norm)
        self.assertEqual(norm["age_days"], 1)
        self.assertIsNone(normalize_observation({**valid_row, "arrival_date": "01/01/2020"}, now=now))
        self.assertIsNone(normalize_observation({**valid_row, "min_price": "3000"}, now=now))
        self.assertIsNone(normalize_observation({**valid_row, "modal_price": "nan"}, now=now))
        self.assertIsNone(normalize_observation({"commodity": "Wheat"}, now=now))

        self.assertIn("error", asyncio.run(get_market_observations(crop=None, state="Delhi")))
        with patch.object(settings, "DATA_GOV_API_KEY", ""):
            res_nokey = asyncio.run(get_market_observations(crop="Wheat", state="Delhi"))
            self.assertIn("unavailable", res_nokey["error"].lower())

        class _FakeResp:
            def __init__(self, payload, err=None):
                self._payload = payload
                self._err = err

            def raise_for_status(self):
                if self._err:
                    raise self._err

            def json(self):
                return self._payload

        today_str = datetime.utcnow().strftime("%Y-%m-%d")
        fake_client = MagicMock()
        fake_client.__aenter__ = AsyncMock(return_value=fake_client)
        fake_client.__aexit__ = AsyncMock(return_value=None)
        fake_client.get = AsyncMock(
            return_value=_FakeResp(
                {
                    "records": [
                        "not-a-dict",
                        {"commodity": "Rice", "market": "Azadpur", "state": "Delhi", "district": "North", "arrival_date": today_str, "min_price": 100, "modal_price": 200, "max_price": 300},
                        {"commodity": "Wheat", "market": "Azadpur", "state": "Delhi", "district": "North", "arrival_date": today_str, "min_price": 2100, "modal_price": 2200, "max_price": 2300},
                    ]
                }
            )
        )
        with patch.object(settings, "DATA_GOV_API_KEY", "live-test-key"), \
             patch("services.whatsapp.market_data.httpx.AsyncClient", return_value=fake_client):
            res_ok = asyncio.run(get_market_observations(crop="Wheat", state="Delhi", market="Azadpur"))
            self.assertEqual(len(res_ok["records"]), 1)

            fake_client.get = AsyncMock(return_value=_FakeResp({"records": []}))
            res_empty = asyncio.run(get_market_observations(crop="Wheat", state="Delhi"))
            self.assertIn("error", res_empty)

            fake_client.get = AsyncMock(side_effect=httpx.ConnectError("down"))
            res_err = asyncio.run(get_market_observations(crop="Wheat", state="Delhi"))
            self.assertIn("unavailable", res_err["error"].lower())

    def test_localization_multilingual_commands(self):
        from services.whatsapp.localization import (
            detect_language_choice,
            is_help_command,
            is_hi_greeting,
            is_language_command,
            is_menu_command,
            is_start_command,
            is_stop_command,
        )

        self.assertIsNone(detect_language_choice(""))
        self.assertEqual(detect_language_choice("मराठी"), "mr")
        self.assertEqual(detect_language_choice("english"), "en")
        self.assertEqual(detect_language_choice("हिन्दी"), "hi")
        self.assertEqual(detect_language_choice("ಕನ್ನಡ"), "kn")
        self.assertIsNone(detect_language_choice("klingon"))

        self.assertFalse(is_hi_greeting(""))
        self.assertTrue(is_hi_greeting("नमस्ते"))
        self.assertFalse(is_menu_command(""))
        self.assertTrue(is_menu_command("मेनू"))
        self.assertFalse(is_language_command(""))
        self.assertTrue(is_language_command("भाषा"))
        self.assertFalse(is_help_command(""))
        self.assertTrue(is_help_command("मदद"))
        self.assertFalse(is_stop_command(""))
        self.assertTrue(is_stop_command("रद्द"))
        self.assertFalse(is_start_command(""))
        self.assertTrue(is_start_command("शुरू करें"))

    def test_v2_repository_edges_and_legacy_inbox_fallback(self):
        from services.whatsapp.v2_repository import reconcile_unmatched_status_events_for_job

        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        eng = create_engine(f"sqlite:///{(Path(td.name)/'edges.db').as_posix()}", connect_args={"check_same_thread": False})
        self.addCleanup(eng.dispose)
        Base.metadata.create_all(bind=eng)
        S = sessionmaker(bind=eng, autocommit=False, autoflush=False)
        with S() as db:
                # 1. Batch skipping malformed messages & duplicates, and missing job atomic commit
                u = User(phone_number="+919855000001", name="U", role="Farmer")
                db.add(u)
                db.commit()
                bad_batch = {
                    "entry": [
                        {
                            "changes": [
                                {
                                    "value": {
                                        "metadata": {"phone_number_id": "pid_e"},
                                        "messages": [
                                            {"id": "", "from": "919855000001"},
                                            {"id": "edge_m_1", "from": "919855000001", "type": "text", "text": {"body": "menu"}},
                                            {"id": "edge_m_1", "from": "919855000001", "type": "text", "text": {"body": "menu"}},
                                        ],
                                    }
                                }
                            ]
                        }
                    ]
                }
                batch_res = persist_inbound_webhook_batch(db, bad_batch)
                self.assertEqual(batch_res["recorded_messages"], 1)
                self.assertEqual(batch_res["duplicate_messages"], 1)

                self.assertFalse(
                    complete_turn_atomically(
                        db,
                        job_id=999999,
                        lease_token="none",
                        fencing_token=1,
                        expected_version=1,
                        expected_erasure_gen=0,
                        logical_responses=[],
                        new_state="MAIN_MENU",
                        context_json_str="{}",
                    )["committed"]
                )

                # Idempotent action replay skips duplicate Notification
                pj = claim_next_processing_job(db, worker_id="w_e")
                conv = db.query(WhatsAppConversation).filter_by(id=pj.conversation_id).first()
                actions = [{"type": "create_notification", "idempotency_key": "same_notif_1", "user_id": u.id, "title": "T", "message": "M"}]
                ok1 = complete_turn_atomically(
                    db,
                    job_id=pj.id,
                    lease_token=pj.lease_token or "",
                    fencing_token=pj.fencing_token,
                    expected_version=conv.version,
                    expected_erasure_gen=conv.erasure_generation,
                    logical_responses=[],
                    new_state="MAIN_MENU",
                    context_json_str="{}",
                    opted_in_update=False,
                    linked_user_id=u.id,
                    business_actions=actions,
                )
                self.assertTrue(ok1["committed"])

                persist_inbound_webhook_batch(db, _wh("919855000001", "edge_m_2", "menu", pid="pid_e"))
                pj2 = claim_next_processing_job(db, worker_id="w_e")
                db.refresh(conv)
                ok2 = complete_turn_atomically(
                    db,
                    job_id=pj2.id,
                    lease_token=pj2.lease_token or "",
                    fencing_token=pj2.fencing_token,
                    expected_version=conv.version,
                    expected_erasure_gen=conv.erasure_generation,
                    logical_responses=[],
                    new_state="MAIN_MENU",
                    context_json_str="{}",
                    business_actions=actions,
                )
                self.assertTrue(ok2["committed"])
                self.assertEqual(db.query(Notification).count(), 1)

                # Early unmatched status events (failed + sent + superseded) reconciled cleanly
                record_and_reconcile_status(db, status_update={"id": "wamid.edge.out", "status": "failed"})
                record_and_reconcile_status(db, status_update={"id": "wamid.edge.out", "status": "sent"})
                record_and_reconcile_status(db, status_update={"id": "wamid.edge.out", "status": "sent"})  # superseded when later read/sent reconciled
                oj_e, created_new = enqueue_outbound_notification(
                    db,
                    normalized_phone="+919855000001",
                    body="b",
                    logical_message_id="dedup_log_edge_1",
                    requires_opt_in=False,
                    requires_template_outside_window=False,
                )
                self.assertTrue(created_new)
                oj_dup, created_dup = enqueue_outbound_notification(
                    db,
                    normalized_phone="+919855000001",
                    body="b",
                    logical_message_id="dedup_log_edge_1",
                    requires_opt_in=False,
                    requires_template_outside_window=False,
                )
                self.assertFalse(created_dup)
                self.assertEqual(oj_dup.id, oj_e.id)
                self.assertEqual(reconcile_unmatched_status_events_for_job(db, oj_e), 0)  # no provider_message_id yet
                oj_e.provider_message_id = "wamid.edge.out"
                db.commit()
                self.assertGreaterEqual(reconcile_unmatched_status_events_for_job(db, oj_e), 1)
                db.commit()
                self.assertEqual(reconcile_unmatched_status_events_for_job(db, oj_e), 0)
                # Unhandled status string on matched job + webhook batch status array
                res_unhandled = persist_inbound_webhook_batch(
                    db,
                    {
                        "entry": [
                            {
                                "changes": [
                                    {
                                        "value": {
                                            "metadata": {"phone_number_id": "pid_e"},
                                            "statuses": [{"id": "wamid.edge.out", "status": "custom_unknown"}],
                                        }
                                    }
                                ]
                            }
                        ]
                    },
                )
                self.assertEqual(res_unhandled["status_updates"], 1)

                # Legacy inbox standalone job exception -> needs_review, and run_worker loop exits on Cancel
                legacy_job = WhatsAppInboxJob(
                    message_id="legacy_only_1",
                    phone_number="+919855000001",
                    payload_json=json.dumps({"msg": {"id": "legacy_only_1", "type": "text", "text": {"body": "hi"}}, "phone_number": "+919855000001"}),
                    status="pending",
                )
                db.add(legacy_job)
                db.commit()

                with patch("services.whatsapp.inbox.SessionLocal", side_effect=lambda: S()), \
                     patch("services.whatsapp.v2_workers.SessionLocal", side_effect=lambda: S()), \
                     patch("services.whatsapp.client.whatsapp_client.mark_message_as_read", new=AsyncMock()), \
                     patch("services.whatsapp.service.whatsapp_service.process_message_turn", new=AsyncMock(side_effect=RuntimeError("turn err"))):
                    self.assertTrue(asyncio.run(legacy_inbox_process_one()))

                db.refresh(legacy_job)
                self.assertEqual(legacy_job.status, "needs_review")

                async def _run_leg_loop():
                    with patch("services.whatsapp.inbox.process_one", new=AsyncMock(side_effect=[RuntimeError("err"), asyncio.CancelledError()])), \
                         patch("services.whatsapp.inbox.asyncio.sleep", new=AsyncMock()):
                        with self.assertRaises(asyncio.CancelledError):
                            await legacy_inbox_run_worker()

                asyncio.run(_run_leg_loop())

