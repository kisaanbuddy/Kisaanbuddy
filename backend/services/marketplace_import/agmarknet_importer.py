"""Official AGMARKNET OGD ingestion. Missing/failed feeds never substitute examples."""
import asyncio
import logging
import math
import os
import re
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional

import httpx
from sqlalchemy import func
from sqlalchemy.orm import Session
from core.config import settings
from db.models import ImportJob, ImportLog, ImportSource, MarketPriceRecord
from services.mandi_prices import AGMARKNET_URL, india_today

log = logging.getLogger("krishiai.marketplace.agmarknet")
_refresh_lock = asyncio.Lock()


class _RedactApiKey(logging.Filter):
    """HTTPX emits full request URLs at INFO, including OGD query credentials."""
    def filter(self, record):
        record.msg = re.sub(r'([?&]api-key=)[^&\s\"\']+', r'\1[REDACTED]', record.getMessage(), flags=re.I)
        record.args = ()
        return True


logging.getLogger("httpx").addFilter(_RedactApiKey())


def normalize_row(raw):
    """Reject invalid dates/prices. OGD resource reports INR per quintal."""
    values = {}
    for field, key in (("commodity", "commodity"), ("variety", "variety"), ("state", "state"),
                       ("district", "district"), ("market_center", "market")):
        value = raw.get(key, raw.get(field))
        values[field] = " ".join(str(value).split()) if value is not None else ""
    if not all(values[f] for f in ("commodity", "state", "district", "market_center")):
        raise ValueError("Missing commodity or location")
    if any(len(v)>150 for v in values.values()):
        raise ValueError("Overlong identifier")
    # Only known spelling aliases; retain cultivar and market identities.
    aliases = {"soyabean":"Soybean", "soybean":"Soybean"}
    values["commodity"] = aliases.get(values["commodity"].casefold(), values["commodity"])
    raw_date = raw.get("arrival_date")
    arr_date = None
    if isinstance(raw_date, datetime):
        arr_date = raw_date.date()
    elif isinstance(raw_date, date):
        arr_date = raw_date
    elif isinstance(raw_date, str):
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
            try:
                arr_date = datetime.strptime(raw_date.strip(), fmt).date()
                break
            except ValueError:
                pass
    if not arr_date or arr_date > india_today():
        raise ValueError("Missing, malformed or future report date")
    prices = [float(str(raw.get(f, "")).replace(",", "")) for f in ("min_price", "modal_price", "max_price")]
    if not all(math.isfinite(p) and 0 < p < 1e10 for p in prices) or not prices[0] <= prices[1] <= prices[2]:
        raise ValueError("Invalid price range")
    values.update(arrival_date=arr_date, min_price=prices[0], modal_price=prices[1], max_price=prices[2])
    values["variety"] = values["variety"] or None
    # The current OGD feed does not guarantee arrival volume fields.
    values["arrival_quantity"] = None
    values["arrival_unit"] = None
    return values


class AgmarknetPriceImporter:
    def __init__(self, db: Session):
        self.db = db
        self.source_slug = "agmarknet_mandi"

    def create_job(self):
        job = ImportJob(source_slug=self.source_slug, target_type="market_prices", status="running",
                        records_read=0, records_inserted=0, records_updated=0, records_skipped=0,
                        started_at=datetime.utcnow())
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def import_benchmarks(self, records=None):
        """Legacy seed entry point deliberately cannot promote reference examples.

        Only fetch_live_api establishes the official-response ingestion boundary.
        Existing seed callers remain harmless and receive an explicit status.
        """
        return {"status":"not_imported", "records_read":0, "records_inserted":0,
                "records_updated":0, "records_skipped":len(records or []),
                "message":"Static benchmarks are not current official market observations."}

    def _store(self, values, job):
        query = self.db.query(MarketPriceRecord)
        for field in ("commodity", "variety", "state", "district", "market_center"):
            query = query.filter(func.lower(func.trim(func.coalesce(getattr(MarketPriceRecord, field), ""))) == (values[field] or "").lower())
        existing = query.filter(MarketPriceRecord.arrival_date == values["arrival_date"]).order_by(MarketPriceRecord.id.desc()).first()
        now = datetime.utcnow()
        if existing:
            for key, value in values.items():
                setattr(existing, key, value)
            existing.source_name = "AGMARKNET OGD API"
            existing.source_url = AGMARKNET_URL
            existing.data_retrieval_timestamp = now
            job.records_updated += 1
        else:
            self.db.add(MarketPriceRecord(**values, source_name="AGMARKNET OGD API", source_url=AGMARKNET_URL,
                                         data_retrieval_timestamp=now))
            job.records_inserted += 1
        self.db.flush()

    async def fetch_live_api(self, limit=200):
        api_key = settings.DATA_GOV_API_KEY or os.getenv("DATA_GOV_API_KEY", "")
        if not api_key:
            return {"status":"not_configured", "message":"DATA_GOV_API_KEY is required. Stored official observations remain available with their original dates."}
        if _refresh_lock.locked():
            return {"status":"already_running"}
        async with _refresh_lock:
            # Durable throttle also reduces duplicate polling across app workers.
            recent = self.db.query(ImportJob).filter(ImportJob.source_slug==self.source_slug,
                       ImportJob.started_at>=datetime.utcnow()-timedelta(seconds=900)).order_by(ImportJob.id.desc()).first()
            if recent and recent.status in ("running", "completed", "completed_partial"):
                return {"status":"cached", "job_id":recent.id, "message":"Official feed refresh already attempted within the refresh interval."}
            job = self.create_job()
            page_size = max(1, min(int(limit), 1000))
            max_pages = max(1, min(int(os.getenv("MANDI_IMPORT_MAX_PAGES", "25")), 200))
            exhausted = False
            provider_total = None
            try:
                async with httpx.AsyncClient(timeout=15.0, follow_redirects=False) as client:
                    for page in range(max_pages):
                        response = await client.get(AGMARKNET_URL, params={"api-key":api_key, "format":"json",
                            "limit":page_size, "offset":page*page_size})
                        if response.status_code != 200:
                            raise ValueError(f"Official feed returned HTTP {response.status_code}")
                        payload = response.json()
                        if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
                            raise ValueError("Official feed response does not contain a records array")
                        rows = payload["records"]
                        provider_total = payload.get("total")
                        for row in rows:
                            job.records_read += 1
                            try:
                                values = normalize_row(row)
                            except (ValueError, TypeError, AttributeError):
                                job.records_skipped += 1
                                continue
                            self._store(values, job)
                        # Persist each successful page and preserve prior histories.
                        self.db.commit()
                        if len(rows)<page_size or (str(provider_total).isdigit() and (page+1)*page_size>=int(provider_total)):
                            exhausted = True
                            break
                job.status = "completed" if exhausted else "completed_partial"
                job.completed_at = datetime.utcnow()
                source = self.db.query(ImportSource).filter(ImportSource.source_slug==self.source_slug).first()
                if source:
                    source.last_imported_at = job.completed_at
                    source.records_count = self.db.query(MarketPriceRecord).filter(MarketPriceRecord.source_url==AGMARKNET_URL).count()
                self.db.commit()
                return {"job_id":job.id,"status":job.status,"records_read":job.records_read,
                        "records_inserted":job.records_inserted,"records_updated":job.records_updated,
                        "records_skipped":job.records_skipped,"provider_total":provider_total,
                        "complete_snapshot":exhausted,"source_url":AGMARKNET_URL,
                        "message":"Provider-reported dates retained; this ingestion time does not make older observations current."}
            except Exception as exc:
                self.db.rollback()
                # Never log exception URLs: httpx request URLs can contain the API key.
                safe_error = f"Official feed refresh failed ({type(exc).__name__}). Existing observations retained."
                job.status = "failed"
                job.error_summary = safe_error
                job.completed_at = datetime.utcnow()
                self.db.commit()
                log.warning(safe_error)
                return {"job_id":job.id,"status":"failed","message":safe_error}
