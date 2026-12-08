"""Multilingual & Farmer Messaging Language Understanding Engine for WhatsApp V2 Phase 2.

Handles noisy Hinglish, Hindi (Devanagari), English, Kannada (script & Kanglish),
and regional Indic scripts with ZERO arbitrary minimum-character thresholds.
Extracts entities, units, negations, and IST-grounded relative dates deterministically.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

from services.chat.language_detect import (
    _BENGALI,
    _DEVANAGARI,
    _GUJARATI,
    _GURMUKHI,
    _KANNADA,
    _MALAYALAM,
    _TAMIL,
    _TELUGU,
    detect_language as base_detect_language,
)

_SCRIPT_RANGES = {
    "hi": _DEVANAGARI,
    "kn": _KANNADA,
    "bn": _BENGALI,
    "gu": _GUJARATI,
    "pa": _GURMUKHI,
    "ta": _TAMIL,
    "te": _TELUGU,
    "ml": _MALAYALAM,
}
from services.whatsapp.normalization import (
    NormalizedMessage,
    normalize_indic_numerals,
    normalize_incoming_message,
)

IST = timezone(timedelta(hours=5, minutes=30))

SUPPORTED_LANGS = {"en", "hi", "hi_en", "kn", "ta", "te", "pa", "bn", "gu", "ml", "or"}

# Expanded Hinglish + noisy transliteration vocabulary (no 8-char gate!)
HINGLISH_MARKERS = {
    "aaj", "kal", "parso", "mausam", "barish", "baarish", "barsat", "bhav", "baw",
    "ret", "fasal", "khad", "khaad", "dawai", "dava", "pani", "paani", "sinchai",
    "keeda", "kida", "keede", "rog", "bimari", "bimaari", "patta", "patte", "patti", "pats",
    "peela", "peele", "pila", "pile", "sukha", "sookha", "sukh", "kitna", "kitni", "kaise",
    "kya", "kyu", "kyon", "kahan", "kaha", "kab", "kaun", "chhodo", "chodo", "rehne",
    "batao", "bataiye", "batana", "karo", "kare", "karen", "karna", "hoga", "hogi", "honge",
    "nahi", "nhi", "nai", "mat", "haan", "ha", "ji", "bhai", "kisan", "kisaan", "khet",
    "kheti", "beej", "bija", "buvai", "katai", "yojana", "sarkar", "sarkari", "madad",
    "kiraya", "kiraye", "traktor", "aur", "mein", "me", "ko", "ka", "ki", "ke",
    "se", "par", "pe", "ab", "abhi", "phir", "fir", "naya", "naye", "sawal", "wapas",
    "gehu", "gehun", "dhan", "dhaan", "chawal", "makka", "sarson", "chana", "pyaj", "pyaz",
    "tamatar", "aloo", "aalu", "kapas", "ganna", "soyabin", "moong", "urad", "arhar", "tur",
    "mirch", "haldi", "lahsun", "bhindi", "baingan",
}

KANGLISH_MARKERS = {
    "havamaana", "havamana", "male", "maale", "bele", "marukatte", "neeru", "niru",
    "rasagobbara", "gobbara", "keeta", "roga", "ele", "haladi", "bhatta", "ragi", "jola",
    "togari", "kadale", "shunti", "menasu", "eerulli", "alugadde", "tomoto", "howdu",
    "illa", "bedaa", "beda", "yenu", "enu", "yaava", "yava", "yelli", "elli", "hege",
    "helu", "heli", "maadi", "madi", "bittu", "badalisi", "kannada",
}

# Canonical crop aliases across English, Hinglish, Hindi, Kannada
CROP_ALIASES: Dict[str, str] = {
    "wheat": "wheat", "gehu": "wheat", "gehun": "wheat", "गेहूं": "wheat", "गेहूँ": "wheat", "godhi": "wheat", "ಗೋಧಿ": "wheat",
    "paddy": "rice", "rice": "rice", "dhan": "rice", "dhaan": "rice", "chawal": "rice", "धान": "rice", "चावल": "rice", "bhatta": "rice", "ಭತ್ತ": "rice",
    "tomato": "tomato", "tamatar": "tomato", "टमाटर": "tomato", "ಟೊಮೇಟೊ": "tomato", "tomoto": "tomato",
    "cotton": "cotton", "kapas": "cotton", "kapaas": "cotton", "कपास": "cotton", "hatti": "cotton", "ಹತ್ತಿ": "cotton",
    "soybean": "soybean", "soya": "soybean", "soyabean": "soybean", "soyabin": "soybean", "सोयाबीन": "soybean",
    "maize": "maize", "corn": "maize", "makka": "maize", "मक्का": "maize", "jola": "maize", "ಮೆಕ್ಕೆಜೋಳ": "maize",
    "onion": "onion", "pyaj": "onion", "pyaz": "onion", "प्याज": "onion", "eerulli": "onion", "ಈರುಳ್ಳಿ": "onion",
    "potato": "potato", "aloo": "potato", "aalu": "potato", "आलू": "potato", "alugadde": "potato", "ಆಲೂಗಡ್ಡೆ": "potato",
    "mustard": "mustard", "sarson": "mustard", "sarso": "mustard", "सरसों": "mustard", "saasive": "mustard",
    "sugarcane": "sugarcane", "ganna": "sugarcane", "गन्ना": "sugarcane", "kabbu": "sugarcane", "ಕಬ್ಬು": "sugarcane",
    "chilli": "chilli", "mirch": "chilli", "mirchi": "chilli", "मिर्च": "chilli", "menasu": "chilli",
    "chickpea": "chickpea", "chana": "chickpea", "gram": "chickpea", "चना": "chickpea", "kadale": "chickpea",
    "ragi": "ragi", "finger millet": "ragi", "रागी": "ragi", "ರಾಗಿ": "ragi",
    "groundnut": "groundnut", "peanut": "groundnut", "moongphali": "groundnut", "mungfali": "groundnut", "मूंगफली": "groundnut",
    "tur": "pigeon pea", "arhar": "pigeon pea", "toor": "pigeon pea", "अरहर": "pigeon pea", "तूर": "pigeon pea", "togari": "pigeon pea",
    "moong": "green gram", "mung": "green gram", "मूंग": "green gram",
    "urad": "black gram", "उड़द": "black gram",
}

AGRI_INPUT_ABBR: Dict[str, str] = {
    "dap": "DAP (Di-ammonium Phosphate)",
    "npk": "NPK",
    "urea": "Urea",
    "mop": "MOP (Muriate of Potash)",
    "ssp": "SSP (Single Super Phosphate)",
    "znso4": "Zinc Sulphate",
    "zinc": "Zinc",
    "neem": "Neem Oil / Azadirachtin",
    "trichoderma": "Trichoderma viride",
}

# Known Indian states & major mandis/cities for reliable deterministic extraction
INDIAN_STATES: Dict[str, str] = {
    "punjab": "Punjab", "haryana": "Haryana", "up": "Uttar Pradesh", "uttar pradesh": "Uttar Pradesh",
    "mp": "Madhya Pradesh", "madhya pradesh": "Madhya Pradesh", "maharashtra": "Maharashtra",
    "karnataka": "Karnataka", "rajasthan": "Rajasthan", "gujarat": "Gujarat", "bihar": "Bihar",
    "tamil nadu": "Tamil Nadu", "telangana": "Telangana", "andhra pradesh": "Andhra Pradesh",
    "odisha": "Odisha", "west bengal": "West Bengal", "assam": "Assam", "kerala": "Kerala",
    "chhattisgarh": "Chhattisgarh", "jharkhand": "Jharkhand", "uttarakhand": "Uttarakhand",
    "पंजाब": "Punjab", "हरियाणा": "Haryana", "उत्तर प्रदेश": "Uttar Pradesh", "मध्य प्रदेश": "Madhya Pradesh",
    "महाराष्ट्र": "Maharashtra", "कर्नाटक": "Karnataka", "राजस्थान": "Rajasthan", "गुजरात": "Gujarat",
    "ಕರ್ನಾಟಕ": "Karnataka",
}

MAJOR_LOCATIONS: Dict[str, str] = {
    "nashik": "Nashik", "nasik": "Nashik", "pune": "Pune", "nagpur": "Nagpur", "kolhapur": "Kolhapur",
    "indore": "Indore", "bhopal": "Bhopal", "ujjain": "Ujjain", "sehore": "Sehore",
    "ludhiana": "Ludhiana", "amritsar": "Amritsar", "patiala": "Patiala", "karnal": "Karnal", "hisar": "Hisar",
    "lucknow": "Lucknow", "kanpur": "Kanpur", "varanasi": "Varanasi", "agra": "Agra", "meerut": "Meerut",
    "jaipur": "Jaipur", "kota": "Kota", "jodhpur": "Jodhpur", "patna": "Patna", "ranchi": "Ranchi",
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "mysuru": "Mysuru", "mysore": "Mysuru",
    "dharwad": "Dharwad", "hubballi": "Hubballi", "hubli": "Hubballi", "belagavi": "Belagavi",
    "mandya": "Mandya", "tumkur": "Tumkur", "kalaburagi": "Kalaburagi", "raichur": "Raichur",
    "ahmedabad": "Ahmedabad", "rajkot": "Rajkot", "surat": "Surat", "hyderabad": "Hyderabad",
    "warangal": "Warangal", "guntur": "Guntur", "vijayawada": "Vijayawada", "coimbatore": "Coimbatore",
    "azadpur": "Azadpur", "delhi": "Delhi", "lasalgaon": "Lasalgaon", "neemuch": "Neemuch",
    "नाशिक": "Nashik", "पुणे": "Pune", "इंदौर": "Indore", "लुधियाना": "Ludhiana", "जयपुर": "Jaipur",
    "ಬೆಂಗಳೂರು": "Bengaluru", "ಧಾರವಾಡ": "Dharwad", "ಮೈಸೂರು": "Mysuru", "ಮಂಡ್ಯ": "Mandya",
}

AFFIRMATIVE_TOKENS = {"yes", "y", "yeah", "yep", "ok", "okay", "haan", "ha", "han", "ji", "theek", "thik", "sahi", "howdu", "houdu", "हाँ", "हां", "जी", "ठीक", "ಹೌದು", "ಸರಿ"}
NEGATIVE_TOKENS = {"no", "n", "nope", "nah", "nahi", "nhi", "nai", "mat", "na", "illa", "beda", "नहीं", "ना", "मत", "ಇಲ್ಲ", "ಬೇಡ"}
TOPIC_RESET_MARKERS = {"chhodo", "chodo", "rehne do", "rahne do", "leave it", "forget it", "never mind", "nevermind", "new topic", "naya sawal", "dusra sawal", "छोड़ो", "रहने दो", "ನಿಲ್ಲಿಸಿ ಬಿಡಿ", "ಬೇರೆ ಪ್ರಶ್ನೆ"}
NEGATION_PHRASES = {"not ", "no ", "don't", "dont", "nahi", "nhi", "nai", "mat ", "without", "never", "illa", "beda", "नहीं", "मत"}


@dataclass
class ExplicitLanguageSwitch:
    target_language: str
    is_persistent: bool = True


@dataclass
class ExtractedEntities:
    crop: Optional[str] = None
    location: Optional[str] = None
    state: Optional[str] = None
    agri_inputs: List[str] = field(default_factory=list)
    area_value: Optional[float] = None
    area_unit: Optional[str] = None
    quantity_value: Optional[float] = None
    quantity_unit: Optional[str] = None
    duration_days: Optional[int] = None
    date_ref: Optional[str] = None
    forecast_days: Optional[int] = None
    raw_numbers: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        if self.crop:
            out["crop"] = self.crop
        if self.location:
            out["location"] = self.location
        if self.state:
            out["state"] = self.state
        if self.agri_inputs:
            out["agri_inputs"] = list(self.agri_inputs)
        if self.area_value is not None:
            out["area_acres"] = (
                round(self.area_value * 2.471, 2) if self.area_unit == "hectare" else self.area_value
            )
            out["area_raw"] = f"{self.area_value} {self.area_unit or 'acre'}"
        if self.quantity_value is not None:
            out["quantity"] = f"{self.quantity_value} {self.quantity_unit or ''}".strip()
        if self.duration_days is not None:
            out["duration_days"] = self.duration_days
        if self.date_ref:
            out["date_ref"] = self.date_ref
        if self.forecast_days is not None:
            out["forecast_days"] = self.forecast_days
        return out


@dataclass
class UnderstoodMessage:
    normalized: NormalizedMessage
    raw_text: str
    clean_text: str
    tokens: List[str]
    detected_language: str
    response_language: str
    explicit_language_switch: Optional[ExplicitLanguageSwitch] = None
    is_short_message: bool = False
    is_affirmative: bool = False
    is_negative: bool = False
    has_negation: bool = False
    is_topic_reset: bool = False
    is_return_to_previous: bool = False
    extracted_entities: ExtractedEntities = field(default_factory=ExtractedEntities)


def normalize_unicode_and_typos(text: str) -> str:
    """Clean Unicode NFKC, Indic digits -> ASCII, whitespace, and punctuation spacing."""
    s = unicodedata.normalize("NFKC", text or "").strip()
    s = normalize_indic_numerals(s)
    s = re.sub(r"\s+", " ", s)
    return s


def detect_message_language(
    text: str,
    *,
    previous_language: str = "en",
) -> Tuple[str, Optional[ExplicitLanguageSwitch]]:
    """Detect language accurately even on 1-2 word messages and bidirectional switches."""
    clean = normalize_unicode_and_typos(text)
    low = clean.lower()

    # Check explicit language-preference requests
    explicit_patterns: List[Tuple[re.Pattern, str]] = [
        (re.compile(r"\b(?:reply|speak|talk|answer|write|type|chat)\s+(?:in\s+)?english\b|^english$", re.I), "en"),
        (re.compile(r"\b(?:reply|speak|talk|answer|write|type|chat)\s+(?:in\s+)?hindi\b|\bhindi\s+mei?n\b|^hindi$|हिंदी|हिन्दी", re.I), "hi"),
        (re.compile(r"\b(?:reply|speak|talk|answer|in)?\s*hinglish\b", re.I), "hi_en"),
        (re.compile(r"\b(?:reply|speak|talk|answer|write|type|in)\s+kannada\b|\bkannada\s+dali\b|^kannada$|ಕನ್ನಡ", re.I), "kn"),
    ]
    for pat, target in explicit_patterns:
        if pat.search(clean) and (len(clean.split()) <= 6 or "reply" in low or "bolo" in low or "heli" in low or "language" in low or "भाषा" in low or "ಭಾಷೆ" in low):
            return target, ExplicitLanguageSwitch(target_language=target, is_persistent=True)

    if not clean:
        return previous_language or "en", None

    # 1. Unicode non-Latin script check immediately (no char count gate)
    for lang, (lo, hi) in _SCRIPT_RANGES.items():
        if any(lo <= ord(ch) <= hi for ch in clean):
            return lang, None

    # 2. Latin/Romanized token scoring across Hinglish, Kanglish, and English
    words = re.findall(r"[a-zA-Z]+", low)
    if not words:
        return previous_language or "en", None

    hi_hits = sum(1 for w in words if w in HINGLISH_MARKERS)
    kn_hits = sum(1 for w in words if w in KANGLISH_MARKERS)

    if kn_hits > hi_hits and kn_hits >= 1:
        return "kn", None
    if hi_hits >= 1:
        # Mixed Hinglish -> hi_en
        return "hi_en", None

    # Bidirectional switch back to English when user clearly writes English sentence/tokens
    ascii_alpha_words = [w for w in words if len(w) >= 2]
    if ascii_alpha_words and all(w not in HINGLISH_MARKERS and w not in KANGLISH_MARKERS for w in ascii_alpha_words):
        if clean.lower() in AFFIRMATIVE_TOKENS or clean.lower() in NEGATIVE_TOKENS:
            # Ambiguous single affirmative/negative token keeps conversation language
            return previous_language or "en", None
        return "en", None

    # Check standard base detector only when Hinglish/Kanglish markers were inconclusive
    base_lang = base_detect_language(clean)
    if base_lang and base_lang != "en":
        return base_lang, None

    return previous_language or "en", None


def extract_agricultural_entities(text: str, *, now_ist: Optional[datetime] = None) -> ExtractedEntities:
    """Deterministically extract crop names, Indian locations/states, inputs, units, and IST dates."""
    clean = normalize_unicode_and_typos(text)
    low = clean.lower()
    now_ist = now_ist or datetime.now(IST)
    ents = ExtractedEntities()

    # Crops (check longest keys first for multi-word names)
    for alias in sorted(CROP_ALIASES.keys(), key=len, reverse=True):
        if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", low, re.UNICODE):
            ents.crop = CROP_ALIASES[alias]
            break

    # States
    for alias in sorted(INDIAN_STATES.keys(), key=len, reverse=True):
        if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", low, re.UNICODE):
            ents.state = INDIAN_STATES[alias]
            break

    # Cities / districts / mandis
    for alias in sorted(MAJOR_LOCATIONS.keys(), key=len, reverse=True):
        if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", low, re.UNICODE):
            ents.location = MAJOR_LOCATIONS[alias]
            break

    # Agri inputs / fertilizers
    for abbr, canonical in AGRI_INPUT_ABBR.items():
        if re.search(rf"(?<!\w){re.escape(abbr)}(?!\w)", low):
            if canonical not in ents.agri_inputs:
                ents.agri_inputs.append(canonical)

    # Numeric areas / quantities / durations
    area_match = re.search(r"(\d+(?:\.\d+)?)\s*(acres?|ekad|bigha|hectares?|ha)\b", low)
    if area_match:
        val = float(area_match.group(1))
        unit = area_match.group(2)
        if unit.startswith("ha") or unit.startswith("hect"):
            ents.area_unit = "hectare"
        elif "bigha" in unit:
            ents.area_unit = "bigha"
            val = round(val * 0.62, 2)
        else:
            ents.area_unit = "acre"
        ents.area_value = val

    qty_match = re.search(r"(\d+(?:\.\d+)?)\s*(kg|kilo|g|gram|ml|litre|liter|l|quintal|ton)\b", low)
    if qty_match:
        ents.quantity_value = float(qty_match.group(1))
        ents.quantity_unit = qty_match.group(2)

    day_match = re.search(r"(\d+)\s*(days?|din|दिन)\b", low)
    if day_match:
        days_n = int(day_match.group(1))
        ents.duration_days = days_n
        if any(k in low for k in ("weather", "forecast", "mausam", "barish", "baarish", "rain", "ಹವಾಮಾನ")):
            ents.forecast_days = max(1, min(7, days_n))

    ents.raw_numbers = re.findall(r"\b\d+(?:\.\d+)?\b", low)

    # Relative IST dates (never fabricated by LLM)
    if any(k in low for k in ("day after tomorrow", "parso", "परसों", "naadiddu")):
        ents.date_ref = (now_ist.date() + timedelta(days=2)).isoformat()
        ents.forecast_days = ents.forecast_days or 3
    elif any(k in low for k in ("tomorrow", "कल", "naale", "ನಾಳೆ")) or re.search(r"\bkal\b", low):
        ents.date_ref = (now_ist.date() + timedelta(days=1)).isoformat()
        ents.forecast_days = ents.forecast_days or 2
    elif any(k in low for k in ("today", "aaj", "आज", "indina", "ಇಂದು")):
        ents.date_ref = now_ist.date().isoformat()

    return ents


def understand_inbound_message(
    raw_msg: Dict[str, Any],
    *,
    previous_language: str = "en",
    now_ist: Optional[datetime] = None,
) -> UnderstoodMessage:
    """Parse and normalize any Meta inbound payload into an UnderstoodMessage."""
    norm = normalize_incoming_message(raw_msg)
    raw_text = norm.text or norm.caption or norm.selected_title or ""
    clean = normalize_unicode_and_typos(raw_text)
    low = clean.lower()
    tokens = [t for t in re.split(r"[\s,!?.।]+", low) if t]

    # Resolve language without skipping short inputs; prioritize explicit user button/text switches
    explicit_switch: Optional[ExplicitLanguageSwitch] = None
    if norm.detected_language:
        detected_lang = norm.detected_language
        response_lang = norm.detected_language
        explicit_switch = ExplicitLanguageSwitch(target_language=norm.detected_language, is_persistent=True)
    else:
        detected_lang, explicit_switch = detect_message_language(clean, previous_language=previous_language)
        if explicit_switch:
            response_lang = explicit_switch.target_language
        else:
            response_lang = detected_lang or previous_language or "en"

    stripped_punct = low.strip(".!?। ")
    is_affirmative = stripped_punct in AFFIRMATIVE_TOKENS
    is_negative = stripped_punct in NEGATIVE_TOKENS
    has_negation = is_negative or any(neg in low for neg in NEGATION_PHRASES)
    is_topic_reset = any(m in low for m in TOPIC_RESET_MARKERS)
    is_return_prev = any(m in low for m in ("back to", "previous topic", "wapas", "pehle wala", "पहले वाला"))

    entities = extract_agricultural_entities(clean, now_ist=now_ist)

    return UnderstoodMessage(
        normalized=norm,
        raw_text=raw_text,
        clean_text=clean,
        tokens=tokens,
        detected_language=detected_lang,
        response_language=response_lang,
        explicit_language_switch=explicit_switch,
        is_short_message=(len(tokens) <= 2),
        is_affirmative=is_affirmative,
        is_negative=is_negative,
        has_negation=has_negation,
        is_topic_reset=is_topic_reset,
        is_return_to_previous=is_return_prev,
        extracted_entities=entities,
    )
