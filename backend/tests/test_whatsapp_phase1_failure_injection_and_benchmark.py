"""Workstream 1D: 20 Mandatory Failure-Injection Tests & 100-Farmer / 1,000-Message Benchmark."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import statistics
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from core.config import settings, validate_production_settings
from db.models import (
    WhatsAppConversation,
    WhatsAppDeliveryAttempt,
    WhatsAppIdempotentAction,
    WhatsAppInboundEvent,
    WhatsAppMessage,
    WhatsAppOutboundJob,
    WhatsAppProcessingJob,
    WhatsAppStatusEvent,
    WhatsAppSupportTicket,
    WhatsAppUser,
)
from db.session import Base, get_db
from main import app
from services.whatsapp.client import WhatsAppAPIError, WhatsAppRoutingError
from services.whatsapp.v2_adapter import process_conversation_turn
from services.whatsapp.v2_repository import (
    claim_next_outbound_job,
    claim_next_processing_job,
    complete_turn_atomically,
    enqueue_outbound_notification,
    persist_inbound_webhook_batch,
    record_and_reconcile_status,
)
from services.whatsapp.v2_workers import (
    drain_pending_work,
    process_one_conversation_job,
    process_one_outbound_job,
    run_recovery_pass,
)


def _signed_headers(raw_bytes: bytes, secret: str) -> dict:
    sig = hmac.new(secret.encode("utf-8"), raw_bytes, hashlib.sha256).hexdigest()
    return {"Content-Type": "application/json", "X-Hub-Signature-256": f"sha256={sig}"}


def _webhook_payload(phone: str, wamid: str, text_body: str = "HI", phone_number_id: str = "prod_num_1") -> dict:
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "entry_1",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {"phone_number_id": phone_number_id},
                            "contacts": [{"profile": {"name": "Kisaan"}, "wa_id": phone.lstrip("+")}],
                            "messages": [
                                {
                                    "from": phone.lstrip("+"),
                                    "id": wamid,
                                    "timestamp": str(int(time.time())),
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


class TestPhase1FailureInjection20(unittest.TestCase):
    """20 distinct isolated failure-injection scenarios verifying Phase 1 V2 guarantees."""

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        db_file = Path(self.tmpdir.name) / "fi.db"
        self.engine = create_engine(
            f"sqlite:///{db_file.as_posix()}",
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)
        self.db = self.SessionLocal()

    def tearDown(self):
        app.dependency_overrides.clear()
        self.db.close()
        self.engine.dispose()
        self.tmpdir.cleanup()

    def _setup_client(self):
        def _override():
            s = self.SessionLocal()
            try:
                yield s
            finally:
                s.close()

        app.dependency_overrides[get_db] = _override
        return TestClient(app)

    def test_fi_01_db_commit_failure_at_webhook_returns_503_and_allows_retry(self):
        client = self._setup_client()
        raw = json.dumps(_webhook_payload("919800001001", "fi01_wamid")).encode("utf-8")
        with patch.object(settings, "WHATSAPP_APP_SECRET", "sec_fi"), \
             patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
            hdr = _signed_headers(raw, "sec_fi")
            with patch.object(Session, "commit", side_effect=OperationalError("stmt", {}, Exception("down"))):
                r1 = client.post("/api/whatsapp/webhook", content=raw, headers=hdr)
                self.assertEqual(r1.status_code, 503)
            self.assertEqual(self.db.query(WhatsAppInboundEvent).count(), 0)
            r2 = client.post("/api/whatsapp/webhook", content=raw, headers=hdr)
            self.assertEqual(r2.status_code, 200)
            self.assertEqual(self.db.query(WhatsAppInboundEvent).count(), 1)

    def test_fi_02_exception_mid_turn_leaves_zero_partial_state_or_outbox(self):
        persist_inbound_webhook_batch(self.db, _webhook_payload("919800001002", "fi02_wamid", "HI"))
        with patch("services.whatsapp.v2_workers.process_conversation_turn", side_effect=RuntimeError("LLM crash")):
            asyncio.run(process_one_conversation_job(self.db))
        job = self.db.query(WhatsAppProcessingJob).first()
        self.assertEqual(job.status, "RETRY_SCHEDULED")
        self.assertEqual(self.db.query(WhatsAppOutboundJob).count(), 0)
        self.assertEqual(self.db.query(WhatsAppSupportTicket).count(), 0)

    def test_fi_03_worker_crash_while_leased_reclaimed_safely(self):
        persist_inbound_webhook_batch(self.db, _webhook_payload("919800001003", "fi03_wamid"))
        pj = claim_next_processing_job(self.db, worker_id="dead-worker", lease_seconds=-10)
        self.assertIsNotNone(pj)
        self.assertEqual(pj.status, "LEASED")
        old_fence = pj.fencing_token
        summary = run_recovery_pass(self.db)
        self.assertEqual(summary["expired_processing"], 1)
        self.db.refresh(pj)
        self.assertEqual(pj.status, "RETRY_SCHEDULED")
        self.assertGreater(pj.fencing_token, old_fence)

    def test_fi_04_worker_crash_during_dispatching_holds_as_delivery_unknown(self):
        conv = WhatsAppConversation(phone_number_id="default", normalized_phone="+919800001004")
        self.db.add(conv)
        self.db.commit()
        oj = WhatsAppOutboundJob(
            conversation_id=conv.id,
            logical_message_id="fi04_msg",
            multipart_index=0,
            phone_number_id="default",
            normalized_phone="+919800001004",
            correlation_id="c04",
            message_kind="service",
            payload_type="text",
            payload_json='{"text":"hi"}',
            status="DISPATCHING",
            attempt_count=1,
            fencing_token=1,
            lease_expires_at=datetime.utcnow() - timedelta(seconds=30),
        )
        self.db.add(oj)
        self.db.commit()
        summary = run_recovery_pass(self.db)
        self.assertEqual(summary["expired_outbound_dispatching"], 1)
        self.db.refresh(oj)
        self.assertEqual(oj.status, "DELIVERY_UNKNOWN")
        self.assertTrue(oj.delivery_uncertain)
        # Never automatically re-claimed by delivery worker
        self.assertIsNone(claim_next_outbound_job(self.db))

    def test_fi_05_read_timeout_sets_delivery_unknown_without_retry(self):
        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001005",
            body="test",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        with patch(
            "services.whatsapp.client.whatsapp_client.send_text_message",
            new=AsyncMock(side_effect=WhatsAppAPIError("timeout", details={"delivery_uncertain": True})),
        ):
            asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj)
        self.assertEqual(oj.status, "DELIVERY_UNKNOWN")
        self.assertTrue(oj.delivery_uncertain)
        self.assertEqual(oj.attempt_count, 1)

    def test_fi_06_rate_limit_429_exhaustion_moves_to_dead_letter(self):
        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001006",
            body="test",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        oj.max_attempts = 2
        self.db.commit()
        with patch(
            "services.whatsapp.client.whatsapp_client.send_text_message",
            new=AsyncMock(side_effect=WhatsAppAPIError("rate limit", status_code=429)),
        ):
            asyncio.run(process_one_outbound_job(self.db))
            self.db.refresh(oj)
            self.assertEqual(oj.status, "RETRY_SCHEDULED")
            oj.next_retry_at = datetime.utcnow() - timedelta(seconds=1)
            self.db.commit()
            asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj)
        self.assertEqual(oj.status, "DEAD_LETTER")
        self.assertEqual(self.db.query(WhatsAppDeliveryAttempt).filter_by(outbound_job_id=oj.id).count(), 2)

    def test_fi_07_interactive_list_400_falls_back_to_text_send(self):
        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001007",
            payload_type="interactive_list",
            payload_data={
                "body_text": "Choose",
                "button_label": "Menu",
                "sections": [],
                "fallback_text": "1. Crop Doctor\n2. Market",
            },
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        with patch(
            "services.whatsapp.client.whatsapp_client.send_interactive_list",
            new=AsyncMock(side_effect=WhatsAppAPIError("bad interactive", status_code=400)),
        ), patch(
            "services.whatsapp.client.whatsapp_client.send_text_message",
            new=AsyncMock(return_value={"messages": [{"id": "wamid.fb.07"}]}),
        ) as mock_fb:
            asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj)
        self.assertEqual(oj.status, "SENT")
        mock_fb.assert_called_once()

    def test_fi_08_http_403_permanent_error_marks_failed_permanent(self):
        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001008",
            body="test",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        with patch(
            "services.whatsapp.client.whatsapp_client.send_text_message",
            new=AsyncMock(side_effect=WhatsAppAPIError("forbidden", status_code=403)),
        ):
            asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj)
        self.assertEqual(oj.status, "FAILED_PERMANENT")

    def test_fi_09_stale_fencing_token_commit_rejected(self):
        persist_inbound_webhook_batch(self.db, _webhook_payload("919800001009", "fi09_wamid"))
        pj = claim_next_processing_job(self.db, worker_id="w1")
        res = complete_turn_atomically(
            self.db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=999,  # wrong/stale fence
            expected_version=1,
            expected_erasure_gen=0,
            logical_responses=[{"payload_type": "text", "text": "stale"}],
            new_state="MAIN_MENU",
            context_json_str="{}",
        )
        self.assertFalse(res["committed"])
        self.assertEqual(res["reason"], "stale_fence_or_lease")
        self.assertEqual(self.db.query(WhatsAppOutboundJob).count(), 0)

    def test_fi_10_optimistic_version_conflict_aborts_commit(self):
        persist_inbound_webhook_batch(self.db, _webhook_payload("919800001010", "fi10_wamid"))
        pj = claim_next_processing_job(self.db, worker_id="w1")
        res = complete_turn_atomically(
            self.db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=pj.fencing_token,
            expected_version=99,  # stale version
            expected_erasure_gen=0,
            logical_responses=[{"payload_type": "text", "text": "conflict"}],
            new_state="MAIN_MENU",
            context_json_str="{}",
        )
        self.assertFalse(res["committed"])
        self.assertEqual(res["reason"], "optimistic_version_conflict")

    def test_fi_11_erasure_generation_fence_cancels_racing_turn(self):
        persist_inbound_webhook_batch(self.db, _webhook_payload("919800001011", "fi11_wamid"))
        pj = claim_next_processing_job(self.db, worker_id="w1")
        conv = self.db.query(WhatsAppConversation).filter_by(id=pj.conversation_id).first()
        conv.erasure_generation += 1
        self.db.commit()
        res = complete_turn_atomically(
            self.db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=pj.fencing_token,
            expected_version=conv.version,
            expected_erasure_gen=0,
            logical_responses=[{"payload_type": "text", "text": "should cancel"}],
            new_state="MAIN_MENU",
            context_json_str="{}",
        )
        self.assertFalse(res["committed"])
        self.assertEqual(res["reason"], "erasure_generation_mismatch")
        self.db.refresh(pj)
        self.assertEqual(pj.status, "CANCELLED")
        self.assertEqual(self.db.query(WhatsAppOutboundJob).count(), 0)

    def test_fi_12_early_unmatched_status_callback_reconciled_after_send(self):
        record_and_reconcile_status(self.db, status_update={"id": "wamid.early.12", "status": "delivered"})
        self.db.commit()
        st = self.db.query(WhatsAppStatusEvent).filter_by(provider_message_id="wamid.early.12").first()
        self.assertFalse(st.reconciled)

        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001012",
            body="hello",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        with patch(
            "services.whatsapp.client.whatsapp_client.send_text_message",
            new=AsyncMock(return_value={"messages": [{"id": "wamid.early.12"}]}),
        ):
            asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(oj)
        self.db.refresh(st)
        self.assertTrue(st.reconciled)
        self.assertEqual(oj.status, "DELIVERED")
        self.assertEqual(oj.status_rank, 2)

    def test_fi_13_out_of_order_status_callbacks_are_strictly_monotonic(self):
        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001013",
            body="hello",
            requires_opt_in=False,
            requires_template_outside_window=False,
        )
        oj.provider_message_id = "wamid.mono.13"
        oj.status = "SENT"
        oj.status_rank = 1
        self.db.commit()

        record_and_reconcile_status(self.db, status_update={"id": "wamid.mono.13", "status": "read"})
        record_and_reconcile_status(self.db, status_update={"id": "wamid.mono.13", "status": "delivered"})
        record_and_reconcile_status(self.db, status_update={"id": "wamid.mono.13", "status": "failed"})
        record_and_reconcile_status(self.db, status_update={"id": "wamid.mono.13", "status": "sent"})
        self.db.commit()
        self.db.refresh(oj)
        self.assertEqual(oj.status, "READ")
        self.assertEqual(oj.status_rank, 3)

    def test_fi_14_redis_unavailable_falls_back_cleanly_without_losing_turn(self):
        with patch.object(settings, "REDIS_URL", "redis://localhost:6399/9"):
            persist_inbound_webhook_batch(self.db, _webhook_payload("919800001014", "fi14_wamid"))
            with patch(
                "services.whatsapp.client.whatsapp_client.send_text_message",
                new=AsyncMock(return_value={"messages": [{"id": "wamid.out.14"}]}),
            ), patch(
                "services.whatsapp.client.whatsapp_client.send_interactive_list",
                new=AsyncMock(return_value={"messages": [{"id": "wamid.menu.14"}]}),
            ):
                stats = asyncio.run(drain_pending_work(self.db))
        self.assertGreaterEqual(stats["processed_turns"], 1)
        self.assertGreaterEqual(stats["delivered_msgs"], 1)

    def test_fi_15_multipart_part0_failure_blocks_part1_until_resolved(self):
        long_text = ("A" * 3500) + ("B" * 200)
        enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001015",
            body=long_text,
            requires_opt_in=False,
            requires_template_outside_window=False,
            logical_message_id="multi_15",
        )
        p0 = self.db.query(WhatsAppOutboundJob).filter_by(logical_message_id="multi_15", multipart_index=0).first()
        p1 = self.db.query(WhatsAppOutboundJob).filter_by(logical_message_id="multi_15", multipart_index=1).first()
        self.assertIsNotNone(p1)
        with patch(
            "services.whatsapp.client.whatsapp_client.send_text_message",
            new=AsyncMock(side_effect=WhatsAppAPIError("uncertain", details={"delivery_uncertain": True})),
        ):
            asyncio.run(process_one_outbound_job(self.db))
        self.db.refresh(p0)
        self.assertEqual(p0.status, "DELIVERY_UNKNOWN")
        # Part 1 MUST NOT be claimed while Part 0 is DELIVERY_UNKNOWN
        self.assertIsNone(claim_next_outbound_job(self.db))

    def test_fi_16_same_farmer_burst_5_messages_strictly_sequential(self):
        for i in range(1, 6):
            persist_inbound_webhook_batch(self.db, _webhook_payload("919800001016", f"fi16_m{i}", "HI"))
        j1 = claim_next_processing_job(self.db, worker_id="w1")
        self.assertEqual(j1.sequence_number, 1)
        # Second worker cannot leapfrog seq 2 while seq 1 is LEASED
        self.assertIsNone(claim_next_processing_job(self.db, worker_id="w2"))

    def test_fi_17_unknown_phone_number_id_raises_routing_error(self):
        with patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "prod_999"), \
             patch.object(settings, "WHATSAPP_TEST_PHONE_NUMBER_ID", ""):
            oj, _ = enqueue_outbound_notification(
                self.db,
                normalized_phone="+919800001017",
                phone_number_id="spoofed_111",
                body="hello",
                requires_opt_in=False,
                requires_template_outside_window=False,
            )
            asyncio.run(process_one_outbound_job(self.db))
            self.db.refresh(oj)
            self.assertEqual(oj.status, "FAILED_PERMANENT")

    def test_fi_18_mock_mode_blocked_in_production_startup(self):
        with patch.object(settings, "DEBUG", False), \
             patch.object(settings, "WHATSAPP_MOCK_MODE", True), \
             patch.object(settings, "JWT_SECRET", "prod-secret-token-value-at-least-48-chars-long-ok"):
            with self.assertRaises(RuntimeError):
                validate_production_settings()

    def test_fi_19_invalid_hmac_rejected_403_zero_db_writes(self):
        client = self._setup_client()
        raw = json.dumps(_webhook_payload("919800001019", "fi19_wamid")).encode("utf-8")
        with patch.object(settings, "WHATSAPP_APP_SECRET", "real_secret"), \
             patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
            r = client.post("/api/whatsapp/webhook", content=raw, headers={"X-Hub-Signature-256": "sha256=bad"})
            self.assertEqual(r.status_code, 403)
            self.assertEqual(self.db.query(WhatsAppInboundEvent).count(), 0)

    def test_fi_20_late_opt_out_blocks_already_queued_promotional_outbox_job(self):
        conv = WhatsAppConversation(phone_number_id="default", normalized_phone="+919800001020", opted_in=True)
        self.db.add(conv)
        self.db.add(WhatsAppUser(phone_number="+919800001020", opted_in=True, last_active_at=datetime.utcnow()))
        self.db.commit()
        oj, _ = enqueue_outbound_notification(
            self.db,
            normalized_phone="+919800001020",
            body="Promo",
            message_kind="marketing",
            requires_opt_in=True,
            requires_template_outside_window=True,
        )
        # Farmer opts out BEFORE delivery worker executes
        conv.opted_in = False
        self.db.query(WhatsAppUser).filter_by(phone_number="+919800001020").update({"opted_in": False})
        self.db.commit()
        with patch("services.whatsapp.client.whatsapp_client.send_text_message", new=AsyncMock()) as mock_send:
            asyncio.run(process_one_outbound_job(self.db))
            mock_send.assert_not_called()
        self.db.refresh(oj)
        self.assertEqual(oj.status, "CANCELLED")
        self.assertEqual(oj.last_error_code, "blocked_opt_out")


class TestPhase1Benchmark100Farmers1000Messages(unittest.TestCase):
    """100-farmer / 1,000-message reliability & latency benchmark (p95 <= 500ms)."""

    def test_benchmark_100_farmers_1000_messages(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = Path(tmpdir) / "benchmark.db"
            engine = create_engine(
                f"sqlite:///{db_file.as_posix()}",
                connect_args={"check_same_thread": False},
            )
            Base.metadata.create_all(bind=engine)
            BenchSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)

            def _override():
                s = BenchSession()
                try:
                    yield s
                finally:
                    s.close()

            app.dependency_overrides[get_db] = _override
            latencies_ms = []
            try:
                secret = "benchmark-secret"
                with patch.object(settings, "WHATSAPP_APP_SECRET", secret), \
                     patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True), \
                     patch.object(settings, "WHATSAPP_PHONE_NUMBER_ID", "bench_num_1"):
                    client = TestClient(app)

                    # 100 farmers x 10 messages = 1,000 webhook events
                    for f_idx in range(100):
                        phone = f"919700{f_idx:06d}"
                        for m_idx in range(10):
                            wamid = f"bench_{f_idx}_{m_idx}"
                            body_text = "menu" if m_idx == 0 else ("en" if m_idx == 1 else "6")
                            raw = json.dumps(
                                _webhook_payload(phone, wamid, body_text, phone_number_id="bench_num_1")
                            ).encode("utf-8")
                            hdr = _signed_headers(raw, secret)
                            t0 = time.perf_counter()
                            resp = client.post("/api/whatsapp/webhook", content=raw, headers=hdr)
                            dt = (time.perf_counter() - t0) * 1000.0
                            self.assertEqual(resp.status_code, 200)
                            latencies_ms.append(dt)

                    # Drain all 1,000 turns & outbound deliveries with mocked Meta transport
                    with BenchSession() as worker_db:
                        with patch(
                            "services.whatsapp.client.whatsapp_client.send_text_message",
                            new=AsyncMock(side_effect=lambda *a, **kw: {"messages": [{"id": f"wamid.b.{time.time_ns()}"}]}),
                        ), patch(
                            "services.whatsapp.client.whatsapp_client.send_interactive_list",
                            new=AsyncMock(side_effect=lambda *a, **kw: {"messages": [{"id": f"wamid.bl.{time.time_ns()}"}]}),
                        ):
                            asyncio.run(drain_pending_work(worker_db, max_cycles=5000))

                        inbound_cnt = worker_db.query(WhatsAppInboundEvent).count()
                        proc_done = worker_db.query(WhatsAppProcessingJob).filter_by(status="COMPLETED").count()
                        out_total = worker_db.query(WhatsAppOutboundJob).count()
                        out_sent = worker_db.query(WhatsAppOutboundJob).filter_by(status="SENT").count()
                        conv_cnt = worker_db.query(WhatsAppConversation).count()

                latencies_ms.sort()
                p50 = statistics.median(latencies_ms)
                p95 = latencies_ms[int(0.95 * len(latencies_ms)) - 1]
                p99 = latencies_ms[int(0.99 * len(latencies_ms)) - 1]
                print(
                    f"\n[BENCHMARK 100 farmers / 1000 msgs] "
                    f"p50={p50:.2f}ms p95={p95:.2f}ms p99={p99:.2f}ms max={latencies_ms[-1]:.2f}ms | "
                    f"convs={conv_cnt} inbound={inbound_cnt} proc_done={proc_done} out_sent={out_sent}/{out_total}"
                )
                self.assertEqual(conv_cnt, 100)
                self.assertEqual(inbound_cnt, 1000)
                self.assertEqual(proc_done, 1000)
                self.assertGreaterEqual(out_total, 1000)
                self.assertEqual(out_sent, out_total)
                self.assertLessEqual(p95, 500.0)
            finally:
                app.dependency_overrides.clear()
                engine.dispose()
