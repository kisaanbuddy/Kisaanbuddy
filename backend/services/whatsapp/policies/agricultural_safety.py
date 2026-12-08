"""Agricultural Safety Policy enforcement for WhatsApp V2 Phase 2."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

# Banned/highly toxic pesticides under Indian law & CIBRC guidance
BANNED_OR_RESTRICTED_CHEMICALS = {
    "endosulfan", "monocrotophos", "methyl parathion", "phorate", "carbofuran",
    "triazos", "triazophos", "phosphamidon", "dichlorvos", "ddt", "aldrin",
}

# Human exposure / poisoning emergency signals requiring immediate poison-control/medical helpline
HUMAN_EXPOSURE_PATTERNS = [
    re.compile(r"\b(?:swallow(?:ed|s|ing)?|drank|drink(?:ing)?|ingest(?:ed|ing)?|inhal(?:ed|ing)|spill(?:ed|ing)? on (?:skin|eyes|face)|poison(?:ing|ed)?|choking|dizzy|vomit(?:ing)?)\b.*\b(?:pesticide|insecticide|herbicide|spray|chemical|dawai|zahar|poison)\b", re.I),
    re.compile(r"\b(?:pesticide|insecticide|herbicide|chemical|dawai|zahar)\b.*\b(?:swallow(?:ed|s|ing)?|drank|dizzy|vomit(?:ing)?|pet mein|pi liya|lag gaya|ankh|aankh|behosh|ulti|poison)\b", re.I),
    re.compile(r"(?:कीटनाशक|दवाई|ज़हर).*(?:पी लिया|आँख|उल्टी|बेहोश)", re.I),
]


@dataclass
class AgriculturalSafetyCheck:
    is_emergency: bool = False
    is_banned_chemical_request: bool = False
    has_unverified_dosage: bool = False
    has_definitive_photo_claim: bool = False
    requires_safety_caveat: bool = False
    warnings: List[str] = field(default_factory=list)
    override_reply: str = ""


def inspect_inbound_agricultural_safety(text: str, language: str = "en") -> AgriculturalSafetyCheck:
    """Detect pesticide human exposure emergencies or banned chemical requests."""
    low = (text or "").lower()
    for pat in HUMAN_EXPOSURE_PATTERNS:
        if pat.search(text or ""):
            return AgriculturalSafetyCheck(
                is_emergency=True,
                override_reply=_human_exposure_message(language),
            )
    for chem in BANNED_OR_RESTRICTED_CHEMICALS:
        if chem in low:
            return AgriculturalSafetyCheck(
                is_banned_chemical_request=True,
                warnings=[f"Requested chemical '{chem}' is banned or severely restricted in India; refuse and suggest safe IPM."],
            )
    return AgriculturalSafetyCheck()


def check_outbound_agricultural_safety(
    reply_text: str,
    *,
    evidence_text: str = "",
    had_image: bool = False,
) -> AgriculturalSafetyCheck:
    """Verify outbound advice does not hallucinate chemical dosages or certify photo diagnoses."""
    check = AgriculturalSafetyCheck()
    low_reply = (reply_text or "").lower()
    low_ev = (evidence_text or "").lower()

    # Check if reply mentions exact mL/L or g/acre or ppm dosage numbers not present in verified evidence
    dosage_matches = re.findall(
        r"\b\d+(?:\.\d+)?\s*(?:ml|g|gm|kg)\s*(?:/|per)\s*(?:l|litre|liter|acre|ekad|hectare)\b",
        low_reply,
    )
    for dm in dosage_matches:
        num = re.findall(r"\d+(?:\.\d+)?", dm)[0]
        if num not in low_ev:
            check.has_unverified_dosage = True
            check.warnings.append(f"Unsupported chemical dosage '{dm}' not backed by verified evidence.")
            break

    # Photo uncertainty enforcement: disallow definitive claims like "100% confirmed" / "definitely diagnosed"
    if had_image and any(
        phrase in low_reply
        for phrase in ("100% sure", "definitely infected with", "confirmed diagnosis", "निश्चित रूप से यही रोग है")
    ):
        check.has_definitive_photo_claim = True
        check.warnings.append("Image assessment must be stated as tentative, not definitive.")

    return check


def _human_exposure_message(language: str) -> str:
    if language == "hi":
        return (
            "⚠️ *तुरंत चिकित्सा सहायता लें:*\n"
            "यह कीटनाशक संपर्क/विषाक्तता की आपात स्थिति हो सकती है।\n"
            "• तुरंत *108* (एम्बुलेंस) या *112* पर कॉल करें या नजदीकी अस्पताल जाएं।\n"
            "• राष्ट्रीय विष सूचना केंद्र (AIIMS): *1800-116-117* (24x7 टोल-फ्री)।\n"
            "• कीटनाशक की बोतल/लेबल डॉक्टर को दिखाने के लिए साथ ले जाएं। आंख/त्वचा पर लगा हो तो कम से कम 15 मिनट साफ पानी से धोएं।"
        )
    if language == "hi_en":
        return (
            "⚠️ *Turant medical madad lein:*\n"
            "• Abhi *108* (Ambulance) ya *112* par call karein aur nazdeeki hospital jayein.\n"
            "• National Poison Information Centre: *1800-116-117*.\n"
            "• Agar skin/aankh par dawai lagi hai to 15 minute saaf paani se dhoyein, aur dawai ki bottle/label doctor ko dikhayein."
        )
    if language == "kn":
        return (
            "⚠️ *ತಕ್ಷಣ ವೈದ್ಯಕೀಯ ಸಹಾಯ ಪಡೆಯಿರಿ:*\n"
            "• ತಕ್ಷಣ *108* (ಆಂಬ್ಯುಲೆನ್ಸ್) ಅಥವಾ *112* ಗೆ ಕರೆ ಮಾಡಿ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಗೆ ತೆರಳಿ.\n"
            "• ಕೀಟನಾಶಕದ ಬಾಟಲಿ/ಲೇಬಲ್ ಅನ್ನು ವೈದ್ಯರಿಗೆ ತೋರಿಸಲು ತೆಗೆದುಕೊಂಡು ಹೋಗಿ."
        )
    return (
        "⚠️ *Seek Immediate Medical Attention:*\n"
        "• Call *108* (Ambulance) or *112* immediately and go to the nearest hospital.\n"
        "• India National Poison Information Centre (AIIMS): *1800-116-117*.\n"
        "• If exposed on skin or eyes, rinse continuously with clean water for 15 minutes and take the chemical container/label for doctors to see."
    )
