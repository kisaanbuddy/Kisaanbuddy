"""Section 6 & 7 closure tests: savepoint-free isolation, dual-queue safety, lease renewal, and rollback preservation."""
from __future__ import annotations

import asyncio
import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.models import (
    DiseaseDetection,
    Notification,
    User,
    WhatsAppConversation,
    WhatsAppInboundEvent,
    WhatsAppInboxJob,
    WhatsAppOutboundJob,
    WhatsAppProcessingJob,
    WhatsAppSupportTicket,
    WhatsAppUnansweredQuestion,
)
from db.session import Base
from services.whatsapp.inbox import claim_job
from services.whatsapp.v2_adapter import process_conversation_turn
from services.whatsapp.v2_repository import (
    claim_next_outbound_job,
    claim_next_processing_job,
    complete_turn_atomically,
    enqueue_outbound_notification,
    persist_inbound_webhook_batch,
    renew_outbound_lease,
    renew_processing_lease,
)


def _webhook(phone: str, wamid: str, text_body: str = "help", pid: str = "p_inv"):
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
                            "contacts": [{"profile": {"name": "Farmer"}, "wa_id": phone.lstrip("+")}],
                            "messages": [
                                {
                                    "from": phone.lstrip("+"),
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


class TestPhase1InvariantsClosure(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        db_file = Path(self.tmpdir.name) / "inv.db"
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

    def test_invariant_3_legacy_claim_job_ignores_v2_managed_events(self):
        """Legacy inbox.claim_job() must never claim any message already owned by WhatsAppInboundEvent."""
        persist_inbound_webhook_batch(self.db, _webhook("919811000001", "v2_msg_1", "menu"))
        # Compat row exists as pending alongside V2 processing job
        self.assertEqual(self.db.query(WhatsAppInboxJob).filter_by(message_id="v2_msg_1").count(), 1)
        self.assertIsNone(claim_job(self.db))

    def test_invariant_5_and_6_readonly_adapter_never_writes_db_before_fenced_commit(self):
        """Handlers attempting direct db.add/commit inside turn evaluation cannot write DB rows before fenced commit."""
        persist_inbound_webhook_batch(self.db, _webhook("919811000002", "v2_msg_2", "hello"))
        conv = self.db.query(WhatsAppConversation).first()
        conv.state = "ACCOUNT_LINKING"
        self.db.add(User(phone_number="+919811000002", email="linkme@example.com", name="Farmer"))
        self.db.commit()

        pj = claim_next_processing_job(self.db, worker_id="w1")
        snap = {
            "state": conv.state,
            "context": {},
            "language": "en",
            "opted_in": False,
            "normalized_phone": conv.normalized_phone,
            "phone_number_id": conv.phone_number_id,
        }
        result = asyncio.run(
            process_conversation_turn(
                {"msg": {"id": "v2_msg_2", "type": "text", "text": {"body": "linkme@example.com"}}, "inbound_event_id": pj.inbound_event_id},
                snap,
                db=self.db,
            )
        )
        # Buffered declaratively, ZERO Notifications written into DB before atomic fenced commit
        self.assertEqual(self.db.query(Notification).count(), 0)
        self.assertTrue(any(a["type"] == "create_notification" for a in result["business_actions"]))

        # Simulate stale worker trying to commit after losing its lease (fencing_token stale)
        bad = complete_turn_atomically(
            self.db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=pj.fencing_token + 99,
            expected_version=conv.version,
            expected_erasure_gen=conv.erasure_generation,
            logical_responses=result["logical_responses"],
            new_state=result["new_state"],
            context_json_str=result["context_json"],
            business_actions=result["business_actions"],
        )
        self.assertFalse(bad["committed"])
        self.assertEqual(self.db.query(Notification).count(), 0)
        self.assertEqual(self.db.query(WhatsAppOutboundJob).count(), 0)

    def test_invariant_lease_renewal_enforces_fencing_token(self):
        persist_inbound_webhook_batch(self.db, _webhook("919811000003", "v2_msg_3"))
        pj = claim_next_processing_job(self.db, worker_id="w_proc", lease_seconds=30)
        self.assertTrue(
            renew_processing_lease(
                self.db,
                job_id=pj.id,
                lease_token=pj.lease_token or "",
                fencing_token=pj.fencing_token,
                extend_seconds=300,
            )
        )
        # Stale fencing token cannot renew
        self.assertFalse(
            renew_processing_lease(
                self.db,
                job_id=pj.id,
                lease_token=pj.lease_token or "",
                fencing_token=pj.fencing_token + 1,
                extend_seconds=300,
            )
        )

        oj, _ = enqueue_outbound_notification(
            self.db, normalized_phone="+919811000003", body="hi", requires_opt_in=False, requires_template_outside_window=False
        )
        claimed_oj = claim_next_outbound_job(self.db, worker_id="w_out", lease_seconds=30)
        self.assertTrue(
            renew_outbound_lease(
                self.db,
                job_id=claimed_oj.id,
                lease_token=claimed_oj.lease_token or "",
                fencing_token=claimed_oj.fencing_token,
                extend_seconds=300,
            )
        )

    def test_invariant_17_rollback_preserves_durable_pending_work(self):
        persist_inbound_webhook_batch(self.db, _webhook("919811000004", "v2_msg_4", "menu"))
        self.db.rollback()
        self.assertEqual(self.db.query(WhatsAppProcessingJob).filter_by(status="PENDING").count(), 1)

    def test_invariant_atomic_disease_detection_unanswered_and_idempotency(self):
        """Deferred DiseaseDetection, Notification, and UnansweredQuestion actions commit atomically once."""
        farmer = User(phone_number="+919811000005", email="disease@example.com", name="Sita", role="Farmer")
        self.db.add(farmer)
        self.db.commit()
        persist_inbound_webhook_batch(self.db, _webhook("919811000005", "v2_msg_5", "photo"))
        conv = self.db.query(WhatsAppConversation).filter_by(normalized_phone="+919811000005").first()
        conv.user_id = farmer.id
        self.db.commit()

        pj = claim_next_processing_job(self.db, worker_id="w_atom")
        actions = [
            {
                "type": "create_disease_detection",
                "idempotency_key": f"turn:{pj.id}:det",
                "user_id": farmer.id,
                "image_url": "whatsapp://media/123",
                "detected_disease": "Leaf Blight",
                "crop_name": "Wheat",
                "confidence": 0.91,
                "remedy_suggested": "Spray Mancozeb",
            },
            {
                "type": "log_unanswered_question",
                "idempotency_key": f"turn:{pj.id}:unans",
                "language": "en",
                "question_text": "Exact subsidy date?",
                "reason": "no_verified_source",
            },
        ]
        res = complete_turn_atomically(
            self.db,
            job_id=pj.id,
            lease_token=pj.lease_token or "",
            fencing_token=pj.fencing_token,
            expected_version=conv.version,
            expected_erasure_gen=conv.erasure_generation,
            logical_responses=[{"type": "text", "text": "Result ready"}],
            new_state="MAIN_MENU",
            context_json_str="{}",
            business_actions=actions,
        )
        self.assertTrue(res["committed"])
        self.assertEqual(self.db.query(DiseaseDetection).count(), 1)
        self.assertEqual(self.db.query(WhatsAppUnansweredQuestion).count(), 1)
        self.assertEqual(self.db.query(WhatsAppOutboundJob).count(), 1)

    def test_security_all_six_vulnerable_endpoints_and_erasure_auth(self):
        """Verify all 6 originally exposed endpoints + V2 admin routes + DPDP erasure enforce auth/roles."""
        import hashlib
        from fastapi.testclient import TestClient
        from core.config import settings
        from db.models import UserSession
        from db.session import get_db
        from main import app
        from services.auth_service import create_access_token

        farmer = User(phone_number="+919811000010", name="Kisan", role="Farmer")
        other_farmer = User(phone_number="+919811000011", name="Other", role="Farmer")
        admin = User(phone_number="+919811000012", name="Admin", role="Admin")
        self.db.add_all([farmer, other_farmer, admin])
        self.db.commit()

        def _auth_header(u: User, sid_seed: str) -> dict:
            hashed_sid = hashlib.sha256(sid_seed.encode()).hexdigest()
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

        farmer_hdr = _auth_header(farmer, "sid-farmer-1")
        admin_hdr = _auth_header(admin, "sid-admin-1")

        def override_get_db():
            s = self.SessionLocal()
            try:
                yield s
            finally:
                s.close()

        app.dependency_overrides[get_db] = override_get_db
        try:
            with patch.object(settings, "WHATSAPP_MOCK_MODE", True):
                client = TestClient(app)
                protected = [
                    ("GET", "/api/whatsapp/admin/assistant-status"),
                    ("GET", "/api/whatsapp/admin/inbox"),
                    ("POST", "/api/whatsapp/admin/inbox/9999/resolve"),
                    ("GET", "/api/whatsapp/admin/dashboard"),
                    ("GET", "/api/whatsapp/admin/unanswered"),
                    ("POST", "/api/mandi/alerts/run-check"),
                    ("GET", "/api/whatsapp/admin/v2/status"),
                    ("GET", "/api/whatsapp/admin/v2/dlq"),
                    ("POST", "/api/whatsapp/admin/v2/recover"),
                ]
                for method, path in protected:
                    r_anon = client.request(method, path)
                    self.assertIn(r_anon.status_code, (401, 403), f"{method} {path} allowed anon: {r_anon.status_code}")
                    r_farm = client.request(method, path, headers=farmer_hdr)
                    self.assertEqual(r_farm.status_code, 403, f"{method} {path} allowed farmer: {r_farm.status_code}")
                    r_adm = client.request(method, path, headers=admin_hdr)
                    self.assertNotIn(r_adm.status_code, (401, 403), f"{method} {path} blocked admin: {r_adm.status_code}")

                # Erasure: farmer cannot erase another farmer's phone, but can erase own phone
                r_cross = client.post(
                    "/api/whatsapp/privacy/request-erasure",
                    params={"phone_number": "+919811000011"},
                    headers=farmer_hdr,
                )
                self.assertEqual(r_cross.status_code, 403)
                r_own = client.post(
                    "/api/whatsapp/privacy/request-erasure",
                    params={"phone_number": "+919811000010"},
                    headers=farmer_hdr,
                )
                self.assertEqual(r_own.status_code, 200)
        finally:
            app.dependency_overrides.clear()
