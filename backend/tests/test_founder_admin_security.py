"""Automated security test suite for founder administrator accounts and security hardening.

Verifies:
1. Claim-admin cannot promote an ordinary farmer.
2. The previous default passcode is rejected.
3. An unverified administrator email cannot be registered and automatically elevated.
4. Ordinary login cannot grant Admin merely from an email match.
5. Existing legitimate administrator accounts continue to work.
6. OTP cannot grant administrator privileges improperly.
7. Google OAuth cannot take over an existing unverified password account.
8. Arbitrary Vercel origins are rejected.
9. Verified project-owned origins are accepted.
10. JWT without sid is rejected for cookie-based sessions.
11. Revoked sessions are rejected.
12. Expired sessions are rejected.
13. Profile updates cannot modify the role.
14. Existing password hashes remain unchanged.
15. Founder seeding remains disabled by default.
16. Email normalization consistency for admin matching.
"""
import hashlib
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from starlette.requests import Request

from core.config import (
    settings,
    is_configured_admin,
    is_dev_founder_seeding_enabled,
    validate_production_settings,
)
from db.models import User, ActivityLog, UserSession, UserOTP, OtpRegistrationGrant
from db.seed_founders import FOUNDERS, seed_founders
from db.session import Base, get_db
from main import app
from services.auth_service import create_access_token, hash_password, verify_password
from api.auth import limiter, validate_request_origin, COOKIE_NAME, REFRESH_COOKIE_NAME


class TestFounderAdminSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.mkdtemp()
        cls.db_path = os.path.join(cls.temp_dir, "test_isolated_security.db")
        cls.db_url = f"sqlite:///{cls.db_path}"
        cls.engine = create_engine(cls.db_url, connect_args={"check_same_thread": False})
        cls.TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=cls.engine)
        Base.metadata.create_all(bind=cls.engine)

        if limiter:
            limiter.enabled = False

        cls._orig_debug = settings.DEBUG
        cls._orig_env = settings.ENVIRONMENT
        cls._orig_seeding = settings.ENABLE_DEV_FOUNDER_SEEDING
        cls._orig_jwt = settings.JWT_SECRET
        cls._orig_google_id = settings.GOOGLE_CLIENT_ID
        cls._orig_origins = list(settings.ALLOWED_ORIGINS)
        cls._orig_origin_regex = settings.ALLOWED_ORIGIN_REGEX
        settings.JWT_SECRET = "test_isolated_founder_security_signing_secret_12345"
        settings.GOOGLE_CLIENT_ID = "test-google-client-id.apps.googleusercontent.com"
        settings.ALLOWED_ORIGINS = [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
            "http://localhost:3002",
            "http://127.0.0.1:3002",
            "https://kisaanbuddy.com",
            "https://www.kisaanbuddy.com",
            "https://krishiai.vercel.app",
            "https://kisaanbuddy.vercel.app",
        ]
        settings.ALLOWED_ORIGIN_REGEX = None
        cls.client = TestClient(app, base_url="https://kisaanbuddy.com")

    @classmethod
    def tearDownClass(cls):
        Base.metadata.drop_all(bind=cls.engine)
        cls.engine.dispose()
        shutil.rmtree(cls.temp_dir, ignore_errors=True)
        settings.DEBUG = cls._orig_debug
        settings.ENVIRONMENT = cls._orig_env
        settings.ENABLE_DEV_FOUNDER_SEEDING = cls._orig_seeding
        settings.JWT_SECRET = cls._orig_jwt
        settings.GOOGLE_CLIENT_ID = cls._orig_google_id
        settings.ALLOWED_ORIGINS = cls._orig_origins
        settings.ALLOWED_ORIGIN_REGEX = cls._orig_origin_regex

    def setUp(self):
        self.db = self.TestingSessionLocal()
        for table in (ActivityLog, UserSession, UserOTP, OtpRegistrationGrant, User):
            self.db.query(table).delete()
        self.db.commit()

        def override_get_db():
            db = self.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        self.client.cookies.clear()

    def tearDown(self):
        self.db.rollback()
        self.db.close()
        app.dependency_overrides.clear()
        settings.DEBUG = False
        settings.ENVIRONMENT = "production"
        settings.ENABLE_DEV_FOUNDER_SEEDING = False

    def _login_as(self, user: User) -> str:
        """Helper to create session record and set session cookie on test client."""
        raw_sid = f"sid_{user.id}_{datetime.utcnow().timestamp()}"
        hashed_sid = hashlib.sha256(raw_sid.encode()).hexdigest()
        session_rec = UserSession(
            user_id=user.id,
            session_token=hashed_sid,
            expires_at=datetime.utcnow() + timedelta(days=30),
            is_revoked=False,
            phone_number=user.phone_number,
        )
        self.db.add(session_rec)
        self.db.commit()

        token = create_access_token(
            data={"sub": str(user.id), "role": user.role, "sid": hashed_sid, "phone": user.phone_number},
            expires_delta=timedelta(minutes=15),
        )
        self.client.cookies.set(COOKIE_NAME, token)
        return token

    # --- Group 1: Founder Seeding & Baseline Security ---

    def test_01_production_startup_does_not_seed_founder_accounts(self):
        """Production configuration must never create founder accounts on startup."""
        settings.DEBUG = False
        settings.ENVIRONMENT = "production"
        settings.ENABLE_DEV_FOUNDER_SEEDING = False

        self.assertFalse(is_dev_founder_seeding_enabled())
        seed_founders(db_session=self.db)
        self.assertEqual(self.db.query(User).count(), 0)

    def test_02_production_startup_does_not_assign_default_passwords(self):
        """Production configuration must never assign default passwords to existing accounts."""
        settings.DEBUG = False
        settings.ENVIRONMENT = "production"
        settings.ENABLE_DEV_FOUNDER_SEEDING = False

        unhashed_founder = User(
            name="KisaanBuddy Admin",
            email="admin@kisaanbuddy.com",
            phone_number="9100000000",
            role="Admin",
            password_hash=None,
            is_active=True,
            provider="phone",
        )
        self.db.add(unhashed_founder)
        self.db.commit()

        seed_founders(db_session=self.db)
        refreshed = self.db.query(User).filter(User.email == "admin@kisaanbuddy.com").first()
        self.assertIsNone(refreshed.password_hash)

    def test_03_development_seeding_works_when_explicitly_enabled(self):
        """Development seeding must create founder accounts when explicitly enabled in dev mode."""
        settings.DEBUG = True
        settings.ENVIRONMENT = "development"
        settings.ENABLE_DEV_FOUNDER_SEEDING = True

        self.assertTrue(is_dev_founder_seeding_enabled())
        seed_founders(db_session=self.db)
        self.assertEqual(self.db.query(User).count(), len(FOUNDERS))

        for founder_spec in FOUNDERS:
            user = self.db.query(User).filter(User.email == founder_spec["email"]).first()
            self.assertIsNotNone(user)
            self.assertEqual(user.role, "Admin")
            self.assertTrue(verify_password(founder_spec["password"], user.password_hash))

    def test_04_existing_founder_accounts_are_not_overwritten(self):
        """Existing founder accounts must retain their custom details and passwords."""
        settings.DEBUG = True
        settings.ENVIRONMENT = "development"
        settings.ENABLE_DEV_FOUNDER_SEEDING = True

        custom_password = "MyCustomSecureFounderPass2026!#"
        existing_admin = User(
            name="Custom Admin Identity",
            email="admin@kisaanbuddy.com",
            phone_number="9100000000",
            role="Admin",
            password_hash=hash_password(custom_password),
            profile_image="/custom_avatar.png",
            is_active=True,
            provider="email",
        )
        self.db.add(existing_admin)
        self.db.commit()

        seed_founders(db_session=self.db)
        refreshed = self.db.query(User).filter(User.email == "admin@kisaanbuddy.com").first()
        self.assertEqual(refreshed.name, "Custom Admin Identity")
        self.assertTrue(verify_password(custom_password, refreshed.password_hash))
        self.assertFalse(verify_password("Admin@Kisaan2026", refreshed.password_hash))

    def test_05_existing_password_hashes_remain_unchanged(self):
        """Existing password hashes must remain byte-for-byte identical when seed_founders runs."""
        settings.DEBUG = True
        settings.ENVIRONMENT = "development"
        settings.ENABLE_DEV_FOUNDER_SEEDING = True

        initial_hash = hash_password("UnchangedFounderPassword2026!")
        user = User(
            name="Aditya Ishwar",
            email="aditya@kisaanbuddy.com",
            phone_number="9100000001",
            role="Admin",
            password_hash=initial_hash,
            is_active=True,
            provider="email",
        )
        self.db.add(user)
        self.db.commit()

        seed_founders(db_session=self.db)
        refreshed = self.db.query(User).filter(User.email == "aditya@kisaanbuddy.com").first()
        self.assertEqual(refreshed.password_hash, initial_hash)

    def test_06_missing_configuration_defaults_to_secure_behavior(self):
        """Default configuration (missing or disabled flags) must be secure."""
        settings.DEBUG = False
        settings.ENVIRONMENT = "production"
        settings.ENABLE_DEV_FOUNDER_SEEDING = False
        self.assertFalse(is_dev_founder_seeding_enabled())

        settings.DEBUG = True
        settings.ENVIRONMENT = "production"
        settings.ENABLE_DEV_FOUNDER_SEEDING = False
        self.assertFalse(is_dev_founder_seeding_enabled())

        settings.DEBUG = False
        settings.ENVIRONMENT = "development"
        settings.ENABLE_DEV_FOUNDER_SEEDING = True
        self.assertFalse(is_dev_founder_seeding_enabled())

        with self.assertRaises(RuntimeError):
            validate_production_settings()

    def test_07_authentication_continues_to_work_for_existing_valid_accounts(self):
        """Standard authentication must function normally for existing valid accounts."""
        settings.DEBUG = False
        settings.ENVIRONMENT = "production"
        settings.ENABLE_DEV_FOUNDER_SEEDING = False

        farmer = User(
            name="Ramesh Patel",
            email="ramesh.patel@example.com",
            phone_number="9876543210",
            password_hash=hash_password("FarmerSecretPass123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        admin = User(
            name="Production Admin",
            email="admin@kisaanbuddy.com",
            phone_number="9100000000",
            password_hash=hash_password("ProdAdminRealPassword2026!"),
            role="Admin",
            is_active=True,
            provider="email",
        )
        self.db.add_all([farmer, admin])
        self.db.commit()

        res_farmer = self.client.post("/api/auth/login", json={
            "email": "ramesh.patel@example.com",
            "password": "FarmerSecretPass123!",
        })
        self.assertEqual(res_farmer.status_code, 200)
        self.assertEqual(res_farmer.json()["user"]["email"], "ramesh.patel@example.com")
        self.assertIn("krishiai_session", res_farmer.cookies)

        res_admin = self.client.post("/api/auth/login", json={
            "email": "admin@kisaanbuddy.com",
            "password": "ProdAdminRealPassword2026!",
        })
        self.assertEqual(res_admin.status_code, 200)
        self.assertEqual(res_admin.json()["user"]["role"], "Admin")

        res_fail = self.client.post("/api/auth/login", json={
            "email": "admin@kisaanbuddy.com",
            "password": "WrongPasswordAttempt!",
        })
        self.assertEqual(res_fail.status_code, 401)

    def test_08_elimination_of_backdoor_default_passwords_in_login(self):
        """Attempting to log in with hardcoded default passwords must fail when account has custom password."""
        settings.DEBUG = False
        settings.ENVIRONMENT = "production"
        settings.ENABLE_DEV_FOUNDER_SEEDING = False

        admin = User(
            name="Production Admin",
            email="admin@kisaanbuddy.com",
            phone_number="9100000000",
            password_hash=hash_password("MyRealSecureProductionPassword2026!"),
            role="Admin",
            is_active=True,
            provider="email",
        )
        self.db.add(admin)
        self.db.commit()

        res = self.client.post("/api/auth/login", json={
            "email": "admin@kisaanbuddy.com",
            "password": "Admin@Kisaan2026",
        })
        self.assertEqual(res.status_code, 401)

        refreshed = self.db.query(User).filter(User.email == "admin@kisaanbuddy.com").first()
        self.assertTrue(verify_password("MyRealSecureProductionPassword2026!", refreshed.password_hash))

    # --- Group 2: Phase 1 & 2 Remediations (Claim Admin & Admin Elevation) ---

    def test_09_claim_admin_cannot_promote_ordinary_farmer(self):
        """Claim-admin endpoint must refuse self-service elevation for authenticated users."""
        farmer = User(
            name="Farmer Ramesh",
            email="farmer.ramesh@example.com",
            phone_number="9876543201",
            password_hash=hash_password("FarmerSecret123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        self.db.add(farmer)
        self.db.commit()

        self._login_as(farmer)

        res = self.client.post("/api/auth/claim-admin", json={"passcode": "arbitrary_attempted_passcode"}, headers={"origin": "https://kisaanbuddy.com"})
        self.assertEqual(res.status_code, 403)
        self.assertIn("Self-service administrator privilege elevation is disabled", res.json()["detail"])

        self.db.expire_all()
        refreshed = self.db.query(User).filter(User.id == farmer.id).first()
        self.assertEqual(refreshed.role, "Farmer")

    def test_10_previous_default_claim_admin_passcode_rejected(self):
        """The legacy default passcode must be strictly rejected and grant no privileges."""
        farmer = User(
            name="Farmer Suresh",
            email="farmer.suresh@example.com",
            phone_number="9876543202",
            password_hash=hash_password("FarmerSecret123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        self.db.add(farmer)
        self.db.commit()

        self._login_as(farmer)

        res = self.client.post("/api/auth/claim-admin", json={"passcode": "kisaanbuddy_admin_2026"}, headers={"origin": "https://kisaanbuddy.com"})
        self.assertEqual(res.status_code, 403)

        self.db.expire_all()
        refreshed = self.db.query(User).filter(User.id == farmer.id).first()
        self.assertEqual(refreshed.role, "Farmer")

    def test_11_unverified_administrator_email_cannot_be_registered(self):
        """Public self-registration using configured administrator emails must be rejected."""
        # 1. Attempt registering admin@kisaanbuddy.com
        res1 = self.client.post("/api/auth/register", json={
            "name": "Impostor Admin",
            "email": "admin@kisaanbuddy.com",
            "password": "AttackerChosenPass123!",
        })
        self.assertEqual(res1.status_code, 403)
        self.assertIn("Administrator accounts cannot be created via public registration", res1.json()["detail"])

        # 2. Attempt registering info@kisaanbuddy.com
        res2 = self.client.post("/api/auth/register", json={
            "name": "Impostor Info",
            "email": "info@kisaanbuddy.com",
            "password": "AttackerChosenPass123!",
        })
        self.assertEqual(res2.status_code, 403)

        # Database must have zero users
        self.assertEqual(self.db.query(User).count(), 0)

    def test_12_ordinary_login_cannot_grant_admin_merely_from_email_match(self):
        """An ordinary user with a whitelisted email must not be elevated to Admin on login."""
        farmer = User(
            name="Legit Farmer With Whitelisted Email",
            email="info@kisaanbuddy.com",
            phone_number="9876543203",
            password_hash=hash_password("FarmerPass123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        self.db.add(farmer)
        self.db.commit()

        res = self.client.post("/api/auth/login", json={
            "email": "info@kisaanbuddy.com",
            "password": "FarmerPass123!",
        })
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["user"]["role"], "Farmer")

        refreshed = self.db.query(User).filter(User.id == farmer.id).first()
        self.assertEqual(refreshed.role, "Farmer")

        # Calling require_admin endpoint must also reject this user
        res_admin = self.client.get("/api/admin/overview", cookies=res.cookies)
        self.assertEqual(res_admin.status_code, 403)

    def test_13_existing_legitimate_administrator_accounts_continue_to_work(self):
        """Legitimate administrator accounts pre-provisioned in database must retain full access."""
        admin = User(
            name="Authorized Platform Admin",
            email="admin@kisaanbuddy.com",
            phone_number="9100000000",
            password_hash=hash_password("SuperSecureAdminPass2026!"),
            role="Admin",
            is_active=True,
            provider="email",
        )
        self.db.add(admin)
        self.db.commit()

        res_login = self.client.post("/api/auth/login", json={
            "email": "admin@kisaanbuddy.com",
            "password": "SuperSecureAdminPass2026!",
        })
        self.assertEqual(res_login.status_code, 200)
        self.assertEqual(res_login.json()["user"]["role"], "Admin")

        # Administrator portal access must succeed
        res_admin = self.client.get("/api/admin/overview", cookies=res_login.cookies)
        self.assertEqual(res_admin.status_code, 200)
        self.assertIn("total_users", res_admin.json())

    def test_14_otp_cannot_grant_administrator_privileges_improperly(self):
        """Users registered via OTP must always receive role='Farmer', never Admin."""
        # 1. Send OTP (using debug/console provider)
        orig_debug = settings.DEBUG
        settings.DEBUG = True
        try:
            res_send = self.client.post("/api/auth/send-otp", json={"phone_number": "9876543210"})
            self.assertEqual(res_send.status_code, 200)
        finally:
            settings.DEBUG = orig_debug

        # Retrieve hashed OTP from DB and verify
        otp_rec = self.db.query(UserOTP).filter(UserOTP.phone_number == "9876543210").first()
        self.assertIsNotNone(otp_rec)

        # 2. Simulate OTP verification for new user
        grant_token = create_access_token(
            data={"sub": "9876543210", "action": "register"},
            expires_delta=timedelta(minutes=5),
        )
        grant_rec = OtpRegistrationGrant(
            phone_number="9876543210",
            token_hash=hashlib.sha256(grant_token.encode()).hexdigest(),
            expires_at=datetime.utcnow() + timedelta(minutes=5),
        )
        self.db.add(grant_rec)
        self.db.commit()

        # 3. Complete registration
        res_comp = self.client.post("/api/auth/verify-otp", json={
            "registration_token": grant_token,
            "name": "OTP Farmer",
        })
        self.assertEqual(res_comp.status_code, 200)
        self.assertEqual(res_comp.json()["user"]["role"], "Farmer")

        created = self.db.query(User).filter(User.phone_number == "9876543210").first()
        self.assertIsNotNone(created)
        self.assertEqual(created.role, "Farmer")

    # --- Group 3: Phase 3 & 4 Remediations (Google OAuth & CORS) ---

    @patch("httpx.AsyncClient.get")
    def test_15_google_oauth_cannot_takeover_existing_unverified_password_account(self, mock_get):
        """Google OAuth must refuse to link an unverified password-based account (pre-account takeover defense)."""
        # Create unverified password account
        existing_victim = User(
            name="Victim Farmer",
            email="victim@example.com",
            phone_number="9876543299",
            password_hash=hash_password("AttackerKnownPassword123!"),
            role="Farmer",
            email_verified=False,
            provider="email",
            is_active=True,
        )
        self.db.add(existing_victim)
        self.db.commit()

        # Mock Google tokeninfo response for legitimate Google user
        mock_resp = MagicMock()
        mock_resp.is_success = True
        mock_resp.json.return_value = {
            "sub": "google_sub_1234567890",
            "email": "victim@example.com",
            "email_verified": "true",
            "aud": settings.GOOGLE_CLIENT_ID,
            "iss": "https://accounts.google.com",
            "name": "Victim Farmer",
        }
        mock_get.return_value = mock_resp

        res = self.client.post("/api/auth/google", json={"credential": "mock_google_id_token"})
        self.assertEqual(res.status_code, 409)
        self.assertIn("unverified password-based account already exists", res.json()["detail"])

        # Verify account was not silently taken over
        refreshed = self.db.query(User).filter(User.email == "victim@example.com").first()
        self.assertEqual(refreshed.provider, "email")
        self.assertIsNone(refreshed.provider_id)

    @patch("httpx.AsyncClient.get")
    def test_15b_google_oauth_links_verified_email_account(self, mock_get):
        """Google OAuth allows linking to an existing account whose email was already verified."""
        verified_user = User(
            name="Verified Farmer",
            email="verified@example.com",
            phone_number="9876543298",
            password_hash=hash_password("LegitPassword123!"),
            role="Farmer",
            email_verified=True,
            provider="email",
            is_active=True,
        )
        self.db.add(verified_user)
        self.db.commit()

        mock_resp = MagicMock()
        mock_resp.is_success = True
        mock_resp.json.return_value = {
            "sub": "google_sub_verified_999",
            "email": "verified@example.com",
            "email_verified": "true",
            "aud": settings.GOOGLE_CLIENT_ID,
            "iss": "https://accounts.google.com",
            "name": "Verified Farmer",
        }
        mock_get.return_value = mock_resp

        res = self.client.post("/api/auth/google", json={"credential": "mock_google_id_token"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["user"]["email"], "verified@example.com")

        self.db.expire_all()
        refreshed = self.db.query(User).filter(User.email == "verified@example.com").first()
        self.assertEqual(refreshed.provider, "google")
        self.assertEqual(refreshed.provider_id, "google_sub_verified_999")
        self.assertTrue(refreshed.email_verified)

    @patch("httpx.AsyncClient.get")
    def test_15c_existing_google_account_logs_in_directly(self, mock_get):
        """Pre-existing Google account directly authenticates without ambiguity."""
        google_user = User(
            name="Direct Google User",
            email="direct.google@example.com",
            phone_number="google_sub_direct_123",
            provider="google",
            provider_id="google_sub_direct_123",
            role="Farmer",
            email_verified=True,
            is_active=True,
        )
        self.db.add(google_user)
        self.db.commit()

        mock_resp = MagicMock()
        mock_resp.is_success = True
        mock_resp.json.return_value = {
            "sub": "google_sub_direct_123",
            "email": "direct.google@example.com",
            "email_verified": "true",
            "aud": settings.GOOGLE_CLIENT_ID,
            "iss": "https://accounts.google.com",
            "name": "Direct Google User",
        }
        mock_get.return_value = mock_resp

        res = self.client.post("/api/auth/google", json={"credential": "mock_google_id_token"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["user"]["email"], "direct.google@example.com")

    @patch("httpx.AsyncClient.get")
    def test_15d_google_oauth_rejects_missing_provider_with_password(self, mock_get):
        """Account with missing provider (None) and unverified password hash must not be silently linked."""
        legacy_user = User(
            name="Legacy Farmer",
            email="legacy.none@example.com",
            phone_number="9876543297",
            password_hash=hash_password("LegacyPass123!"),
            role="Farmer",
            email_verified=False,
            provider=None,
            is_active=True,
        )
        self.db.add(legacy_user)
        self.db.commit()

        mock_resp = MagicMock()
        mock_resp.is_success = True
        mock_resp.json.return_value = {
            "sub": "google_sub_legacy_none",
            "email": "legacy.none@example.com",
            "email_verified": "true",
            "aud": settings.GOOGLE_CLIENT_ID,
            "iss": "https://accounts.google.com",
            "name": "Legacy Farmer",
        }
        mock_get.return_value = mock_resp

        res = self.client.post("/api/auth/google", json={"credential": "mock_google_id_token"})
        self.assertEqual(res.status_code, 409)

        self.db.expire_all()
        refreshed = self.db.query(User).filter(User.email == "legacy.none@example.com").first()
        self.assertNotEqual(refreshed.provider, "google")
        self.assertIsNone(refreshed.provider_id)

    @patch("httpx.AsyncClient.get")
    def test_15e_google_oauth_rejects_different_provider_with_password(self, mock_get):
        """Account with different provider ('phone') and unverified password hash must not be silently linked."""
        phone_user = User(
            name="Phone Farmer",
            email="phone.farmer@example.com",
            phone_number="9876543296",
            password_hash=hash_password("PhonePass123!"),
            role="Farmer",
            email_verified=False,
            provider="phone",
            is_active=True,
        )
        self.db.add(phone_user)
        self.db.commit()

        mock_resp = MagicMock()
        mock_resp.is_success = True
        mock_resp.json.return_value = {
            "sub": "google_sub_phone_farmer",
            "email": "phone.farmer@example.com",
            "email_verified": "true",
            "aud": settings.GOOGLE_CLIENT_ID,
            "iss": "https://accounts.google.com",
            "name": "Phone Farmer",
        }
        mock_get.return_value = mock_resp

        res = self.client.post("/api/auth/google", json={"credential": "mock_google_id_token"})
        self.assertEqual(res.status_code, 409)

        self.db.expire_all()
        refreshed = self.db.query(User).filter(User.email == "phone.farmer@example.com").first()
        self.assertEqual(refreshed.provider, "phone")
        self.assertIsNone(refreshed.provider_id)

    def test_16_adversarial_and_untrusted_origins_rejected(self):
        """Adversarial Vercel domains, external phishing origins, HTTP origins, spoofed Host headers, and localhost in production must be rejected."""
        orig_debug = settings.DEBUG
        try:
            settings.DEBUG = False
            # 1. Adversarial external and phishing origins
            adversarial_origins = [
                b"https://kisaanbuddy-phishing.vercel.app",
                b"https://krishiai-attacker.vercel.app",
                b"https://attacker.vercel.app",
                b"https://evil-attacker.com",
            ]
            for origin in adversarial_origins:
                fake_req = Request({
                    "type": "http",
                    "headers": [(b"origin", origin)],
                })
                with self.assertRaises(HTTPException) as ctx:
                    validate_request_origin(fake_req)
                self.assertEqual(ctx.exception.status_code, 403, f"Expected 403 for {origin.decode()}")
                self.assertIn("Untrusted request origin", ctx.exception.detail)

            # 2. HTTP origin with matching Host but HTTPS-only configuration: MUST BE REJECTED
            insecure_http_pairs = [
                (b"http://kisaanbuddy.com", b"kisaanbuddy.com"),
                (b"http://krishiai.vercel.app", b"krishiai.vercel.app"),
                (b"http://www.kisaanbuddy.com", b"www.kisaanbuddy.com"),
            ]
            for http_origin, host in insecure_http_pairs:
                fake_req_http = Request({
                    "type": "http",
                    "headers": [(b"origin", http_origin), (b"host", host)],
                })
                with self.assertRaises(HTTPException) as ctx_http:
                    validate_request_origin(fake_req_http)
                self.assertEqual(ctx_http.exception.status_code, 403, f"Insecure HTTP origin {http_origin.decode()} was not rejected!")
                self.assertIn("Insecure HTTP origin not permitted", ctx_http.exception.detail)

            # 3. Untrusted Host with trusted-looking Origin: MUST BE REJECTED
            fake_req_bad_host = Request({
                "type": "http",
                "headers": [(b"origin", b"https://kisaanbuddy.com"), (b"host", b"evil-attacker.com")],
            })
            with self.assertRaises(HTTPException) as ctx_bad_host:
                validate_request_origin(fake_req_bad_host)
            self.assertEqual(ctx_bad_host.exception.status_code, 403)
            self.assertIn("Untrusted request host header", ctx_bad_host.exception.detail)

            # 4. Trusted Host with an unrelated Origin: MUST BE REJECTED
            fake_req_bad_origin = Request({
                "type": "http",
                "headers": [(b"origin", b"https://evil-attacker.com"), (b"host", b"kisaanbuddy.com")],
            })
            with self.assertRaises(HTTPException) as ctx_bad_origin:
                validate_request_origin(fake_req_bad_origin)
            self.assertEqual(ctx_bad_origin.exception.status_code, 403)
            self.assertIn("Untrusted request origin", ctx_bad_origin.exception.detail)

            # 5. Adversarial Host header spoofing attack: Attacker sends matching Host and Origin
            spoofed_pairs = [
                (b"https://evil-attacker.com", b"evil-attacker.com"),
                (b"https://kisaanbuddy-phishing.vercel.app", b"kisaanbuddy-phishing.vercel.app"),
                (b"https://attacker.vercel.app", b"attacker.vercel.app"),
            ]
            for origin, spoofed_host in spoofed_pairs:
                fake_req_spoof = Request({
                    "type": "http",
                    "headers": [(b"origin", origin), (b"host", spoofed_host)],
                })
                with self.assertRaises(HTTPException) as ctx_spoof:
                    validate_request_origin(fake_req_spoof)
                self.assertEqual(ctx_spoof.exception.status_code, 403, f"Host spoofing bypass failed to block {origin.decode()}")

            # 6. Localhost in production (DEBUG=False)
            fake_req_local = Request({
                "type": "http",
                "headers": [(b"origin", b"http://localhost:3000")],
            })
            with self.assertRaises(HTTPException) as ctx_local:
                validate_request_origin(fake_req_local)
            self.assertEqual(ctx_local.exception.status_code, 403)
        finally:
            settings.DEBUG = orig_debug

    def test_17_verified_project_owned_origins_accepted(self):
        """Verified project-owned production domains, legitimate same-origin proxies, and localhost in development must be accepted."""
        # 1. HTTPS trusted origins
        trusted_origins = [
            b"https://kisaanbuddy.com",
            b"https://www.kisaanbuddy.com",
            b"https://krishiai.vercel.app",
            b"https://kisaanbuddy.vercel.app",
        ]
        for origin in trusted_origins:
            fake_request = Request({
                "type": "http",
                "headers": [(b"origin", origin)],
            })
            try:
                validate_request_origin(fake_request)
            except HTTPException as e:
                self.fail(f"Trusted origin {origin.decode()} was unexpectedly rejected: {e.detail}")

        # 2. HTTPS trusted origin with matching Host (legitimate same-origin behind reverse proxy)
        same_origin_pairs = [
            (b"https://kisaanbuddy.com", b"kisaanbuddy.com"),
            (b"https://www.kisaanbuddy.com", b"www.kisaanbuddy.com"),
            (b"https://krishiai.vercel.app", b"krishiai.vercel.app"),
            (b"https://kisaanbuddy.vercel.app", b"kisaanbuddy.vercel.app"),
        ]
        for origin, host in same_origin_pairs:
            fake_proxy_req = Request({
                "type": "http",
                "headers": [(b"origin", origin), (b"host", host)],
            })
            try:
                validate_request_origin(fake_proxy_req)
            except HTTPException as e:
                self.fail(f"Legitimate same-origin proxy request for {origin.decode()} rejected: {e.detail}")

        # 3. Localhost in development (DEBUG=True) must be accepted
        orig_debug = settings.DEBUG
        try:
            settings.DEBUG = True
            fake_local = Request({
                "type": "http",
                "headers": [(b"origin", b"http://localhost:3000")],
            })
            validate_request_origin(fake_local)
        finally:
            settings.DEBUG = orig_debug

    # --- Group 4: Phase 5 & 6 Remediations (JWT Session Revocation, Profile & Normalization) ---

    def test_18_jwt_without_sid_rejected_for_cookie_based_sessions(self):
        """Cookie-based sessions lacking a session identifier must be rejected in strict production mode."""
        settings.DEBUG = False

        farmer = User(
            name="Farmer Without Sid",
            email="nosid@example.com",
            phone_number="9876543204",
            password_hash=hash_password("Pass123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        self.db.add(farmer)
        self.db.commit()

        # Create token without sid
        token_no_sid = create_access_token(
            data={"sub": str(farmer.id), "role": farmer.role, "phone": farmer.phone_number},
            expires_delta=timedelta(minutes=15),
        )

        res = self.client.get("/api/auth/me", cookies={COOKIE_NAME: token_no_sid})
        self.assertEqual(res.status_code, 401)
        self.assertIn("Session identifier missing", res.json()["detail"])

    def test_19_revoked_sessions_rejected(self):
        """Tokens associated with a revoked session must be rejected."""
        farmer = User(
            name="Farmer Revoked",
            email="revoked@example.com",
            phone_number="9876543205",
            password_hash=hash_password("Pass123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        self.db.add(farmer)
        self.db.commit()

        raw_sid = "test_revoked_session_token_123"
        session_rec = UserSession(
            user_id=farmer.id,
            session_token=raw_sid,
            expires_at=datetime.utcnow() + timedelta(days=1),
            is_revoked=True,  # Explicitly revoked
            phone_number=farmer.phone_number,
        )
        self.db.add(session_rec)
        self.db.commit()

        token = create_access_token(
            data={"sub": str(farmer.id), "role": farmer.role, "sid": raw_sid},
            expires_delta=timedelta(minutes=15),
        )

        res = self.client.get("/api/auth/me", cookies={COOKIE_NAME: token})
        self.assertEqual(res.status_code, 401)
        self.assertIn("Session has been revoked or has expired", res.json()["detail"])

    def test_20_expired_sessions_rejected(self):
        """Tokens associated with an expired database session must be rejected."""
        farmer = User(
            name="Farmer Expired",
            email="expired@example.com",
            phone_number="9876543206",
            password_hash=hash_password("Pass123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        self.db.add(farmer)
        self.db.commit()

        raw_sid = "test_expired_session_token_456"
        session_rec = UserSession(
            user_id=farmer.id,
            session_token=raw_sid,
            expires_at=datetime.utcnow() - timedelta(minutes=10),  # Expired in past
            is_revoked=False,
            phone_number=farmer.phone_number,
        )
        self.db.add(session_rec)
        self.db.commit()

        token = create_access_token(
            data={"sub": str(farmer.id), "role": farmer.role, "sid": raw_sid},
            expires_delta=timedelta(minutes=15),
        )

        res = self.client.get("/api/auth/me", cookies={COOKIE_NAME: token})
        self.assertEqual(res.status_code, 401)
        self.assertIn("Session has been revoked or has expired", res.json()["detail"])

    def test_21_profile_updates_cannot_modify_role(self):
        """Profile update endpoint (/api/auth/me) must strictly ignore attempts to alter role."""
        farmer = User(
            name="Farmer Original Name",
            email="farmer.updaterole@example.com",
            phone_number="9876543207",
            password_hash=hash_password("FarmerPass123!"),
            role="Farmer",
            is_active=True,
            provider="email",
        )
        self.db.add(farmer)
        self.db.commit()

        self._login_as(farmer)

        # Attempt sending role in payload from trusted production origin
        res = self.client.patch("/api/auth/me", json={
            "name": "Updated Farmer Name",
            "role": "Admin",
        }, headers={"origin": "https://kisaanbuddy.com"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["name"], "Updated Farmer Name")
        self.assertEqual(res.json()["role"], "Farmer")

        self.db.expire_all()
        refreshed = self.db.query(User).filter(User.id == farmer.id).first()
        self.assertEqual(refreshed.name, "Updated Farmer Name")
        self.assertEqual(refreshed.role, "Farmer")

    def test_22_email_normalization_consistency(self):
        """Email matching in is_configured_admin must normalize whitespace and case folding."""
        self.assertTrue(is_configured_admin("   ADMIN@KisaanBuddy.COM  "))
        self.assertTrue(is_configured_admin("admin@kisaanbuddy.com"))
        self.assertTrue(is_configured_admin("\taditya@kisaanbuddy.com\n"))
        self.assertTrue(is_configured_admin("INFO@KISAANBUDDY.COM"))
        self.assertFalse(is_configured_admin("   unauthorized@example.com  "))
        self.assertFalse(is_configured_admin(""))
        self.assertFalse(is_configured_admin(None))

    def test_23_missing_origin_csrf_enforcement(self):
        """State-changing requests authenticated via ambient browser cookies cannot bypass CSRF by omitting Origin."""
        orig_debug = settings.DEBUG
        try:
            settings.DEBUG = False

            # 1. Production + cookie + POST + missing Origin/Referer + normal Host => HTTP 403
            req_case1 = Request({
                "type": "http",
                "method": "POST",
                "headers": [
                    (b"cookie", f"{COOKIE_NAME}=sample_session_jwt; {REFRESH_COOKIE_NAME}=sample_refresh".encode()),
                    (b"host", b"kisaanbuddy.com"),
                ],
            })
            with self.assertRaises(HTTPException) as ctx1:
                validate_request_origin(req_case1)
            self.assertEqual(ctx1.exception.status_code, 403)
            self.assertIn("Origin or Referer header required", ctx1.exception.detail)

            # 2. Production + cookie + POST + Host: testserver + missing Origin/Referer => HTTP 403
            # (Proves Host: testserver header CANNOT bypass missing-Origin rejection)
            req_case2 = Request({
                "type": "http",
                "method": "POST",
                "headers": [
                    (b"cookie", f"{COOKIE_NAME}=sample_session_jwt".encode()),
                    (b"host", b"testserver"),
                ],
            })
            with self.assertRaises(HTTPException) as ctx2:
                validate_request_origin(req_case2)
            self.assertEqual(ctx2.exception.status_code, 403)
            self.assertIn("Origin or Referer header required", ctx2.exception.detail)

            # 3. Production + cookie + PATCH + Host: testserver + missing Origin/Referer => HTTP 403
            req_case3 = Request({
                "type": "http",
                "method": "PATCH",
                "headers": [
                    (b"cookie", f"{COOKIE_NAME}=sample_session_jwt".encode()),
                    (b"host", b"testserver"),
                ],
            })
            with self.assertRaises(HTTPException) as ctx3:
                validate_request_origin(req_case3)
            self.assertEqual(ctx3.exception.status_code, 403)
            self.assertIn("Origin or Referer header required", ctx3.exception.detail)

            # 4. Production + valid trusted Origin + cookie mutation => accepted
            req_case4 = Request({
                "type": "http",
                "method": "POST",
                "headers": [
                    (b"cookie", f"{COOKIE_NAME}=sample_session_jwt".encode()),
                    (b"origin", b"https://kisaanbuddy.com"),
                    (b"host", b"kisaanbuddy.com"),
                ],
            })
            try:
                validate_request_origin(req_case4)
            except HTTPException as e:
                self.fail(f"Production cookie mutation with trusted Origin was unexpectedly rejected: {e.detail}")

            # 5. Production + valid trusted Referer + cookie mutation => accepted
            req_case5 = Request({
                "type": "http",
                "method": "POST",
                "headers": [
                    (b"cookie", f"{COOKIE_NAME}=sample_session_jwt".encode()),
                    (b"referer", b"https://kisaanbuddy.com/dashboard/profile"),
                    (b"host", b"kisaanbuddy.com"),
                ],
            })
            try:
                validate_request_origin(req_case5)
            except HTTPException as e:
                self.fail(f"Production cookie mutation with trusted Referer was unexpectedly rejected: {e.detail}")

            # 6. Production + Bearer token + no cookies + missing Origin => legitimate client remains functional
            req_case6 = Request({
                "type": "http",
                "method": "POST",
                "headers": [
                    (b"authorization", b"Bearer some_valid_jwt_token"),
                    (b"host", b"kisaanbuddy.com"),
                ],
            })
            try:
                validate_request_origin(req_case6)
            except HTTPException as e:
                self.fail(f"Legitimate Bearer token client without Origin was unexpectedly rejected: {e.detail}")

            # 7. Production + cookie + GET + missing Origin => safe read remains functional
            req_case7 = Request({
                "type": "http",
                "method": "GET",
                "headers": [
                    (b"cookie", f"{COOKIE_NAME}=sample_session_jwt".encode()),
                    (b"host", b"kisaanbuddy.com"),
                ],
            })
            try:
                validate_request_origin(req_case7)
            except HTTPException as e:
                self.fail(f"Safe GET read without Origin was unexpectedly rejected: {e.detail}")

            # 8. Sec-Fetch-Site: cross-site on cookie mutation => rejected
            req_case8 = Request({
                "type": "http",
                "method": "POST",
                "headers": [
                    (b"cookie", f"{COOKIE_NAME}=sample_session_jwt".encode()),
                    (b"sec-fetch-site", b"cross-site"),
                    (b"origin", b"https://kisaanbuddy.com"),
                    (b"host", b"kisaanbuddy.com"),
                ],
            })
            with self.assertRaises(HTTPException) as ctx8:
                validate_request_origin(req_case8)
            self.assertEqual(ctx8.exception.status_code, 403)
            self.assertIn("Cross-site request blocked", ctx8.exception.detail)

        finally:
            settings.DEBUG = orig_debug


if __name__ == "__main__":
    unittest.main()
