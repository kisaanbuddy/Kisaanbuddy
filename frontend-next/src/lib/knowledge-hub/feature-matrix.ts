import type { FeatureStatus, LocalizedList, LocalizedText } from "./types";

export type FeatureId =
  | "mandi-prices"
  | "weather-intelligence"
  | "farm-marketplace"
  | "worker-connect"
  | "government-schemes"
  | "khet-diary"
  | "soil-health"
  | "satellite-monitoring"
  | "crop-doctor"
  | "crop-recommendation"
  | "ai-advisor"
  | "account-dashboard"
  | "language-settings"
  | "automated-iot-valve-control";

export interface FeatureCoverageEntry {
  id: FeatureId;
  name: LocalizedText;
  route: string;
  secondaryRoutes?: string[];
  guideSlug: string;
  status: FeatureStatus;
  authRequired: "none" | "optional-for-save" | "required";
  roles: Array<"farmer" | "worker" | "buyer-seller" | "guest">;
  prerequisites: LocalizedList;
  dependencies: string[];
  workflowSummary: LocalizedText;
  statusNote: LocalizedText;
}

/**
 * Single authoritative source of truth for KisaanBuddy feature coverage,
 * authentication gates, prerequisites, and availability states.
 * Audited directly against frontend-next/src/app/* and backend/*.
 */
export const FEATURE_COVERAGE_MATRIX: Record<FeatureId, FeatureCoverageEntry> = {
  "mandi-prices": {
    id: "mandi-prices",
    name: {
      en: "Mandi Prices & MSP Benchmarks",
      hi: "मंडी भाव और MSP जानकारी",
      kn: "ಮಂಡಿ ದರಗಳು ಮತ್ತು MSP ಮಾಹಿತಿ",
    },
    route: "/mandi",
    guideSlug: "mandi-prices",
    status: "operational",
    authRequired: "optional-for-save",
    roles: ["farmer", "buyer-seller", "guest"],
    prerequisites: {
      en: ["Internet connection for live APMC/eNAM rates; state or crop name"],
      hi: ["लाइव APMC/eNAM भाव देखने के लिए इंटरनेट; राज्य या फसल का नाम"],
      kn: ["ಲೈವ್ APMC/eNAM ದರಗಳಿಗೆ ಇಂಟರ್ನೆಟ್; ರಾಜ್ಯ ಅಥವಾ ಬೆಳೆಯ ಹೆಸರು"],
    },
    dependencies: ["/api/mandi/crops", "/api/mandi/historical-prices", "AGMARKNET/eNAM feeds"],
    workflowSummary: {
      en: "Search commodity prices, view Minimum/Modal/Maximum rates, inspect historical charts, browse buyer demands, and compare statutory MSP benchmarks.",
      hi: "फसल के न्यूनतम/मॉडल/अधिकतम भाव खोजें, पुराने भाव का चार्ट देखें, खरीदार मांग पढ़ें और सरकारी MSP से तुलना करें।",
    },
    statusNote: {
      en: "Available for guests and signed-in farmers. Price records reflect official feeds or explicitly state when official data is unavailable.",
      hi: "बिना लॉगिन और लॉगिन दोनों उपयोगकर्ताओं के लिए उपलब्ध। आधिकारिक रिकॉर्ड न मिलने पर सिस्टम स्पष्ट सूचना देता है।",
      kn: "ಲಾಗಿನ್ ಇಲ್ಲದೆಯೂ ಲಭ್ಯವಿದೆ. ಅಧಿಕೃತ ದರಗಳು ಲಭ್ಯವಿಲ್ಲದಿದ್ದರೆ ಸ್ಪಷ್ಟವಾಗಿ ತಿಳಿಸಲಾಗುತ್ತದೆ.",
    },
  },
  "weather-intelligence": {
    id: "weather-intelligence",
    name: {
      en: "Weather Intelligence & Spray Window",
      hi: "मौसम पूर्वानुमान और स्प्रे सलाह",
      kn: "ಹವಾಮಾನ ಮಾಹಿತಿ ಮತ್ತು ಸಿಂಪರಣೆ ಸಮಯ",
    },
    route: "/crop-predictor",
    guideSlug: "weather-intelligence",
    status: "operational",
    authRequired: "none",
    roles: ["farmer", "worker", "guest"],
    prerequisites: {
      en: ["Town/district name or browser GPS permission inside Crop & Weather Predictor", "Active weather API backend connectivity"],
      hi: ["फ़सल व मौसम सलाह पृष्ठ में शहर/जिले का नाम या GPS अनुमति", "सक्रिय मौसम API कनेक्शन"],
      kn: ["ಪಟ್ಟಣ/ಜಿಲ್ಲೆಯ ಹೆಸರು ಅಥವಾ GPS ಅನುಮತಿ", "ಸಕ್ರಿಯ ಹವಾಮಾನ API ಸಂಪರ್ಕ"],
    },
    dependencies: ["/api/weather/*", "Configured weather provider keys (ENABLE_DEMO_WEATHER=False)"],
    workflowSummary: {
      en: "Set farm location via manual town search or GPS in the Weather Intelligence section of Crop & Weather Advisory, then check temperature, humidity, wind, rain forecast, and spraying safety.",
      hi: "फ़सल व मौसम सलाह पृष्ठ के मौसम अनुभाग में शहर या GPS से स्थान चुनें, और तापमान, नमी, हवा, बारिश व छिड़काव सलाह देखें।",
    },
    statusNote: {
      en: "Available inside the Weather Intelligence section on Crop & Weather Advisory (/crop-predictor) for all visitors. Live weather relies on configured meteorological API keys; synthetic demo weather is disabled.",
      hi: "सभी उपयोगकर्ताओं के लिए /crop-predictor पृष्ठ के मौसम अनुभाग में उपलब्ध। लाइव मौसम के लिए मौसम API कॉन्फ़िगर होना आवश्यक है; नकली डेमो मौसम बंद है।",
      kn: "ಎಲ್ಲಾ ಬಳಕೆದಾರರಿಗೆ /crop-predictor ಪುಟದ ಹವಾಮಾನ ವಿಭಾಗದಲ್ಲಿ ಲಭ್ಯವಿದೆ. ನಕಲಿ ಹವಾಮಾನ ಡೇಟಾವನ್ನು ನಿಷ್ಕ್ರಿಯಗೊಳಿಸಲಾಗಿದೆ.",
    },
  },
  "farm-marketplace": {
    id: "farm-marketplace",
    name: {
      en: "Farm Marketplace (Machinery & Produce)",
      hi: "किसान मार्केटप्लेस (मशीनरी और उपज)",
      kn: "ರೈತರ ಮಾರುಕಟ್ಟೆ (ಯಂತ್ರೋಪಕರಣ ಮತ್ತು ಬೆಳೆ)",
    },
    route: "/marketplace",
    guideSlug: "farm-marketplace",
    status: "operational",
    authRequired: "optional-for-save",
    roles: ["farmer", "buyer-seller", "guest"],
    prerequisites: {
      en: ["State and district selection for local dealer/listing proximity"],
      hi: ["नजदीकी डीलर और लिस्टिंग देखने के लिए राज्य व जिले का चयन"],
    },
    dependencies: ["/api/marketplace/catalog/*", "/api/marketplace/listings", "/api/marketplace/dealers"],
    workflowSummary: {
      en: "Browse reference tractor/implement specifications separately from genuine farmer/dealer listings, compare specs, and send direct inquiries.",
      hi: "कंपनी रेफरेंस मशीनरी कैटलॉग को असली किसान/डीलर लिस्टिंग से अलग देखें, तुलना करें और सीधे संपर्क करें।",
    },
    statusNote: {
      en: "Available without login for browsing. Strictly separates Reference Catalogue models from live commercial seller inventory.",
      hi: "ब्राउज़ करने के लिए बिना लॉगिन उपलब्ध। रेफरेंस कैटलॉग और असली विक्रेता स्टॉक को स्पष्ट रूप से अलग रखा गया है।",
    },
  },
  "worker-connect": {
    id: "worker-connect",
    name: {
      en: "AgriLabour (Worker Connect)",
      hi: "AgriLabour (कृषि श्रमिक संपर्क)",
      kn: "AgriLabour (ಕೃಷಿ ಕಾರ್ಮಿಕರ ಸಂಪರ್ಕ)",
    },
    route: "/worker-connect",
    guideSlug: "worker-connect",
    status: "operational",
    authRequired: "none",
    roles: ["worker", "farmer", "guest"],
    prerequisites: {
      en: ["State/district, agricultural skill category, and valid phone number for registration or job posting"],
      hi: ["पंजीकरण या काम पोस्ट करने के लिए राज्य/जिला, कार्य श्रेणी और फोन नंबर"],
    },
    dependencies: ["/api/worker-connect/*"],
    workflowSummary: {
      en: "Find farm labour crews, browse open farm jobs, post labour requirements, register as a worker (?tab=worker_portal), and inspect state wage benchmarks.",
      hi: "कृषि मजदूर खोजें, काम देखें, काम पोस्ट करें, श्रमिक के रूप में पंजीकरण करें और राज्य मजदूरी मानक देखें।",
    },
    statusNote: {
      en: "Available on /worker-connect with 5 tabs including Worker Registration and Wage Benchmarks.",
      hi: "/worker-connect पर श्रमिक पंजीकरण और मजदूरी दरों सहित 5 टैब उपलब्ध हैं।",
    },
  },
  "government-schemes": {
    id: "government-schemes",
    name: {
      en: "Government Schemes & Subsidy Finder",
      hi: "सरकारी योजनाएं और सब्सिडी मार्गदर्शक",
      kn: "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು ಮತ್ತು ಸಬ್ಸಿಡಿ ಮಾಹಿತಿ",
    },
    route: "/schemes",
    guideSlug: "government-schemes",
    status: "operational",
    authRequired: "none",
    roles: ["farmer", "worker", "guest"],
    prerequisites: {
      en: ["State, approximate landholding (acres), irrigation status, and crop/activity details for eligibility screening"],
      hi: ["पात्रता जांच के लिए राज्य, जमीन का क्षेत्रफल (एकड़), सिंचाई स्थिति और फसल विवरण"],
    },
    dependencies: ["Static verified scheme dataset (schemes-data.json)", "Official .gov.in portals for final filing"],
    workflowSummary: {
      en: "Screen Central and State schemes (PM-KISAN, PMFBY, KCC, PMKSY), review required documents, and follow links to official government portals.",
      hi: "केंद्र और राज्य योजनाओं की प्रारंभिक पात्रता जांचें, ज़रूरी दस्तावेज़ सूची देखें और आधिकारिक पोर्टल लिंक पर जाएं।",
    },
    statusNote: {
      en: "Available without login. Provides informational eligibility matching and links out to official government portals.",
      hi: "बिना लॉगिन उपलब्ध। केवल पात्रता जानकारी और आधिकारिक पोर्टल लिंक प्रदान करता है; फॉर्म जमा सरकारी वेबसाइट पर ही होता है।",
    },
  },
  "khet-diary": {
    id: "khet-diary",
    name: {
      en: "Khet Diary (Digital Farm Ledger)",
      hi: "खेत डायरी (डिजिटल कृषि बहीखाता)",
      kn: "ಖೇತ್ ಡೈರಿ (ಡಿಜಿಟಲ್ ಕೃಷಿ ಲೆಕ್ಕಪುಸ್ತಕ)",
    },
    route: "/khet-diary",
    guideSlug: "khet-diary",
    status: "operational",
    authRequired: "optional-for-save",
    roles: ["farmer", "guest"],
    prerequisites: {
      en: ["Free KisaanBuddy account required to save persistent farm entries; guests see demonstration rows"],
      hi: ["असली रिकॉर्ड सहेजने के लिए निशुल्क KisaanBuddy खाता आवश्यक; अतिथि मोड में उदाहरण पंक्तियाँ दिखती हैं"],
    },
    dependencies: ["/api/farmer/activities (authenticated)"],
    workflowSummary: {
      en: "Record sowing, fertilizer, labour expenses, and harvest sales per crop to calculate net seasonal returns.",
      hi: "फसल के अनुसार बुवाई, खाद, मजदूरी खर्च और बिक्री आय दर्ज कर शुद्ध मुनाफा जांचें।",
    },
    statusNote: {
      en: "Publicly inspectable; signed-in farmers save entries to their account while guests see clearly labeled sample demonstration rows.",
      hi: "सभी देख सकते हैं; लॉगिन किसानों का हिसाब खाते में सहेजा जाता है और अतिथियों को स्पष्ट उदाहरण प्रविष्टियाँ दिखती हैं।",
    },
  },
  "soil-health": {
    id: "soil-health",
    name: {
      en: "Soil Health & NPK Fertilizer Advisory",
      hi: "मृदा स्वास्थ्य कार्ड और NPK खाद सलाह",
      kn: "ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಮತ್ತು NPK ಗೊಬ್ಬರ ಸಲಹೆ",
    },
    route: "/soil-health",
    guideSlug: "soil-health",
    status: "operational",
    authRequired: "none",
    roles: ["farmer", "guest"],
    prerequisites: {
      en: ["Soil Health Card / KVK lab values (Low/Medium/High for N, P, K, pH, Organic Carbon) and crop selection"],
      hi: ["मृदा स्वास्थ्य कार्ड / KVK रिपोर्ट के मान (N, P, K, pH, जैविक कार्बन) और फसल का नाम"],
    },
    dependencies: ["Offline scientific sampling protocol + assistant streaming API for tailored fertilizer guidance"],
    workflowSummary: {
      en: "Enter Soil Health Card NPK/pH levels and crop area to receive balanced nutrient and organic amendment guidance alongside KVK sampling steps.",
      hi: "मृदा स्वास्थ्य कार्ड के NPK/pH स्तर दर्ज कर संतुलित खाद, जैविक सुधार और KVK नमूना लेने के चरण देखें।",
    },
    statusNote: {
      en: "Calculator form and ICAR sampling guide work publicly; AI-streamed narrative advisory requires backend connectivity.",
      hi: "फॉर्म और मिट्टी नमूना गाइड सार्वजनिक रूप से उपलब्ध हैं; AI सलाह स्ट्रीम के लिए बैकएंड कनेक्शन ज़रूरी है।",
    },
  },
  "satellite-monitoring": {
    id: "satellite-monitoring",
    name: {
      en: "Satellite Field Monitoring (Sentinel NDVI & SAR)",
      hi: "सैटेलाइट खेत निगरानी (NDVI और नमी रडार)",
      kn: "ಉಪಗ್ರಹ ಜಮೀನು ವೀಕ್ಷಣೆ (NDVI ಮತ್ತು ತೇವಾಂಶ)",
    },
    route: "/satellite",
    guideSlug: "satellite-monitoring",
    status: "conditional",
    authRequired: "none",
    roles: ["farmer", "guest"],
    prerequisites: {
      en: ["Farm coordinates or drawn field polygon (3+ points)", "External Planetary Computer STAC & backend connectivity; clear sky for optical NDVI"],
      hi: ["खेत की लोकेशन या नक्शे पर बनी सीमा (3+ बिंदु)", "सक्रिय बैकएंड और Planetary Computer STAC कनेक्शन"],
    },
    dependencies: ["Microsoft Planetary Computer STAC", "Backend satellite service"],
    workflowSummary: {
      en: "Draw your field boundary on the GIS map to request Sentinel-2 vegetation index (NDVI), water index (NDWI), and Sentinel-1 radar soil moisture observations.",
      hi: "नक्शे पर अपने खेत की सीमा चुनकर Sentinel-2 हरियाली (NDVI), नमी (NDWI) और रडार डेटा देखें।",
    },
    statusNote: {
      en: "Requires live backend and Planetary Computer STAC access; returns an explicit unavailable message during cloud cover or service outages.",
      hi: "लाइव बैकएंड और STAC सेवा पर निर्भर; बादल या सेवा बंद होने पर साफ़ अनुपलब्ध सूचना दिखती है।",
    },
  },
  "crop-doctor": {
    id: "crop-doctor",
    name: {
      en: "Crop Doctor (Leaf Disease & Pest Guide)",
      hi: "फसल डॉक्टर (रोग एवं कीट पहचान)",
      kn: "ಬೆಳೆ ವೈದ್ಯ (ರೋಗ ಮತ್ತು ಕೀಟ ಪತ್ತೆ)",
    },
    route: "/disease",
    guideSlug: "crop-doctor",
    status: "conditional",
    authRequired: "none",
    roles: ["farmer", "guest"],
    prerequisites: {
      en: ["Crop name plus focused leaf photo (for vision backend) or written symptom description (for ICAR text lookup)"],
      hi: ["फसल का नाम और प्रभावित पत्ती की साफ़ फोटो या लक्षणों का विवरण"],
    },
    dependencies: ["/api/disease/predict", "FastAPI ML vision server (fails closed with 503 if offline)", "ICAR knowledge store"],
    workflowSummary: {
      en: "Upload a leaf photo or describe symptoms to inspect ICAR-referenced cultural, biological, and CIBRC chemical management guidance and KVK contacts.",
      hi: "पत्ती की फोटो या लक्षण दर्ज कर ICAR/CIBRC आधारित प्रबंधन और KVK विशेषज्ञ सहायता देखें।",
    },
    statusNote: {
      en: "Leaf photo vision diagnosis requires the FastAPI ML backend to be online (returns 503 if offline). Text-only lookups return explicit 'uncertain' ICAR reference notes.",
      hi: "फोटो जांच के लिए ML बैकएंड चालू होना ज़रूरी है (ऑफ़लाइन होने पर 503 दिखता है)। केवल टेक्स्ट खोज 'uncertain' नोट के साथ दिखती है।",
    },
  },
  "crop-recommendation": {
    id: "crop-recommendation",
    name: {
      en: "Crop Recommendation (Farm & Soil Suitability)",
      hi: "फसल चयन सलाह (मिट्टी व मौसम आधारित)",
      kn: "ಬೆಳೆ ಶಿಫಾರಸು (ಮಣ್ಣು ಮತ್ತು ಹವಾಮಾನ ಆಧಾರಿತ)",
    },
    route: "/crop-predictor",
    guideSlug: "crop-recommendation",
    status: "conditional",
    authRequired: "optional-for-save",
    roles: ["farmer", "guest"],
    prerequisites: {
      en: ["Farm location, soil N/P/K/pH inputs, and active backend ML/advisory connectivity"],
      hi: ["खेत की लोकेशन, मिट्टी N/P/K/pH मान और सक्रिय बैकएंड सेवा"],
    },
    dependencies: ["/api/ml/*", "/api/weather/*", "Satellite API", "Saved analysis requires account"],
    workflowSummary: {
      en: "Combine soil nutrient inputs, weather data, and optional field polygon NDVI to evaluate suitable crop options and save analyses when signed in.",
      hi: "मिट्टी, मौसम और उपग्रह जानकारी मिलाकर उपयुक्त फसलों की जांच करें और लॉगिन होने पर परिणाम सहेजें।",
    },
    statusNote: {
      en: "Requires backend ML and weather services for live crop suitability scoring; saving history requires an account.",
      hi: "लाइव फसल विश्लेषण के लिए बैकएंड ML व मौसम सेवा ज़रूरी है; इतिहास सहेजने के लिए खाता आवश्यक है।",
    },
  },
  "ai-advisor": {
    id: "ai-advisor",
    name: {
      en: "AI Farm Advisor (Voice & Chat)",
      hi: "AI कृषि सलाहकार (आवाज और चैट)",
      kn: "AI ಕೃಷಿ ಸಲಹೆಗಾರ (ಧ್ವನಿ ಮತ್ತು ಚಾಟ್)",
    },
    route: "/chatbot",
    guideSlug: "ai-advisor",
    status: "conditional",
    authRequired: "none",
    roles: ["farmer", "worker", "guest"],
    prerequisites: {
      en: ["Active Gemini/Sarvam backend service; microphone permission only if using voice recording"],
      hi: ["सक्रिय Gemini/Sarvam बैकएंड सेवा; आवाज से पूछने पर माइक्रोफोन अनुमति"],
    },
    dependencies: ["/api/chat/*", "Backend Gemini / Sarvam providers"],
    workflowSummary: {
      en: "Ask farming questions by typing or speaking in supported Indian languages, attach crop photos, and bookmark answers locally.",
      hi: "भारतीय भाषाओं में लिखकर या बोलकर खेती के प्रश्न पूछें, फोटो जोड़ें और उत्तर सहेजें।",
    },
    statusNote: {
      en: "Live AI replies depend on backend Gemini/Sarvam availability; when unreachable, the advisor notifies you honestly without fabricating answers.",
      hi: "लाइव AI उत्तर बैकएंड Gemini/Sarvam सेवा पर निर्भर हैं; सर्वर न मिलने पर यह स्पष्ट सूचना देता है।",
    },
  },
  "account-dashboard": {
    id: "account-dashboard",
    name: {
      en: "Account, Farm Profile & Dashboard",
      hi: "किसान खाता, खेत प्रोफ़ाइल और डैशबोर्ड",
      kn: "ಖಾತೆ, ಜಮೀನು ಪ್ರೊಫೈಲ್ ಮತ್ತು ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
    },
    route: "/dashboard",
    secondaryRoutes: ["/profile", "/farmer-profile", "/reports", "/crops", "/login", "/signup"],
    guideSlug: "account-dashboard",
    status: "operational",
    authRequired: "required",
    roles: ["farmer"],
    prerequisites: {
      en: ["Registered KisaanBuddy account via email/password or OTP login (/login or /signup)"],
      hi: ["ईमेल/पासवर्ड या OTP द्वारा बना KisaanBuddy खाता (/login या /signup)"],
    },
    dependencies: ["/api/auth/*", "/api/farmer/*", "AuthGate protected route guard"],
    workflowSummary: {
      en: "Manage farm plots, crop profiles, task planners, saved analyses, and printable financial/agronomic reports behind authenticated session cookies.",
      hi: "लॉगिन के बाद अपने खेत के प्लॉट, फसल प्रोफ़ाइल, कार्य योजना और प्रिंट करने योग्य रिपोर्ट देखें।",
    },
    statusNote: {
      en: "Protected by AuthGate; unauthenticated visitors are redirected to /login cleanly without exposing private data.",
      hi: "AuthGate द्वारा सुरक्षित; बिना लॉगिन निजी डेटा नहीं दिखता और उपयोगकर्ता /login पर जाते हैं।",
    },
  },
  "language-settings": {
    id: "language-settings",
    name: {
      en: "Language, Theme & Privacy Settings",
      hi: "भाषा, थीम और डेटा सेटिंग्स",
      kn: "ಭಾಷೆ, ಥೀಮ್ ಮತ್ತು ಗೌಪ್ಯತಾ ಸೆಟ್ಟಿಂಗ್‌ಗಳು",
    },
    route: "/settings",
    guideSlug: "language-settings",
    status: "operational",
    authRequired: "required",
    roles: ["farmer", "worker"],
    prerequisites: {
      en: ["/settings requires login via AuthGate; global language and theme switchers in the header and footer work without login"],
      hi: ["/settings पेज के लिए लॉगिन आवश्यक है; हेडर और फुटर में भाषा व थीम बटन बिना लॉगिन काम करते हैं"],
    },
    dependencies: ["sessionStorage (kisaanbuddy_session_lang)", "ThemeProvider (kisaanbuddy-theme)", "/api/farmer/profile for JSON export"],
    workflowSummary: {
      en: "Switch across 11 Indian languages + Hinglish, toggle light/dark mode, and export personal farm records as JSON when signed in.",
      hi: "11 भारतीय भाषाओं व हिंग्लिश में से चुनें, लाइट/डार्क थीम बदलें और लॉगिन होने पर अपने रिकॉर्ड JSON में डाउनलोड करें।",
    },
    statusNote: {
      en: "Header/footer language & theme controls work for all guests; the full /settings page is AuthGate-protected.",
      hi: "हेडर/फुटर भाषा व थीम नियंत्रण सभी के लिए हैं; पूरा /settings पेज लॉगिन से सुरक्षित है।",
    },
  },
  "automated-iot-valve-control": {
    id: "automated-iot-valve-control",
    name: {
      en: "Automated IoT Irrigation Valve Control",
      hi: "स्वचालित IoT सिंचाई वाल्व नियंत्रण",
      kn: "ಸ್ವಯಂಚಾಲಿತ IoT ನೀರಾವರಿ ನಿಯಂತ್ರಣ",
    },
    route: "/soil-monitor",
    guideSlug: "automated-iot-valve-control",
    status: "unavailable",
    authRequired: "required",
    roles: ["farmer"],
    prerequisites: {
      en: ["Physically installed and paired ESP32 soil sensor & solenoid relay gateway (not available via web signup)"],
      hi: ["खेत में भौतिक रूप से स्थापित और जुड़ा ESP32 सेंसर व वाल्व रिले हार्डवेयर"],
    },
    dependencies: ["Physical ESP32 hardware gateway"],
    workflowSummary: {
      en: "Informational notice explaining hardware prerequisites for /soil-monitor and why public automated valve control is unavailable.",
      hi: "/soil-monitor की हार्डवेयर आवश्यकताएं और सार्वजनिक वाल्व नियंत्रण बंद होने की स्पष्ट जानकारी।",
    },
    statusNote: {
      en: "Currently unavailable for general web users. Remote irrigation actuation is not active without an authenticated, physically wired ESP32 gateway.",
      hi: "सामान्य वेब उपयोगकर्ताओं के लिए अभी उपलब्ध नहीं है। बिना भौतिक ESP32 हार्डवेयर के रिमोट वाल्व नियंत्रण सक्रिय नहीं है।",
    },
  },
};

export const FEATURE_COVERAGE_LIST: FeatureCoverageEntry[] = Object.values(
  FEATURE_COVERAGE_MATRIX
);

export function getFeatureCoverage(id: FeatureId): FeatureCoverageEntry {
  return FEATURE_COVERAGE_MATRIX[id];
}
