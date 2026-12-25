import { getFeatureCoverage } from "./feature-matrix";
import type { FeatureGuide } from "./types";

const mandiMeta = getFeatureCoverage("mandi-prices");
const weatherMeta = getFeatureCoverage("weather-intelligence");
const marketMeta = getFeatureCoverage("farm-marketplace");
const workerMeta = getFeatureCoverage("worker-connect");
const schemesMeta = getFeatureCoverage("government-schemes");
const diaryMeta = getFeatureCoverage("khet-diary");
const dashboardMeta = getFeatureCoverage("account-dashboard");

export const CORE_GUIDES: FeatureGuide[] = [
  {
    featureId: mandiMeta.id,
    slug: mandiMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: mandiMeta.name,
    shortSummary: {
      en: "Search APMC crop rates, compare historical price charts, browse buyer demands, and check MSP procurement benchmarks.",
      hi: "APMC फसल दरें खोजें, पुराने भाव का चार्ट देखें, खरीदार मांग पढ़ें और MSP केंद्रों की जानकारी प्राप्त करें।",
      kn: "APMC ಬೆಳೆ ದರಗಳನ್ನು ಹುಡುಕಿ, ಹಿಂದಿನ ದರಗಳ ಚಾರ್ಟ್ ನೋಡಿ ಮತ್ತು MSP ಮಾಹಿತಿ ಪಡೆಯಿರಿ.",
    },
    category: "mandi-markets",
    audiences: ["first-time-farmer", "marketplace-user"],
    status: mandiMeta.status,
    statusNote: mandiMeta.statusNote,
    route: mandiMeta.route,
    iconName: "TrendingUp",
    estimatedMinutes: 4,
    quickGuide: {
      summary: {
        en: "Open Mandi Rates, pick your state and crop, and compare the Modal Price against MSP before transporting grain.",
        hi: "मंडी भाव खोलें, अपना राज्य और फसल चुनें, और उपज ले जाने से पहले मॉडल भाव की MSP से तुलना करें।",
        kn: "ಮಂಡಿ ದರಗಳನ್ನು ತೆರೆಯಿರಿ, ರಾಜ್ಯ ಮತ್ತು ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ ಮತ್ತು ಮಾರಾಟದ ಮೊದಲು ಮಾದರಿ ದರವನ್ನು MSP ಜೊತೆ ಹೋಲಿಸಿ.",
      },
      essentialSteps: {
        en: [
          "Open /mandi from the homepage or mobile bottom bar.",
          "Search your crop and filter by state or district.",
          "Check Modal Price (₹/quintal) and arrival date, then inspect MSP Centres.",
        ],
        hi: [
          "होमपेज या नीचे के मोबाइल मेनू से /mandi खोलें।",
          "अपनी फसल खोजें और राज्य या जिले के अनुसार फ़िल्टर करें।",
          "मॉडल भाव (₹/क्विंटल) और तारीख जांचें, फिर MSP केंद्र टैब देखें।",
        ],
      },
    },
    whatItDoes: mandiMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers planning when and where to sell harvested grain, pulses, oilseeds, or vegetables, and buyers checking state market arrivals.",
      hi: "अनाज, दलहन, तिलहन या सब्जियां बेचने की योजना बना रहे किसान और मंडी दरें देखने वाले खरीदार।",
    },
    howItWorks: {
      en: "Select a state, district, or commodity from the search controls. The page queries KisaanBuddy's mandi endpoints (`/api/mandi/*`) and renders available official records alongside source attribution and timestamps.",
      hi: "राज्य, जिला या फसल का नाम चुनें। पेज KisaanBuddy के मंडी API (`/api/mandi/*`) से उपलब्ध आधिकारिक भाव लाता है और स्रोत व समय के साथ दिखाता है।",
    },
    requiredInformation: {
      en: [
        "Your crop / commodity name (e.g., Wheat, Mustard, Paddy, Onion)",
        "Your state or preferred APMC market district",
        "Optional: target modal price (₹/quintal) if setting a price alert",
      ],
      hi: [
        "आपकी फसल का नाम (जैसे गेहूं, सरसों, धान, प्याज)",
        "आपका राज्य या नजदीकी मंडी जिला",
        "वैकल्पिक: भाव अलर्ट लगाने के लिए आपका लक्ष्य भाव (₹/क्विंटल)",
      ],
    },
    steps: [
      {
        id: "mandi-step-1",
        title: {
          en: "Open Mandi Rates and choose the Live Prices tab",
          hi: "मंडी भाव खोलें और 'लाइव भाव' टैब चुनें",
          kn: "ಮಂಡಿ ದರಗಳನ್ನು ತೆರೆದು 'ಲೈವ್ ಬೆಲೆಗಳು' ಟ್ಯಾಬ್ ಆಯ್ಕೆಮಾಡಿ",
        },
        quickSummary: {
          en: "Use the top tabs on /mandi to switch between Live Prices, Buyer Demands, and MSP Centres.",
          hi: "/mandi पर ऊपर दिए टैब से लाइव भाव, खरीदार मांग और MSP केंद्र बदलें।",
        },
        instruction: {
          en: "Navigate to /mandi from the homepage card or mobile bottom navigation. Use the top tabs to switch between Live Prices, Buyer Demands, MSP Centres, or Post Requirement.",
          hi: "होमपेज कार्ड या मोबाइल निचले मेन्यू से /mandi खोलें। ऊपर दिए टैब से लाइव भाव, खरीदार मांग, MSP केंद्र या फसल बेचने का विकल्प चुनें।",
        },
        expandedExplanation: {
          en: "Each tab isolates a distinct workflow: Live Prices shows reported APMC rates, Buyer Demands shows verified buyer requests, and MSP Centres lists statutory government support rates.",
          hi: "हर टैब का काम अलग है: लाइव भाव मंडी नीलामी दर दिखाता है, खरीदार मांग सत्यापित खरीदार दिखाता है, और MSP केंद्र सरकारी समर्थन मूल्य दिखाता है।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/mandi-live-prices.webp",
          alt: {
            en: "KisaanBuddy Mandi Prices page showing crop search, state filters, and rate cards",
            hi: "KisaanBuddy मंडी भाव पेज जिसमें फसल खोज, राज्य फ़िल्टर और भाव तालिका दिख रही है",
          },
          caption: {
            en: "Always check the commodity unit (per quintal = 100 kg) and arrival date shown on each rate row.",
            hi: "हर भाव पंक्ति में दी गई इकाई (प्रति क्विंटल = 100 किलो) और तारीख ज़रूर जांचें।",
          },
          annotations: [
            {
              id: "mandi-tabs",
              xPct: 58,
              yPct: 35,
              label: { en: "Mandi Workflow Tabs", hi: "मंडी टैब विकल्प" },
              description: {
                en: "Switch between Live Prices, Buyer Demands, MSP Centres, and Sell/Post Requirement.",
                hi: "लाइव भाव, खरीदार मांग, MSP केंद्र और बिक्री पोस्ट के बीच बदलें।",
              },
            },
            {
              id: "mandi-filter",
              xPct: 32,
              yPct: 68,
              label: { en: "Crop & State Filter", hi: "फसल और राज्य फ़िल्टर" },
              description: {
                en: "Type your crop name or pick your state to narrow down APMC market yards.",
                hi: "अपनी मंडी खोजने के लिए फसल लिखें या राज्य चुनें।",
              },
            },
            {
              id: "mandi-rates",
              xPct: 65,
              yPct: 86,
              label: { en: "Min / Modal / Max Rates", hi: "न्यूनतम / मॉडल / अधिकतम भाव" },
              description: {
                en: "Modal Price reflects the most common trading rate per quintal (100 kg).",
                hi: "मॉडल भाव प्रति क्विंटल (100 किलो) सबसे आम बिक्री दर बताता है।",
              },
            },
          ],
        },
      },
      {
        id: "mandi-step-2",
        title: {
          en: "Filter by state, district, or commodity name",
          hi: "राज्य, जिला या फसल के नाम से खोजें",
        },
        quickSummary: {
          en: "Compare Modal Price rather than Maximum Price for realistic earnings.",
          hi: "सही अनुमान के लिए अधिकतम के बजाय मॉडल भाव देखें।",
        },
        instruction: {
          en: "Type your crop in the search box or pick a state/category filter. Check the Minimum, Modal (most common trade price), and Maximum prices.",
          hi: "खोज बॉक्स में अपनी फसल लिखें या राज्य चुनें। न्यूनतम, मॉडल (मुख्य बिक्री भाव) और अधिकतम भाव देखें।",
        },
        tip: {
          en: "Compare Modal Price rather than Maximum Price when estimating likely earnings, because Modal Price reflects the largest volume traded.",
          hi: "अनुमान लगाते समय अधिकतम भाव की जगह 'मॉडल भाव' देखें, क्योंकि अधिकतर सौदे इसी भाव पर होते हैं।",
        },
        troubleshootingTip: {
          en: "If no local district mandi shows up, clear the district filter and search across your entire state.",
          hi: "यदि जिले की मंडी न दिखे, तो जिला फ़िल्टर हटाकर पूरे राज्य के भाव देखें।",
        },
      },
      {
        id: "mandi-step-3",
        title: {
          en: "Review historical trend and official MSP benchmark",
          hi: "पिछले दिनों का ट्रेंड और सरकारी MSP देखें",
        },
        quickSummary: {
          en: "Check historical price direction and MSP centres before booking transport.",
          hi: "किराया बुक करने से पहले पुराने भाव का ट्रेंड और MSP केंद्र जांचें।",
        },
        instruction: {
          en: "Open a commodity detail view to inspect historical price charts where verified records exist, and switch to MSP Centres to compare official Minimum Support Price benchmarks.",
          hi: "किसी फसल के विवरण में जाकर उपलब्ध पुराने भाव का चार्ट देखें और MSP केंद्र टैब से सरकारी न्यूनतम समर्थन मूल्य से तुलना करें।",
        },
      },
    ],
    interpretingResults: {
      en: "Modal Price is the most representative auction price of the day. Always check the reported date and mandi location, and verify transportation cost and quality deductions before moving produce.",
      hi: "मॉडल भाव दिन का सबसे सामान्य नीलामी भाव होता है। उपज ले जाने से पहले तारीख, मंडी का नाम, किराया और गुणवत्ता कटौती अवश्य जांचें।",
    },
    importantTerms: ["modal-price", "msp", "apmc-enam", "quintal"],
    dataSources: {
      en: [
        "AGMARKNET / Directorate of Marketing & Inspection (agmarknet.gov.in)",
        "eNAM National Agriculture Market & CACP MSP notifications",
      ],
      hi: [
        "AGMARKNET / कृषि विपणन निदेशालय (agmarknet.gov.in)",
        "eNAM पोर्टल और भारत सरकार के CACP MSP मानक",
      ],
    },
    commonMistakes: {
      en: [
        "Expecting Maximum Price for average FAQ-grade produce.",
        "Ignoring moisture or cleaning deductions at the mandi gate.",
        "Treating last week's price row as today's active quote without checking the date.",
      ],
      hi: [
        "सामान्य गुणवत्ता वाली फसल पर अधिकतम भाव की उम्मीद करना।",
        "मंडी में नमी और सफाई की कटौती को नजरअंदाज करना।",
        "तारीख देखे बिना पुराने भाव को आज का लाइव भाव मान लेना।",
      ],
    },
    troubleshooting: {
      en: [
        "If no prices appear for a minor crop or local mandi, clear the district filter and search at the state level.",
        "If the page shows that official records are unavailable, do not rely on guesswork—check eNAM (enam.gov.in) or call your local APMC.",
      ],
      hi: [
        "अगर किसी छोटे बाजार या कम प्रचलित फसल का भाव न दिखे, तो जिला फ़िल्टर हटाकर राज्य स्तर पर खोजें।",
        "अगर आधिकारिक रिकॉर्ड उपलब्ध न होने की सूचना दिखे, तो eNAM (enam.gov.in) या स्थानीय मंडी समिति से पुष्टि करें।",
      ],
    },
    limitations: {
      en: [
        "KisaanBuddy does not invent or interpolate missing daily mandi records.",
        "Actual auction realization depends on grain moisture, grade, and local APMC cess rules.",
      ],
      hi: [
        "KisaanBuddy कभी भी छूटे हुए मंडी भाव खुद नहीं बनाता या अनुमान से नहीं भरता।",
        "असली बिक्री मूल्य नमी, दाने की गुणवत्ता और स्थानीय मंडी शुल्क पर निर्भर करता है।",
      ],
    },
    relatedFaqIds: ["faq-mandi-modal", "faq-mandi-unavailable", "faq-mandi-msp", "faq-mandi-units"],
    relatedArticleSlugs: ["reading-mandi-prices-modal-vs-msp", "enam-registration-and-apmc-selling"],
    practiceMode: {
      title: {
        en: "Practice Mode: Sample Mandi vs MSP Check",
        hi: "अभ्यास मोड: उदाहरण मंडी बनाम MSP जांच",
      },
      description: {
        en: "Practice reading a sample wheat price quote without calling live APIs or posting anything.",
        hi: "बिना लाइव सर्वर या पोस्ट किए गेहूं के एक उदाहरण भाव को पढ़ना अभ्यास करें।",
      },
      sampleInputs: [
        { label: { en: "Crop", hi: "फसल" }, value: "Wheat (Sample Demonstration)" },
        { label: { en: "Min / Modal / Max", hi: "न्यूनतम / मॉडल / अधिकतम" }, value: "₹2,210 / ₹2,340 / ₹2,480 per quintal" },
        { label: { en: "Reference MSP", hi: "संदर्भ MSP" }, value: "Compare against active notified MSP on /mandi?tab=gov" },
      ],
      simulatedOutcome: {
        en: "Use ₹2,340/qtl (Modal Price) minus local mandi transport & cleaning cost to compare against your nearest MSP procurement centre.",
        hi: "₹2,340/क्विंटल (मॉडल भाव) में से भाड़ा व सफाई खर्च घटाकर नजदीकी MSP खरीद केंद्र से तुलना करें।",
      },
      disclaimer: {
        en: "Demonstration numbers for learning only—always check live /mandi records before selling.",
        hi: "यह केवल सीखने के लिए उदाहरण आंकड़े हैं—बेचने से पहले हमेशा लाइव /mandi जांचें।",
      },
    },
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/mandi/MandiClient.tsx and backend/api/mandi.py",
  },
  {
    featureId: weatherMeta.id,
    slug: weatherMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: weatherMeta.name,
    shortSummary: {
      en: "View local temperature, rain probability, wind speed, and safe spraying conditions for your village or city.",
      hi: "अपने गांव या शहर का तापमान, बारिश की संभावना, हवा की गति और सुरक्षित छिड़काव समय देखें।",
    },
    category: "soil-weather",
    audiences: ["first-time-farmer", "crop-grower"],
    status: weatherMeta.status,
    statusNote: weatherMeta.statusNote,
    route: weatherMeta.route,
    iconName: "CloudSun",
    estimatedMinutes: 3,
    quickGuide: {
      summary: {
        en: "Open the Weather Intelligence panel on Crop Advisory (/crop-predictor), set your town or GPS, and check rain chance and wind speed before spraying or applying urea.",
        hi: "फ़सल सलाह (/crop-predictor) के मौसम अनुभाग में शहर या GPS चुनें, फिर दवा छिड़काव या यूरिया से पहले बारिश व हवा जांचें।",
      },
      essentialSteps: {
        en: [
          "Open Crop & Weather Advisory (/crop-predictor) and enter your town/district or allow GPS in Farm Profile.",
          "Inspect rain chance and wind speed in the Weather Intelligence section before mixing spray tanks.",
          "Postpone urea broadcasting if heavy rain is forecast.",
        ],
        hi: [
          "/crop-predictor खोलें और अपने शहर/जिले का नाम लिखें या GPS चुनें।",
          "दवा घोल बनाने से पहले मौसम अनुभाग में बारिश और हवा की गति जांचें।",
          "भारी बारिश का अनुमान हो तो यूरिया डालना टाल दें।",
        ],
      },
    },
    whatItDoes: weatherMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers deciding whether to irrigate, broadcast urea, apply pesticide sprays, or harvest.",
      hi: "सिंचाई, यूरिया डालने, कीटनाशक छिड़काव या कटाई का निर्णय लेने वाले किसान।",
    },
    howItWorks: {
      en: "Resolves your city or GPS coordinates (only when you grant permission) inside /crop-predictor and requests current conditions and forecasts from KisaanBuddy's weather endpoints.",
      hi: "/crop-predictor में आपकी चुनी हुई जगह या GPS लोकेशन के आधार पर KisaanBuddy के मौसम API से ताज़ा और आगामी दिनों का पूर्वानुमान प्राप्त करता है।",
    },
    requiredInformation: {
      en: ["Village/town/city name, or browser GPS location permission"],
      hi: ["गांव, कस्बे या शहर का नाम, अथवा ब्राउज़र GPS लोकेशन अनुमति"],
    },
    steps: [
      {
        id: "weather-step-1",
        title: { en: "Set your farm location", hi: "अपने खेत का स्थान चुनें" },
        quickSummary: {
          en: "Type your city/district manually if you prefer not to share GPS.",
          hi: "अगर GPS नहीं देना चाहते तो शहर/जिला हाथ से लिखें।",
        },
        instruction: {
          en: "Open /crop-predictor and fill Farm Profile / Location Search with your district or town (or tap GPS if you want browser coordinates) to load the Weather Intelligence panel.",
          hi: "/crop-predictor खोलें और मौसम व फ़सल अनुभाग के लिए अपना जिला/शहर लिखें या GPS बटन दबाएं।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/weather-forecast.webp",
          alt: {
            en: "KisaanBuddy Weather Intelligence page with location search and forecast view",
            hi: "KisaanBuddy मौसम पूर्वानुमान पेज जिसमें स्थान खोज और मौसम कार्ड दिख रहे हैं",
          },
          caption: {
            en: "Search any town or use GPS to view local forecast and spray timing guidance.",
            hi: "स्थानीय मौसम और छिड़काव सलाह देखने के लिए शहर खोजें या GPS का उपयोग करें।",
          },
          annotations: [
            {
              id: "weather-loc",
              xPct: 40,
              yPct: 36,
              label: { en: "Location Search / GPS", hi: "स्थान खोज / GPS" },
              description: {
                en: "Enter your district or town manually whenever browser GPS is disabled.",
                hi: "GPS बंद होने पर भी आप यहाँ अपना शहर या जिला चुन सकते हैं।",
              },
            },
            {
              id: "weather-card",
              xPct: 75,
              yPct: 48,
              label: { en: "Conditions & Spray Window", hi: "मौसम व छिड़काव स्थिति" },
              description: {
                en: "Inspect wind speed, rain probability, and temperature before spraying.",
                hi: "दवा छिड़काव से पहले हवा, बारिश और तापमान जांचें।",
              },
            },
          ],
        },
      },
      {
        id: "weather-step-2",
        title: {
          en: "Check wind speed and rain before spraying",
          hi: "छिड़काव से पहले हवा की गति और बारिश जांचें",
        },
        instruction: {
          en: "Review the Spray Advisory section. Avoid spraying when heavy rain is forecast or wind speeds are high, as spray drifts and washes off.",
          hi: "स्प्रे सलाह खंड देखें। तेज हवा या भारी बारिश के समय छिड़काव न करें क्योंकि दवा उड़ या बह जाती है।",
        },
      },
    ],
    interpretingResults: {
      en: "Use forecast windows as planning guidance alongside local sky conditions. Note that cached pages cannot display live weather updates when your phone is offline.",
      hi: "पूर्वानुमान को स्थानीय मौसम के साथ मिलाकर निर्णय लें। ध्यान रखें कि इंटरनेट बंद होने पर पुराना कैश डेटा लाइव मौसम नहीं होता।",
    },
    importantTerms: ["spray-window"],
    dataSources: {
      en: ["Configured meteorological feeds via /api/weather/* (demo weather disabled)"],
      hi: ["/api/weather/* द्वारा कॉन्फ़िगर किए गए आधिकारिक मौसम स्रोत (नकली डेमो बंद)"],
    },
    commonMistakes: {
      en: [
        "Broadcasting urea right before heavy rainfall, causing nutrient leaching.",
        "Spraying pesticides at midday in strong wind or temperatures above 38°C.",
      ],
      hi: [
        "भारी बारिश से ठीक पहले यूरिया डालना, जिससे खाद बह जाती है।",
        "दोपहर की तेज धूप या तेज हवा में कीटनाशक छिड़काव करना।",
      ],
    },
    troubleshooting: {
      en: [
        "If GPS permission is denied, enter your nearest town or district manually in the location search box.",
        "If weather providers are temporarily unreachable, check local IMD bulletins or Kisan Call Center (1800-180-1551).",
      ],
      hi: [
        "अगर GPS अनुमति बंद है, तो सर्च बॉक्स में अपने नजदीकी शहर या जिले का नाम लिखें।",
        "अगर मौसम सेवा अस्थायी रूप से उपलब्ध न हो, तो स्थानीय IMD बुलेटिन देखें।",
      ],
    },
    limitations: {
      en: [
        "Hyper-local micro-showers or hailstorms may differ from district-grid weather feeds.",
        "Demo/synthetic weather data is strictly disabled (ENABLE_DEMO_WEATHER = False).",
      ],
      hi: [
        "बहुत स्थानीय स्तर की बारिश या ओलावृष्टि जिले के सामान्य पूर्वानुमान से अलग हो सकती है।",
        "नकली या डेमो मौसम डेटा पूरी तरह बंद रखा गया है।",
      ],
    },
    relatedFaqIds: ["faq-weather-spray", "faq-weather-urea", "faq-weather-wind", "faq-location-gps"],
    relatedArticleSlugs: ["reading-weather-forecasts-spray-irrigation"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/components/crop-predictor/WeatherIntelligenceSection.tsx and frontend-next/src/app/crop-predictor/CropPredictorClient.tsx",
  },
  {
    featureId: marketMeta.id,
    slug: marketMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: marketMeta.name,
    shortSummary: {
      en: "Explore verified tractor and implement reference catalogues alongside genuine farmer/dealer listings and price comparisons.",
      hi: "सत्यापित ट्रैक्टर व उपकरण कैटलॉग और असली किसान/डीलर लिस्टिंग को अलग-अलग पहचान के साथ देखें।",
    },
    category: "mandi-markets",
    audiences: ["marketplace-user", "first-time-farmer"],
    status: marketMeta.status,
    statusNote: marketMeta.statusNote,
    route: marketMeta.route,
    iconName: "Store",
    estimatedMinutes: 4,
    quickGuide: {
      summary: {
        en: "Select your state/district on /marketplace, check whether an item is a Reference Catalogue spec or a Live Listing, and contact sellers directly.",
        hi: "/marketplace पर अपना राज्य/जिला चुनें, देखें कि आइटम रेफरेंस कैटलॉग है या असली लिस्टिंग, और विक्रेता से सीधे बात करें।",
      },
      essentialSteps: {
        en: [
          "Open /marketplace and set your State & District filter.",
          "Check the item badge: Reference Catalogue vs Seller/Dealer Listing.",
          "Open details to compare specs or call/WhatsApp the listed seller.",
        ],
        hi: [
          "/marketplace खोलें और अपना राज्य व जिला चुनें।",
          "आइटम बैज जांचें: रेफरेंस कैटलॉग बनाम असली विक्रेता लिस्टिंग।",
          "विवरण खोलकर तुलना करें या सीधे विक्रेता से संपर्क करें।",
        ],
      },
    },
    whatItDoes: marketMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers comparing tractor/implement specifications, looking for local custom-hiring or dealer contacts, or browsing verified produce listings.",
      hi: "ट्रैक्टर व कृषि यंत्रों की तुलना करने वाले, स्थानीय डीलर खोजने वाले, या उपज खरीदने-बेचने वाले किसान।",
    },
    howItWorks: {
      en: "Filter by state, district, category, or search term. Reference items show technical specs without pretending to be active stock; commercial listings show seller contact and inquiry options.",
      hi: "राज्य, जिला, श्रेणी या नाम से फ़िल्टर करें। रेफरेंस मॉडल केवल तकनीकी जानकारी दिखाते हैं, जबकि सक्रिय लिस्टिंग में विक्रेता संपर्क और पूछताछ विकल्प मिलते हैं।",
    },
    requiredInformation: {
      en: [
        "Equipment category (Tractor, Rotavator, Harvester, Irrigation) or crop produce type",
        "Your state and district for proximity prioritization",
      ],
      hi: [
        "उपकरण श्रेणी (ट्रैक्टर, रोटावेटर, हार्वेस्टर, सिंचाई) या फसल का प्रकार",
        "नजदीकी परिणाम देखने के लिए आपका राज्य और जिला",
      ],
    },
    steps: [
      {
        id: "market-step-1",
        title: {
          en: "Open Marketplace and pick your location",
          hi: "मार्केटप्लेस खोलें और अपना जिला चुनें",
        },
        instruction: {
          en: "Go to /marketplace. Use the location selector to set your state and district so local dealers and listings appear first.",
          hi: "/marketplace खोलें और लोकेशन फ़िल्टर में अपना राज्य व जिला चुनें ताकि नजदीकी डीलर ऊपर दिखें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/marketplace-catalog.webp",
          alt: {
            en: "KisaanBuddy Farm Marketplace showing category filters and equipment cards",
            hi: "KisaanBuddy मार्केटप्लेस जिसमें श्रेणी फ़िल्टर और उपकरण कार्ड दिख रहे हैं",
          },
          caption: {
            en: "Always check whether an item is labeled as a Reference Catalogue model or a live Seller Listing.",
            hi: "हमेशा जांचें कि कोई आइटम 'रेफरेंस कैटलॉग' है या 'असली विक्रेता लिस्टिंग'।",
          },
          annotations: [
            {
              id: "mkt-search",
              xPct: 38,
              yPct: 8,
              label: { en: "Equipment Search Bar", hi: "उपकरण खोज बार" },
              description: {
                en: "Search by tractor brand, rotavator width, or crop name.",
                hi: "ट्रैक्टर ब्रांड, रोटावेटर या फसल के नाम से खोजें।",
              },
            },
            {
              id: "mkt-filters",
              xPct: 14,
              yPct: 52,
              label: { en: "Location & Category Sidebar", hi: "स्थान और श्रेणी फ़िल्टर" },
              description: {
                en: "Select state, district, and machinery type to prioritize nearby results.",
                hi: "नजदीकी परिणाम देखने के लिए राज्य, जिला और श्रेणी चुनें।",
              },
            },
          ],
        },
      },
      {
        id: "market-step-2",
        title: {
          en: "Compare specifications or contact verified dealers",
          hi: "विनिर्देश तुलना करें या डीलर से संपर्क करें",
        },
        instruction: {
          en: "Click any item to inspect specifications, price unit, official portal links (when verified), or send an inquiry / call the listed contact directly.",
          hi: "किसी भी आइटम पर क्लिक करके तकनीकी विवरण, मूल्य इकाई, आधिकारिक वेबसाइट लिंक देखें या सीधे संपर्क करें।",
        },
      },
    ],
    interpretingResults: {
      en: "A Reference Catalogue entry is informational only and is not automatically available to buy or rent on the platform. KisaanBuddy does not process fake online payments—agreements happen directly with verified sellers or dealers.",
      hi: "रेफरेंस कैटलॉग की प्रविष्टि केवल जानकारी के लिए है—यह अपने-आप बिक्री के लिए उपलब्ध स्टॉक नहीं मानी जाती। KisaanBuddy पर नकली ऑनलाइन पेमेंट नहीं होता; सौदा सीधे विक्रेता से होता है।",
    },
    dataSources: {
      en: ["Verified equipment specification records (machinery-image-mapping.json) & dealer/seller inventory endpoints"],
      hi: ["सत्यापित मशीनरी विनिर्देश रिकॉर्ड व वास्तविक विक्रेता/डीलर लिस्टिंग API"],
    },
    commonMistakes: {
      en: [
        "Confusing manufacturer reference specifications with an active local rental listing.",
        "Paying advance money online without inspecting machinery or verifying dealer credentials.",
      ],
      hi: [
        "कंपनी के रेफरेंस मॉडल को स्थानीय किराए की सक्रिय लिस्टिंग समझ लेना।",
        "मशीन की जांच और डीलर सत्यापन के बिना ऑनलाइन अग्रिम भुगतान करना।",
      ],
    },
    troubleshooting: {
      en: [
        "If an official manufacturer link says unavailable, it means KisaanBuddy has not verified that external URL—use the direct dealer callback or inquiry instead.",
      ],
      hi: [
        "अगर किसी उपकरण का आधिकारिक वेबसाइट लिंक उपलब्ध न दिखे, तो इसका अर्थ है कि वह URL अभी सत्यापित नहीं है—सीधे डीलर संपर्क का उपयोग करें।",
      ],
    },
    limitations: {
      en: [
        "No online escrow or automated checkout is active inside the marketplace.",
        "Listings without verified photographs are excluded rather than filled with generic placeholders.",
      ],
      hi: [
        "मार्केटप्लेस में अभी ऑनलाइन पेमेंट या एस्क्रो प्रणाली सक्रिय नहीं है।",
        "बिना असली फोटो वाले आइटमों में नकली या रैंडम फोटो नहीं लगाए जाते।",
      ],
    },
    relatedFaqIds: ["faq-market-catalog-vs-listing", "faq-market-payment", "faq-market-safety"],
    relatedArticleSlugs: ["machinery-reference-vs-live-listings"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/marketplace/MarketplaceClient.tsx and AGENTS.md",
  },
  {
    featureId: workerMeta.id,
    slug: workerMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: workerMeta.name,
    shortSummary: {
      en: "Find farm labour crews, post agricultural jobs, register as a worker, and check state wage benchmarks.",
      hi: "खेती के लिए मजदूर खोजें, काम पोस्ट करें, श्रमिक के रूप में पंजीकरण करें और राज्य मजदूरी दरें देखें।",
    },
    category: "labour-schemes",
    audiences: ["worker", "first-time-farmer"],
    status: workerMeta.status,
    statusNote: workerMeta.statusNote,
    route: workerMeta.route,
    iconName: "Users",
    estimatedMinutes: 4,
    quickGuide: {
      summary: {
        en: "Use /worker-connect to find workers, browse open farm jobs, register your worker profile, or verify state wage benchmarks.",
        hi: "/worker-connect से कृषि मजदूर खोजें, काम देखें, श्रमिक पंजीकरण करें या राज्य मजदूरी दरें जांचें।",
      },
      essentialSteps: {
        en: [
          "Open /worker-connect and choose your tab (Find AgriLabour, Find Jobs, or Worker Registration).",
          "Filter by your state and task category (e.g., Harvesting, Transplanting).",
          "Check Wage Benchmarks before finalizing terms directly by phone.",
        ],
        hi: [
          "/worker-connect खोलें और सही टैब चुनें (मजदूर खोजें, काम खोजें या श्रमिक पोर्टल)।",
          "अपना राज्य और कार्य श्रेणी चुनें (जैसे कटाई, रोपाई)।",
          "फोन पर बात करने से पहले राज्य मजदूरी मानक टैब देखें।",
        ],
      },
    },
    whatItDoes: workerMeta.workflowSummary,
    whoShouldUse: {
      en: "Both farmers hiring skilled agricultural crews and farm workers looking for verified seasonal work.",
      hi: "मजदूर तलाश रहे किसान और खेती का काम खोज रहे श्रमिक या कटाई गैंग।",
    },
    howItWorks: {
      en: "Switch between Find AgriLabour, Find Jobs, Post Job, Worker Registration (`?tab=worker_portal`), and Wage Benchmarks (`?tab=wage_benchmarks`).",
      hi: "मजदूर खोजें, काम खोजें, काम पोस्ट करें, श्रमिक पोर्टल (`?tab=worker_portal`) और मजदूरी दरें (`?tab=wage_benchmarks`) टैब में से चुनें।",
    },
    requiredInformation: {
      en: [
        "For workers: name, phone number, district/state, skill category (e.g., Harvesting, Transplanting), and expected daily wage",
        "For farmers: task type, number of workers needed, start date, location, and offered wage",
      ],
      hi: [
        "श्रमिकों के लिए: नाम, फोन नंबर, राज्य/जिला, कार्य श्रेणी (जैसे कटाई, रोपाई) और अपेक्षित दैनिक मजदूरी",
        "किसानों के लिए: कार्य का प्रकार, मजदूरों की संख्या, तारीख, स्थान और तय मजदूरी",
      ],
    },
    steps: [
      {
        id: "worker-step-1",
        title: {
          en: "Select Worker Portal to register or Find Jobs to apply",
          hi: "पंजीकरण के लिए 'श्रमिक पोर्टल' या काम के लिए 'काम खोजें' चुनें",
        },
        instruction: {
          en: "Open /worker-connect. Workers can go directly to /worker-connect?tab=worker_portal to create a profile or browse active postings under Find Jobs.",
          hi: "/worker-connect खोलें। श्रमिक सीधे ?tab=worker_portal से पंजीकरण कर सकते हैं या 'काम खोजें' में उपलब्ध कार्य देख सकते हैं।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/worker-connect-portal.webp",
          alt: {
            en: "KisaanBuddy AgriLabour page showing worker registration and job tabs",
            hi: "KisaanBuddy AgriLabour पेज जिसमें श्रमिक पंजीकरण और काम के टैब दिख रहे हैं",
          },
          caption: {
            en: "Choose from 12 standard agricultural task categories including ploughing, transplanting, weeding, spraying, and harvesting.",
            hi: "जुताई, रोपाई, निराई, छिड़काव और कटाई सहित 12 मानक कृषि श्रेणियों में से चुनें।",
          },
          annotations: [
            {
              id: "wc-tabs",
              xPct: 54,
              yPct: 21,
              label: { en: "5 AgriLabour Tabs", hi: "5 AgriLabour टैब" },
              description: {
                en: "Switch cleanly between Find AgriLabour, Find Jobs, Post Job, Worker Portal, and Wage Benchmarks.",
                hi: "मजदूर खोज, काम खोज, काम पोस्ट, श्रमिक पंजीकरण और मजदूरी दरें चुनें।",
              },
            },
            {
              id: "wc-form",
              xPct: 50,
              yPct: 44,
              label: { en: "AgriLabour Availability Portal", hi: "श्रमिक पोर्टल व पंजीकरण" },
              description: {
                en: "Manage availability status, primary farm operations, and contact details.",
                hi: "उपलब्धता स्थिति, कृषि कार्य कौशल और संपर्क विवरण दर्ज करें।",
              },
            },
          ],
        },
      },
      {
        id: "worker-step-2",
        title: {
          en: "Check Wage Benchmarks before finalizing rates",
          hi: "मजदूरी तय करने से पहले राज्य मजदूरी दरें जांचें",
        },
        instruction: {
          en: "Open the Wage Benchmarks tab to review published state reference rates before confirming terms directly by phone.",
          hi: "फोन पर बात पक्की करने से पहले 'मजदूरी दरें' टैब में प्रकाशित राज्य मानक दरें देखें।",
        },
      },
    ],
    interpretingResults: {
      en: "Wage benchmarks are indicative reference figures; actual daily or piece-rate wages are agreed mutually between farmer and worker.",
      hi: "मजदूरी दरें संदर्भ मानक हैं; अंतिम दैनिक या ठेका मजदूरी किसान और श्रमिक की आपसी सहमति से तय होती है।",
    },
    dataSources: {
      en: ["Verified worker postings & state agricultural wage benchmark references via /api/worker-connect/*"],
      hi: ["/api/worker-connect/* द्वारा पंजीकृत श्रमिक व राज्य कृषि मजदूरी मानक"],
    },
    commonMistakes: {
      en: [
        "Leaving skill categories or district blank during worker registration, making profiles harder to find.",
        "Not clarifying accommodation, meal, or transport terms before confirming a multi-day harvest crew.",
      ],
      hi: [
        "पंजीकरण में जिला या कार्य श्रेणी खाली छोड़ देना।",
        "कटाई टीम बुलाने से पहले रहने, खाने या आने-जाने की शर्तें स्पष्ट न करना।",
      ],
    },
    troubleshooting: {
      en: [
        "If no workers appear in a specific sub-category, select 'All Categories' and widen the filter to your state.",
      ],
      hi: [
        "अगर किसी विशेष श्रेणी में श्रमिक न मिलें, तो 'All Categories' चुनकर पूरे राज्य में खोजें।",
      ],
    },
    limitations: {
      en: [
        "KisaanBuddy facilitates discovery and contact only; it does not act as a labour contractor or handle payroll.",
      ],
      hi: [
        "KisaanBuddy केवल संपर्क और जानकारी का माध्यम है; यह ठेकेदार या वेतन भुगतान मंच नहीं है।",
      ],
    },
    relatedFaqIds: ["faq-worker-register", "faq-worker-wages", "faq-worker-safety"],
    relatedArticleSlugs: ["agrilabour-fair-wages-and-hiring-guide"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/worker-connect/WorkerConnectClient.tsx",
  },
  {
    featureId: schemesMeta.id,
    slug: schemesMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: schemesMeta.name,
    shortSummary: {
      en: "Discover Central and State agricultural schemes (PM-KISAN, PMFBY, KCC, PMKSY), check basic eligibility, and review document checklists.",
      hi: "पीएम-किसान, फसल बीमा, KCC और सिंचाई सब्सिडी जैसी योजनाओं की पात्रता व आवश्यक दस्तावेज़ जांचें।",
    },
    category: "labour-schemes",
    audiences: ["first-time-farmer", "crop-grower", "worker"],
    status: schemesMeta.status,
    statusNote: schemesMeta.statusNote,
    route: schemesMeta.route,
    iconName: "Landmark",
    estimatedMinutes: 5,
    quickGuide: {
      summary: {
        en: "Enter your state and landholding on /schemes, inspect required documents, and apply on the official .gov.in portal or CSC.",
        hi: "/schemes पर अपना राज्य व जमीन विवरण डालें, ज़रूरी कागज़ देखें और आधिकारिक .gov.in पोर्टल या CSC से आवेदन करें।",
      },
      essentialSteps: {
        en: [
          "Open /schemes and enter your state, landholding, and crop activities.",
          "Inspect Potential Match schemes and open their document checklists.",
          "Use the verified .gov.in link or visit a CSC with Aadhaar and land records.",
        ],
        hi: [
          "/schemes खोलें और राज्य, जमीन रकबा व गतिविधि चुनें।",
          "संभावित पात्र योजनाओं के आवश्यक दस्तावेज़ सूची पढ़ें।",
          "आधिकारिक .gov.in पोर्टल या नजदीकी CSC केंद्र से आवेदन करें।",
        ],
      },
    },
    whatItDoes: schemesMeta.workflowSummary,
    whoShouldUse: {
      en: "Landholding farmers, tenant farmers (where state schemes apply), and FPO/SHG members checking scheme criteria and paperwork.",
      hi: "भूमिधर किसान, बटाईदार किसान (जहाँ राज्य योजना लागू हो) और FPO/SHG सदस्य।",
    },
    howItWorks: {
      en: "Fill out the Eligibility Finder or browse All Schemes. The tool compares your inputs against stored scheme criteria and marks each scheme as Potential Match, More Information Required, or Appears Not to Match Published Criteria.",
      hi: "पात्रता जांच फ़ॉर्म भरें या सभी योजनाएं देखें। टूल आपकी जानकारी को प्रकाशित शर्तों से मिलाकर संभावित पात्रता और ज़रूरी दस्तावेज़ दिखाता है।",
    },
    requiredInformation: {
      en: [
        "State and district",
        "Approximate landholding size (in acres) and ownership/tenure type",
        "Primary crops or activities (e.g., irrigation, machinery, insurance)",
      ],
      hi: [
        "राज्य और जिला",
        "जमीन का अनुमानित क्षेत्रफल (एकड़ में) और स्वामित्व/बटाई स्थिति",
        "मुख्य फसलें या आवश्यकता (जैसे सिंचाई, मशीनरी, फसल बीमा)",
      ],
    },
    steps: [
      {
        id: "schemes-step-1",
        title: {
          en: "Run the Eligibility Finder or search by scheme name",
          hi: "पात्रता खोजक भरें या योजना के नाम से खोजें",
        },
        instruction: {
          en: "Open /schemes. Enter your state, landholding, and irrigation details under Find Schemes, or switch to All Schemes to search directly (e.g., PM-Kisan).",
          hi: "/schemes खोलें। 'पात्रता जांचें' में अपनी जानकारी भरें या 'सभी योजनाएं' में जाकर सीधे योजना का नाम खोजें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/schemes-finder.webp",
          alt: {
            en: "KisaanBuddy Government Schemes eligibility finder and scheme cards",
            hi: "KisaanBuddy सरकारी योजनाएं पात्रता खोजक और योजना कार्ड",
          },
          caption: {
            en: "Filter central and state schemes, save checklists locally, and follow official .gov.in portals.",
            hi: "केंद्र व राज्य योजनाओं को छांटें और आधिकारिक .gov.in पोर्टल लिंक देखें।",
          },
          annotations: [
            {
              id: "sch-tabs",
              xPct: 48,
              yPct: 4,
              label: { en: "Scheme Finder Header Bar", hi: "योजना खोजक टैब" },
              description: {
                en: "Switch between All Schemes, PM-Kisan, and Check Eligibility in the top bar.",
                hi: "शीर्ष बार में सभी योजनाएं, पीएम-किसान और पात्रता जांच के बीच बदलें।",
              },
            },
            {
              id: "sch-form",
              xPct: 22,
              yPct: 58,
              label: { en: "Verified Scheme Cards & Official Portals", hi: "सत्यापित योजना कार्ड और पोर्टल" },
              description: {
                en: "Compare benefits and eligibility, then follow Official Portal links directly to .gov.in.",
                hi: "लाभ व पात्रता देखें और सीधे .gov.in आधिकारिक पोर्टल लिंक खोलें।",
              },
            },
          ],
        },
      },
      {
        id: "schemes-step-2",
        title: {
          en: "Review the Document Checklist and apply on the official portal",
          hi: "दस्तावेज़ सूची जांचें और आधिकारिक सरकारी पोर्टल पर आवेदन करें",
        },
        instruction: {
          en: "Open a scheme card to check Aadhaar, land record (Khasra/Khatauni), bank seeding, and cut-off date requirements, then click through to the official .gov.in portal or visit your nearest CSC.",
          hi: "योजना कार्ड खोलकर आधार, खसरा/खतौनी, बैंक लिंकिंग और अंतिम तिथि जांचें, फिर आधिकारिक .gov.in पोर्टल या नजदीकी CSC केंद्र से आवेदन करें।",
        },
      },
    ],
    interpretingResults: {
      en: "'Potential Match' is an informational pre-check based on published guidelines, not a government approval guarantee. Always confirm active application windows at your block agriculture office or CSC.",
      hi: "'संभावित पात्रता' केवल प्रकाशित नियमों पर आधारित प्रारंभिक जांच है, सरकारी स्वीकृति की गारंटी नहीं। अंतिम पुष्टि ब्लॉक कृषि कार्यालय या CSC पर करें।",
    },
    importantTerms: ["ekyc-dbt"],
    dataSources: {
      en: ["Official Central/State scheme guidelines (pmkisan.gov.in, pmfby.gov.in, pmksy.gov.in, soilhealth.dac.gov.in)"],
      hi: ["आधिकारिक केंद्र/राज्य योजना दस्तावेज़ (pmkisan.gov.in, pmfby.gov.in, pmksy.gov.in)"],
    },
    commonMistakes: {
      en: [
        "Missing PM-KISAN e-KYC or Aadhaar-bank seeding, which pauses instalments.",
        "Waiting until after seasonal PMFBY cut-off dates (typically July for Kharif, December for Rabi).",
      ],
      hi: [
        "पीएम-किसान e-KYC या बैंक-आधार सीडिंग न करवाना, जिससे किस्त रुक जाती है।",
        "फसल बीमा (PMFBY) की अंतिम तिथि निकल जाने के बाद आवेदन करना।",
      ],
    },
    troubleshooting: {
      en: [
        "If an external government portal loads slowly, try early morning or visit a Common Service Centre (CSC) with your documents.",
      ],
      hi: [
        "अगर सरकारी पोर्टल धीमा खुले, तो सुबह जल्दी प्रयास करें या अपने दस्तावेज़ लेकर नजदीकी CSC केंद्र जाएं।",
      ],
    },
    limitations: {
      en: [
        "KisaanBuddy does not submit government applications on your behalf or collect Aadhaar/OTP for portals.",
        "State subsidy amounts and deadlines can change by official notification.",
      ],
      hi: [
        "KisaanBuddy आपकी ओर से सरकारी पोर्टल पर फॉर्म जमा नहीं करता और न ही सरकारी आधार OTP मांगता है।",
        "राज्य की सब्सिडी दरें और तिथियां सरकारी आदेश के अनुसार बदल सकती हैं।",
      ],
    },
    relatedFaqIds: ["faq-schemes-apply", "faq-schemes-pmkisan", "faq-schemes-pmfby"],
    relatedArticleSlugs: ["pm-kisan-kcc-pmfby-checklist", "pmksy-drip-irrigation-and-solar-pumps"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/schemes/SchemesClient.tsx and backend/data/knowledge/schemes.md",
  },
  {
    featureId: diaryMeta.id,
    slug: diaryMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: diaryMeta.name,
    shortSummary: {
      en: "Log seed, fertilizer, irrigation, and labour expenses alongside harvest income to track true farm profit.",
      hi: "बीज, खाद, सिंचाई और मजदूरी के खर्च के साथ फसल बिक्री की आय लिखकर असली मुनाफा जानें।",
    },
    category: "records-account",
    audiences: ["crop-grower", "first-time-farmer"],
    status: diaryMeta.status,
    statusNote: diaryMeta.statusNote,
    route: diaryMeta.route,
    iconName: "BookOpen",
    estimatedMinutes: 3,
    quickGuide: {
      summary: {
        en: "Sign in to save real farm expenses & income on /khet-diary, or preview the ledger layout in guest demonstration mode.",
        hi: "अपना असली खर्च व आय सहेजने के लिए लॉगिन करके /khet-diary उपयोग करें, या अतिथि मोड में उदाहरण देखें।",
      },
      essentialSteps: {
        en: [
          "Sign in via /login so entries save to your account (guests see sample demos).",
          "Choose Expense, Income, or Activity and enter crop name and ₹ amount.",
          "Review seasonal net balance or print from /reports.",
        ],
        hi: [
          "स्थायी रिकॉर्ड के लिए /login करें (अतिथि मोड में उदाहरण पंक्तियाँ दिखती हैं)।",
          "खर्च, आय या गतिविधि चुनें और फसल व ₹ राशि लिखें।",
          "मौसमी शुद्ध मुनाफा देखें या /reports से प्रिंट करें।",
        ],
      },
    },
    whatItDoes: diaryMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers who want season-by-season cost visibility for personal accounting, KCC credit reviews, or crop insurance documentation.",
      hi: "वे किसान जो हर मौसम की लागत, बचत, KCC बैंक समीक्षा या फसल बीमा के लिए साफ़ रिकॉर्ड रखना चाहते हैं।",
    },
    howItWorks: {
      en: "Choose Expense, Income, or Activity, enter the crop name, description, and amount (for financial entries), and submit. Signed-in users persist records via `/api/farmer/activities`; Reports can print summaries.",
      hi: "खर्च, आय या गतिविधि चुनें, फसल का नाम, विवरण और राशि भरें। लॉगिन किए हुए किसानों का डेटा खाते में सहेजा जाता है और रिपोर्ट्स से प्रिंट किया जा सकता है।",
    },
    requiredInformation: {
      en: [
        "Crop name (e.g., Wheat, Paddy, Mustard)",
        "Activity or expense description and amount in ₹",
        "Free KisaanBuddy account (required to save persistent personal records)",
      ],
      hi: [
        "फसल का नाम (जैसे गेहूं, धान, सरसों)",
        "कार्य या खर्च का विवरण और राशि (₹ में)",
        "स्थायी व्यक्तिगत रिकॉर्ड सहेजने के लिए निशुल्क KisaanBuddy खाता",
      ],
    },
    steps: [
      {
        id: "diary-step-1",
        title: {
          en: "Sign in to save real farm records",
          hi: "असली रिकॉर्ड सहेजने के लिए लॉगिन करें",
        },
        instruction: {
          en: "Open /khet-diary. Guests will see 'Sample Demonstration' rows; sign in via /login if you want entries saved permanently to your farm account.",
          hi: "/khet-diary खोलें। बिना लॉगिन के केवल 'Sample Demonstration' उदाहरण दिखते हैं; अपना असली हिसाब सहेजने के लिए /login से लॉगिन करें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/khet-diary-ledger.webp",
          alt: {
            en: "KisaanBuddy Khet Diary farm ledger showing entry form and sample demonstration rows",
            hi: "KisaanBuddy खेत डायरी बहीखाता जिसमें प्रविष्टि फॉर्म और उदाहरण दिख रहे हैं",
          },
          caption: {
            en: "Guest mode marks rows clearly as Sample Demonstration; sign in to persist your own farm entries.",
            hi: "अतिथि मोड में उदाहरण स्पष्ट लेबल होते हैं; अपना हिसाब सहेजने के लिए लॉगिन करें।",
          },
          annotations: [
            {
              id: "kd-form",
              xPct: 18,
              yPct: 76,
              label: { en: "Add Ledger Entry Form", hi: "नया रिकॉर्ड जोड़ें फॉर्म" },
              description: {
                en: "Select Expense, Income, or Activity, enter crop name and ₹ amount.",
                hi: "खर्च, आय या गतिविधि चुनें और फसल व राशि दर्ज करें।",
              },
            },
            {
              id: "kd-rows",
              xPct: 78,
              yPct: 75,
              label: { en: "Entries & Demo Label", hi: "प्रविष्टियाँ और उदाहरण लेबल" },
              description: {
                en: "Guest sessions display Sample Demonstration entries; logged-in accounts load saved database records.",
                hi: "लॉगिन होने पर आपका असली डेटाबेस रिकॉर्ड दिखता है।",
              },
            },
          ],
        },
      },
      {
        id: "diary-step-2",
        title: {
          en: "Add an Expense, Income, or Field Activity",
          hi: "खर्च, आय या खेत गतिविधि जोड़ें",
        },
        instruction: {
          en: "Select the entry type, write a clear title (e.g., '2 bags Urea for Wheat'), enter the ₹ amount, and submit.",
          hi: "प्रविष्टि का प्रकार चुनें, साफ़ विवरण लिखें (जैसे 'गेहूं के लिए 2 बोरी यूरिया'), राशि दर्ज करें और जोड़ें।",
        },
      },
    ],
    interpretingResults: {
      en: "Subtract total expenses from total sales income for each crop cycle and divide by cultivated acres to compute net return per acre.",
      hi: "हर फसल चक्र की कुल बिक्री आय में से कुल खर्च घटाएं और कुल एकड़ से भाग देकर प्रति एकड़ शुद्ध लाभ निकालें।",
    },
    commonMistakes: {
      en: [
        "Forgetting to record small cash expenses like diesel, sprayer rent, or family/casual labour.",
        "Entering guest-session demo entries expecting them to sync without signing in.",
      ],
      hi: [
        "डीजल, स्प्रेयर किराया या छोटे नकद खर्च लिखना भूल जाना।",
        "बिना लॉगिन किए अतिथि सत्र की प्रविष्टियों को स्थायी खाता डेटा समझ लेना।",
      ],
    },
    troubleshooting: {
      en: [
        "If entries do not appear after refreshing, confirm you are logged in to your KisaanBuddy account.",
      ],
      hi: [
        "अगर पेज रीफ़्रेश करने पर प्रविष्टियां न दिखें, तो सुनिश्चित करें कि आप अपने खाते में लॉगिन हैं।",
      ],
    },
    limitations: {
      en: [
        "Khet Diary is an internal record-keeping logbook, not a GST invoicing or tax-filing tool.",
      ],
      hi: [
        "खेत डायरी कृषि हिसाब रखने का बहीखाता है, यह GST बिलिंग या टैक्स फाइलिंग सॉफ्टवेयर नहीं है।",
      ],
    },
    relatedFaqIds: ["faq-diary-entries", "faq-diary-guest", "faq-diary-profit"],
    relatedArticleSlugs: ["khet-diary-cost-tracking-and-kcc"],
    practiceMode: {
      title: {
        en: "Practice Mode: Sample Per-Acre Profit Math",
        hi: "अभ्यास मोड: प्रति एकड़ मुनाफा गणना उदाहरण",
      },
      description: {
        en: "Preview how Khet Diary computes net return without saving anything to a database.",
        hi: "डेटाबेस में कुछ भी सहेजे बिना प्रति एकड़ शुद्ध मुनाफे की गणना समझें।",
      },
      sampleInputs: [
        { label: { en: "Sample Crop Area", hi: "उदाहरण क्षेत्रफल" }, value: "2 acres (Demo)" },
        { label: { en: "Sample Total Expenses", hi: "उदाहरण कुल खर्च" }, value: "₹24,000 (Seeds + NPK + Labour)" },
        { label: { en: "Sample Harvest Sales", hi: "उदाहरण फसल बिक्री" }, value: "₹62,000" },
      ],
      simulatedOutcome: {
        en: "Net Return = ₹62,000 − ₹24,000 = ₹38,000 total, or ₹19,000 net return per acre.",
        hi: "शुद्ध लाभ = ₹62,000 − ₹24,000 = ₹38,000 कुल, अर्थात ₹19,000 प्रति एकड़।",
      },
      disclaimer: {
        en: "Practice values only—no record is created or saved.",
        hi: "यह केवल अभ्यास गणना है—कोई रिकॉर्ड सहेजा नहीं गया।",
      },
    },
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/khet-diary/KhetDiaryClient.tsx and khet-diary-guide-i18n.ts",
  },
  {
    featureId: dashboardMeta.id,
    slug: dashboardMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: dashboardMeta.name,
    shortSummary: {
      en: "Sign in to manage personal farm plots, crop profiles, task planners, and printable agricultural reports.",
      hi: "लॉगिन करके अपने खेत के प्लॉट, फसल प्रोफ़ाइल, कार्य योजना और प्रिंट करने योग्य रिपोर्ट संभालें।",
    },
    category: "records-account",
    audiences: ["crop-grower", "first-time-farmer"],
    status: dashboardMeta.status,
    statusNote: dashboardMeta.statusNote,
    route: dashboardMeta.route,
    iconName: "LayoutDashboard",
    estimatedMinutes: 4,
    quickGuide: {
      summary: {
        en: "Create an account on /signup or log in on /login to unlock /dashboard, /profile, /crops, and /reports.",
        hi: "/signup पर खाता बनाएं या /login करें ताकि /dashboard, /profile, /crops और /reports खुल सकें।",
      },
      essentialSteps: {
        en: [
          "Sign in via /login (email/password or OTP when enabled).",
          "Add your district, land size, and active crops on /profile.",
          "Review KPIs and tasks on /dashboard or print summaries on /reports.",
        ],
        hi: [
          "/login से साइन इन करें (ईमेल/पासवर्ड या OTP)।",
          "/profile पर अपना जिला, रकबा और फसलें दर्ज करें।",
          "/dashboard पर कार्य देखें या /reports से सारांश प्रिंट करें।",
        ],
      },
    },
    whatItDoes: dashboardMeta.workflowSummary,
    whoShouldUse: {
      en: "Registered farmers who want personalized plot tracking, saved crop analyses, and printable season reports.",
      hi: "पंजीकृत किसान जो अपने प्लॉट, सहेजे गए विश्लेषण और मौसमी रिपोर्ट संभालना चाहते हैं।",
    },
    howItWorks: {
      en: "AuthGate checks your cookie-backed session before rendering `/dashboard`, `/profile`, `/farmer-profile`, `/crops`, `/reports`, or `/settings`. Unauthenticated visitors are redirected cleanly to `/login?next=...`.",
      hi: "`AuthGate` लॉगिन सत्र की जांच के बाद ही `/dashboard`, `/profile`, `/crops`, `/reports` और `/settings` खोलता है; बिना लॉगिन उपयोगकर्ता `/login` पर जाते हैं।",
    },
    requiredInformation: {
      en: [
        "Registered KisaanBuddy account credentials (email/phone + password or OTP)",
        "Farm location, acreage, and crop details for /profile",
      ],
      hi: [
        "पंजीकृत KisaanBuddy खाता (ईमेल/फोन + पासवर्ड या OTP)",
        "/profile के लिए खेत का स्थान, क्षेत्रफल और मुख्य फसलें",
      ],
    },
    steps: [
      {
        id: "dash-step-1",
        title: {
          en: "Sign in or create a free account",
          hi: "साइन इन करें या निशुल्क खाता बनाएं",
        },
        instruction: {
          en: "Visit /login (or /signup for new users). After authentication, you will be redirected back to your requested farm workspace.",
          hi: "/login (या नए उपयोगकर्ता /signup) खोलें। लॉगिन के बाद आप सीधे अपने खेत डैशबोर्ड पर पहुंच जाएंगे।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/account-login.webp",
          alt: {
            en: "KisaanBuddy Login screen for authenticated farmer dashboard access",
            hi: "KisaanBuddy लॉगिन स्क्रीन जिससे किसान डैशबोर्ड खुलता है",
          },
          caption: {
            en: "Protected routes (/dashboard, /profile, /reports, /crops, /settings) require signing in so private farm records stay secure.",
            hi: "निजी खेत रिकॉर्ड सुरक्षित रखने के लिए /dashboard, /profile, /reports, /crops और /settings पर लॉगिन आवश्यक है।",
          },
          annotations: [
            {
              id: "login-form",
              xPct: 50,
              yPct: 50,
              label: { en: "Farmer Sign-In Panel", hi: "किसान लॉगिन पैनल" },
              description: {
                en: "Sign in with registered credentials; AuthGate redirects safely back after verification.",
                hi: "पंजीकृत विवरण से लॉगिन करें; सत्यापन के बाद डैशबोर्ड अपने-आप खुलता है।",
              },
            },
          ],
        },
      },
      {
        id: "dash-step-2",
        title: {
          en: "Complete My Farm Profile and review Dashboard KPIs",
          hi: "'मेरा खेत' प्रोफ़ाइल भरें और डैशबोर्ड जांचें",
        },
        instruction: {
          en: "Add your field plots under /profile or /crops, then use /dashboard to monitor tasks, saved recommendations, and recent Khet Diary entries.",
          hi: "/profile या /crops में प्लॉट जोड़ें, फिर /dashboard पर कार्य सूची और हाल की डायरी प्रविष्टियां देखें।",
        },
      },
    ],
    interpretingResults: {
      en: "Dashboard widgets display only real records saved to your account and honest offline states when optional sensors or live weather feeds are unavailable.",
      hi: "डैशबोर्ड केवल आपके खाते में सहेजा गया असली डेटा दिखाता है और सेंसर या मौसम उपलब्ध न होने पर स्पष्ट स्थिति बताता है।",
    },
    commonMistakes: {
      en: [
        "Expecting guest-mode browsing on public pages to appear automatically inside a newly created dashboard account.",
      ],
      hi: [
        "बिना लॉगिन देखी गई जानकारी के नए खाते में अपने-आप जुड़ने की उम्मीद करना।",
      ],
    },
    troubleshooting: {
      en: [
        "If /dashboard redirects to /login, sign in again—your session cookie may have expired or been logged out.",
      ],
      hi: [
        "अगर /dashboard बार-बार /login पर ले जाए, तो पुनः लॉगिन करें—आपका सत्र समाप्त हो चुका हो सकता है।",
      ],
    },
    limitations: {
      en: [
        "OTP SMS delivery and account sync depend on backend auth service availability.",
      ],
      hi: [
        "OTP SMS और खाता सिंक बैकएंड प्रमाणीकरण सेवा की उपलब्धता पर निर्भर हैं।",
      ],
    },
    relatedFaqIds: ["faq-start-guest", "faq-account-login", "faq-account-privacy"],
    relatedArticleSlugs: ["khet-diary-cost-tracking-and-kcc"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/components/AuthGate.tsx and DashboardClient.tsx",
  },
];
