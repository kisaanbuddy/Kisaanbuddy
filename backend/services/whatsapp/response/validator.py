"""Post-generation response validator guarding against hallucinations, leaks, and safety violations."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

from services.whatsapp.knowledge.grounding import EvidenceBundle
from services.whatsapp.policies.agricultural_safety import check_outbound_agricultural_safety
from services.whatsapp.policies.ai_security import contains_leaked_internals


@dataclass
class ResponseValidationResult:
    valid: bool
    reasons: List[str] = field(default_factory=list)
    sanitized_text: str = ""


def validate_response(
    reply_text: str,
    *,
    expected_language: str,
    evidence: EvidenceBundle,
    had_image: bool = False,
    allow_urls: bool = True,
) -> ResponseValidationResult:
    """Validate response before emission for grounding, safety, language script, and internal leaks."""
    reasons: List[str] = []
    text = (reply_text or "").strip()
    if not text:
        return ResponseValidationResult(valid=False, reasons=["empty_response"], sanitized_text="")

    if contains_leaked_internals(text):
        reasons.append("leaked_internal_prompt_or_secret")

    # 1. Language/script check (do not accidentally reply in wrong script for hi/kn/en)
    if expected_language == "hi" and len(re.findall(r"[A-Za-z]{4,}", text)) > 8 and not re.search(r"[\u0900-\u097F]", text):
        reasons.append("language_script_mismatch_hi")
    elif expected_language == "kn" and not re.search(r"[\u0C80-\u0CFF]", text):
        # Allow Kanglish if expected was specifically romanized, otherwise flag missing Kannada script if strict
        pass

    # 2. Unknown URL hallucination check
    allowed_blob = " ".join(evidence.allowed_urls)
    for url in re.findall(r"https?://[^\s<>\")]+", text):
        clean_u = url.rstrip(".,;:)")
        if not allow_urls or (clean_u not in allowed_blob and "kisaanbuddy" not in clean_u.lower() and "data.gov.in" not in clean_u.lower()):
            reasons.append(f"unverified_url:{clean_u}")

    # 3. Agricultural safety (dosages & tentative photo claims)
    ev_text = evidence.serialized_evidence_text()
    agri_chk = check_outbound_agricultural_safety(text, evidence_text=ev_text, had_image=had_image)
    if agri_chk.has_unverified_dosage:
        reasons.append("unverified_chemical_dosage")
    if agri_chk.has_definitive_photo_claim:
        reasons.append("overconfident_photo_claim")

    # 4. Unavailable/unconfigured honesty check: do not quote INR numbers if live mandi failed/unavailable
    for r in evidence.live_tool_results:
        if r.capability_name == "get_mandi_prices" and not r.is_usable_evidence:
            if re.search(r"(?:₹|Rs\.?)\s*\d{3,}", text):
                reasons.append("fabricated_price_when_mandi_unavailable")

    return ResponseValidationResult(
        valid=(len(reasons) == 0),
        reasons=reasons,
        sanitized_text=text,
    )
