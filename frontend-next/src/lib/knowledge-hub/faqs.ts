import { SOIL_HEALTH_GUIDE_I18N } from "@/lib/soil-health-guide-i18n";
import { KHET_DIARY_GUIDE_I18N } from "@/lib/khet-diary-guide-i18n";
import type { FaqItem } from "./types";

const REUSED_WEATHER_FAQS: FaqItem[] = [
  {
    id: "faq-weather-spray",
    category: "soil-weather",
    question: {
      en: "What is the best time for foliar spraying and sprinkler irrigation?",
      hi: "कीटनाशक छिड़काव और फव्वारा सिंचाई का सही समय क्या है?",
      kn: "ಸಿಂಪಡಣೆ ನೀರಾವರಿಗೆ ಸೂಕ್ತ ಸಮಯ ಯಾವುದು?",
    },
    answer: {
      en: "Early morning or late afternoon when wind speeds are under 10 km/h and evaporative loss is lowest.",
      hi: "सुबह जल्दी या शाम के समय, जब हवा की गति धीमी हो और धूप तेज न हो।",
      kn: "ಗಾಳಿಯ ವೇಗ ಕಡಿಮೆಯಿರುವ ಮುಂಜಾನೆ ಅಥವಾ ಸಂಜೆಯ ವೇಳೆ ನೀರು ಹಾಯಿಸುವುದು ಉತ್ತಮ.",
    },
    relatedGuideSlug: "weather-intelligence",
    tags: ["weather", "spray", "irrigation", "wind", "mausam"],
  },
  {
    id: "faq-weather-urea",
    category: "soil-weather",
    question: {
      en: "Should nitrogen/urea fertilizers be applied right after heavy rainfall?",
      hi: "क्या बारिश के तुरंत बाद यूरिया खाद डालनी चाहिए?",
      kn: "ಮಳೆಯ ತಕ್ಷಣವೇ ಯೂರಿಯಾ ಗೊಬ್ಬರ ಹಾಕಬಹುದೇ?",
    },
    answer: {
      en: "No. Soluble nitrogen dissolves and leaches into deep groundwater or drains off the plot surface with excess water.",
      hi: "नहीं, भारी बारिश में यूरिया पानी में घुलकर बह जाता है और पौधे इसे सोख नहीं पाते।",
      kn: "ಇಲ್ಲ, ಭಾರೀ ಮಳೆಯ ಸಮಯದಲ್ಲಿ ಯೂರಿಯಾ ಹಾಕಿದರೆ ಅದು ನೀರಿನಲ್ಲಿ ಕರಗಿ ಹರಿದು ವ್ಯರ್ಥವಾಗುತ್ತದೆ.",
    },
    relatedGuideSlug: "weather-intelligence",
    tags: ["weather", "urea", "rain", "fertilizer", "mausam"],
  },
  {
    id: "faq-weather-wind",
    category: "soil-weather",
    question: {
      en: "Why is wind speed and direction critical for spraying?",
      hi: "दवा छिड़काव में हवा की गति क्यों महत्वपूर्ण है?",
      kn: "ಗಾಳಿಯ ವೇಗ ಮತ್ತು ದಿಕ್ಕು ತಿಳಿಯುವುದು ಏಕೆ ಮುಖ್ಯ?",
    },
    answer: {
      en: "High wind speeds cause pesticide drift, contaminating adjacent crops and reducing chemical coverage on the target pests.",
      hi: "तेज हवा में दवा उड़कर दूसरे खेतों में चली जाती है और कीटों पर सही असर नहीं हो पाता।",
      kn: "ವೇಗವಾಗಿ ಗಾಳಿ ಬೀಸುವಾಗ ಕೀಟನಾಶಕ ಸಿಂಪಡಿಸಬಾರದು, ಔಷಧ ಪಕ್ಕದ ಜಮೀನಿಗೆ ಹಾರಿ ವ್ಯರ್ಥವಾಗುತ್ತದೆ.",
    },
    relatedGuideSlug: "weather-intelligence",
    tags: ["wind", "pesticide", "drift", "spray"],
  },
];

const REUSED_SOIL_FAQS: FaqItem[] = SOIL_HEALTH_GUIDE_I18N.en.faqs.map((item, idx) => ({
  id: `faq-soil-${idx + 1}`,
  category: "soil-weather" as const,
  question: {
    en: item.q.replace(/^Q\d+\.\s*/, ""),
    hi: (SOIL_HEALTH_GUIDE_I18N.hi.faqs[idx]?.q || item.q).replace(/^प्र\d+\.\s*/, ""),
    kn: (SOIL_HEALTH_GUIDE_I18N.kn.faqs[idx]?.q || item.q).replace(/^ಪ್ರ\d+\.\s*/, ""),
  },
  answer: {
    en: item.a,
    hi: SOIL_HEALTH_GUIDE_I18N.hi.faqs[idx]?.a || item.a,
    kn: SOIL_HEALTH_GUIDE_I18N.kn.faqs[idx]?.a || item.a,
  },
  relatedGuideSlug: "soil-health",
  sourceNote: "Reused from soil-health-guide-i18n.ts",
  tags: ["soil", "npk", "ph", "organic carbon", "kvk", "mitti"],
}));

const REUSED_DIARY_FAQS: FaqItem[] = [
  {
    id: "faq-diary-entries",
    category: "records-account",
    question: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[0].q.replace(/^Q\d+\.\s*/, ""),
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[0].q.replace(/^प्र\d+\.\s*/, ""),
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[0].q.replace(/^ಪ್ರ\d+\.\s*/, ""),
    },
    answer: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[0].a,
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[0].a,
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[0].a,
    },
    relatedGuideSlug: "khet-diary",
    sourceNote: "Reused from khet-diary-guide-i18n.ts",
    tags: ["khet diary", "expenses", "ledger"],
  },
  {
    id: "faq-diary-reports",
    category: "records-account",
    question: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[1].q.replace(/^Q\d+\.\s*/, ""),
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[1].q.replace(/^प्र\d+\.\s*/, ""),
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[1].q.replace(/^ಪ್ರ\d+\.\s*/, ""),
    },
    answer: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[1].a,
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[1].a,
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[1].a,
    },
    relatedGuideSlug: "khet-diary",
    sourceNote: "Reused from khet-diary-guide-i18n.ts",
    tags: ["reports", "print", "khet diary"],
  },
  {
    id: "faq-diary-kcc",
    category: "records-account",
    question: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[2].q.replace(/^Q\d+\.\s*/, ""),
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[2].q.replace(/^प्र\d+\.\s*/, ""),
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[2].q.replace(/^ಪ್ರ\d+\.\s*/, ""),
    },
    answer: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[2].a,
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[2].a,
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[2].a,
    },
    relatedGuideSlug: "khet-diary",
    sourceNote: "Reused from khet-diary-guide-i18n.ts",
    tags: ["kcc", "loan", "bank", "khet diary"],
  },
  {
    id: "faq-diary-profit",
    category: "records-account",
    question: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[4].q.replace(/^Q\d+\.\s*/, ""),
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[4].q.replace(/^प्र\d+\.\s*/, ""),
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[4].q.replace(/^ಪ್ರ\d+\.\s*/, ""),
    },
    answer: {
      en: KHET_DIARY_GUIDE_I18N.en.faqs[4].a,
      hi: KHET_DIARY_GUIDE_I18N.hi.faqs[4].a,
      kn: KHET_DIARY_GUIDE_I18N.kn.faqs[4].a,
    },
    relatedGuideSlug: "khet-diary",
    sourceNote: "Reused from khet-diary-guide-i18n.ts",
    tags: ["profit", "acre", "khet diary"],
  },
];

const PLATFORM_FAQS: FaqItem[] = [
  // Getting Started & Language
  {
    id: "faq-start-guest",
    category: "getting-started",
    question: {
      en: "Can I use KisaanBuddy without creating an account?",
      hi: "क्या मैं बिना खाता बनाए KisaanBuddy का उपयोग कर सकता हूँ?",
      kn: "ಖಾತೆ ತೆರೆಯದೆಯೇ ನಾನು KisaanBuddy ಬಳಸಬಹುದೇ?",
    },
    answer: {
      en: "Yes. Public tools including Mandi Prices, Weather, Farm Marketplace, AgriLabour browsing, Government Schemes, Crop Doctor, Soil Health calculator, and this Knowledge Hub work in guest mode. Personal routes like Dashboard, My Farm Profile, Reports, and permanent Khet Diary saving require signing in.",
      hi: "हाँ। मंडी भाव, मौसम, मार्केटप्लेस, AgriLabour ब्राउज़िंग, सरकारी योजनाएं, फसल डॉक्टर, मिट्टी स्वास्थ्य और नॉलेज हब बिना लॉगिन के चलते हैं। डैशबोर्ड, मेरा खेत प्रोफ़ाइल, रिपोर्ट्स और स्थायी खेत डायरी के लिए लॉगिन आवश्यक है।",
      kn: "ಹೌದು. ಮಂಡಿ ದರಗಳು, ಹವಾಮಾನ, ಮಾರುಕಟ್ಟೆ, ಯೋಜನೆಗಳು ಮತ್ತು ಜ್ಞಾನ ಕೇಂದ್ರವನ್ನು ಲಾಗಿನ್ ಇಲ್ಲದೆಯೇ ಬಳಸಬಹುದು.",
    },
    relatedGuideSlug: "account-dashboard",
    tags: ["guest", "account", "login", "getting started"],
  },
  {
    id: "faq-start-language",
    category: "getting-started",
    question: {
      en: "How do I change the language to Hindi, Kannada, or another Indian language?",
      hi: "मैं भाषा को हिन्दी, कन्नड़ या किसी अन्य भारतीय भाषा में कैसे बदलूं?",
      kn: "ಭಾಷೆಯನ್ನು ಕನ್ನಡ, ಹಿಂದಿ ಅಥವಾ ಇತರ ಭಾಷೆಗೆ ಹೇಗೆ ಬದಲಾಯಿಸುವುದು?",
    },
    answer: {
      en: "Tap the Globe language button in the top header, mobile drawer, or footer—or visit /settings when signed in—to choose from 11 Indian languages plus Hinglish. Language selection applies to your current browsing session.",
      hi: "ऊपरी हेडर, मोबाइल मेन्यू या फुटर में बने ग्लोब भाषा बटन पर क्लिक करें। आप 11 भारतीय भाषाओं और हिंग्लिश में से चुन सकते हैं।",
      kn: "ಮೇಲಿನ ಹೆಡರ್, ಮೊಬೈಲ್ ಮೆನು ಅಥವಾ ಫುಟರ್‌ನಲ್ಲಿರುವ ಭಾಷೆ ಬಟನ್ ಒತ್ತಿ 11 ಭಾರತೀಯ ಭಾಷೆಗಳಲ್ಲಿ ಒಂದನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
    },
    relatedGuideSlug: "language-settings",
    tags: ["language", "hindi", "kannada", "settings"],
  },
  {
    id: "faq-start-free",
    category: "getting-started",
    question: {
      en: "Is KisaanBuddy free for Indian farmers and agricultural workers?",
      hi: "क्या KisaanBuddy भारतीय किसानों और कृषि श्रमिकों के लिए निशुल्क है?",
    },
    answer: {
      en: "Yes. Checking mandi rates, browsing marketplace listings, registering on AgriLabour, using Knowledge Hub guides, and screening government schemes are free to use.",
      hi: "हाँ। मंडी भाव देखना, मार्केटप्लेस ब्राउज़ करना, AgriLabour पंजीकरण, नॉलेज हब गाइड और योजना खोज सभी किसानों के लिए निशुल्क हैं।",
    },
    tags: ["free", "pricing", "farmers"],
  },
  {
    id: "faq-start-low-network",
    category: "getting-started",
    question: {
      en: "What happens if my mobile internet drops while using KisaanBuddy?",
      hi: "अगर KisaanBuddy उपयोग करते समय मोबाइल इंटरनेट बंद हो जाए तो क्या होगा?",
    },
    answer: {
      en: "Public pages stay lightweight and honest: live weather, mandi prices, and AI tools never display fake cached figures as live data. If an upstream server is unreachable, KisaanBuddy reports the offline status clearly.",
      hi: "नेटवर्क बंद होने पर KisaanBuddy कभी नकली भाव, मौसम या AI उत्तर नहीं दिखाता; इसके बजाय साफ़ तौर पर सर्वर अनुपलब्ध होने की सूचना देता है।",
    },
    tags: ["offline", "slow network", "rural", "2g", "3g"],
  },
  {
    id: "faq-location-gps",
    category: "soil-weather",
    question: {
      en: "Do I have to turn on phone GPS to check weather or marketplace listings?",
      hi: "क्या मौसम या मार्केटप्लेस देखने के लिए फोन का GPS चालू करना अनिवार्य है?",
    },
    answer: {
      en: "No. Both Weather Intelligence on Crop Advisory (/crop-predictor) and Farm Marketplace (/marketplace) allow manual town, district, and state selection whenever browser GPS permission is denied or unavailable.",
      hi: "नहीं। फ़सल सलाह (/crop-predictor) के मौसम अनुभाग और मार्केटप्लेस (/marketplace) दोनों में आप GPS के बिना भी हाथ से अपना राज्य, जिला या शहर चुन सकते हैं।",
    },
    relatedGuideSlug: "weather-intelligence",
    tags: ["gps", "location", "permission", "weather", "marketplace"],
  },
  {
    id: "faq-start-darkmode",
    category: "getting-started",
    question: {
      en: "How do I switch between Light and Dark mode for outdoor sunlight or night reading?",
      hi: "धूप में या रात में पढ़ने के लिए लाइट और डार्क मोड कैसे बदलें?",
    },
    answer: {
      en: "Tap the Sun/Moon Theme Toggle icon in the header or mobile drawer. Light mode is designed for bright outdoor field readability, while Dark mode reduces glare at night.",
      hi: "हेडर या मोबाइल मेन्यू में बने सूर्य/चांद बटन से लाइट या डार्क मोड चुनें। खेत की तेज धूप में लाइट मोड और रात में डार्क मोड आरामदायक रहता है।",
    },
    relatedGuideSlug: "language-settings",
    tags: ["dark mode", "light mode", "theme", "contrast"],
  },

  // Mandi & Marketplace
  {
    id: "faq-mandi-modal",
    category: "mandi-markets",
    question: {
      en: "What is the difference between Minimum, Modal, and Maximum mandi prices?",
      hi: "मंडी भाव में न्यूनतम, मॉडल और अधिकतम कीमत में क्या अंतर है?",
      kn: "ಮಂಡಿ ಬೆಲೆಯಲ್ಲಿ ಕನಿಷ್ಠ, ಮಾದರಿ ಮತ್ತು ಗರಿಷ್ಠ ದರಗಳ ನಡುವಿನ ವ್ಯತ್ಯಾಸವೇನು?",
    },
    answer: {
      en: "Minimum is the lowest auction rate recorded (usually lower-grade or high-moisture lots), Maximum is the highest rate for top-grade produce, and Modal Price is the rate at which the largest quantity traded—making Modal Price the best everyday benchmark.",
      hi: "न्यूनतम भाव सबसे कम गुणवत्ता या अधिक नमी वाली उपज का होता है, अधिकतम भाव सर्वोत्तम गुणवत्ता का, और मॉडल भाव वह दर होती है जिस पर मंडी में सबसे अधिक माल बिका हो।",
    },
    relatedGuideSlug: "mandi-prices",
    tags: ["mandi", "modal price", "apmc", "quintal", "mandi bhav"],
  },
  {
    id: "faq-mandi-units",
    category: "mandi-markets",
    question: {
      en: "Are Mandi rates listed per kilogram or per quintal?",
      hi: "क्या मंडी भाव प्रति किलोग्राम में होते हैं या प्रति क्विंटल में?",
    },
    answer: {
      en: "Standard Indian APMC mandi rates are shown per quintal (1 quintal = 100 kilograms). Divide the per-quintal rate by 100 to calculate the approximate per-kg rate.",
      hi: "मानक भारतीय मंडी भाव प्रति क्विंटल (1 क्विंटल = 100 किलोग्राम) में दिखाए जाते हैं। प्रति किलो दर जानने के लिए क्विंटल भाव को 100 से भाग दें।",
    },
    relatedGuideSlug: "mandi-prices",
    tags: ["quintal", "kg", "unit", "mandi bhav"],
  },
  {
    id: "faq-mandi-unavailable",
    category: "mandi-markets",
    question: {
      en: "Why do some crops or mandis show 'official records unavailable'?",
      hi: "कुछ फसलों या मंडियों में 'आधिकारिक रिकॉर्ड उपलब्ध नहीं' क्यों दिखता है?",
    },
    answer: {
      en: "Under KisaanBuddy's Reality-First standard, we never fabricate or estimate missing APMC prices. If an official AGMARKNET/eNAM feed has no record for a date or market (for instance on mandi holidays), KisaanBuddy states that the data is unavailable.",
      hi: "KisaanBuddy की Reality-First नीति के तहत हम छूटे हुए मंडी भाव अनुमान से नहीं बनाते। यदि मंडी अवकाश या डेटा न आने के कारण आधिकारिक रिकॉर्ड उपलब्ध नहीं है, तो सिस्टम साफ़ तौर पर यही बताता है।",
    },
    relatedGuideSlug: "mandi-prices",
    tags: ["mandi", "unavailable", "reality-first", "agmarknet"],
  },
  {
    id: "faq-mandi-msp",
    category: "mandi-markets",
    question: {
      en: "How do I compare market rates with Government MSP?",
      hi: "मैं बाजार के भाव की तुलना सरकारी MSP (न्यूनतम समर्थन मूल्य) से कैसे करूँ?",
    },
    answer: {
      en: "Open /mandi and switch to the MSP Centres tab to view statutory MSP benchmarks and procurement centre information alongside market arrivals.",
      hi: "/mandi खोलें और 'MSP केंद्र' टैब चुनें, जहाँ सरकारी न्यूनतम समर्थन मूल्य और खरीद केंद्रों की जानकारी देखी जा सकती है।",
    },
    relatedGuideSlug: "mandi-prices",
    tags: ["msp", "mandi", "procurement"],
  },
  {
    id: "faq-mandi-alerts",
    category: "mandi-markets",
    question: {
      en: "How do Mandi target price alerts work?",
      hi: "मंडी लक्ष्य भाव अलर्ट कैसे काम करते हैं?",
    },
    answer: {
      en: "In /mandi, signed-in farmers can configure a target modal price for a crop and market watchlist to track when official reported prices reach their threshold.",
      hi: "/mandi में लॉगिन किए हुए किसान किसी फसल के लिए लक्ष्य भाव अलर्ट सेट कर सकते हैं ताकि आधिकारिक भाव लक्ष्य तक पहुंचने पर जानकारी मिल सके।",
    },
    relatedGuideSlug: "mandi-prices",
    tags: ["mandi", "price alert", "watchlist"],
  },
  {
    id: "faq-market-catalog-vs-listing",
    category: "mandi-markets",
    question: {
      en: "What is the difference between a Reference Catalogue machine and a live Seller Listing?",
      hi: "रेफरेंस कैटलॉग मशीन और लाइव विक्रेता लिस्टिंग में क्या अंतर है?",
    },
    answer: {
      en: "Reference Catalogue items document verified manufacturer specifications (such as tractor HP or rotavator width) for comparison. Live Seller Listings represent real inventory posted by identified farmers or equipment dealers for rent or sale.",
      hi: "रेफरेंस कैटलॉग में केवल कंपनी द्वारा दिए गए तकनीकी विनिर्देश (जैसे ट्रैक्टर HP या रोटावेटर चौड़ाई) तुलना के लिए होते हैं। लाइव विक्रेता लिस्टिंग में असली किसान या डीलर की बिक्री/किराया उपलब्धता होती है।",
    },
    relatedGuideSlug: "farm-marketplace",
    tags: ["marketplace", "reference catalog", "tractor", "tractor rent", "dealer"],
  },
  {
    id: "faq-market-payment",
    category: "mandi-markets",
    question: {
      en: "Does KisaanBuddy process online payments for tractors or produce?",
      hi: "क्या KisaanBuddy ट्रैक्टर या उपज खरीदने-बेचने के लिए ऑनलाइन पेमेंट लेता है?",
    },
    answer: {
      en: "No. KisaanBuddy does not run simulated transactions or online marketplace checkout. Farmers and buyers contact verified dealers or sellers directly by phone, WhatsApp, or trade inquiry.",
      hi: "नहीं। KisaanBuddy पर कोई नकली लेन-देन या ऑनलाइन पेमेंट गेटवे नहीं है। किसान और खरीदार सीधे फोन, व्हाट्सएप या पूछताछ के माध्यम से संपर्क करते हैं।",
    },
    relatedGuideSlug: "farm-marketplace",
    tags: ["marketplace", "payment", "inquiry"],
  },
  {
    id: "faq-market-safety",
    category: "mandi-markets",
    question: {
      en: "What safety checks should I follow before renting or buying equipment from Marketplace?",
      hi: "मार्केटप्लेस से मशीनरी किराए पर लेने या खरीदने से पहले क्या सावधानी बरतें?",
    },
    answer: {
      en: "Inspect the tractor or implement in person, verify RC/ownership documents for second-hand machinery, confirm fuel/operator terms for rentals, and never send advance UPI payments to unverified callers.",
      hi: "मशीन की प्रत्यक्ष जांच करें, पुराने ट्रैक्टर के कागज़ देखें, किराए पर ऑपरेटर व डीजल शर्तें तय करें और बिना जांच किसी अनजान को अग्रिम पैसा न भेजें।",
    },
    relatedGuideSlug: "farm-marketplace",
    tags: ["marketplace", "safety", "fraud prevention", "tractor rent"],
  },

  // Worker Connect & Govt Schemes
  {
    id: "faq-worker-register",
    category: "labour-schemes",
    question: {
      en: "How can an agricultural worker or crew register on AgriLabour?",
      hi: "कृषि श्रमिक या कटाई टीम AgriLabour पर पंजीकरण कैसे करें?",
      kn: "ಕೃಷಿ ಕಾರ್ಮಿಕರು AgriLabour ನಲ್ಲಿ ನೋಂದಾಯಿಸುವುದು ಹೇಗೆ?",
    },
    answer: {
      en: "Visit /worker-connect and open the Worker Registration tab (/worker-connect?tab=worker_portal). Select your agricultural skills (e.g., harvesting, transplanting, weeding), enter your district and contact details, and submit.",
      hi: "/worker-connect खोलें और 'श्रमिक पोर्टल' (/worker-connect?tab=worker_portal) पर जाएं। अपना कार्य कौशल (जैसे कटाई, रोपाई, निराई), जिला और संपर्क जानकारी दर्ज करें।",
    },
    relatedGuideSlug: "worker-connect",
    tags: ["worker", "agrilabour", "registration", "jobs", "mazdoor"],
  },
  {
    id: "faq-worker-wages",
    category: "labour-schemes",
    question: {
      en: "Where do AgriLabour wage benchmarks come from?",
      hi: "AgriLabour में दिखाई जाने वाली मजदूरी दरें कहाँ से आती हैं?",
    },
    answer: {
      en: "The Wage Benchmarks tab displays official state reference wage benchmarks for agricultural tasks. Final wages are negotiated directly between the farmer and worker or crew.",
      hi: "मजदूरी दरें टैब में राज्यों के आधिकारिक संदर्भ मानक दिखाए जाते हैं। वास्तविक मजदूरी किसान और श्रमिक की आपसी सहमति से तय होती है।",
    },
    relatedGuideSlug: "worker-connect",
    tags: ["wages", "worker", "agrilabour", "mazdoor"],
  },
  {
    id: "faq-worker-safety",
    category: "labour-schemes",
    question: {
      en: "Does KisaanBuddy deduct commission from farm workers' wages?",
      hi: "क्या KisaanBuddy कृषि श्रमिकों की मजदूरी से कोई कमीशन काटता है?",
    },
    answer: {
      en: "No. KisaanBuddy connects farmers and workers directly with zero brokerage or wage commission. Payment terms are settled directly between the employer and worker.",
      hi: "नहीं। KisaanBuddy किसानों और श्रमिकों को बिना किसी कमीशन या दलाली के सीधे जोड़ता है।",
    },
    relatedGuideSlug: "worker-connect",
    tags: ["worker", "commission", "mazdoor"],
  },
  {
    id: "faq-schemes-apply",
    category: "labour-schemes",
    question: {
      en: "Can I submit PM-KISAN or subsidy forms directly inside KisaanBuddy?",
      hi: "क्या मैं पीएम-किसान या सब्सिडी फॉर्म सीधे KisaanBuddy के अंदर जमा कर सकता हूँ?",
    },
    answer: {
      en: "No. KisaanBuddy helps you check eligibility criteria and prepare required documents, then provides links to official government portals (such as pmkisan.gov.in or pmfby.gov.in) or advises visiting your nearest CSC.",
      hi: "नहीं। KisaanBuddy आपको पात्रता जांचने और दस्तावेज़ तैयार करने में मदद करता है, और आवेदन के लिए आधिकारिक सरकारी पोर्टल या नजदीकी CSC केंद्र का मार्गदर्शन देता है।",
    },
    relatedGuideSlug: "government-schemes",
    tags: ["schemes", "pm-kisan", "pmfby", "csc"],
  },
  {
    id: "faq-schemes-pmkisan",
    category: "labour-schemes",
    question: {
      en: "Why is e-KYC mandatory for PM-KISAN instalments?",
      hi: "पीएम-किसान की किस्त के लिए e-KYC क्यों ज़रूरी है?",
    },
    answer: {
      en: "Under PM-KISAN guidelines, e-KYC and Aadhaar seeding with your bank account are required to verify beneficiary identity before Direct Benefit Transfer (DBT) instalments are released.",
      hi: "पीएम-किसान नियमों के अनुसार, DBT किस्त जारी होने से पहले लाभार्थी की पहचान के लिए e-KYC और बैंक खाते से आधार लिंकिंग अनिवार्य है।",
    },
    relatedGuideSlug: "government-schemes",
    tags: ["pm-kisan", "ekyc", "dbt"],
  },
  {
    id: "faq-schemes-pmfby",
    category: "labour-schemes",
    question: {
      en: "When should farmers enroll in PMFBY crop insurance?",
      hi: "किसानों को PMFBY फसल बीमा के लिए कब नामांकन कराना चाहिए?",
    },
    answer: {
      en: "Enrol before the seasonal cut-off dates notified by your state (typically July for Kharif crops and December for Rabi crops) via your bank, CSC, or pmfby.gov.in.",
      hi: "अपने राज्य द्वारा अधिसूचित अंतिम तिथि (आमतौर पर खरीफ के लिए जुलाई और रबी के लिए दिसंबर) से पहले बैंक, CSC या pmfby.gov.in पर नामांकन कराएं।",
    },
    relatedGuideSlug: "government-schemes",
    tags: ["pmfby", "crop insurance", "fasal bima"],
  },

  // Crop Doctor, AI Advisor, Crop Rec, Satellite
  {
    id: "faq-doctor-offline",
    category: "crop-care",
    question: {
      en: "What happens if Crop Doctor cannot reach the vision backend?",
      hi: "यदि फसल डॉक्टर का विज़न सर्वर उपलब्ध न हो तो क्या होता है?",
    },
    answer: {
      en: "If you upload a leaf photo while the backend vision service is offline, Crop Doctor returns a clear unavailability notice (503) instead of faking an AI diagnosis. Text-only queries use the ICAR knowledge base and are explicitly labeled as 'uncertain'.",
      hi: "यदि पत्ती की फोटो अपलोड करते समय विज़न सर्वर बंद हो, तो फसल डॉक्टर नकली AI परिणाम देने के बजाय साफ़ तौर पर सर्वर अनुपलब्ध बताता है। बिना फोटो के टेक्स्ट खोज केवल ICAR संदर्भ के रूप में 'अनिश्चित' लेबल के साथ दिखती है।",
    },
    relatedGuideSlug: "crop-doctor",
    tags: ["crop doctor", "offline", "icar", "disease", "fasal"],
  },
  {
    id: "faq-doctor-photo",
    category: "crop-care",
    question: {
      en: "How should I photograph a diseased leaf for Crop Doctor?",
      hi: "फसल डॉक्टर के लिए पत्ती की फोटो कैसे खींचनी चाहिए?",
    },
    answer: {
      en: "Take a close-up photo in bright natural daylight focusing on a single affected leaf against a plain background, avoiding heavy shadows or camera blur.",
      hi: "दिन की साफ़ रोशनी में एक प्रभावित पत्ती की नजदीकी और साफ़ फोटो लें; तेज परछाई या धुंधलेपन से बचें।",
    },
    relatedGuideSlug: "crop-doctor",
    tags: ["photo", "leaf", "disease"],
  },
  {
    id: "faq-doctor-phi",
    category: "crop-care",
    question: {
      en: "What does Pre-Harvest Interval (PHI) mean in Crop Doctor treatment tabs?",
      hi: "फसल डॉक्टर के उपचार टैब में PHI (कटाई पूर्व अंतराल) का क्या अर्थ है?",
    },
    answer: {
      en: "PHI is the minimum number of days you must wait after spraying a crop protection chemical before harvesting produce safely. Never harvest early after spraying.",
      hi: "PHI वह न्यूनतम दिनों की संख्या है जो दवा छिड़काव के बाद सुरक्षित फसल कटाई से पहले रुकना ज़रूरी होता है।",
    },
    relatedGuideSlug: "crop-doctor",
    tags: ["phi", "cibrc", "spray safety"],
  },
  {
    id: "faq-rec-accuracy",
    category: "crop-care",
    question: {
      en: "Should I rely solely on Crop Recommendation without checking local seed and water availability?",
      hi: "क्या केवल फसल सलाह देखकर बिना पानी व बीज जांचे बुवाई कर देनी चाहिए?",
    },
    answer: {
      en: "No. Crop Recommendation provides data-driven suitability suggestions based on your soil NPK, pH, and weather inputs, but you should always confirm irrigation capacity, certified seed stock, and mandi demand with your local KVK.",
      hi: "नहीं। फसल सलाह आपकी मिट्टी और मौसम इनपुट पर आधारित मार्गदर्शन देती है; बुवाई से पहले सिंचाई, प्रमाणित बीज और स्थानीय मंडी मांग की पुष्टि KVK से अवश्य करें।",
    },
    relatedGuideSlug: "crop-recommendation",
    tags: ["crop recommendation", "crop predictor", "fasal"],
  },
  {
    id: "faq-ai-offline",
    category: "crop-care",
    question: {
      en: "Why does AI Farm Advisor sometimes say the live advisor server cannot be reached?",
      hi: "AI कृषि सलाहकार कभी-कभी सर्वर उपलब्ध न होने की सूचना क्यों देता है?",
    },
    answer: {
      en: "Live conversational answers require the backend Gemini/Sarvam providers to be active. When unreachable, KisaanBuddy informs you honestly rather than generating misleading offline replies.",
      hi: "लाइव बातचीत उत्तर बैकएंड Gemini/Sarvam सेवा पर चलते हैं। सर्वर न जुड़ने पर सिस्टम नकली जवाब देने के बजाय साफ़ सूचना देता है।",
    },
    relatedGuideSlug: "ai-advisor",
    tags: ["ai advisor", "chatbot", "voice", "offline"],
  },
  {
    id: "faq-sat-clouds",
    category: "soil-weather",
    question: {
      en: "Why can Satellite NDVI fail or look missing during heavy monsoon clouds?",
      hi: "मानसून के घने बादलों में सैटेलाइट NDVI डेटा क्यों नहीं दिखता?",
    },
    answer: {
      en: "Sentinel-2 optical sensors cannot see green vegetation through dense cloud cover. When clouds block a pass or STAC services are busy, KisaanBuddy reports unavailable rather than inventing values.",
      hi: "Sentinel-2 ऑप्टिकल सेंसर घने बादलों के आर-पार नहीं देख सकता। बादल होने या सेवा बंद होने पर KisaanBuddy नकली आंकड़े नहीं बनाता।",
    },
    relatedGuideSlug: "satellite-monitoring",
    tags: ["satellite", "ndvi", "clouds", "sentinel"],
  },
  {
    id: "faq-sat-scouting",
    category: "soil-weather",
    question: {
      en: "Can Satellite Monitoring diagnose which pest is attacking my field?",
      hi: "क्या उपग्रह निगरानी से पता चलता है कि खेत में कौन सा कीट लगा है?",
    },
    answer: {
      en: "No. NDVI and NDWI highlight patches with lower canopy vigor or moisture stress, but you must inspect the field in person or use Crop Doctor / KVK scouting to identify the exact pest or nutrient issue.",
      hi: "नहीं। NDVI/NDWI केवल कमजोर हरियाली या नमी तनाव का क्षेत्र दिखाते हैं; कीट या पोषक तत्व की पहचान खेत देखकर या KVK/फसल डॉक्टर से होती है।",
    },
    relatedGuideSlug: "satellite-monitoring",
    tags: ["satellite", "ndvi", "pest", "scouting"],
  },

  // Account, Diary, Unavailable Hardware
  {
    id: "faq-diary-guest",
    category: "records-account",
    question: {
      en: "Why do I see 'Sample Demonstration' rows in Khet Diary before signing in?",
      hi: "लॉगिन से पहले खेत डायरी में 'Sample Demonstration' प्रविष्टियां क्यों दिखती हैं?",
    },
    answer: {
      en: "Guest mode shows clearly labeled demonstration rows so you can preview how income, expenses, and activities are organized. Sign in to save real personal records to your account.",
      hi: "अतिथि मोड में आपको प्रारूप समझाने के लिए स्पष्ट लेबल वाले उदाहरण दिखते हैं। अपने असली खेत के खर्च और आय सहेजने के लिए लॉगिन करें।",
    },
    relatedGuideSlug: "khet-diary",
    tags: ["khet diary", "guest", "demo"],
  },
  {
    id: "faq-account-login",
    category: "records-account",
    question: {
      en: "Why do /dashboard, /profile, /crops, and /settings redirect to /login?",
      hi: "/dashboard, /profile, /crops और /settings लॉगिन पेज पर क्यों ले जाते हैं?",
    },
    answer: {
      en: "These routes hold private farmer profile, field plot, and ledger records protected by AuthGate. Signing in ensures your personal farm data is never exposed to public visitors.",
      hi: "इन पेजों में आपका निजी खेत और हिसाब डेटा होता है, जिसे `AuthGate` सुरक्षित रखता है ताकि बिना लॉगिन कोई आपका डेटा न देख सके।",
    },
    relatedGuideSlug: "account-dashboard",
    tags: ["login", "auth", "dashboard", "profile"],
  },
  {
    id: "faq-account-privacy",
    category: "records-account",
    question: {
      en: "Does Knowledge Hub tutorial progress or bookmarking upload my personal data?",
      hi: "क्या नॉलेज हब में ट्यूटोरियल प्रगति या बुकमार्क मेरा निजी डेटा सर्वर पर भेजते हैं?",
    },
    answer: {
      en: "No. Your completed guides, tutorial step position, and bookmarked guides are stored only in your own browser's localStorage and can be reset anytime.",
      hi: "नहीं। आपकी ट्यूटोरियल प्रगति और बुकमार्क केवल आपके ब्राउज़र के `localStorage` में सहेजे जाते हैं और कभी भी रीसेट किए जा सकते हैं।",
    },
    relatedGuideSlug: "language-settings",
    tags: ["privacy", "progress", "localstorage", "bookmarks"],
  },
  {
    id: "faq-iot-hardware",
    category: "soil-weather",
    question: {
      en: "Can I control farm irrigation valves from KisaanBuddy without hardware?",
      hi: "क्या बिना हार्डवेयर के KisaanBuddy से खेत के सिंचाई वाल्व चलाए जा सकते हैं?",
    },
    answer: {
      en: "No. Automated irrigation valve control is currently unavailable for general web users and requires physically installed, paired ESP32 gateway hardware.",
      hi: "नहीं। सामान्य वेब उपयोगकर्ताओं के लिए स्वचालित सिंचाई वाल्व नियंत्रण अभी उपलब्ध नहीं है; इसके लिए खेत में जुड़ा हुआ ESP32 हार्डवेयर आवश्यक होता है।",
    },
    relatedGuideSlug: "automated-iot-valve-control",
    tags: ["iot", "valve", "soil monitor", "unavailable"],
  },
];

export const ALL_FAQS: FaqItem[] = [
  ...PLATFORM_FAQS,
  ...REUSED_WEATHER_FAQS,
  ...REUSED_SOIL_FAQS,
  ...REUSED_DIARY_FAQS,
];
