"""Development-only seeding for Founder Administrator Accounts.

Provides pre-seeded accounts strictly for local development environments.
Disabled by default in production and secure deployments.
"""
import logging
from datetime import datetime
from db.session import SessionLocal
from db.models import User
from services.auth_service import hash_password
from core.config import is_dev_founder_seeding_enabled

log = logging.getLogger("krishiai.db.seed")

FOUNDERS = [
    {
        "name": "KisaanBuddy Admin",
        "email": "admin@kisaanbuddy.com",
        "phone_number": "9100000000",
        "role": "Admin",
        "profile_image": "/logo.jpeg",
        "password": "Admin@Kisaan2026",
    },
    {
        "name": "Aditya Ishwar",
        "email": "aditya@kisaanbuddy.com",
        "phone_number": "9100000001",
        "role": "Admin",
        "profile_image": "/aditya.png",
        "password": "Admin@Aditya2026",
    },
    {
        "name": "Utkarsh Sinha",
        "email": "utkarsh@kisaanbuddy.com",
        "phone_number": "9100000002",
        "role": "Admin",
        "profile_image": "/utkarsh.png",
        "password": "Admin@Utkarsh2026",
    },
    {
        "name": "Yash Singh",
        "email": "yash@kisaanbuddy.com",
        "phone_number": "9100000004",
        "role": "Admin",
        "profile_image": "/yash.png",
        "password": "Admin@Yash2026",
    },
]


def seed_founders(db_session=None):
    """Creates development founder accounts ONLY if explicitly enabled in local development mode.

    In production or secure default mode, this function immediately returns without
    creating any accounts or modifying any credentials.
    """
    if not is_dev_founder_seeding_enabled():
        log.info("Founder seeding skipped: disabled in current environment (production/default secure mode).")
        return

    log.warning("Seeding local development founder accounts. DO NOT enable in production!")

    db = db_session if db_session is not None else SessionLocal()
    should_close = db_session is None
    try:
        for f in FOUNDERS:
            user = db.query(User).filter(User.email == f["email"]).first()
            if not user:
                # Also check phone
                user = db.query(User).filter(User.phone_number == f["phone_number"]).first()

            if not user:
                user = User(
                    name=f["name"],
                    email=f["email"],
                    phone_number=f["phone_number"],
                    role="Admin",
                    is_active=True,
                    email_verified=True,
                    provider="email",
                    profile_image=f.get("profile_image"),
                    password_hash=hash_password(f["password"]),
                    created_at=datetime.utcnow(),
                )
                db.add(user)
                log.info("Created development founder admin account: %s (%s)", f["name"], f["email"])
            else:
                # Existing account: PRESERVE existing credentials and state!
                # NEVER overwrite password_hash or assign default passwords.
                # Only ensure role is Admin if already present.
                if (user.role or "").casefold() != "admin":
                    user.role = "Admin"
                log.info("Founder account %s (%s) already exists; preserving existing credentials and state.", f["name"], f["email"])

        db.commit()
    except Exception as e:
        db.rollback()
        log.error("Failed to seed founders: %s", e)
    finally:
        if should_close:
            db.close()

