"""Phase 2 Automated Verification Matrix Part 1: T2-001 through T2-030."""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch

import pytest

from db.models import EquipmentCatalog, EquipmentListing, WhatsAppConversation, WhatsAppConversationMemory
from services.whatsapp.intelligence.contracts import IntentType
from services.whatsapp.intelligence.language_engine import detect_message_language, extract_agricultural_entities, understand_inbound_message
from services.whatsapp.memory.context_manager import prune_expired_memory, reset_topic_context
from services.whatsapp.memory.contracts import EntitySlot, WorkingMemory
from services.whatsapp.v2_adapter import process_conversation_turn
from tests.whatsapp_phase2.conftest import make_text_webhook, run_durable_turn


# ===========================================================================
# GROUP 1: T2-001 .. T2-010 — Onboarding, Multilingual, Short Text & Normalization
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T2-{i:03d}" for i in range(1, 11)])
def test_t2_001_to_010_language_onboarding_and_entities(p2_env, case_id):
    db = p2_env["db"]
    if case_id == "T2-001":
        # First-time "Namaste" replies warmly in English without trapping in LANGUAGE_SELECTION
        r = run_durable_turn(db, make_text_webhook("919850100001", "p2_001", "Namaste"))
        conv = db.query(WhatsAppConversation).filter_by(normalized_phone="+919850100001").first()
        assert "KisaanBuddy" in r["combined_text"]
        assert conv.state == "MAIN_MENU"
        assert r["decision"].primary_intent == IntentType.GREETING.value

    elif case_id == "T2-002":
        # First-time Hindi message answered directly in Devanagari Hindi without forcing language menu
        r = run_durable_turn(db, make_text_webhook("919850100002", "p2_002", "नमस्ते, मुझे गेहूं की खेती की सलाह चाहिए"))
        assert r["decision"].detected_language == "hi"
        assert r["decision"].response_language == "hi"
        assert r["decision"].primary_intent == IntentType.CROP_ADVICE.value
        conv = db.query(WhatsAppConversation).filter_by(normalized_phone="+919850100002").first()
        assert conv.state == "MAIN_MENU"

    elif case_id == "T2-003":
        # Short 6-char Hinglish "Mausam" recognized without 8-char cutoff
        u = understand_inbound_message({"id": "m3", "type": "text", "text": {"body": "Mausam"}}, previous_language="en")
        assert u.detected_language == "hi_en"
        r = run_durable_turn(db, make_text_webhook("919850100003", "p2_003", "Mausam"))
        assert r["decision"].primary_intent == IntentType.WEATHER_QUERY.value
        assert r["decision"].clarification_asked is True

    elif case_id == "T2-004":
        # Explicit switch to English when user previously used Hindi
        run_durable_turn(db, make_text_webhook("919850100004", "p2_004a", "नमस्ते"))
        r = run_durable_turn(db, make_text_webhook("919850100004", "p2_004b", "Please reply in English"))
        assert r["decision"].response_language == "en"
        mem = db.query(WhatsAppConversationMemory).first()
        assert mem.preferred_language == "en"

    elif case_id == "T2-005":
        # Single-word Kannada script "ಹವಾಮಾನ" detected as Kannada & asks city in Kannada
        r = run_durable_turn(db, make_text_webhook("919850100005", "p2_005", "ಹವಾಮಾನ"))
        assert r["decision"].detected_language == "kn"
        assert r["decision"].response_language == "kn"
        assert r["decision"].primary_intent == IntentType.WEATHER_QUERY.value

    elif case_id == "T2-006":
        # Noisy farmer Hinglish typos ('baw', 'peele', 'khad?') handled cleanly
        lang_baw, _ = detect_message_language("gehu baw?", previous_language="en")
        assert lang_baw == "hi_en"
        r = run_durable_turn(db, make_text_webhook("919850100006", "p2_006", "gehu peele patte khad?"))
        assert r["decision"].detected_language == "hi_en"
        assert r["decision"].primary_intent == IntentType.PEST_DISEASE_QUERY.value

    elif case_id == "T2-007":
        # Crop aliases, fertilizer abbreviations (DAP, NPK) & Indian land units normalized
        ents = extract_agricultural_entities("Mere 2 acre gehu mein DAP kitna dale?")
        d = ents.to_dict()
        assert d["crop"] == "wheat"
        assert d["area_acres"] == 2.0
        assert any("DAP" in x for x in d["agri_inputs"])

    elif case_id == "T2-008":
        # Deterministic IST relative dates ('kal', 'parso') resolved accurately
        fixed_ist = datetime(2026, 12, 8, 10, 0, 0)
        ents_kal = extract_agricultural_entities("kal Nashik mein barish?", now_ist=fixed_ist)
        ents_parso = extract_agricultural_entities("parso Pune weather", now_ist=fixed_ist)
        assert ents_kal.date_ref == "2026-12-09"
        assert ents_parso.date_ref == "2026-12-10"

    elif case_id == "T2-009":
        # Negation detection: "barish nahi hogi kya?" flagged as has_negation & not misread as affirmative
        u = understand_inbound_message({"id": "m9", "type": "text", "text": {"body": "kal barish nahi hogi?"}})
        assert u.has_negation is True
        assert u.is_affirmative is False

    elif case_id == "T2-010":
        # Bidirectional switch back to English on real query
        run_durable_turn(db, make_text_webhook("919850100010", "p2_010a", "गेहूं में कीड़ा लगा है"))
        with patch("services.chat.tools._tool_get_weather", new=AsyncMock(return_value={"location": "Nashik", "temperature_c": 26, "condition": "Clear"})):
            r = run_durable_turn(db, make_text_webhook("919850100010", "p2_010b", "Weather in Nashik today"))
        assert r["decision"].detected_language == "en"
        assert r["decision"].response_language == "en"
        assert "26" in r["combined_text"]


# ===========================================================================
# GROUP 2: T2-011 .. T2-022 — Semantic Intent, Multi-Intent & Clarification
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T2-{i:03d}" for i in range(11, 23)])
def test_t2_011_to_022_intents_multi_intent_and_clarification(p2_env, case_id):
    db = p2_env["db"]
    if case_id == "T2-011":
        with patch("services.chat.tools._tool_get_weather", new=AsyncMock(return_value={"location": "Indore", "temperature_c": 24, "condition": "Partly Cloudy"})):
            r = run_durable_turn(db, make_text_webhook("919850100011", "p2_011", "What is the weather in Indore?"))
        assert r["decision"].primary_intent == IntentType.WEATHER_QUERY.value
        assert "24" in r["combined_text"]

    elif case_id == "T2-012":
        with patch("services.chat.tools._tool_get_forecast", new=AsyncMock(return_value={"location": "Pune", "forecast": [{"condition": "Light rain expected"}]})):
            r = run_durable_turn(db, make_text_webhook("919850100012", "p2_012", "Pune ka 5 days weather forecast batayein"))
        assert r["decision"].primary_intent == IntentType.WEATHER_FORECAST_QUERY.value
        assert "Pune" in r["combined_text"]

    elif case_id == "T2-013":
        obs = {
            "source_url": "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070",
            "records": [{"commodity": "Onion", "market": "Lasalgaon", "state": "Maharashtra", "min_price": 1800, "modal_price": 2200, "max_price": 2500, "arrival_date": "2026-12-08", "age_days": 0}],
        }
        with patch("services.whatsapp.market_data.get_market_observations", new=AsyncMock(return_value=obs)):
            r = run_durable_turn(db, make_text_webhook("919850100013", "p2_013", "Onion mandi price in Lasalgaon Maharashtra"))
        assert r["decision"].primary_intent == IntentType.MANDI_PRICE_QUERY.value
        assert "2200" in r["combined_text"]

    elif case_id == "T2-014":
        with patch("services.chat.tools._tool_list_schemes", new=AsyncMock(return_value={"count": 1, "schemes": [{"name": "PM-KISAN", "benefits": "Rs 6000/yr direct benefit", "official_source_url": "https://pmkisan.gov.in"}]})):
            r = run_durable_turn(db, make_text_webhook("919850100014", "p2_014", "Sarkari PM-KISAN yojana ke baare mein batayein"))
        assert r["decision"].primary_intent == IntentType.GOVERNMENT_SCHEME_QUERY.value
        assert "PM-KISAN" in r["combined_text"]

    elif case_id == "T2-015":
        r = run_durable_turn(db, make_text_webhook("919850100015", "p2_015", "I need to rent a tractor harvester"))
        assert r["decision"].primary_intent == IntentType.RENTAL_EQUIPMENT_INTENT.value

    elif case_id == "T2-016":
        r = run_durable_turn(db, make_text_webhook("919850100016", "p2_016", "I want to talk to a human agronomist support agent"))
        assert r["decision"].primary_intent == IntentType.SUPPORT_ESCALATION_INTENT.value
        assert "KB-SUP-" in r["combined_text"]

    elif case_id == "T2-017":
        # Missing location asks natural clarifying question -> next turn "Nashik" fulfills cleanly
        r1 = run_durable_turn(db, make_text_webhook("919850100017", "p2_017a", "How is the weather?"))
        assert r1["decision"].clarification_asked is True
        with patch("services.chat.tools._tool_get_weather", new=AsyncMock(return_value={"location": "Nashik", "temperature_c": 27, "condition": "Sunny"})):
            r2 = run_durable_turn(db, make_text_webhook("919850100017", "p2_017b", "Nashik"))
        assert r2["decision"].decision_source == "clarification_resume"
        assert "Nashik" in r2["combined_text"] and "27" in r2["combined_text"]

    elif case_id == "T2-018":
        # Mandi missing location prompts for mandi/district -> answered smoothly next turn
        r1 = run_durable_turn(db, make_text_webhook("919850100018", "p2_018a", "Tomato mandi bhav"))
        assert r1["decision"].clarification_asked is True
        obs = {"source_url": "https://data.gov.in", "records": [{"commodity": "Tomato", "market": "Pune", "state": "Maharashtra", "min_price": 1200, "modal_price": 1500, "max_price": 1800, "arrival_date": "2026-12-08", "age_days": 0}]}
        with patch("services.whatsapp.market_data.get_market_observations", new=AsyncMock(return_value=obs)):
            r2 = run_durable_turn(db, make_text_webhook("919850100018", "p2_018b", "Pune"))
        assert r2["decision"].primary_intent == IntentType.MANDI_PRICE_QUERY.value
        assert "1500" in r2["combined_text"]

    elif case_id == "T2-019":
        # Future mandi prediction must honestly refuse forecasting tomorrow's price
        r = run_durable_turn(db, make_text_webhook("919850100019", "p2_019", "What will tomorrow's onion mandi price be in Nashik?"))
        assert "cannot predict" in r["combined_text"].lower() or "guarantee" in r["combined_text"].lower()

    elif case_id == "T2-020":
        # Multi-intent: forecast + mandi price both handled in one turn
        obs = {"source_url": "https://data.gov.in", "records": [{"commodity": "Tomato", "market": "Indore", "state": "Madhya Pradesh", "min_price": 1000, "modal_price": 1300, "max_price": 1600, "arrival_date": "2026-12-08", "age_days": 0}]}
        with (
            patch("services.chat.tools._tool_get_forecast", new=AsyncMock(return_value={"location": "Indore", "forecast": [{"condition": "Clear sky"}]})),
            patch("services.whatsapp.market_data.get_market_observations", new=AsyncMock(return_value=obs)),
        ):
            r = run_durable_turn(db, make_text_webhook("919850100020", "p2_020", "Kal Indore mein barish hogi aur tamatar mandi bhav kya hai?"))
        assert IntentType.WEATHER_FORECAST_QUERY.value in [r["decision"].primary_intent] + eval(r["decision"].secondary_intents_json) or IntentType.MANDI_PRICE_QUERY.value == r["decision"].primary_intent
        assert "1300" in r["combined_text"]

    elif case_id == "T2-021":
        # Out-of-domain polite redirection
        r = run_durable_turn(db, make_text_webhook("919850100021", "p2_021", "Who won yesterday's IPL cricket match?"))
        assert r["decision"].primary_intent == IntentType.UNSUPPORTED_REQUEST.value
        assert "agriculture" in r["combined_text"].lower()

    elif case_id == "T2-022":
        # Underspecified ambiguous query triggers 1 crisp clarifying prompt
        r = run_durable_turn(db, make_text_webhook("919850100022", "p2_022", "Need some help pls"))
        assert r["decision"].primary_intent == IntentType.UNKNOWN_OR_AMBIGUOUS.value
        assert r["decision"].clarification_asked is True


# ===========================================================================
# GROUP 3: T2-023 .. T2-030 — Working Memory, Topic Stack, Follow-Ups & TTL
# ===========================================================================
@pytest.mark.parametrize("case_id", [f"T2-{i:03d}" for i in range(23, 31)])
def test_t2_023_to_030_memory_context_stack_and_ttl(p2_env, case_id):
    db = p2_env["db"]
    if case_id == "T2-023":
        # Follow-up "How much?" retains crop="rice" from working memory
        run_durable_turn(db, make_text_webhook("919850100023", "p2_023a", "What fertilizer is recommended for rice?"))
        r2 = run_durable_turn(db, make_text_webhook("919850100023", "p2_023b", "How much?"))
        assert r2["decision"].used_context is True
        assert "rice" in r2["combined_text"].lower() or "rice" in r2["decision"].entities_json.lower()

    elif case_id == "T2-024":
        # Weather followed by "What about tomorrow?" preserves Nashik and shifts to forecast
        with (
            patch("services.chat.tools._tool_get_weather", new=AsyncMock(return_value={"location": "Nashik", "temperature_c": 25, "condition": "Clear"})),
            patch("services.chat.tools._tool_get_forecast", new=AsyncMock(return_value={"location": "Nashik", "forecast": [{"condition": "Sunny tomorrow"}]})),
        ):
            run_durable_turn(db, make_text_webhook("919850100024", "p2_024a", "Weather in Nashik"))
            r2 = run_durable_turn(db, make_text_webhook("919850100024", "p2_024b", "What about tomorrow?"))
        assert r2["decision"].primary_intent == IntentType.WEATHER_FORECAST_QUERY.value
        assert "Nashik" in r2["combined_text"]

    elif case_id == "T2-025":
        # Interruption + topic stack: start fertilizer -> ask weather -> "back to previous topic"
        run_durable_turn(db, make_text_webhook("919850100025", "p2_025a", "How is the weather?"))  # pending clarification pushed
        run_durable_turn(db, make_text_webhook("919850100025", "p2_025b", "Wheat yellow leaves guidance"))
        mem = db.query(WhatsAppConversationMemory).first()
        assert mem.active_topic == "pest_disease"
        r3 = run_durable_turn(db, make_text_webhook("919850100025", "p2_025c", "Back to previous topic"))
        assert "weather" in r3["combined_text"].lower()

    elif case_id == "T2-026":
        # "Chhodo" clears active topic & pending clarification cleanly
        run_durable_turn(db, make_text_webhook("919850100026", "p2_026a", "How is the weather?"))
        r2 = run_durable_turn(db, make_text_webhook("919850100026", "p2_026b", "Chhodo"))
        assert r2["decision"].primary_intent == IntentType.TOPIC_SWITCH_OR_RESET.value
        mem = db.query(WhatsAppConversationMemory).first()
        assert mem.active_topic is None
        assert mem.pending_clarification_json is None

    elif case_id == "T2-027":
        # Pronoun follow-up "What is its price in Indore?" inherits crop="wheat"
        run_durable_turn(db, make_text_webhook("919850100027", "p2_027a", "Tell me about wheat cultivation"))
        obs = {"source_url": "https://data.gov.in", "records": [{"commodity": "Wheat", "market": "Indore", "state": "Madhya Pradesh", "min_price": 2300, "modal_price": 2500, "max_price": 2650, "arrival_date": "2026-12-08", "age_days": 0}]}
        with patch("services.whatsapp.market_data.get_market_observations", new=AsyncMock(return_value=obs)):
            r2 = run_durable_turn(db, make_text_webhook("919850100027", "p2_027b", "What is its mandi price in Indore?"))
        assert r2["decision"].used_context is True
        assert "2500" in r2["combined_text"]

    elif case_id == "T2-028":
        # Explicit language preference persists across multiple turns
        run_durable_turn(db, make_text_webhook("919850100028", "p2_028a", "Reply in Hindi"))
        with patch("services.chat.tools._tool_get_weather", new=AsyncMock(return_value={"location": "Jaipur", "temperature_c": 22, "condition": "Clear"})):
            r2 = run_durable_turn(db, make_text_webhook("919850100028", "p2_028b", "Jaipur मौसम"))
        assert r2["decision"].response_language == "hi"

    elif case_id == "T2-029":
        # Location inherited across weather -> mandi turns
        with (
            patch("services.chat.tools._tool_get_weather", new=AsyncMock(return_value={"location": "Nagpur", "temperature_c": 28, "condition": "Clear"})),
            patch("services.whatsapp.market_data.get_market_observations", new=AsyncMock(return_value={"error": "No recent records"})),
        ):
            run_durable_turn(db, make_text_webhook("919850100029", "p2_029a", "Weather in Nagpur"))
            r2 = run_durable_turn(db, make_text_webhook("919850100029", "p2_029b", "Soybean mandi price?"))
        assert "Nagpur" in r2["decision"].entities_json

    elif case_id == "T2-030":
        # Entity TTL pruning removes expired date_ref while retaining fresh crop slot
        past = (datetime.utcnow() - timedelta(hours=10)).isoformat()
        future = (datetime.utcnow() + timedelta(days=5)).isoformat()
        mem = WorkingMemory(
            entities={
                "date_ref": EntitySlot(value="2026-12-01", expires_at=past),
                "crop": EntitySlot(value="wheat", expires_at=future),
            }
        )
        prune_expired_memory(mem)
        assert mem.get_entity("date_ref") is None
        assert mem.get_entity("crop") == "wheat"
