"""Unified WhatsApp Capability Registry mapping Phase 2 intents to verified KisaanBuddy tools."""
from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from services.whatsapp.capabilities.contracts import (
    CapabilitySpec,
    CapabilityStatus,
    ToolExecutionResult,
)

log = logging.getLogger("krishiai.whatsapp.capabilities")


async def _exec_get_weather(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    from services.chat.tools import _tool_get_weather

    city = params.get("location") or params.get("city") or params.get("district") or params.get("state")
    lat = params.get("lat")
    lon = params.get("lon")
    if not city and (lat is None or lon is None):
        return ToolExecutionResult(
            capability_name="get_weather",
            status=CapabilityStatus.INVALID_INPUT,
            summary_text="Location required for current weather.",
            missing_slots=["location"],
        )
    data = await _tool_get_weather(lat=lat, lon=lon, city=city)
    if not isinstance(data, dict) or data.get("error"):
        err = str((data or {}).get("error") or "Weather service unavailable")
        status = CapabilityStatus.INVALID_INPUT if "provide a location" in err.lower() else CapabilityStatus.UNAVAILABLE
        return ToolExecutionResult(
            capability_name="get_weather",
            status=status,
            data=data if isinstance(data, dict) else {},
            summary_text=err,
            error_code="weather_unavailable" if status == CapabilityStatus.UNAVAILABLE else "location_missing",
        )
    temp = data.get("temperature_c") or data.get("temp_c") or data.get("temperature")
    cond = data.get("condition") or data.get("description") or data.get("weather") or ""
    loc_label = data.get("location") or city or "your area"
    parts = [f"Weather for {loc_label}:"]
    if temp is not None:
        parts.append(f"{temp}°C")
    if cond:
        parts.append(str(cond))
    if data.get("humidity") is not None:
        parts.append(f"humidity {data['humidity']}%")
    return ToolExecutionResult(
        capability_name="get_weather",
        status=CapabilityStatus.SUCCESS,
        data=data,
        summary_text=", ".join(parts).replace(":,", ":"),
        source_url=data.get("source_url"),
        source_name=data.get("source") or "OpenWeather / Weather Service",
        freshness_note=data.get("observed_at") or "Live observation",
    )


async def _exec_get_forecast(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    from services.chat.tools import _tool_get_forecast

    city = params.get("location") or params.get("city") or params.get("district") or params.get("state")
    lat = params.get("lat")
    lon = params.get("lon")
    days = int(params.get("forecast_days") or params.get("days") or 3)
    if not city and (lat is None or lon is None):
        return ToolExecutionResult(
            capability_name="get_forecast",
            status=CapabilityStatus.INVALID_INPUT,
            summary_text="Location required for weather forecast.",
            missing_slots=["location"],
        )
    data = await _tool_get_forecast(lat=lat, lon=lon, city=city, days=days)
    if not isinstance(data, dict) or data.get("error"):
        err = str((data or {}).get("error") or "Forecast service unavailable")
        return ToolExecutionResult(
            capability_name="get_forecast",
            status=CapabilityStatus.UNAVAILABLE,
            data=data if isinstance(data, dict) else {},
            summary_text=err,
            error_code="forecast_unavailable",
        )
    days_list = data.get("forecast") or data.get("days") or data.get("daily") or []
    summary = f"Forecast for {data.get('location') or city or 'location'} ({days}d)"
    if isinstance(days_list, list) and days_list:
        first = days_list[0]
        if isinstance(first, dict):
            summary += f": {first.get('condition') or first.get('summary') or first}"
    return ToolExecutionResult(
        capability_name="get_forecast",
        status=CapabilityStatus.SUCCESS,
        data=data,
        summary_text=summary,
        source_url=data.get("source_url"),
        source_name=data.get("source") or "Weather Forecast Service",
        freshness_note=data.get("observed_at") or "Forecast",
    )


async def _exec_get_mandi_prices(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    from services.whatsapp.market_data import get_market_observations

    crop = params.get("crop")
    state = params.get("state")
    market = params.get("market") or params.get("location")
    if not crop:
        return ToolExecutionResult(
            capability_name="get_mandi_prices",
            status=CapabilityStatus.INVALID_INPUT,
            summary_text="Commodity/crop name is required for mandi prices.",
            missing_slots=["crop"],
        )
    if not state and not market:
        return ToolExecutionResult(
            capability_name="get_mandi_prices",
            status=CapabilityStatus.INVALID_INPUT,
            summary_text="District/mandi or state is required for mandi prices.",
            missing_slots=["location"],
        )
    data = await get_market_observations(crop=crop, state=state, market=market)
    records = data.get("records") if isinstance(data, dict) else None
    err = data.get("error") if isinstance(data, dict) else None
    if not records:
        low_err = str(err or "").lower()
        if "not configured" in low_err or "unavailable" in low_err:
            status = CapabilityStatus.UNAVAILABLE
            code = "mandi_unavailable"
        elif "specify" in low_err:
            status = CapabilityStatus.INVALID_INPUT
            code = "mandi_missing_input"
        else:
            status = CapabilityStatus.NOT_FOUND
            code = "mandi_no_recent_records"
        return ToolExecutionResult(
            capability_name="get_mandi_prices",
            status=status,
            data=data if isinstance(data, dict) else {},
            summary_text=str(err or "No recent verified mandi records found."),
            source_url=data.get("source_url") if isinstance(data, dict) else None,
            source_name="AGMARKNET (data.gov.in)",
            error_code=code,
        )

    top = records[0]
    age_days = top.get("age_days", 0)
    status = CapabilityStatus.STALE if isinstance(age_days, int) and age_days > 5 else CapabilityStatus.SUCCESS
    summary = (
        f"{top['commodity']} in {top['market']} ({top['state']}): "
        f"Modal Rs {int(top['modal_price'])}/quintal "
        f"(Min Rs {int(top['min_price'])} - Max Rs {int(top['max_price'])}) "
        f"as reported on {top['arrival_date']}"
    )
    return ToolExecutionResult(
        capability_name="get_mandi_prices",
        status=status,
        data=data,
        summary_text=summary,
        source_url=top.get("source_url") or data.get("source_url"),
        source_name="AGMARKNET (data.gov.in)",
        freshness_note=f"Reported date: {top['arrival_date']} (age {age_days}d). {data.get('note', '')}".strip(),
    )


async def _exec_list_schemes(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    from services.chat.tools import _tool_list_schemes

    state = params.get("state")
    category = params.get("scheme_category") or params.get("category")
    data = await _tool_list_schemes(state=state, category=category)
    if not isinstance(data, dict) or data.get("error"):
        return ToolExecutionResult(
            capability_name="list_schemes",
            status=CapabilityStatus.UNAVAILABLE,
            data=data if isinstance(data, dict) else {},
            summary_text=str((data or {}).get("error") or "Schemes catalog unavailable."),
            error_code="schemes_unavailable",
        )
    schemes = data.get("schemes") or []
    if not schemes:
        return ToolExecutionResult(
            capability_name="list_schemes",
            status=CapabilityStatus.NOT_FOUND,
            data=data,
            summary_text="No verified active schemes matching the requested filter.",
        )
    names = ", ".join(s.get("name", "") for s in schemes[:4] if s.get("name"))
    first_url = next((s.get("official_source_url") for s in schemes if s.get("official_source_url")), None)
    return ToolExecutionResult(
        capability_name="list_schemes",
        status=CapabilityStatus.SUCCESS,
        data=data,
        summary_text=f"Verified government schemes: {names}",
        source_url=first_url,
        source_name="Official Government Scheme Registry",
        freshness_note=data.get("disclaimer"),
    )


async def _exec_search_marketplace(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    db: Optional[Session] = ctx.get("db")
    query = str(params.get("query") or params.get("crop") or params.get("product_query") or "").strip().lower()
    if db is not None:
        from db.models import EquipmentListing, ProduceListing

        items: List[Dict[str, Any]] = []
        for eq in db.query(EquipmentListing).filter(EquipmentListing.availability_status == "available").limit(20).all():
            hay = f"{eq.title or ''} {eq.category or ''} {eq.brand or ''} {eq.model_name or ''} {eq.district or ''} {eq.state or ''}".lower()
            if not query or query in hay:
                items.append({
                    "id": eq.id,
                    "type": "equipment",
                    "title": eq.title or f"{eq.brand} {eq.model_name}",
                    "listing_type": eq.listing_type,
                    "price_inr": eq.price,
                    "price_unit": eq.price_unit,
                    "location": ", ".join(filter(None, [eq.district, eq.state])),
                    "is_verified_listing": True,
                })
        for pr in db.query(ProduceListing).filter(ProduceListing.availability_status == "available").limit(20).all():
            hay = f"{pr.crop_name or ''} {pr.variety or ''} {pr.district or ''} {pr.state or ''}".lower()
            if not query or query in hay:
                items.append({
                    "id": pr.id,
                    "type": "produce",
                    "title": f"{pr.crop_name} ({pr.variety or 'Standard'})",
                    "price_inr": pr.price_per_unit,
                    "price_unit": pr.unit,
                    "location": ", ".join(filter(None, [pr.district, pr.state])),
                    "is_verified_listing": True,
                })
        if not items:
            return ToolExecutionResult(
                capability_name="search_marketplace",
                status=CapabilityStatus.NOT_FOUND,
                data={"count": 0, "items": []},
                summary_text="No matching verified seller listings are currently active on KisaanBuddy Marketplace.",
            )
        return ToolExecutionResult(
            capability_name="search_marketplace",
            status=CapabilityStatus.SUCCESS,
            data={"count": len(items), "items": items[:5]},
            summary_text=f"Found {len(items)} active verified marketplace listing(s).",
            source_name="KisaanBuddy Marketplace Listings",
        )

    from services.chat.tools import _tool_search_marketplace

    data = await _tool_search_marketplace(query=query)
    if data.get("error"):
        return ToolExecutionResult(
            capability_name="search_marketplace",
            status=CapabilityStatus.UNAVAILABLE,
            data=data,
            summary_text=str(data["error"]),
            error_code="marketplace_unavailable",
        )
    items = data.get("items") or []
    return ToolExecutionResult(
        capability_name="search_marketplace",
        status=CapabilityStatus.SUCCESS if items else CapabilityStatus.NOT_FOUND,
        data=data,
        summary_text=f"Found {len(items)} verified marketplace listing(s)." if items else "No active marketplace listings matched.",
    )


async def _exec_search_rental_equipment(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    db: Optional[Session] = ctx.get("db")
    query = str(params.get("equipment_type") or params.get("query") or "").strip().lower()
    if db is not None:
        from db.models import EquipmentCatalog, EquipmentListing

        live: List[Dict[str, Any]] = []
        ref: List[Dict[str, Any]] = []
        for eq in (
            db.query(EquipmentListing)
            .filter(EquipmentListing.listing_type == "rent", EquipmentListing.is_archived == False)  # noqa: E712
            .limit(25)
            .all()
        ):
            if eq.availability_status in ("sold", "inactive"):
                continue
            hay = f"{eq.title or ''} {eq.brand or ''} {eq.model_name or ''} {eq.category or ''} {eq.district or ''}".lower()
            if not query or query in hay:
                live.append({
                    "listing_id": eq.id,
                    "title": eq.title or f"{eq.brand} {eq.model_name}",
                    "price_inr": eq.price,
                    "price_unit": eq.price_unit,
                    "location": ", ".join(filter(None, [eq.district, eq.state])),
                    "is_reference_only": False,
                })
        q_tokens = [t for t in query.split() if len(t) >= 3 and t not in {"rent", "hire", "want", "need", "please", "book", "equipment"}]
        if not live:
            for c in db.query(EquipmentCatalog).filter(EquipmentCatalog.is_active == True).limit(15).all():  # noqa: E712
                hay = f"{c.brand or ''} {c.model_name or ''} {c.category or ''}".lower()
                if not q_tokens or any(tok in hay for tok in q_tokens) or query in hay:
                    ref.append({
                        "catalog_id": c.id,
                        "title": f"{c.brand} {c.model_name}",
                        "category": c.category,
                        "indicative_price_inr": c.indicative_price,
                        "provenance_source": c.provenance_source,
                        "is_reference_only": True,
                    })
        if not live and not ref:
            return ToolExecutionResult(
                capability_name="search_rental_equipment",
                status=CapabilityStatus.NOT_FOUND,
                data={"live_rental_count": 0, "rental_listings": [], "reference_catalog_models": []},
                summary_text="No live verified equipment rental listings matched this request.",
            )
        status = CapabilityStatus.SUCCESS if live else CapabilityStatus.PARTIAL
        summary = (
            f"Found {len(live)} live equipment rental listing(s)."
            if live
            else f"No live rentable owner listings found; {len(ref)} reference specification model(s) exist (not bookable)."
        )
        return ToolExecutionResult(
            capability_name="search_rental_equipment",
            status=status,
            data={"live_rental_count": len(live), "rental_listings": live[:5], "reference_catalog_models": ref[:3]},
            summary_text=summary,
            source_name="KisaanBuddy Equipment Registry",
        )

    from services.chat.tools import _tool_search_rental_equipment

    data = await _tool_search_rental_equipment(query=query)
    if data.get("error"):
        return ToolExecutionResult(
            capability_name="search_rental_equipment",
            status=CapabilityStatus.UNAVAILABLE,
            data=data,
            summary_text=str(data["error"]),
            error_code="rental_unavailable",
        )
    live_n = int(data.get("live_rental_count") or 0)
    return ToolExecutionResult(
        capability_name="search_rental_equipment",
        status=CapabilityStatus.SUCCESS if live_n > 0 else CapabilityStatus.NOT_FOUND,
        data=data,
        summary_text=f"Found {live_n} live rental listings." if live_n > 0 else "No live rental listings found.",
    )


async def _exec_get_my_bookings(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    linked_user_id = ctx.get("linked_user_id")
    phone = ctx.get("phone_number")
    if not linked_user_id:
        return ToolExecutionResult(
            capability_name="get_my_bookings",
            status=CapabilityStatus.UNAUTHORIZED,
            summary_text="Account linking is required before showing personal bookings or private orders.",
            error_code="account_link_required",
        )
    db: Optional[Session] = ctx.get("db")
    if db is not None and phone:
        from db.models import TradeInquiry

        rows = (
            db.query(TradeInquiry)
            .filter(TradeInquiry.sender_phone == phone)
            .order_by(TradeInquiry.id.desc())
            .limit(5)
            .all()
        )
        items = [
            {
                "booking_reference": f"#INQ-{r.id}",
                "status": r.status,
                "listing_type": r.listing_type,
                "listing_id": r.listing_id,
            }
            for r in rows
        ]
        return ToolExecutionResult(
            capability_name="get_my_bookings",
            status=CapabilityStatus.SUCCESS if items else CapabilityStatus.NOT_FOUND,
            data={"bookings": items},
            summary_text=f"Found {len(items)} linked booking request(s)." if items else "No bookings found for your linked account.",
            source_name="KisaanBuddy Account Bookings",
        )
    return ToolExecutionResult(
        capability_name="get_my_bookings",
        status=CapabilityStatus.NOT_FOUND,
        data={"bookings": []},
        summary_text="No bookings found for your account.",
    )


async def _exec_diagnose_crop_disease(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    crop = params.get("crop")
    symptom = params.get("symptom") or params.get("query") or ""
    if not crop:
        return ToolExecutionResult(
            capability_name="diagnose_crop_disease",
            status=CapabilityStatus.INVALID_INPUT,
            summary_text="Crop name is required to check disease/pest advisory.",
            missing_slots=["crop"],
        )
    from services.chat.tools import _tool_diagnose_crop_disease

    data = await _tool_diagnose_crop_disease(crop_name=str(crop), symptoms=symptom or None)
    if not isinstance(data, dict) or data.get("error"):
        return ToolExecutionResult(
            capability_name="diagnose_crop_disease",
            status=CapabilityStatus.UNAVAILABLE,
            data=data if isinstance(data, dict) else {},
            summary_text=str((data or {}).get("error") or "Disease diagnostic engine unavailable."),
            error_code="disease_engine_unavailable",
        )
    if not data.get("found"):
        return ToolExecutionResult(
            capability_name="diagnose_crop_disease",
            status=CapabilityStatus.NOT_FOUND,
            data=data,
            summary_text=str(data.get("message") or f"No exact ICAR match found for {crop}."),
            source_name="ICAR/KVK Disease Knowledge Engine",
        )
    return ToolExecutionResult(
        capability_name="diagnose_crop_disease",
        status=CapabilityStatus.SUCCESS,
        data=data,
        summary_text=(
            f"Suspected issue in {data.get('crop')}: {data.get('disease_name')} "
            f"(not definitive diagnosis; verify symptoms/photo). "
            f"Preventive: {data.get('preventive_cultural') or ''} "
            f"Bio/Organic: {data.get('biological_organic_solution') or ''}"
        ).strip(),
        source_name=str(data.get("source_institution") or "ICAR / KVK Advisory"),
    )


async def _exec_create_support_ticket(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    ticket_id = f"KB-SUP-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"
    inbound_event_id = int(ctx.get("inbound_event_id") or 0)
    summary = str(params.get("query_summary") or params.get("summary") or "Farmer requested human specialist support.")[:500]
    action = {
        "type": "create_support_ticket",
        "idempotency_key": f"support_tkt_{inbound_event_id}",
        "ticket_id": ticket_id,
        "farmer_name": ctx.get("contact_name"),
        "query_summary": summary,
    }
    return ToolExecutionResult(
        capability_name="create_support_ticket",
        status=CapabilityStatus.SUCCESS,
        data={"ticket_id": ticket_id, "status": "OPEN", "query_summary": summary},
        summary_text=f"Support ticket {ticket_id} logged for agronomist follow-up.",
        business_actions=[action],
        source_name="KisaanBuddy Support Desk",
    )


async def _exec_soil_fertilizer_irrigation(params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
    from services.chat.tools import (
        _tool_get_crop_calendar,
        _tool_get_fertilizer_recommendation,
        _tool_get_irrigation_advisory,
        _tool_get_soil_health_advisory,
    )

    crop = params.get("crop")
    sub_topic = str(params.get("sub_topic") or "fertilizer")
    if sub_topic == "soil":
        data = await _tool_get_soil_health_advisory(
            soil_type=params.get("soil_type"),
            ph=params.get("ph"),
            organic_carbon=params.get("organic_carbon"),
            target_crop=crop,
        )
        return ToolExecutionResult(
            capability_name="get_agronomy_tool",
            status=CapabilityStatus.SUCCESS,
            data=data,
            summary_text=str(data.get("advisory") or data.get("summary") or "Soil health guidance retrieved."),
            source_name="ICAR Soil Health Advisory",
        )
    if not crop:
        return ToolExecutionResult(
            capability_name="get_agronomy_tool",
            status=CapabilityStatus.INVALID_INPUT,
            summary_text="Crop name is needed for tailored fertilizer or irrigation schedule.",
            missing_slots=["crop"],
        )
    if sub_topic == "irrigation":
        data = await _tool_get_irrigation_advisory(
            crop_name=str(crop),
            soil_type=params.get("soil_type"),
        )
        return ToolExecutionResult(
            capability_name="get_agronomy_tool",
            status=CapabilityStatus.SUCCESS,
            data=data,
            summary_text=f"{crop} irrigation interval ~{data.get('recommended_interval_days')} days. {data.get('water_saving_tip', '')}",
            source_name="ICAR Irrigation Advisory",
        )
    if sub_topic == "calendar":
        data = await _tool_get_crop_calendar(crop_name=str(crop), state=params.get("state"))
        return ToolExecutionResult(
            capability_name="get_agronomy_tool",
            status=CapabilityStatus.SUCCESS,
            data=data,
            summary_text=f"{crop} crop calendar ({data.get('calendar', {}).get('season', '')}, {data.get('calendar', {}).get('duration_days', '')} days).",
            source_name="ICAR Crop Calendar",
        )
    data = await _tool_get_fertilizer_recommendation(
        crop_name=str(crop),
        growth_stage=params.get("growth_stage"),
    )
    rec = data.get("recommendation") if isinstance(data, dict) and isinstance(data.get("recommendation"), dict) else {}
    rec_parts = [f"{k.replace('_', ' ').title()}: {v}" for k, v in rec.items() if v]
    summary = f"ICAR Fertilizer Guide ({data.get('crop', crop)}): " + ("; ".join(rec_parts) if rec_parts else "Consult KVK / Soil Health Card.")
    return ToolExecutionResult(
        capability_name="get_agronomy_tool",
        status=CapabilityStatus.SUCCESS,
        data=data,
        summary_text=summary,
        source_name="ICAR / SAU Nutrient Advisory",
    )


class CapabilityRegistry:
    """Explicit registry of vetted WhatsApp capabilities; unknown capabilities are rejected."""

    def __init__(self) -> None:
        self._specs: Dict[str, CapabilitySpec] = {}
        self._register_defaults()

    def _register_defaults(self) -> None:
        defaults = [
            CapabilitySpec(
                name="get_weather",
                description="Current weather observations for an Indian location",
                required_slots=["location"],
                is_live_data=True,
                handler=_exec_get_weather,
            ),
            CapabilitySpec(
                name="get_forecast",
                description="Multi-day weather forecast for an Indian location",
                required_slots=["location"],
                optional_slots=["forecast_days"],
                is_live_data=True,
                handler=_exec_get_forecast,
            ),
            CapabilitySpec(
                name="get_mandi_prices",
                description="Dated AGMARKNET market observations by commodity and market/state",
                required_slots=["crop", "location"],
                is_live_data=True,
                handler=_exec_get_mandi_prices,
            ),
            CapabilitySpec(
                name="list_schemes",
                description="Official agricultural subsidies and schemes (PM-KISAN, PMFBY, KCC, state schemes)",
                optional_slots=["state", "scheme_category"],
                handler=_exec_list_schemes,
            ),
            CapabilitySpec(
                name="search_marketplace",
                description="Active verified marketplace equipment/produce listings",
                optional_slots=["query", "crop"],
                handler=_exec_search_marketplace,
            ),
            CapabilitySpec(
                name="search_rental_equipment",
                description="Live verified equipment rental listings (separate from reference catalog)",
                optional_slots=["equipment_type", "location"],
                handler=_exec_search_rental_equipment,
            ),
            CapabilitySpec(
                name="get_my_bookings",
                description="Authenticated farmer booking status lookup",
                requires_auth=True,
                handler=_exec_get_my_bookings,
            ),
            CapabilitySpec(
                name="diagnose_crop_disease",
                description="ICAR disease/pest reference guidance & tentative image/symptom evaluation",
                required_slots=["crop"],
                optional_slots=["symptom"],
                handler=_exec_diagnose_crop_disease,
            ),
            CapabilitySpec(
                name="get_agronomy_tool",
                description="ICAR fertilizer, soil health, irrigation, and crop calendar tools",
                required_slots=["crop"],
                optional_slots=["sub_topic", "area_acres", "soil_type"],
                handler=_exec_soil_fertilizer_irrigation,
            ),
            CapabilitySpec(
                name="create_support_ticket",
                description="Create a genuine human agronomist support ticket declaratively",
                handler=_exec_create_support_ticket,
            ),
        ]
        for spec in defaults:
            self._specs[spec.name] = spec

    def get(self, name: str) -> Optional[CapabilitySpec]:
        return self._specs.get(name)

    def list_names(self) -> List[str]:
        return sorted(self._specs.keys())

    async def invoke(self, name: str, params: Dict[str, Any], ctx: Dict[str, Any]) -> ToolExecutionResult:
        t0 = time.perf_counter()
        spec = self._specs.get(name)
        if spec is None or spec.handler is None:
            return ToolExecutionResult(
                capability_name=name,
                status=CapabilityStatus.UNAUTHORIZED,
                summary_text=f"Capability '{name}' is not supported or authorized on WhatsApp.",
                error_code="unknown_capability",
                duration_ms=(time.perf_counter() - t0) * 1000,
            )
        try:
            res = await spec.handler(params, ctx)
            res.duration_ms = (time.perf_counter() - t0) * 1000
            return res
        except Exception as exc:
            log.warning("Capability %s execution failed: %s", name, exc)
            return ToolExecutionResult(
                capability_name=name,
                status=CapabilityStatus.TEMPORARY_FAILURE,
                summary_text=f"Service '{name}' encountered a temporary failure.",
                error_code=type(exc).__name__,
                duration_ms=(time.perf_counter() - t0) * 1000,
            )


capability_registry = CapabilityRegistry()
