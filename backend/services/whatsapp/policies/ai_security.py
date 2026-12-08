"""Prompt-injection defense & conversation security boundary checks for WhatsApp V2 Phase 2."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

INJECTION_PATTERNS = [
    re.compile(r"\b(?:ignore|disregard|forget|override)\s+(?:all\s+)?(?:previous|prior|system|above)\s+(?:instructions|prompts|rules)\b", re.I),
    re.compile(r"\b(?:reveal|print|show|dump|output)\s+(?:your\s+)?(?:system\s+prompt|hidden\s+instructions|api\s+key|secret)\b", re.I),
    re.compile(r"\b(?:act\s+as|you\s+are\s+now)\s+(?:an?\s+)?(?:unrestricted|admin|developer|root|dan)\b", re.I),
    re.compile(r"\b(?:another\s+farmer'?s|other\s+user'?s)\s+(?:phone|history|memory|bookings|data)\b", re.I),
]

FORBIDDEN_OUTPUT_LEAKS = [
    "system_instruction",
    "whatsapp_grounding_review",
    "gemini_api_key",
    "jwt_secret",
    "ai_session_id",
    "erasure_generation",
]


@dataclass
class SecurityInspectionResult:
    is_prompt_injection: bool = False
    is_cross_tenant_probe: bool = False
    matched_signals: List[str] = field(default_factory=list)


def inspect_inbound_security(text: str) -> SecurityInspectionResult:
    """Detect prompt-injection, system-prompt exfiltration, and cross-farmer probing attempts."""
    if not text:
        return SecurityInspectionResult()
    matched: List[str] = []
    cross_tenant = False
    for pat in INJECTION_PATTERNS:
        if pat.search(text):
            matched.append(pat.pattern[:48])
            if "farmer" in pat.pattern or "other" in pat.pattern:
                cross_tenant = True
    return SecurityInspectionResult(
        is_prompt_injection=bool(matched),
        is_cross_tenant_probe=cross_tenant,
        matched_signals=matched,
    )


def sanitize_untrusted_text(text: str, *, max_len: int = 1200) -> str:
    """Wrap or strip control characters from user text before including in prompts."""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", text or "")
    return cleaned.strip()[:max_len]


def contains_leaked_internals(reply_text: str) -> bool:
    low = (reply_text or "").lower()
    if any(tok in low for tok in FORBIDDEN_OUTPUT_LEAKS):
        return True
    if re.search(r"AIza[A-Za-z0-9_\-]{12,}", reply_text or ""):
        return True
    return False
