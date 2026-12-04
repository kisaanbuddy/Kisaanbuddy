"""Read-only Mandi deployment checks. Never prints secrets or changes the DB.

Run from backend: python scripts/check_mandi_readiness.py --check-db --probe-feed
--check-db inspects the configured database; --probe-feed reads five official
records using the configured key, validates them and stores nothing.
Exit 0: checks pass; 2: missing/failed prerequisites. Missing maps are a warning.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.config import settings
from services.mandi_prices import AGMARKNET_URL, directory


def check(*, check_db=False, probe_feed=False):
    result = {'checked_at': datetime.now(timezone.utc).isoformat(), 'checks': {}, 'blockers': [], 'warnings': []}
    checks = result['checks']
    key = settings.DATA_GOV_API_KEY or os.getenv('DATA_GOV_API_KEY', '')
    checks['official_api_key_configured'] = bool(key)
    if not key:
        result['blockers'].append('DATA_GOV_API_KEY is missing; a successful authorized import is still required.')
    checks['eligible_directory_entries'] = len(directory())
    if not checks['eligible_directory_entries']:
        result['warnings'].append('No eligible official market directory. Maps and distances must remain unavailable.')
    if check_db:
        from sqlalchemy import inspect, func
        from db.session import engine, SessionLocal
        from db.models import MarketPriceRecord
        from services.mandi_prices import trusted_prices
        try:
            if engine.url.get_backend_name() == 'sqlite' and engine.url.database not in (None, '', ':memory:'):
                if not Path(engine.url.database).is_file():
                    raise FileNotFoundError('Configured SQLite database does not exist')
            expected = {'mandi_watches', 'mandi_notification_preferences', 'mandi_inbox_notifications', 'market_price_records'}
            checks['missing_tables'] = sorted(expected - set(inspect(engine).get_table_names()))
            if checks['missing_tables']:
                result['blockers'].append('Required Mandi tables are missing; apply the deployment migration.')
            if 'market_price_records' not in checks['missing_tables']:
                with SessionLocal() as db:
                    query = trusted_prices(db)
                    checks['eligible_observations'] = query.count()
                    latest = query.with_entities(func.max(MarketPriceRecord.arrival_date)).scalar()
                    checks['latest_reported_date'] = latest.isoformat() if latest else None
                    if not latest:
                        result['blockers'].append('No eligible official observations are stored. No fallback prices may be substituted.')
        except Exception as exc:
            # Exception messages and connection URLs can include credentials.
            checks['database_error_type'] = type(exc).__name__
            result['blockers'].append('Database readiness could not be checked.')
    if probe_feed:
        checks['official_probe'] = 'skipped_missing_key'
        if key:
            import httpx
            from services.marketplace_import.agmarknet_importer import normalize_row
            try:
                response = httpx.get(AGMARKNET_URL, params={'api-key': key, 'format': 'json', 'limit': 5},
                                     timeout=15, follow_redirects=False)
                checks['official_http_status'] = response.status_code
                response.raise_for_status()
                rows = response.json().get('records')
                if not isinstance(rows, list) or not rows:
                    raise ValueError('No observations returned')
                normalized = [normalize_row(row) for row in rows]
                checks['official_probe'] = 'validated_sample_only'
                checks['sample_count'] = len(normalized)
                checks['sample_latest_reported_date'] = max(row['arrival_date'] for row in normalized).isoformat()
            except Exception as exc:
                checks['official_probe'] = 'failed'
                checks['official_error_type'] = type(exc).__name__
                result['blockers'].append('Official feed sample could not be validated. No data was imported.')
    result['ready'] = not result['blockers']
    result['scope'] = 'Configuration and requested read-only checks; not full production certification.'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-db', action='store_true')
    parser.add_argument('--probe-feed', action='store_true')
    args = parser.parse_args()
    report = check(check_db=args.check_db, probe_feed=args.probe_feed)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report['ready'] else 2)
