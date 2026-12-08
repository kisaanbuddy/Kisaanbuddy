"""Multilingual BM25 knowledge retrieval with Hinglish/Hindi/Kannada agricultural query expansion."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from services.chat.knowledge import KB

# Transliterated & regional farming query expansion tokens -> English KB keywords
MULTILINGUAL_EXPANSIONS: Dict[str, str] = {
    "gehu": "wheat",
    "gehun": "wheat",
    "dhan": "rice paddy",
    "dhaan": "rice paddy",
    "bhatta": "rice paddy",
    "tamatar": "tomato",
    "kapas": "cotton",
    "soyabin": "soybean",
    "makka": "maize",
    "sarson": "mustard",
    "pyaj": "onion",
    "pyaz": "onion",
    "aloo": "potato",
    "ganna": "sugarcane",
    "peela": "yellowing chlorosis nitrogen deficiency",
    "peele": "yellowing chlorosis nitrogen deficiency",
    "pila": "yellowing chlorosis nitrogen deficiency",
    "patta": "leaf leaves",
    "patte": "leaf leaves",
    "keeda": "pest insect borer caterpillar aphid",
    "kida": "pest insect borer",
    "keede": "pest insect",
    "rog": "disease fungus blight rust wilt",
    "bimari": "disease infection",
    "khad": "fertilizer manure nitrogen urea dap npk",
    "khaad": "fertilizer manure",
    "sinchai": "irrigation water moisture",
    "pani": "water irrigation drainage",
    "paani": "water irrigation drainage",
    "dawai": "pesticide fungicide treatment ipm neem",
    "beej": "seed treatment variety sowing",
    "yojana": "scheme subsidy government",
    "mitti": "soil ph organic carbon",
    "barish": "rain rainfall weather",
    "baarish": "rain rainfall weather",
    "havamaana": "weather rain",
    "rasagobbara": "fertilizer",
    "keeta": "pest insect",
    "roga": "disease blight",
}


def expand_agricultural_query(query: str, *, crop: Optional[str] = None, symptom: Optional[str] = None) -> str:
    tokens = [query.strip()]
    low = (query or "").lower()
    words = re.findall(r"[A-Za-z0-9\u0900-\u0D7F]+", low)
    for w in words:
        if w in MULTILINGUAL_EXPANSIONS:
            tokens.append(MULTILINGUAL_EXPANSIONS[w])
    if crop and crop.lower() not in low:
        tokens.append(crop)
    if symptom and symptom.lower() not in low:
        tokens.append(symptom)
    return " ".join(t for t in tokens if t)


def retrieve_grounded_knowledge(
    query: str,
    *,
    crop: Optional[str] = None,
    symptom: Optional[str] = None,
    k: int = 4,
) -> List[Dict[str, Any]]:
    """Retrieve deduplicated KB chunks with explicit provenance metadata."""
    expanded = expand_agricultural_query(query, crop=crop, symptom=symptom)
    hits = KB.search(expanded, k=max(1, min(k + 2, 8)), min_score=0.8)
    results: List[Dict[str, Any]] = []
    seen_ids = set()
    for chunk, score in hits:
        if chunk.id in seen_ids:
            continue
        seen_ids.add(chunk.id)
        prov = chunk.provenance or {}
        urls = [str(u) for u in (prov.get("sources") or []) if str(u).startswith("http")]
        results.append({
            "chunk_id": chunk.id,
            "source": chunk.source,
            "heading": chunk.heading,
            "text": chunk.text[:1400],
            "score": round(float(score), 3),
            "reviewed_at": prov.get("last_reviewed"),
            "source_urls": urls,
        })
        if len(results) >= k:
            break
    return results
