"""Execution planning & slot completeness validation before invoking external capabilities."""
from __future__ import annotations

from typing import List

from services.whatsapp.intelligence.contracts import (
    ExecutionAction,
    ExecutionPlan,
    IntentDecision,
    IntentType,
    PlannedCapabilityCall,
)
from services.whatsapp.intelligence.language_engine import UnderstoodMessage
from services.whatsapp.policies.agricultural_safety import inspect_inbound_agricultural_safety


def build_execution_plan(
    decision: IntentDecision,
    understood: UnderstoodMessage,
    *,
    linked_user_id: int | None = None,
) -> ExecutionPlan:
    """Decide whether to execute tools, ask one targeted clarification, answer from KB, or refuse safely."""
    intents: List[IntentType] = [decision.primary_intent] + [
        s for s in decision.secondary_intents if s != decision.primary_intent
    ]
    ents = decision.entities or {}
    clean = understood.clean_text

    # 1. Agricultural emergency or banned chemical check FIRST
    safety = inspect_inbound_agricultural_safety(clean, language=decision.response_language)
    if safety.is_emergency:
        return ExecutionPlan(action=ExecutionAction.SAFETY_REFUSAL, safety_reason="human_pesticide_exposure")
    if safety.is_banned_chemical_request:
        return ExecutionPlan(
            action=ExecutionAction.SAFETY_REFUSAL,
            safety_reason="banned_chemical_requested",
        )

    # 2. Unsupported future price prediction -> answer honestly, do NOT fabricate prices
    if decision.is_future_price_prediction or decision.primary_intent == IntentType.UNSUPPORTED_REQUEST:
        return ExecutionPlan(action=ExecutionAction.ANSWER_DIRECTLY)

    if decision.primary_intent in (
        IntentType.GREETING,
        IntentType.LANGUAGE_PREFERENCE,
        IntentType.TOPIC_SWITCH_OR_RESET,
        IntentType.HELP_OR_CAPABILITIES,
        IntentType.CONFIRMATION_NO,
    ):
        return ExecutionPlan(action=ExecutionAction.ANSWER_DIRECTLY)

    if decision.primary_intent == IntentType.UNKNOWN_OR_AMBIGUOUS:
        return ExecutionPlan(
            action=ExecutionAction.CLARIFY,
            clarification_slot="intent",
            clarification_type="ambiguous_intent",
        )

    if decision.primary_intent == IntentType.SUPPORT_ESCALATION_INTENT:
        return ExecutionPlan(
            action=ExecutionAction.EXECUTE_CAPABILITY,
            capability_calls=[
                PlannedCapabilityCall(
                    capability_name="create_support_ticket",
                    params={"query_summary": clean or "Farmer requested human support."},
                )
            ],
        )

    calls: List[PlannedCapabilityCall] = []
    needs_kb = False

    for intent in intents:
        if intent == IntentType.WEATHER_QUERY:
            loc = ents.get("location") or ents.get("state")
            lat, lon = ents.get("lat"), ents.get("lon")
            if not loc and (lat is None or lon is None):
                return ExecutionPlan(
                    action=ExecutionAction.CLARIFY,
                    clarification_slot="location",
                    clarification_type="weather_location",
                )
            calls.append(PlannedCapabilityCall("get_weather", {"location": loc, "lat": lat, "lon": lon}))

        elif intent == IntentType.WEATHER_FORECAST_QUERY:
            loc = ents.get("location") or ents.get("state")
            lat, lon = ents.get("lat"), ents.get("lon")
            if not loc and (lat is None or lon is None):
                return ExecutionPlan(
                    action=ExecutionAction.CLARIFY,
                    clarification_slot="location",
                    clarification_type="forecast_location",
                )
            calls.append(
                PlannedCapabilityCall(
                    "get_forecast",
                    {"location": loc, "lat": lat, "lon": lon, "forecast_days": ents.get("forecast_days") or 3},
                )
            )

        elif intent == IntentType.MANDI_PRICE_QUERY:
            crop = ents.get("crop")
            loc = ents.get("location") or ents.get("state")
            if not crop:
                return ExecutionPlan(
                    action=ExecutionAction.CLARIFY,
                    clarification_slot="crop",
                    clarification_type="mandi_crop",
                )
            if not loc:
                return ExecutionPlan(
                    action=ExecutionAction.CLARIFY,
                    clarification_slot="location",
                    clarification_type="mandi_location",
                )
            calls.append(
                PlannedCapabilityCall(
                    "get_mandi_prices",
                    {"crop": crop, "state": ents.get("state"), "market": ents.get("location")},
                )
            )

        elif intent == IntentType.GOVERNMENT_SCHEME_QUERY:
            calls.append(PlannedCapabilityCall("list_schemes", {"state": ents.get("state")}))

        elif intent == IntentType.MARKETPLACE_SEARCH_QUERY:
            calls.append(
                PlannedCapabilityCall(
                    "search_marketplace",
                    {"query": ents.get("crop") or ents.get("product_query") or clean},
                )
            )

        elif intent == IntentType.RENTAL_EQUIPMENT_INTENT:
            calls.append(
                PlannedCapabilityCall(
                    "search_rental_equipment",
                    {"equipment_type": ents.get("equipment_type") or "", "query": clean},
                )
            )

        elif intent == IntentType.ORDER_OR_BOOKING_STATUS_INTENT:
            calls.append(PlannedCapabilityCall("get_my_bookings", {}))

        elif intent == IntentType.PEST_DISEASE_QUERY:
            needs_kb = True
            crop = ents.get("crop")
            if crop:
                calls.append(
                    PlannedCapabilityCall(
                        "diagnose_crop_disease",
                        {"crop": crop, "symptom": ents.get("symptom") or clean},
                    )
                )
            elif len(understood.tokens) <= 2:
                return ExecutionPlan(
                    action=ExecutionAction.CLARIFY,
                    clarification_slot="crop",
                    clarification_type="disease_crop",
                )

        elif intent == IntentType.SOIL_FERTILIZER_QUERY:
            needs_kb = True
            if ents.get("crop"):
                calls.append(
                    PlannedCapabilityCall(
                        "get_agronomy_tool",
                        {
                            "crop": ents.get("crop"),
                            "sub_topic": "soil" if "soil" in clean.lower() or "mitti" in clean.lower() else "fertilizer",
                            "area_acres": ents.get("area_acres") or 1.0,
                            "soil_type": ents.get("soil_type"),
                        },
                    )
                )

        elif intent == IntentType.IRRIGATION_QUERY:
            needs_kb = True
            if ents.get("crop"):
                calls.append(
                    PlannedCapabilityCall(
                        "get_agronomy_tool",
                        {"crop": ents.get("crop"), "sub_topic": "irrigation", "soil_type": ents.get("soil_type")},
                    )
                )

        elif intent == IntentType.CROP_ADVICE:
            needs_kb = True
            if ents.get("crop"):
                calls.append(
                    PlannedCapabilityCall(
                        "get_agronomy_tool",
                        {"crop": ents.get("crop"), "sub_topic": "calendar", "state": ents.get("state")},
                    )
                )

        elif intent == IntentType.CROP_PHOTO_DIAGNOSIS:
            needs_kb = True

    if calls:
        return ExecutionPlan(
            action=ExecutionAction.EXECUTE_CAPABILITY,
            capability_calls=calls,
            needs_knowledge_retrieval=needs_kb,
            knowledge_query=clean,
        )

    return ExecutionPlan(
        action=ExecutionAction.ANSWER_DIRECTLY,
        needs_knowledge_retrieval=True,
        knowledge_query=clean,
    )
