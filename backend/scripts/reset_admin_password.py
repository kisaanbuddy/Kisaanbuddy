"""Owner-operated password reset from the trusted backend shell.

python scripts/reset_admin_password.py --email owner@example.com
Prompts without echo. Never accepts a password as an argument or logs it.
Updates only an existing active admin and revokes that account's sessions.
"""
import argparse
import getpass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from db.session import SessionLocal
from db.models import User, UserSession
from services.auth_service import hash_password


def reset(db, email, password):
    user = db.query(User).filter(User.email == email.strip().lower()).first()
    if not user or not user.is_active or user.role != 'Admin':
        raise ValueError('An existing active administrator account is required; no account was changed.')
    if len(password) < 12 or len(password.encode('utf-8')) > 72:
        raise ValueError('Use at least 12 characters and no more than 72 UTF-8 bytes.')
    user.password_hash = hash_password(password)
    db.query(UserSession).filter(UserSession.user_id == user.id).update({'is_revoked': True})
    db.commit()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--email', required=True)
    args = parser.parse_args()
    if not sys.stdin.isatty():
        raise SystemExit('Run in an interactive trusted backend terminal; passwords cannot be piped or logged.')
    password = getpass.getpass('New administrator password (hidden): ')
    confirmation = getpass.getpass('Confirm new password (hidden): ')
    if password != confirmation:
        raise SystemExit('Passwords do not match; nothing changed.')
    try:
        with SessionLocal() as db:
            reset(db, args.email, password)
    except ValueError as exc:
        raise SystemExit(str(exc))
    except Exception:
        raise SystemExit('Reset failed; inspect backend connectivity without exposing passwords.')
    print('Administrator password updated. Existing sessions revoked. Sign in with the new password.')
