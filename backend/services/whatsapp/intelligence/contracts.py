"""Typed semantic intent, planning, and turn orchestration contracts for WhatsApp V2 Phase 2."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class IntentType(str, Enum):
    GREETING = "greeting"
    LANGUAGE_PREFERENCE = "language_preference"
    WEATHER_QUERY = "weather_query"
    WEATHER_FORECAST_QUERY = "weather_forecast_query"
    CROP_ADVICE = "crop_advice"
    PEST_DISEASE_QUERY = "pest_disease_query"
    CROP_PHOTO_DIAGNOSIS = "crop_photo_diagnosis"
    SOIL_FERTILIZER_QUERY = "soil_fertilizer_query"
    IRRIGATION_QUERY = "irrigation_query"
    MANDI_PRICE_QUERY = "mandi_price_query"
    GOVERNMENT_SCHEME_QUERY = "government_scheme_query"
    MARKETPLACE_SEARCH_QUERY = "marketplace_search_query"
    RENTAL_EQUIPMENT_INTENT = "rental_equipment_intent"
    ORDER_OR_BOOKING_STATUS_INTENT = "order_or_booking_status_intent"
    ACCOUNT_LINKING_INTENT = "account_linking_intent"
    SUPPORT_ESCALATION_INTENT = "support_escalation_intent"
    FOLLOWUP_CLARIFICATION = "followup_clarification"
    CONFIRMATION_YES = "confirmation_yes"
    CONFIRMATION_NO = "confirmation_no"
    TOPIC_SWITCH_OR_RESET = "topic_switch_or_reset"
    HELP_OR_CAPABILITIES = "help_or_capabilities"
    OPT_OUT_CONTROL = "opt_out_control"
    UNSUPPORTED_REQUEST = "unsupported_request"
    UNKNOWN_OR_AMBIGUOUS = "unknown_or_ambiguous"


class ExecutionAction(str, Enum):
    EXECUTE_CAPABILITY = "execute_capability"
    CLARIFY = "clarify"
    ANSWER_DIRECTLY = "answer_directly"
    SAFETY_REFUSAL = "safety_refusal"
    HANDOFF_SUPPORT = "handoff_support"
    FALLBACK = "fallback"


@dataclass
class IntentDecision:
    primary_intent: IntentType
    secondary_intents: List[IntentType] = field(default_factory=list)
    detected_language: str = "en"
    response_language: str = "en"
    confidence: float = 0.85
    decision_source: str = "deterministic"  # deterministic | gemini_structured | clarification_resume | control_router | fallback
    entities: Dict[str, Any] = field(default_factory=dict)
    missing_slots: List[str] = field(default_factory=list)
    used_context: bool = False
    is_topic_switch: bool = False
    is_future_price_prediction: bool = False
    reasoning_code: str = ""

    def to_telemetry_dict(
        self,
        *,
        execution_action: str,
        clarification_asked: bool,
        fallback_used: bool,
        shadow_mode: bool = False,
    ) -> Dict[str, Any]:
        return {
            "primary_intent": self.primary_intent.value,
            "secondary_intents": [i.value for i in self.secondary_intents],
            "detected_language": self.detected_language,
            "response_language": self.response_language,
            "confidence": round(float(self.confidence), 3),
            "decision_source": self.decision_source,
            "execution_action": execution_action,
            "entities": dict(self.entities),
            "used_context": self.used_context,
            "clarification_asked": clarification_asked,
            "fallback_used": fallback_used,
            "shadow_mode": shadow_mode,
        }


@dataclass
class PlannedCapabilityCall:
    capability_name: str
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionPlan:
    action: ExecutionAction
    capability_calls: List[PlannedCapabilityCall] = field(default_factory=list)
    clarification_slot: Optional[str] = None
    clarification_type: Optional[str] = None
    needs_knowledge_retrieval: bool = False
    knowledge_query: str = ""
    safety_reason: Optional[str] = None
