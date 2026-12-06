"""Shared, conservative eligibility and identity rules for market observations.

Legacy hand-entered benchmarks are not accepted as API observations. Only the
official resource URL and a known ingestion marker enter this price surface.
"""
import json
import math
import os
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from sqlalchemy import func, and_
from db.models import MarketPriceRecord as Price

AGMARKNET_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
SOURCE_NAMES = ("AGMARKNET OGD API", "data.gov.in / AGMARKNET Live Feed")

def india_today():
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()

def trusted_conditions():
    return [Price.source_url == AGMARKNET_URL, Price.source_name.in_(SOURCE_NAMES),
            Price.arrival_date <= india_today(), Price.min_price > 0,
            Price.min_price <= Price.modal_price, Price.modal_price <= Price.max_price,
            Price.max_price < 1e10, Price.commodity != "", Price.market_center != ""]

def trusted_prices(db):
    return db.query(Price).filter(*trusted_conditions())

IDENTITY_FIELDS = ("commodity", "variety", "state", "district", "market_center")

def identity(row):
    return tuple((getattr(row, field) or "").strip().casefold() for field in IDENTITY_FIELDS)

def latest_prices(db):
    """Deduplicate and choose latest exact series BEFORE sorting/pagination."""
    ranked = db.query(Price.id.label("id"), func.row_number().over(
        partition_by=[func.lower(func.trim(func.coalesce(getattr(Price, f), ""))) for f in IDENTITY_FIELDS],
        order_by=[Price.arrival_date.desc(), Price.data_retrieval_timestamp.desc(), Price.id.desc()]
    ).label("position")).filter(*trusted_conditions()).subquery()
    return db.query(Price).join(ranked, Price.id == ranked.c.id).filter(ranked.c.position == 1)

def exact_filters(query, **values):
    for field, value in values.items():
        if value is not None and value.strip().casefold() != "all":
            query = query.filter(func.lower(func.trim(func.coalesce(getattr(Price, field), ""))) == value.strip().lower())
    return query

def previous_observations(db, rows):
    """One query for a bounded page, never one query per card."""
    from sqlalchemy import or_
    if not rows:
        return {}
    clauses = [and_(*[func.lower(func.trim(func.coalesce(getattr(Price, f), ""))) == value
                       for f, value in zip(IDENTITY_FIELDS, identity(row))], Price.arrival_date < row.arrival_date) for row in rows]
    candidates = trusted_prices(db).filter(or_(*clauses)).order_by(Price.arrival_date.desc(), Price.id.desc()).all()
    result = {}
    for row in candidates:
        result.setdefault(identity(row), row)
    return result

def iso_timestamp(value):
    return value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z") if value else None

def directory():
    """Operator-configured official directory; never geocode a vague market name.

    JSON array: market,state,district,latitude,longitude,source_url,verified_at,
    address?,contact_phone?. Source must be an Indian government NIC/GOV host.
    No directory is bundled: missing configuration means unknown coordinates.
    """
    path = os.getenv("MANDI_DIRECTORY_PATH", "")
    if not path:
        return {}
    try:
        records = json.loads(Path(path).read_text(encoding="utf8"))
        result = {}
        for row in records:
            host = urlparse(row.get("source_url", "")).hostname or ""
            verified = date.fromisoformat(row.get("verified_at", "")[:10])
            if not (host.endswith(".gov.in") or host.endswith(".nic.in")) or verified > india_today():
                continue
            lat, lon = float(row["latitude"]), float(row["longitude"])
            if not math.isfinite(lat) or not math.isfinite(lon) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
                continue
            key = tuple(str(row[k]).strip().casefold() for k in ("state", "district", "market"))
            if not all(key):
                continue
            result[key] = {**{k: row.get(k) for k in ("address", "contact_phone", "source_url", "verified_at")}, "latitude": lat, "longitude": lon}
        return result
    except (OSError, ValueError, TypeError, KeyError):
        return {}

def market_location(row, locations, latitude=None, longitude=None):
    value = locations.get(tuple((getattr(row, k) or "").strip().casefold() for k in ("state", "district", "market_center")))
    distance = None
    if value and latitude is not None and longitude is not None:
        lat1, lat2 = math.radians(latitude), math.radians(value["latitude"])
        dlat, dlon = lat2-lat1, math.radians(value["longitude"]-longitude)
        a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
        distance = round(6371 * 2 * math.asin(min(1, math.sqrt(a))), 1)
    return {"latitude": value["latitude"] if value else None, "longitude": value["longitude"] if value else None,
            "distance_km": distance, "distance_type": "straight_line" if distance is not None else None,
            "address": value.get("address") if value else None, "contact_phone": value.get("contact_phone") if value else None,
            "location_source_url": value.get("source_url") if value else None,
            "location_verified_at": value.get("verified_at") if value else None}

# Category mapping for AGMARKNET commodities
CATEGORY_MAP = {
    "wheat": "Cereals", "rice": "Cereals", "paddy": "Cereals",
    "maize": "Cereals", "jowar": "Cereals", "bajra": "Cereals", "barley": "Cereals", "ragi": "Cereals",
    "chana": "Pulses", "gram": "Pulses", "tur": "Pulses", "arhar": "Pulses",
    "urad": "Pulses", "moong": "Pulses", "masur": "Pulses", "masoor": "Pulses", "peas": "Pulses",
    "soyabean": "Oilseeds", "soybean": "Oilseeds", "mustard": "Oilseeds", "groundnut": "Oilseeds",
    "sunflower": "Oilseeds", "sesame": "Oilseeds", "linseed": "Oilseeds", "castor": "Oilseeds",
    "cotton": "Commercial Crops", "jute": "Commercial Crops", "sugarcane": "Commercial Crops", "tobacco": "Commercial Crops",
    "onion": "Vegetables", "potato": "Vegetables", "tomato": "Vegetables",
    "cabbage": "Vegetables", "cauliflower": "Vegetables", "brinjal": "Vegetables",
    "chilli": "Vegetables", "okra": "Vegetables", "cucumber": "Vegetables",
    "garlic": "Vegetables", "ginger": "Vegetables", "carrot": "Vegetables",
    "capsicum": "Vegetables", "spinach": "Vegetables",
    "mango": "Fruits", "banana": "Fruits", "apple": "Fruits", "grapes": "Fruits",
    "orange": "Fruits", "papaya": "Fruits", "guava": "Fruits", "pomegranate": "Fruits",
    "watermelon": "Fruits", "litchi": "Fruits",
    "turmeric": "Spices", "coriander": "Spices", "cumin": "Spices",
    "cardamom": "Spices", "pepper": "Spices", "fenugreek": "Spices",
}


def get_category(commodity: str) -> str:
    name = (commodity or "").lower()
    for key, cat in CATEGORY_MAP.items():
        if key in name:
            return cat
    return "Other"
