import type { GlossaryTerm } from "./types";

export const AGRICULTURAL_GLOSSARY: GlossaryTerm[] = [
  {
    id: "modal-price",
    term: {
      en: "Modal Price",
      hi: "मॉडल भाव (Modal Price)",
      kn: "ಮಾದರಿ ದರ (Modal Price)",
    },
    shortDef: {
      en: "The auction rate at which the largest quantity of a crop sold on that day in an APMC mandi.",
      hi: "मंडी में उस दिन सबसे अधिक मात्रा में फसल जिस दर पर बिकी हो, उसे मॉडल भाव कहते हैं।",
    },
    detailedNote: {
      en: "Modal Price reflects Fair Average Quality (FAQ) lots better than Maximum Price, which usually applies only to small premium-grade lots.",
      hi: "अधिकतम भाव केवल कुछ उच्च गुणवत्ता वाले ढेरों पर मिलता है, जबकि मॉडल भाव सामान्य अच्छी उपज की वास्तविक स्थिति बताता है।",
    },
    aliases: ["modal rate", "mandi modal", "मॉडल रेट", "सामान्य भाव"],
    category: "mandi-markets",
    relatedGuideSlug: "mandi-prices",
    sourceNote: "AGMARKNET / Directorate of Marketing & Inspection terminology",
  },
  {
    id: "msp",
    term: {
      en: "MSP (Minimum Support Price)",
      hi: "MSP (न्यूनतम समर्थन मूल्य)",
      kn: "MSP (ಕನಿಷ್ಠ ಬೆಂಬಲ ಬೆಲೆ)",
    },
    shortDef: {
      en: "Government-announced baseline price for notified crops recommended by CACP to protect farmers against sharp price drops.",
      hi: "CACP की सिफारिश पर भारत सरकार द्वारा अधिसूचित फसलों के लिए घोषित न्यूनतम मूल्य सुरक्षा।",
    },
    detailedNote: {
      en: "MSP procurement applies at designated government procurement centres for Fair Average Quality (FAQ) produce during procurement windows.",
      hi: "MSP पर खरीद अधिसूचित खरीद केंद्रों और तय समय के भीतर मानक गुणवत्ता वाली फसल के लिए होती है।",
    },
    aliases: ["minimum support price", "सरकारी समर्थन मूल्य", "एमएसपी"],
    category: "mandi-markets",
    relatedGuideSlug: "mandi-prices",
    sourceNote: "Commission for Agricultural Costs and Prices (CACP), Govt. of India",
  },
  {
    id: "apmc-enam",
    term: {
      en: "APMC & eNAM",
      hi: "APMC मंडी और eNAM",
    },
    shortDef: {
      en: "APMC is a regulated state agricultural market yard; eNAM is India's unified electronic trading portal connecting participating APMCs.",
      hi: "APMC राज्य द्वारा विनियमित कृषि मंडी है और eNAM विभिन्न मंडियों को जोड़ने वाला राष्ट्रीय ऑनलाइन व्यापार पोर्टल है।",
    },
    detailedNote: {
      en: "Farmers register for eNAM at their local APMC with Aadhaar, bank details, and land documents for transparent bidding.",
      hi: "किसान अपनी स्थानीय APMC मंडी में आधार, बैंक और जमीन कागज़ात के साथ eNAM पंजीकरण करा सकते हैं।",
    },
    aliases: ["enam", "apmc", "ई-नाम", "मंडी समिति"],
    category: "mandi-markets",
    relatedGuideSlug: "mandi-prices",
    sourceNote: "SFAC eNAM Portal (enam.gov.in)",
  },
  {
    id: "quintal",
    term: {
      en: "Quintal (100 kg)",
      hi: "क्विंटल (100 किलोग्राम)",
    },
    shortDef: {
      en: "Standard Indian wholesale crop weight unit equal to 100 kilograms (10 quintals = 1 metric tonne).",
      hi: "भारत में थोक अनाज तौल की मानक इकाई, जो 100 किलोग्राम के बराबर होती है।",
    },
    detailedNote: {
      en: "All mandi rates shown in ₹/qtl represent price per 100 kg.",
      hi: "मंडी तालिका में ₹/क्विंटल का अर्थ 100 किलो उपज का मूल्य है।",
    },
    aliases: ["qtl", "100 kg", "क्विंटल"],
    category: "mandi-markets",
    relatedGuideSlug: "mandi-prices",
    sourceNote: "Standard Indian agricultural trade measure",
  },
  {
    id: "npk",
    term: {
      en: "NPK (Nitrogen, Phosphorus, Potassium)",
      hi: "NPK (नाइट्रोजन, फास्फोरस, पोटाश)",
      kn: "NPK (ಸಾರಜನಕ, ರಂಜಕ, ಪೊಟ್ಯಾಶ್)",
    },
    shortDef: {
      en: "The three primary macronutrients crops need: N for leaf growth, P for roots & flowering, and K for grain weight & stress tolerance.",
      hi: "तीन मुख्य पोषक तत्व: N (पत्ती-हरियाली), P (जड़ व फूल), और K (दाने का वजन व रोग सहनशीलता)।",
    },
    detailedNote: {
      en: "Soil Health Cards classify N, P, and K as Low, Medium, or High so farmers apply balanced fertilizers rather than overusing Urea.",
      hi: "मृदा स्वास्थ्य कार्ड में NPK को कम, मध्यम या अधिक श्रेणी में दिखाकर संतुलित खाद की सिफारिश दी जाती है।",
    },
    aliases: ["urea", "dap", "mop", "एनपीके", "यूरिया", "डीएमपी", "npk kya hai"],
    category: "soil-weather",
    relatedGuideSlug: "soil-health",
    sourceNote: "ICAR & Soil Health Card Scheme guidelines",
  },
  {
    id: "soil-ph",
    term: {
      en: "Soil pH",
      hi: "मिट्टी का pH मान",
    },
    shortDef: {
      en: "Measures soil acidity or alkalinity on a 0–14 scale. Most Indian crops grow best between pH 6.5 and 7.5.",
      hi: "मिट्टी के अम्लीय या क्षारीय होने का माप (0–14)। अधिकांश फसलों के लिए 6.5 से 7.5 pH सबसे उपयुक्त है।",
    },
    detailedNote: {
      en: "Acidic soil (<6.0) often needs agricultural lime, while alkaline/sodic soil (>8.0) is commonly reclaimed with gypsum based on KVK lab tests.",
      hi: "अम्लीय मिट्टी (<6.0) में कृषि चूना और क्षारीय मिट्टी (>8.0) में KVK सलाह अनुसार जिप्सम उपयोगी होता है।",
    },
    aliases: ["ph", "acidic", "alkaline", "gypsum", "lime", "पीएच"],
    category: "soil-weather",
    relatedGuideSlug: "soil-health",
    sourceNote: "ICAR Soil Science guidelines",
  },
  {
    id: "organic-carbon",
    term: {
      en: "Organic Carbon (OC)",
      hi: "जैविक कार्बन (Organic Carbon)",
    },
    shortDef: {
      en: "Indicator of decomposed organic matter in soil that improves water retention, microbial activity, and fertilizer efficiency.",
      hi: "मिट्टी में सड़े हुए जैविक पदार्थ की मात्रा, जो नमी और खाद की कार्यक्षमता बढ़ाती है।",
    },
    detailedNote: {
      en: "Below 0.5% OC indicates low organic matter; farmyard manure (FYM), compost, and green manures like Dhaincha help rebuild OC.",
      hi: "0.5% से कम जैविक कार्बन होने पर गोबर की खाद, केंचुआ खाद और ढैंचा जैसी हरी खाद से मिट्टी सुधारी जाती है।",
    },
    aliases: ["oc", "humus", "fym", "जैविक कार्बन"],
    category: "soil-weather",
    relatedGuideSlug: "soil-health",
    sourceNote: "ICAR Soil Health Card standards",
  },
  {
    id: "spray-window",
    term: {
      en: "Safe Spray Window & Drift",
      hi: "सुरक्षित छिड़काव समय और ड्रिफ्ट",
    },
    shortDef: {
      en: "Calm, dry morning or late afternoon hours when wind is low and no rain is expected, preventing chemical wash-off or drift.",
      hi: "सुबह या शाम का शांत व सूखा समय जब हवा धीमी हो और बारिश न हो, ताकि दवा उड़े या बहे नहीं।",
    },
    detailedNote: {
      en: "Avoid spraying in strong wind or midday heat above 38°C to protect both crop foliage and neighboring plots.",
      hi: "तेज हवा या दोपहर की तेज गर्मी (38°C+) में छिड़काव से पत्ती झुलसने और दवा उड़ने का खतरा रहता है।",
    },
    aliases: ["spray", "wind", "drift", "mausam", "छिड़काव", "मौसम"],
    category: "soil-weather",
    relatedGuideSlug: "weather-intelligence",
    sourceNote: "KisaanBuddy Agro-Meteorology Reference & spray-window practices",
  },
  {
    id: "phi-days",
    term: {
      en: "Pre-Harvest Interval (PHI)",
      hi: "कटाई पूर्व अंतराल (PHI दिन)",
    },
    shortDef: {
      en: "Minimum waiting days required between the last pesticide/fungicide spray and harvesting the crop safely.",
      hi: "आखिरी कीटनाशक/फफूंदनाशक छिड़काव और फसल कटाई के बीच आवश्यक न्यूनतम सुरक्षित प्रतीक्षा दिन।",
    },
    detailedNote: {
      en: "Ignoring PHI can leave unsafe chemical residues on vegetables or grain. Always read the product label.",
      hi: "PHI पूरा होने से पहले कटाई करने से उपज में रासायनिक अवशेष रह सकते हैं। हमेशा दवा के पैकेट का लेबल पढ़ें।",
    },
    aliases: ["phi", "waiting period", "harvest interval", "प्रतीक्षा अवधि"],
    category: "crop-care",
    relatedGuideSlug: "crop-doctor",
    sourceNote: "CIBRC pesticide safety guidelines",
  },
  {
    id: "cibrc",
    term: {
      en: "CIBRC Approved Formulations",
      hi: "CIBRC अनुमोदित कीटनाशक",
    },
    shortDef: {
      en: "Pesticides and fungicides legally registered by India's Central Insecticides Board & Registration Committee under the Insecticides Act, 1968.",
      hi: "भारत सरकार के केंद्रीय कीटनाशक बोर्ड व पंजीकरण समिति (CIBRC) द्वारा कानूनी रूप से स्वीकृत कृषि दवाएं।",
    },
    detailedNote: {
      en: "KisaanBuddy Crop Doctor advisories reference CIBRC-approved actives rather than unregistered mixtures.",
      hi: "फसल डॉक्टर केवल CIBRC द्वारा मान्य सक्रिय तत्वों का संदर्भ देता है, अनधिकृत मिश्रण का नहीं।",
    },
    aliases: ["cibrc", "registered pesticide", "कीटनाशक पंजीकरण"],
    category: "crop-care",
    relatedGuideSlug: "crop-doctor",
    sourceNote: "Central Insecticides Board & Registration Committee (ppqs.gov.in)",
  },
  {
    id: "ndvi",
    term: {
      en: "NDVI (Normalized Difference Vegetation Index)",
      hi: "NDVI (उपग्रह हरियाली सूचकांक)",
    },
    shortDef: {
      en: "Satellite reflectance indicator measuring live green crop canopy vigor, typically from 0 to 1 for healthy vegetation.",
      hi: "उपग्रह से खेत की हरी फसल घनत्व और सक्रिय बढ़वार मापने वाला सूचकांक।",
    },
    detailedNote: {
      en: "Cloud cover blocks optical Sentinel-2 NDVI readings; field scouting is always needed to find the exact cause of low NDVI patches.",
      hi: "घने बादलों में ऑप्टिकल NDVI डेटा प्रभावित होता है; कम NDVI वाले हिस्से का कारण खेत जाकर ही जांचा जाता है।",
    },
    aliases: ["ndvi", "ndwi", "satellite", "sentinel", "उपग्रह"],
    category: "soil-weather",
    relatedGuideSlug: "satellite-monitoring",
    sourceNote: "Copernicus Sentinel-2 remote sensing documentation",
  },
  {
    id: "kvk",
    term: {
      en: "KVK (Krishi Vigyan Kendra)",
      hi: "KVK (कृषि विज्ञान केंद्र)",
    },
    shortDef: {
      en: "District-level agricultural extension and soil-testing centres supported by ICAR and State Agricultural Universities.",
      hi: "ICAR और कृषि विश्वविद्यालयों से जुड़े जिला-स्तरीय कृषि विज्ञान व मिट्टी जांच केंद्र।",
    },
    detailedNote: {
      en: "Use KVKs for free/subsidized soil lab tests, local pest outbreak confirmation, and verified seed varieties.",
      hi: "मिट्टी की प्रयोगशाला जांच, स्थानीय रोग पुष्टि और प्रमाणित बीज सलाह के लिए नजदीकी KVK सबसे भरोसेमंद केंद्र है।",
    },
    aliases: ["kvk", "krishi vigyan kendra", "कृषि विज्ञान केंद्र"],
    category: "crop-care",
    relatedGuideSlug: "crop-doctor",
    sourceNote: "ICAR KVK Network (kvk.icar.gov.in)",
  },
  {
    id: "ekyc-dbt",
    term: {
      en: "e-KYC & Aadhaar DBT Seeding",
      hi: "e-KYC और बैंक-आधार DBT सीडिंग",
    },
    shortDef: {
      en: "Electronic Aadhaar identity verification and NPCI bank account linking required before receiving government scheme transfers.",
      hi: "सरकारी योजनाओं की सीधी सहायता (DBT) प्राप्त करने के लिए आधार सत्यापन और बैंक खाते से NPCI लिंकिंग।",
    },
    detailedNote: {
      en: "Even eligible PM-KISAN beneficiaries can have instalments held if e-KYC or bank Aadhaar seeding is pending.",
      hi: "पात्र होने पर भी यदि e-KYC या बैंक आधार सीडिंग अधूरी है तो किस्त अटक सकती है।",
    },
    aliases: ["ekyc", "dbt", "pm-kisan", "aadhaar seeding", "ई-केवाईसी"],
    category: "labour-schemes",
    relatedGuideSlug: "government-schemes",
    sourceNote: "PM-KISAN & DBT Bharat guidelines",
  },
];
