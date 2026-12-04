"""Release checks using isolated memory DBs and real cookie authentication.

All accounts/observations here are test fixtures, never production seed data.
"""
import importlib.util
from pathlib import Path
import secrets
import logging
import httpx

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.auth import router as auth_router, limiter, COOKIE_NAME
from api.mandi_preferences import router as preferences_router
from core.config import settings
from db.session import Base, get_db
from db.models import User, UserSession, MarketPriceRecord
from db.mandi_preferences import MandiWatch, MandiNotificationPreference, MandiInboxNotification
from services.auth_service import hash_password


def test_official_request_logging_never_exposes_api_key(caplog):
    from services.marketplace_import.agmarknet_importer import AGMARKNET_URL
    secret = secrets.token_urlsafe(32)
    with caplog.at_level(logging.INFO, logger='httpx'):
        with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json={'records': []}))) as client:
            client.get(AGMARKNET_URL, params={'api-key': secret, 'format': 'json'})
    assert secret not in caplog.text
    assert '[REDACTED]' in caplog.text


@pytest.fixture
def session_ctx(monkeypatch):
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    monkeypatch.setattr(settings, 'JWT_SECRET', secrets.token_urlsafe(48))
    monkeypatch.setattr(settings, 'DEBUG', False)
    if limiter:
        monkeypatch.setattr(limiter, 'enabled', False)
    password = secrets.token_urlsafe(24)
    user = User(name='Isolated test farmer', email='farmer@example.com', phone_number='9000000001',
                password_hash=hash_password(password), role='Farmer', provider='email', is_active=True)
    db.add(user); db.commit()
    app = FastAPI()
    app.include_router(auth_router, prefix='/api/auth')
    app.include_router(preferences_router, prefix='/api/mandi/preferences')
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app, base_url='https://krishiai-api.onrender.com', headers={'Origin': 'https://www.kisaanbuddy.com'}) as client:
        yield client, db, user, password
    db.close(); engine.dispose()


def test_real_cookie_watchlist_flow_and_revocation(session_ctx):
    c, db, user, password = session_ctx
    base = '/api/mandi/preferences/watchlist'
    assert c.get(base).status_code == 401
    login = c.post('/api/auth/login', json={'email': user.email, 'password': password})
    assert login.status_code == 200
    cookie = login.headers.get_list('set-cookie')[0].lower()
    assert 'httponly' in cookie and 'secure' in cookie and 'samesite=lax' in cookie
    saved = c.post(base, json={'kind': 'crop', 'commodity': 'Wheat', 'variety': 'Test variety', 'target_price': 100})
    assert saved.status_code in (200, 201)
    watch_id = saved.json()['id']
    assert c.patch(f'{base}/{watch_id}', json={'target_price': 200}).status_code == 200
    assert c.get(base).json()['items'][0]['target_price'] == 200
    assert c.post('/api/auth/refresh-session').status_code == 200
    assert c.get(base).json()['items'][0]['id'] == watch_id
    assert c.delete(f'{base}/{watch_id}').status_code == 200
    assert c.get(base).json()['items'] == []
    old_cookie = c.cookies.get(COOKIE_NAME)
    assert c.post('/api/auth/logout').status_code == 200
    assert c.get(base).status_code == 401
    assert c.get(base, headers={'Authorization': f'Bearer {old_cookie}'}).status_code == 401
    assert db.query(UserSession).filter_by(is_revoked=False).count() == 0


@pytest.mark.parametrize('exists', [False, True])
def test_legacy_admin_password_cannot_provision_or_modify_accounts(session_ctx, exists):
    c, db, _, _ = session_ctx
    # Former public master password is a regression input, not a credential.
    email = 'admin@kisaanbuddy.com'
    if exists:
        account = User(email=email, phone_number='9000000002', role='Farmer', is_active=False,
                       password_hash=hash_password(secrets.token_urlsafe(24)), provider='email')
        db.add(account); db.commit()
        original_hash = account.password_hash
    result = c.post('/api/auth/login', json={'email': email, 'password': 'Admin@Kisaan2026'})
    assert result.status_code == 401
    account = db.query(User).filter_by(email=email).first()
    if exists:
        db.refresh(account)
        assert account.role == 'Farmer' and not account.is_active and account.password_hash == original_hash
    else:
        assert account is None


def test_mandi_migration_preserves_existing_tables_and_rows():
    path = Path(__file__).resolve().parents[1] / 'alembic/versions/011_mandi_preferences.py'
    spec = importlib.util.spec_from_file_location('mandi_revision', path)
    revision = importlib.util.module_from_spec(spec); spec.loader.exec_module(revision)
    engine = create_engine('sqlite://')
    with engine.begin() as connection:
        User.__table__.create(connection)
        MarketPriceRecord.__table__.create(connection)
        connection.execute(User.__table__.insert().values(phone_number='9000000099', name='Migration test'))
        revision.op = Operations(MigrationContext.configure(connection))
        revision.upgrade(); revision.upgrade()
        expected = {'mandi_watches', 'mandi_notification_preferences', 'mandi_inbox_notifications'}
        assert expected <= set(inspect(connection).get_table_names())
        assert inspect(connection).get_unique_constraints('mandi_watches')[0]['column_names'] == ['user_id', 'scope_key']
        assert connection.execute(User.__table__.select()).first().name == 'Migration test'
        revision.downgrade()
        assert not expected.intersection(inspect(connection).get_table_names())
        assert connection.execute(User.__table__.select()).first().name == 'Migration test'
    engine.dispose()


def test_readiness_skips_official_network_without_key(monkeypatch):
    import httpx
    from scripts.check_mandi_readiness import check
    monkeypatch.setattr(settings, 'DATA_GOV_API_KEY', None)
    monkeypatch.delenv('DATA_GOV_API_KEY', raising=False)
    def forbidden(*args, **kwargs):
        pytest.fail('Missing credentials must not issue a provider request')
    monkeypatch.setattr(httpx, 'get', forbidden)
    result = check(probe_feed=True)
    assert result['ready'] is False
    assert result['checks']['official_probe'] == 'skipped_missing_key'


def test_readiness_never_echoes_provider_credentials(monkeypatch):
    import httpx
    import json
    from scripts.check_mandi_readiness import check
    fake_key = 'isolated-test-secret-do-not-publish'
    monkeypatch.setattr(settings, 'DATA_GOV_API_KEY', fake_key)
    def fails(*args, **kwargs):
        raise RuntimeError('request failed: api-key=' + fake_key)
    monkeypatch.setattr(httpx, 'get', fails)
    result = check(probe_feed=True)
    assert result['ready'] is False
    assert fake_key not in json.dumps(result)
    assert result['checks']['official_error_type'] == 'RuntimeError'
