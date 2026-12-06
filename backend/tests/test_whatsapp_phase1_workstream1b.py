"""Regression tests for WhatsApp V2 Phase 1 Workstream 1B baseline defect remediations."""
from __future__ import annotations

import hashlib
import hmac
import logging
import os
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

from core.config import Settings, settings, validate_production_settings, validate_whatsapp_settings
from db.models import User, WhatsAppUser
from db.session import Base, get_db
from main import app
from services.whatsapp.deduplication import _IN_MEMORY_DEDUP_CACHE, deduplicator
from services.whatsapp.promotions import send_farming_update
from services.whatsapp.service import whatsapp_service
from services.whatsapp.state_machine import WhatsAppState, state_manager


BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent


class TestWorkstream1BRemediations(unittest.TestCase):
    def test_no_hardcoded_twofactor_secret_and_mock_flag(self):
        self.assertIsNone(Settings.model_fields["TWOFACTOR_API_KEY"].default)
        self.assertFalse(Settings.model_fields["WHATSAPP_MOCK_MODE"].default)
        render_text = (REPO_ROOT / "render.yaml").read_text(encoding="utf-8")
        self.assertNotIn("3dee1f51", render_text)
        self.assertIn("WHATSAPP_MOCK_MODE", render_text)

    def test_validate_whatsapp_settings_rejects_mock_in_production(self):
        with patch.object(settings, "DEBUG", False), \
             patch.object(settings, "WHATSAPP_MOCK_MODE", True), \
             patch.object(settings, "JWT_SECRET", "a-very-strong-production-secret-token-for-tests-12345"):
            wa = validate_whatsapp_settings()
            self.assertFalse(wa["ready"])
            self.assertTrue(wa["errors"])
            with self.assertRaises(RuntimeError):
                validate_production_settings()

    def test_alembic_upgrade_head_on_empty_and_create_all_dbs(self):
        for mode in ("empty", "create_all_with_data"):
            with tempfile.TemporaryDirectory() as tmpdir:
                db_path = Path(tmpdir) / f"{mode}.db"
                db_url = f"sqlite:///{db_path.as_posix()}"
                if mode == "create_all_with_data":
                    eng = create_engine(db_url)
                    Base.metadata.create_all(bind=eng)
                    with eng.begin() as conn:
                        conn.execute(
                            text("INSERT INTO users (phone_number, name, role) VALUES ('+919876543210', 'Ramesh', 'Farmer')")
                        )
                    eng.dispose()

                cfg = Config(str(BACKEND_DIR / "alembic.ini"))
                cfg.set_main_option("sqlalchemy.url", db_url)
                cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
                command.upgrade(cfg, "head")

                eng = create_engine(db_url)
                tables = set(inspect(eng).get_table_names())
                self.assertIn("whatsapp_users", tables)
                self.assertIn("whatsapp_inbox_jobs", tables)
                self.assertIn("mandi_watches", tables)
                if mode == "create_all_with_data":
                    with eng.connect() as conn:
                        count = conn.execute(text("SELECT COUNT(*) FROM users WHERE name = 'Ramesh'")).scalar()
                    self.assertEqual(count, 1)
                eng.dispose()

    def test_webhook_exempt_from_global_slowapi_rate_limit(self):
        engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        Base.metadata.create_all(bind=engine)

        def override_db():
            s = TestingSession()
            try:
                yield s
            finally:
                s.close()

        app.dependency_overrides[get_db] = override_db
        try:
            body = b'{"object": "whatsapp_business_account", "entry": []}'
            with patch.object(settings, "WHATSAPP_APP_SECRET", "test-secret"), \
                 patch.object(settings, "WHATSAPP_SIGNATURE_VERIFICATION", True):
                sig = "sha256=" + hmac.new(b"test-secret", body, hashlib.sha256).hexdigest()
                client = TestClient(app)
                statuses = []
                for _ in range(70):
                    resp = client.post(
                        "/api/whatsapp/webhook",
                        content=body,
                        headers={"X-Hub-Signature-256": sig, "Content-Type": "application/json"},
                    )
                    statuses.append(resp.status_code)
                self.assertNotIn(429, statuses)
                self.assertEqual(set(statuses), {200})
        finally:
            app.dependency_overrides.clear()
            engine.dispose()

    def test_record_inbound_preserves_stale_last_active_for_session_expiry(self):
        import asyncio

        engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        Base.metadata.create_all(bind=engine)
        db = TestingSession()
        phone = "+919800011223"
        stale_ts = datetime.utcnow() - timedelta(hours=30)
        db.add(
            WhatsAppUser(
                phone_number=phone,
                language="en",
                current_state=WhatsAppState.MAIN_MENU.value,
                last_active_at=stale_ts,
            )
        )
        db.commit()

        async def _check():
            whatsapp_service._record_inbound_message(
                {"id": "wamid.stale.1", "type": "text", "text": {"body": "hello"}},
                phone,
                db,
            )
            state, _, is_expired = await state_manager.get_state(phone, db=db)
            return state, is_expired

        state, is_expired = asyncio.run(_check())
        self.assertEqual(state, WhatsAppState.SESSION_EXPIRED)
        self.assertTrue(is_expired)
        db.close()
        engine.dispose()

    def test_pre_db_dedup_does_not_poison_cache_on_persistence_failure(self):
        import asyncio

        _IN_MEMORY_DEDUP_CACHE.clear()
        msg_id = "wamid.fail.then.retry.1"

        async def _run():
            is_dup_before = await deduplicator.is_duplicate(msg_id, write_cache=False)
            self.assertFalse(is_dup_before)
            self.assertNotIn(msg_id, _IN_MEMORY_DEDUP_CACHE)

        asyncio.run(_run())

    def test_promotions_block_outside_24h_without_template_and_mask_phone_logs(self):
        import asyncio

        engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
        Base.metadata.create_all(bind=engine)
        db = TestingSession()
        phone = "+919811122233"
        db.add(
            WhatsAppUser(
                phone_number=phone,
                opted_in=True,
                last_active_at=datetime.utcnow() - timedelta(hours=40),
            )
        )
        db.commit()

        import services.whatsapp.promotions as promo_mod
        with self.assertLogs(promo_mod.log, level=logging.WARNING) as cm:
            res = asyncio.run(
                send_farming_update(
                    recipient_phone=phone,
                    title="Test",
                    body="Update",
                    db=db,
                )
            )
        self.assertEqual(res["status"], "blocked_window")
        joined_logs = "\n".join(cm.output)
        self.assertNotIn("9811122233", joined_logs)
        db.close()
        engine.dispose()
