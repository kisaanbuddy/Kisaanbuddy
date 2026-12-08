"""Safe deterministic fallback when AI or capability execution exhausts time or fails."""
from __future__ import annotations

from typing import List


def build_safe_degradation_reply(*, language: str = "en", reason: str = "service_degraded") -> str:
    if language == "hi":
        return (
            "🙏 अभी तकनीकी कारणों से पूरा उत्तर तैयार करने में देरी हो रही है। "
            "कृपया थोड़ी देर बाद अपना संदेश दोबारा भेजें, या तत्काल खेती सहायता के लिए किसान कॉल सेंटर *1800-180-1551* पर कॉल करें।"
        )
    if language == "hi_en":
        return (
            "🙏 Abhi technical dikkat ke kaaran jawab dene mein samasya aa rahi hai. "
            "Kripya thodi der baad dobara poochein, ya turant madad ke liye Kisan Call Centre *1800-180-1551* par call karein."
        )
    if language == "kn":
        return (
            "🙏 ತಾಂತ್ರಿಕ ಕಾರಣಗಳಿಂದ ಸದ್ಯಕ್ಕೆ ಉತ್ತರಿಸಲು ತೊಂದರೆಯಾಗುತ್ತಿದೆ. "
            "ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಸಮಯದ ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ ಅಥವಾ ಕಿಸಾನ್ ಕಾಲ್ ಸೆಂಟರ್ *1800-180-1551* ಗೆ ಕರೆ ಮಾಡಿ."
        )
    return (
        "🙏 I am having trouble reaching the advisor service right now. "
        "Please retry in a moment, or call the toll-free Kisan Call Centre (*1800-180-1551*) for urgent farming assistance."
    )


def format_help_reply(*, language: str = "en") -> str:
    if language == "hi":
        return (
            "🌾 *KisaanBuddy सहायता:*\n"
            "आप सीधे अपनी भाषा में पूछ सकते हैं:\n"
            "• मौसम / बारिश (जैसे: 'कल नाशिक में मौसम')\n"
            "• मंडी भाव (जैसे: 'इंदौर में गेहूं का भाव')\n"
            "• फसल रोग व कीट (पत्ती की फोटो भी भेज सकते हैं)\n"
            "• सरकारी योजनाएं व उपकरण\n"
            "मेनू देखने के लिए *MENU*, भाषा बदलने के लिए *LANGUAGE* और बंद करने के लिए *STOP* लिखें।"
        )
    if language == "hi_en":
        return (
            "🌾 *KisaanBuddy Madad:*\n"
            "Aap seedha likh kar pooch sakte hain:\n"
            "• Mausam aur baarish ('kal Nashik ka mausam')\n"
            "• Mandi bhav ('Indore mein gehu ka bhav')\n"
            "• Fasal ke keede / peele patte (photo bhi bhej sakte hain)\n"
            "• Sarkari yojana (PM-KISAN, PMFBY)\n"
            "Menu ke liye *MENU*, bhasha ke liye *LANGUAGE*, band karne ke liye *STOP* likhein."
        )
    return (
        "🌾 *KisaanBuddy Help:*\n"
        "Simply type your question naturally or send a crop photo:\n"
        "• Weather & rain forecasts\n"
        "• Live AGMARKNET mandi prices\n"
        "• Crop disease, fertilizer & irrigation advice\n"
        "• Government schemes & equipment listings\n"
        "Commands: *MENU* (options), *LANGUAGE* (switch language), *STOP* (unsubscribe)."
    )
