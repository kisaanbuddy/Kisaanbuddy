import type { LearningPathway } from "./types";

export const LEARNING_PATHWAYS: LearningPathway[] = [
  {
    id: "first-time-farmer",
    title: {
      en: "First-Time Farmer on Mobile",
      hi: "पहली बार उपयोग करने वाले किसान (मोबाइल)",
      kn: "ಮೊಬೈಲ್‌ನಲ್ಲಿ ಮೊದಲ ಬಾರಿ ಬಳಸುವ ರೈತರು",
    },
    subtitle: {
      en: "Start in your own language without creating an account",
      hi: "बिना खाता बनाए अपनी भाषा में शुरुआत करें",
      kn: "ಖಾತೆ ತೆರೆಯದೆಯೇ ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಪ್ರಾರಂಭಿಸಿ",
    },
    description: {
      en: "Pick your preferred Indian language, check local mandi rates and weather, and learn how to navigate KisaanBuddy on a basic smartphone.",
      hi: "अपनी पसंद की भारतीय भाषा चुनें, नजदीकी मंडी भाव और मौसम देखें, और साधारण मोबाइल पर KisaanBuddy चलाना सीखें।",
      kn: "ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ, ಸ್ಥಳೀಯ ಮಂಡಿ ದರಗಳು ಮತ್ತು ಹವಾಮಾನವನ್ನು ಪರಿಶೀಲಿಸಿ.",
    },
    recommendedSteps: [
      {
        type: "getting-started",
        label: {
          en: "Step 1: Platform Onboarding & Language Choice",
          hi: "चरण 1: प्लेटफ़ॉर्म और भाषा की शुरुआत",
          kn: "ಹಂತ 1: ಭಾಷೆ ಮತ್ತು ಪ್ರಾರಂಭಿಕ ಮಾರ್ಗದರ್ಶಿ",
        },
        href: "/learn/getting-started",
      },
      {
        type: "guide",
        label: {
          en: "Step 2: Check Mandi Rates & MSP",
          hi: "चरण 2: मंडी भाव और MSP देखें",
          kn: "ಹಂತ 2: ಮಂಡಿ ದರಗಳು ಮತ್ತು MSP ಪರಿಶೀಲಿಸಿ",
        },
        href: "/learn/guides/mandi-prices",
      },
      {
        type: "guide",
        label: {
          en: "Step 3: Check Weather & Spray Window",
          hi: "चरण 3: मौसम और स्प्रे समय जांचें",
          kn: "ಹಂತ 3: ಹವಾಮಾನ ಮತ್ತು ಸಿಂಪಡಣೆ ಸಮಯ",
        },
        href: "/learn/guides/weather-intelligence",
      },
    ],
  },
  {
    id: "crop-grower",
    title: {
      en: "Crop Care, Soil & Diary Tracker",
      hi: "फसल सुरक्षा, मिट्टी और खेत डायरी",
      kn: "ಬೆಳೆ ರಕ್ಷಣೆ, ಮಣ್ಣು ಮತ್ತು ದಿನಚರಿ",
    },
    subtitle: {
      en: "Diagnose leaf symptoms, balance NPK, and track expenses",
      hi: "पत्ती के लक्षण समझें, खाद संतुलित करें और खर्च लिखें",
      kn: "ರೋಗ ಲಕ್ಷಣಗಳು, NPK ಮತ್ತು ಖರ್ಚು ನಿರ್ವಹಣೆ",
    },
    description: {
      en: "Follow verified ICAR/CIBRC guidance for leaf symptoms, calculate fertilizer doses from your Soil Health Card, and log farm costs in Khet Diary.",
      hi: "पत्ती के लक्षणों के लिए ICAR/CIBRC आधारित जानकारी पढ़ें, मृदा स्वास्थ्य कार्ड से खाद मात्रा निकालें और खेत डायरी में हिसाब रखें।",
      kn: "ICAR ಆಧಾರಿತ ಬೆಳೆ ಸಲಹೆ, ಮಣ್ಣಿನ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಲೆಕ್ಕಾಚಾರ ಮತ್ತು ಖೇತ್ ಡೈರಿ ಬಳಸಿ.",
    },
    recommendedSteps: [
      {
        type: "guide",
        label: {
          en: "Step 1: Using Crop Doctor Safely",
          hi: "चरण 1: फसल डॉक्टर का सही उपयोग",
          kn: "ಹಂತ 1: ಬೆಳೆ ವೈದ್ಯ ಮಾರ್ಗದರ್ಶಿ",
        },
        href: "/learn/guides/crop-doctor",
      },
      {
        type: "guide",
        label: {
          en: "Step 2: Record Expenses in Khet Diary",
          hi: "चरण 2: खेत डायरी में खर्च लिखें",
          kn: "ಹಂತ 2: ಖೇತ್ ಡೈರಿಯಲ್ಲಿ ವೆಚ್ಚ ದಾಖಲಿಸಿ",
        },
        href: "/learn/guides/khet-diary",
      },
      {
        type: "blog",
        label: {
          en: "Read: Scientific Soil Sampling Before Sowing",
          hi: "पढ़ें: बुवाई से पहले वैज्ञानिक मिट्टी नमूना लेना",
          kn: "ಓದಿ: ಬಿತ್ತನೆಗೆ ಮುನ್ನ ವೈಜ್ಞಾನಿಕ ಮಣ್ಣು ಪರೀಕ್ಷೆ",
        },
        href: "/learn/blogs/soil-sampling-kvk-guide",
      },
    ],
  },
  {
    id: "marketplace-user",
    title: {
      en: "Marketplace & Equipment User",
      hi: "मार्केटप्लेस और कृषि उपकरण उपयोगकर्ता",
      kn: "ಮಾರುಕಟ್ಟೆ ಮತ್ತು ಯಂತ್ರೋಪಕರಣ ಬಳಕೆದಾರರು",
    },
    subtitle: {
      en: "Distinguish reference specs from verified seller listings",
      hi: "रेफरेंस कैटलॉग और असली विक्रेता लिस्टिंग में अंतर समझें",
      kn: "ಉಲ್ಲೇಖ ಮಾದರಿಗಳು ಮತ್ತು ನೈಜ ಮಾರಾಟಗಾರರ ಪಟ್ಟಿಗಳನ್ನು ತಿಳಿಯಿರಿ",
    },
    description: {
      en: "Learn how KisaanBuddy separates manufacturer reference specifications from live farmer/dealer inventory and how direct enquiries work without fake payments.",
      hi: "जानें कि KisaanBuddy कैसे कंपनी कैटलॉग को असली किसान/डीलर लिस्टिंग से अलग रखता है और सीधी पूछताछ कैसे होती है।",
      kn: "ಉಪಕರಣಗಳ ವಿವರಗಳು ಮತ್ತು ನೇರ ಸಂಪರ್ಕ ಪ್ರಕ್ರಿಯೆಯನ್ನು ತಿಳಿಯಿರಿ.",
    },
    recommendedSteps: [
      {
        type: "guide",
        label: {
          en: "Step 1: Navigating Farm Marketplace",
          hi: "चरण 1: फार्म मार्केटप्लेस गाइड",
          kn: "ಹಂತ 1: ಕೃಷಿ ಮಾರುಕಟ್ಟೆ ಮಾರ್ಗದರ್ಶಿ",
        },
        href: "/learn/guides/farm-marketplace",
      },
      {
        type: "guide",
        label: {
          en: "Step 2: Compare Mandi Rates Before Selling",
          hi: "चरण 2: बेचने से पहले मंडी भाव देखें",
          kn: "ಹಂತ 2: ಮಾರಾಟದ ಮುನ್ನ ಮಂಡಿ ದರ ಹೋಲಿಸಿ",
        },
        href: "/learn/guides/mandi-prices",
      },
      {
        type: "faq",
        label: {
          en: "FAQ: Reference Catalogue vs Live Listings",
          hi: "FAQ: रेफरेंस कैटलॉग बनाम लाइव लिस्टिंग",
          kn: "FAQ: ಉಲ್ಲೇಖ ಕ್ಯಾಟಲಾಗ್ ಮತ್ತು ನೈಜ ಪಟ್ಟಿಗಳು",
        },
        href: "/learn/faq?category=mandi-markets",
      },
    ],
  },
  {
    id: "worker",
    title: {
      en: "AgriLabour Worker & Crew Registration",
      hi: "AgriLabour श्रमिक और टीम पंजीकरण",
      kn: "AgriLabour ಕಾರ್ಮಿಕರ ನೋಂದಣಿ",
    },
    subtitle: {
      en: "Register skills, view state wage benchmarks, and find work",
      hi: "अपना कौशल दर्ज करें, राज्य मजदूरी दरें देखें और काम खोजें",
      kn: "ಕೌಶಲ್ಯ ನೋಂದಾಯಿಸಿ, ಕೂಲಿ ದರಗಳನ್ನು ನೋಡಿ ಮತ್ತು ಕೆಲಸ ಹುಡುಕಿ",
    },
    description: {
      en: "Guidance for agricultural workers and harvesting crews to register on AgriLabour, browse open farm jobs, and verify official wage benchmarks.",
      hi: "कृषि श्रमिकों और कटाई समूहों के लिए AgriLabour पर पंजीकरण, काम खोजने और आधिकारिक मजदूरी दरें देखने की पूरी प्रक्रिया।",
      kn: "ಕೃಷಿ ಕಾರ್ಮಿಕರಿಗೆ ನೋಂದಣಿ ಮತ್ತು ಉದ್ಯೋಗ ಹುಡುಕಾಟದ ಮಾರ್ಗದರ್ಶಿ.",
    },
    recommendedSteps: [
      {
        type: "guide",
        label: {
          en: "Step 1: AgriLabour Registration & Job Search",
          hi: "चरण 1: AgriLabour पंजीकरण और काम खोज",
          kn: "ಹಂತ 1: AgriLabour ನೋಂದಣಿ ಮತ್ತು ಉದ್ಯೋಗ",
        },
        href: "/learn/guides/worker-connect",
      },
      {
        type: "guide",
        label: {
          en: "Step 2: Check Government Welfare Schemes",
          hi: "चरण 2: सरकारी योजनाएं और सहायता देखें",
          kn: "ಹಂತ 2: ಸರ್ಕಾರಿ ಯೋಜನೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ",
        },
        href: "/learn/guides/government-schemes",
      },
      {
        type: "faq",
        label: {
          en: "FAQ: Worker Connect & Wage Benchmarks",
          hi: "FAQ: AgriLabour और मजदूरी दरें",
          kn: "FAQ: ಕಾರ್ಮಿಕ ಸಂಪರ್ಕ ಮತ್ತು ಕೂಲಿ ದರಗಳು",
        },
        href: "/learn/faq?category=labour-schemes",
      },
    ],
  },
];
