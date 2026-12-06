"""Exact-scope, provenance-filtered target-price notifications; never sends messages."""
import asyncio
import logging
import time
from datetime import date, datetime, timedelta
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from db.models import MarketPriceRecord
from db.mandi_preferences import MandiWatch, MandiInboxNotification, MandiNotificationPreference

log = logging.getLogger(__name__)


def evaluate_watches(db, user_id=None, today=None):
    from services.mandi_prices import latest_prices, india_today
    today = today or india_today()
    watches = db.query(MandiWatch).filter(MandiWatch.alerts_enabled.is_(True), MandiWatch.target_price.isnot(None))
    if user_id is not None:
        watches = watches.filter(MandiWatch.user_id == user_id)
    disabled = {r.user_id for r in db.query(MandiNotificationPreference).filter(MandiNotificationPreference.enabled.is_(False)).all()}
    created = 0
    for watch in watches.all():
        if watch.user_id in disabled or not watch.commodity or not watch.variety:
            continue
        # A target refers to INR/quintal and an exact variety, never mixed-grade prices.
        query = latest_prices(db).filter(MarketPriceRecord.arrival_date >= today - timedelta(days=2), MarketPriceRecord.arrival_date <= today)
        for field in ("commodity", "variety", "state", "district", "market_center"):
            value = getattr(watch, field)
            if value:
                query = query.filter(func.lower(func.trim(getattr(MarketPriceRecord, field))) == value.casefold())
        # Evaluate the latest observation per market, including non-triggering observations.
        seen = set()
        for obs in query.order_by(MarketPriceRecord.arrival_date.desc(), MarketPriceRecord.id.desc()).all():
            scope = (obs.state.casefold(), obs.district.casefold(), obs.market_center.casefold())
            if scope in seen:
                continue
            seen.add(scope)
            if obs.modal_price < watch.target_price:
                continue
            if db.query(MandiInboxNotification.id).filter_by(watch_id=watch.id, observation_id=obs.id).first():
                continue
            # Savepoint + unique constraint make concurrent polling/worker runs idempotent.
            try:
                with db.begin_nested():
                    db.add(MandiInboxNotification(user_id=watch.user_id, watch_id=watch.id,
                        observation_id=obs.id, commodity=obs.commodity, variety=obs.variety,
                        state=obs.state, district=obs.district, market_center=obs.market_center,
                        modal_price=obs.modal_price, target_price=watch.target_price,
                        arrival_date=obs.arrival_date, source_url=obs.source_url))
                    db.flush()
                created += 1
            except IntegrityError:
                pass
    db.commit()
    return created


def _evaluate_all():
    from db.session import SessionLocal
    if SessionLocal:
        with SessionLocal() as db:
            return evaluate_watches(db)


async def run_worker():
    """Five-minute in-app monitoring; official refresh at most every 15 minutes."""
    from db.session import SessionLocal
    from services.marketplace_import.agmarknet_importer import AgmarknetPriceImporter
    last_refresh = -900.0
    while True:
        try:
            if SessionLocal and time.monotonic() - last_refresh >= 900:
                last_refresh = time.monotonic()
                with SessionLocal() as db:
                    await AgmarknetPriceImporter(db).fetch_live_api(limit=200)
            await asyncio.to_thread(_evaluate_all)
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("Mandi refresh/notification cycle failed; will retry")
        await asyncio.sleep(300)
