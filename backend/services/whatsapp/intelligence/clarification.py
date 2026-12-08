"""Focused natural-language clarification prompts without menu trapping."""
from __future__ import annotations


def build_clarification_question(clarification_type: str, *, language: str = "en") -> str:
    """Return one concise, natural question asking only for the missing slot."""
    if language == "hi":
        prompts = {
            "weather_location": "कृपया अपने शहर, गाँव या जिले का नाम बताएं ताकि मैं सही मौसम की जानकारी दे सकूं।",
            "forecast_location": "कृपया अपना शहर या जिला लिखें, मैं आने वाले दिनों का मौसम पूर्वानुमान बताता हूँ।",
            "mandi_crop": "किस फसल या उपज का मंडी भाव जानना है? (जैसे गेहूँ, धान, टमाटर, प्याज)",
            "mandi_location": "किस मंडी, जिले या राज्य का मंडी भाव चाहिए? कृपया स्थान लिखें।",
            "disease_crop": "यह समस्या किस फसल में आ रही है? कृपया फसल का नाम और पत्तियों/तना के लक्षण बताएं।",
            "ambiguous_intent": "कृपया थोड़ा स्पष्ट लिखें — क्या आप मौसम, मंडी भाव, फसल रोग, खाद/सिंचाई या किसी सरकारी योजना के बारे में पूछ रहे हैं?",
        }
        return prompts.get(clarification_type, prompts["ambiguous_intent"])

    if language == "hi_en":
        prompts = {
            "weather_location": "Kripya apne shehar ya jile ka naam batayein, main aapko wahan ka sahi mausam bata dunga.",
            "forecast_location": "Aap kis shehar ya jile ka mausam forecast dekhna chahte hain?",
            "mandi_crop": "Kis fasal ka mandi bhav chahiye? (jaise Gehu, Dhan, Tamatar, Pyaj)",
            "mandi_location": "Kis mandi, jile ya rajya ka mandi bhav chahiye?",
            "disease_crop": "Yeh dikkat kis fasal mein hai? Fasal ka naam aur patton ke lakshan batayein.",
            "ambiguous_intent": "Kripya thoda vistaar se batayein — aap mausam, mandi bhav, fasal bimari, khad/sinchai ya kisi yojana ke baare mein pooch rahe hain?",
        }
        return prompts.get(clarification_type, prompts["ambiguous_intent"])

    if language == "kn":
        prompts = {
            "weather_location": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಊರು ಅಥವಾ ಜಿಲ್ಲೆಯ ಹೆಸರನ್ನು ತಿಳಿಸಿ, ನಾನು ಹವಾಮಾನ ಮಾಹಿತಿ ನೀಡುತ್ತೇನೆ.",
            "forecast_location": "ಯಾವ ಊರು ಅಥವಾ ಜಿಲ್ಲೆಯ ಹವಾಮಾನ ಮುನ್ಸೂಚನೆ ಬೇಕು?",
            "mandi_crop": "ಯಾವ ಬೆಳೆಯ ಮಂಡಿ ಬೆಲೆ ತಿಳಿಯಬೇಕು? (ಉದಾ: ಭತ್ತ, ರಾಗಿ, ಟೊಮೇಟೊ)",
            "mandi_location": "ಯಾವ ಮಂಡಿ ಅಥವಾ ಜಿಲ್ಲೆಯ ಬೆಲೆ ಬೇಕು? ದಯವಿಟ್ಟು ಸ್ಥಳ ತಿಳಿಸಿ.",
            "disease_crop": "ಈ ಸಮಸ್ಯೆ ಯಾವ ಬೆಳೆಯಲ್ಲಿದೆ? ಬೆಳೆಯ ಹೆಸರು ಮತ್ತು ಲಕ್ಷಣಗಳನ್ನು ತಿಳಿಸಿ.",
            "ambiguous_intent": "ದಯವಿಟ್ಟು ಸ್ಪಷ್ಟವಾಗಿ ತಿಳಿಸಿ — ಹವಾಮಾನ, ಮಂಡಿ ಬೆಲೆ, ಬೆಳೆ ರೋಗ ಅಥವಾ ಗೊಬ್ಬರದ ಬಗ್ಗೆ ಕೇಳುತ್ತಿದ್ದೀರಾ?",
        }
        return prompts.get(clarification_type, prompts["ambiguous_intent"])

    prompts = {
        "weather_location": "Which city or district would you like the current weather for?",
        "forecast_location": "Which city or district would you like the upcoming weather forecast for?",
        "mandi_crop": "Which crop or commodity would you like the mandi price for? (e.g., Wheat, Tomato, Onion)",
        "mandi_location": "Which mandi, district, or state should I check prices for?",
        "disease_crop": "Which crop is affected, and what symptoms do you see (e.g., yellow leaves, spots, insects)?",
        "ambiguous_intent": "Could you clarify a bit more — are you asking about weather, mandi prices, a crop pest/disease, fertilizer, or a government scheme?",
    }
    return prompts.get(clarification_type, prompts["ambiguous_intent"])
