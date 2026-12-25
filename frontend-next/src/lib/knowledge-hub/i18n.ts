import type { Lang } from "@/lib/language";
import type { FeatureStatus, KnowledgeCategory, LocalizedText } from "./types";

export interface KnowledgeHubCopy {
  brandName: string;
  navLabel: string;
  tagline: string;
  tabs: {
    overview: string;
    gettingStarted: string;
    guides: string;
    faq: string;
    blogs: string;
  };
  searchPlaceholder: string;
  searchButton: string;
  clearSearch: string;
  noResultsTitle: string;
  noResultsBody: string;
  fallbackNotice: string;
  statusLabels: Record<FeatureStatus, string>;
  statusDescriptions: Record<FeatureStatus, string>;
  categoryLabels: Record<KnowledgeCategory | "all", string>;
  actions: {
    openFeature: string;
    featureUnavailableBtn: string;
    readGuide: string;
    readArticle: string;
    startJourney: string;
    viewAllGuides: string;
    viewAllFaqs: string;
    viewAllBlogs: string;
    backToHub: string;
    backToGuides: string;
    backToBlogs: string;
    askHelpVoice: string;
  };
  sections: {
    quickStartTitle: string;
    quickStartSubtitle: string;
    pathwaysTitle: string;
    pathwaysSubtitle: string;
    featuredGuidesTitle: string;
    featuredGuidesSubtitle: string;
    popularFaqsTitle: string;
    popularFaqsSubtitle: string;
    articlesTitle: string;
    articlesSubtitle: string;
    trustTitle: string;
    trustBody: string;
  };
  guideTemplate: {
    whatItDoes: string;
    whoShouldUse: string;
    howItWorks: string;
    requiredInfo: string;
    stepsTitle: string;
    interpretingResults: string;
    commonMistakes: string;
    troubleshooting: string;
    limitations: string;
    relatedFaqs: string;
    relatedArticles: string;
    unavailableBannerTitle: string;
    unavailableBannerBody: string;
    conditionalNotice: string;
    lastVerifiedLabel: string;
    minutesRead: string;
  };
  blogTemplate: {
    editorialBadge: string;
    reviewedBy: string;
    publishedLabel: string;
    updatedLabel: string;
    limitationsHeading: string;
    referencesHeading: string;
    relatedGuidesHeading: string;
    relatedFaqsHeading: string;
    draftsExcludedNotice: string;
  };
}

const EN_COPY: KnowledgeHubCopy = {
  brandName: "KisaanBuddy Knowledge Hub",
  navLabel: "Learn & Help",
  tagline: "Learn. Explore. Grow with Confidence.",
  tabs: {
    overview: "Overview",
    gettingStarted: "Getting Started",
    guides: "Feature Guides",
    faq: "FAQs",
    blogs: "Agri Blogs",
  },
  searchPlaceholder: "Search guides, FAQs, mandi instructions, or crop topics...",
  searchButton: "Search",
  clearSearch: "Clear",
  noResultsTitle: "No matching guides, FAQs, or articles found",
  noResultsBody:
    "Try simpler words like 'mandi', 'soil', 'worker', 'scheme', or browse by category below.",
  fallbackNotice:
    "Some content in this section is shown in English because a verified translation in your selected language is not yet complete.",
  statusLabels: {
    operational: "Available",
    conditional: "Requires Live Backend / Connection",
    unavailable: "Temporarily Unavailable",
  },
  statusDescriptions: {
    operational: "This feature is active and ready to use on KisaanBuddy.",
    conditional:
      "Core workflow works when the required backend, weather/satellite API, or AI service is connected; otherwise it stops safely without fake results.",
    unavailable:
      "This capability is currently paused or unavailable. Read the guide to understand limitations; direct activation is disabled.",
  },
  categoryLabels: {
    all: "All Topics",
    "getting-started": "Getting Started",
    "mandi-markets": "Mandi & Marketplace",
    "crop-care": "Crop Care & Protection",
    "soil-weather": "Soil, Weather & Satellite",
    "labour-schemes": "AgriLabour & Govt Schemes",
    "records-account": "Records, Account & Settings",
  },
  actions: {
    openFeature: "Open Feature",
    featureUnavailableBtn: "Currently Unavailable",
    readGuide: "Read Step-by-Step Guide",
    readArticle: "Read Article",
    startJourney: "Start Onboarding",
    viewAllGuides: "Explore All Guides",
    viewAllFaqs: "Browse All FAQs",
    viewAllBlogs: "Browse All Articles",
    backToHub: "Back to Knowledge Hub",
    backToGuides: "All Feature Guides",
    backToBlogs: "All Agri Blogs",
    askHelpVoice: "Read Kisan Call Center Helpline",
  },
  sections: {
    quickStartTitle: "New to KisaanBuddy? Start Here",
    quickStartSubtitle:
      "Learn how to pick your language, check mandi rates, or use Crop Doctor in simple steps.",
    pathwaysTitle: "Choose Your Learning Path",
    pathwaysSubtitle:
      "Step-by-step journeys tailored to how you use KisaanBuddy.",
    featuredGuidesTitle: "Feature Guides & Real Workflows",
    featuredGuidesSubtitle:
      "Every guide documents actual screens, honest requirements, and current availability.",
    popularFaqsTitle: "Common Farmer Questions",
    popularFaqsSubtitle:
      "Clear answers on mandi data, soil cards, AgriLabour registration, and account privacy.",
    articlesTitle: "Verified Agricultural Articles",
    articlesSubtitle:
      "Practical field notes grounded in ICAR, IMD, AGMARKNET, and official scheme circulars.",
    trustTitle: "Built on Reality-First Documentation",
    trustBody:
      "KisaanBuddy Knowledge Hub never invents crop prices, hides limitations, or activates offline AI tools. Every guide reflects real platform behavior.",
  },
  guideTemplate: {
    whatItDoes: "1. What This Feature Does",
    whoShouldUse: "2. Who Should Use It",
    howItWorks: "3. How It Works",
    requiredInfo: "4. Information You Need Ready",
    stepsTitle: "5. Step-by-Step Instructions",
    interpretingResults: "6. How to Understand the Results",
    commonMistakes: "7. Common Mistakes to Avoid",
    troubleshooting: "8. Troubleshooting",
    limitations: "9. Current Limitations & Reality-First Notes",
    relatedFaqs: "10. Related FAQs",
    relatedArticles: "11. Related Agricultural Articles",
    unavailableBannerTitle: "Feature Currently Unavailable",
    unavailableBannerBody:
      "Direct access to this feature is disabled right now so you do not encounter broken or simulated results.",
    conditionalNotice:
      "Live results depend on active backend / official API connectivity. When offline, KisaanBuddy informs you instead of showing fabricated output.",
    lastVerifiedLabel: "Workflow verified",
    minutesRead: "min guide",
  },
  blogTemplate: {
    editorialBadge: "Reviewed Agricultural Guide",
    reviewedBy: "Reference basis",
    publishedLabel: "Published",
    updatedLabel: "Updated",
    limitationsHeading: "Agronomic Scope & Limitations",
    referencesHeading: "Verified Sources & Official References",
    relatedGuidesHeading: "Related KisaanBuddy Guides",
    relatedFaqsHeading: "Related FAQs",
    draftsExcludedNotice:
      "Only reviewed, reference-verified articles are listed here. Unreviewed drafts are kept unpublished.",
  },
};

const HI_COPY: KnowledgeHubCopy = {
  brandName: "KisaanBuddy नॉलेज हब",
  navLabel: "सीखें और मदद",
  tagline: "सीखें। समझें। भरोसे के साथ आगे बढ़ें।",
  tabs: {
    overview: "मुख्य पृष्ठ",
    gettingStarted: "शुरुआत कैसे करें",
    guides: "फ़ीचर गाइड",
    faq: "सवाल-जवाब (FAQ)",
    blogs: "कृषि लेख",
  },
  searchPlaceholder: "गाइड, मंडी भाव निर्देश, मिट्टी जांच या सवाल खोजें...",
  searchButton: "खोजें",
  clearSearch: "साफ़ करें",
  noResultsTitle: "कोई मिलता-जुलता गाइड, FAQ या लेख नहीं मिला",
  noResultsBody:
    "'मंडी', 'मिट्टी', 'मजदूर', 'योजना' जैसे आसान शब्द खोजें या नीचे विषय चुनें।",
  fallbackNotice:
    "इस भाग की कुछ सामग्री अभी अंग्रेज़ी में दिखाई जा रही है क्योंकि चुनी हुई भाषा में सत्यापित अनुवाद पूरा होना बाकी है।",
  statusLabels: {
    operational: "उपलब्ध",
    conditional: "लाइव सर्वर / नेटवर्क आवश्यक",
    unavailable: "फ़िलहाल उपलब्ध नहीं",
  },
  statusDescriptions: {
    operational: "यह सुविधा अभी KisaanBuddy पर सक्रिय है और उपयोग के लिए तैयार है।",
    conditional:
      "जब लाइव बैकएंड या आधिकारिक मौसम/सैटेलाइट/AI सेवा जुड़ी होती है तब यह काम करती है; ऑफ़लाइन होने पर नकली परिणाम नहीं दिखाती।",
    unavailable:
      "यह सुविधा अभी बंद या सीमित है। जानकारी पढ़ें, लेकिन अभी सीधा लॉन्च बटन बंद रखा गया है।",
  },
  categoryLabels: {
    all: "सभी विषय",
    "getting-started": "प्लेटफ़ॉर्म की शुरुआत",
    "mandi-markets": "मंडी और मार्केटप्लेस",
    "crop-care": "फसल सुरक्षा और डॉक्टर",
    "soil-weather": "मिट्टी, मौसम और उपग्रह",
    "labour-schemes": "AgriLabour और योजनाएं",
    "records-account": "खेत डायरी, खाता और सेटिंग्स",
  },
  actions: {
    openFeature: "सुविधा खोलें",
    featureUnavailableBtn: "अभी उपलब्ध नहीं",
    readGuide: "चरण-दर-चरण गाइड पढ़ें",
    readArticle: "लेख पढ़ें",
    startJourney: "शुरुआती गाइड खोलें",
    viewAllGuides: "सभी गाइड देखें",
    viewAllFaqs: "सभी सवाल-जवाब देखें",
    viewAllBlogs: "सभी कृषि लेख देखें",
    backToHub: "नॉलेज हब पर लौटें",
    backToGuides: "सभी फ़ीचर गाइड",
    backToBlogs: "सभी कृषि लेख",
    askHelpVoice: "किसान कॉल सेंटर सहायता",
  },
  sections: {
    quickStartTitle: "KisaanBuddy पर नए हैं? यहाँ से शुरू करें",
    quickStartSubtitle:
      "अपनी भाषा चुनना, मंडी भाव देखना या फसल डॉक्टर इस्तेमाल करना आसान चरणों में सीखें।",
    pathwaysTitle: "अपना सीखने का रास्ता चुनें",
    pathwaysSubtitle: "आपकी ज़रूरत के अनुसार आसान मार्गदर्शन।",
    featuredGuidesTitle: "फ़ीचर गाइड और वास्तविक कार्यप्रणाली",
    featuredGuidesSubtitle:
      "हर गाइड में असली स्क्रीन, ज़रूरी जानकारी और वर्तमान उपलब्धता साफ़ लिखी है।",
    popularFaqsTitle: "सामान्य किसान प्रश्न (FAQs)",
    popularFaqsSubtitle:
      "मंडी भाव, मिट्टी कार्ड, AgriLabour पंजीकरण और खाता सुरक्षा पर साफ़ उत्तर।",
    articlesTitle: "सत्यापित कृषि लेख",
    articlesSubtitle:
      "ICAR, IMD, AGMARKNET और आधिकारिक योजना दस्तावेज़ों पर आधारित व्यावहारिक जानकारी।",
    trustTitle: "Reality-First प्रामाणिक जानकारी",
    trustBody:
      "KisaanBuddy नॉलेज हब कभी नकली भाव नहीं दिखाता, सीमाएं नहीं छुपाता और बंद AI टूल को चालू नहीं दिखाता।",
  },
  guideTemplate: {
    whatItDoes: "1. यह सुविधा क्या करती है",
    whoShouldUse: "2. यह किसके लिए है",
    howItWorks: "3. यह कैसे काम करती है",
    requiredInfo: "4. उपयोग से पहले क्या तैयार रखें",
    stepsTitle: "5. चरण-दर-चरण निर्देश",
    interpretingResults: "6. परिणाम कैसे समझें",
    commonMistakes: "7. आम गलतियां जिनसे बचें",
    troubleshooting: "8. समस्या आने पर समाधान",
    limitations: "9. वर्तमान सीमाएं और Reality-First नोट",
    relatedFaqs: "10. जुड़े हुए सवाल (FAQs)",
    relatedArticles: "11. जुड़े हुए कृषि लेख",
    unavailableBannerTitle: "यह सुविधा फ़िलहाल उपलब्ध नहीं है",
    unavailableBannerBody:
      "इस टूल का सीधा लिंक अभी बंद रखा गया है ताकि आपको टूटे या नकली परिणाम न दिखें।",
    conditionalNotice:
      "लाइव परिणाम सक्रिय बैकएंड और आधिकारिक API कनेक्शन पर निर्भर करते हैं। कनेक्शन न होने पर सिस्टम साफ़ सूचना देता है।",
    lastVerifiedLabel: "कार्यप्रणाली सत्यापित",
    minutesRead: "मिनट गाइड",
  },
  blogTemplate: {
    editorialBadge: "सत्यापित कृषि मार्गदर्शिका",
    reviewedBy: "संदर्भ आधार",
    publishedLabel: "प्रकाशित",
    updatedLabel: "अपडेट",
    limitationsHeading: "कृषि सीमाएं और सावधानियां",
    referencesHeading: "सत्यापित स्रोत और आधिकारिक संदर्भ",
    relatedGuidesHeading: "संबंधित KisaanBuddy गाइड",
    relatedFaqsHeading: "संबंधित सवाल-जवाब",
    draftsExcludedNotice:
      "यहाँ केवल सत्यापित संदर्भ वाले प्रकाशित लेख दिखाए जाते हैं। अपूर्ण ड्राफ्ट सार्वजनिक नहीं होते।",
  },
};

const KN_COPY: KnowledgeHubCopy = {
  ...EN_COPY,
  brandName: "KisaanBuddy ಜ್ಞಾನ ಕೇಂದ್ರ",
  navLabel: "ಕಲಿಕೆ ಮತ್ತು ಸಹಾಯ",
  tagline: "ಕಲಿಯಿರಿ. ಅನ್ವೇಷಿಸಿ. ಆತ್ಮವಿಶ್ವಾಸದಿಂದ ಬೆಳೆಯಿರಿ.",
  tabs: {
    overview: "ಮುಖಪುಟ",
    gettingStarted: "ಪ್ರಾರಂಭಿಸುವುದು ಹೇಗೆ",
    guides: "ವೈಶಿಷ್ಟ್ಯ ಮಾರ್ಗದರ್ಶಿ",
    faq: "ಪ್ರಶ್ನೋತ್ತರಗಳು",
    blogs: "ಕೃಷಿ ಲೇಖನಗಳು",
  },
  searchPlaceholder: "ಮಾರ್ಗದರ್ಶಿ, ಮಂಡಿ ದರ ಅಥವಾ FAQ ಹುಡುಕಿ...",
  searchButton: "ಹುಡುಕಿ",
  clearSearch: "ತೆರವುಗೊಳಿಸಿ",
  fallbackNotice:
    "ಈ ವಿಭಾಗದ ಕೆಲವು ಮಾಹಿತಿಯನ್ನು ಪ್ರಸ್ತುತ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ತೋರಿಸಲಾಗುತ್ತಿದೆ ಏಕೆಂದರೆ ಪರಿಶೀಲಿಸಿದ ಕನ್ನಡ ಅನುವಾದ ಇನ್ನೂ ಪೂರ್ಣಗೊಂಡಿಲ್ಲ.",
  statusLabels: {
    operational: "ಲಭ್ಯವಿದೆ",
    conditional: "ಲೈವ್ ಸರ್ವರ್ / ಸಂಪರ್ಕ ಅಗತ್ಯ",
    unavailable: "ತಾತ್ಕಾಲಿಕವಾಗಿ ಲಭ್ಯವಿಲ್ಲ",
  },
  actions: {
    ...EN_COPY.actions,
    openFeature: "ವೈಶಿಷ್ಟ್ಯ ತೆರೆಯಿರಿ",
    featureUnavailableBtn: "ಪ್ರಸ್ತುತ ಲಭ್ಯವಿಲ್ಲ",
    readGuide: "ಹಂತ-ಹಂತದ ಮಾರ್ಗದರ್ಶಿ ಓದಿ",
    readArticle: "ಲೇಖನ ಓದಿ",
    startJourney: "ಪ್ರಾರಂಭಿಕ ಮಾರ್ಗದರ್ಶಿ",
    viewAllGuides: "ಎಲ್ಲಾ ಮಾರ್ಗದರ್ಶಿಗಳು",
    viewAllFaqs: "ಎಲ್ಲಾ ಪ್ರಶ್ನೋತ್ತರಗಳು",
    viewAllBlogs: "ಎಲ್ಲಾ ಲೇಖನಗಳು",
    backToHub: "ಜ್ಞಾನ ಕೇಂದ್ರಕ್ಕೆ ಹಿಂತಿರುಗಿ",
    backToGuides: "ಎಲ್ಲಾ ಮಾರ್ಗದರ್ಶಿಗಳು",
    backToBlogs: "ಎಲ್ಲಾ ಲೇಖನಗಳು",
  },
};

export function getKnowledgeHubCopy(lang: Lang | string): {
  copy: KnowledgeHubCopy;
  isPartialTranslation: boolean;
} {
  if (lang === "hi") return { copy: HI_COPY, isPartialTranslation: false };
  if (lang === "kn") return { copy: KN_COPY, isPartialTranslation: true };
  if (lang === "en") return { copy: EN_COPY, isPartialTranslation: false };
  return { copy: EN_COPY, isPartialTranslation: true };
}

export const KNOWLEDGE_NAV_LABEL: LocalizedText = {
  en: "Learn & Help",
  hi: "सीखें और मदद",
  kn: "ಕಲಿಕೆ ಮತ್ತು ಸಹಾಯ",
};
