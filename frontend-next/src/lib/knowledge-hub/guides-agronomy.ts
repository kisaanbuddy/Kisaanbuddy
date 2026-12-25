import { getFeatureCoverage } from "./feature-matrix";
import type { FeatureGuide } from "./types";

const soilMeta = getFeatureCoverage("soil-health");
const satMeta = getFeatureCoverage("satellite-monitoring");
const doctorMeta = getFeatureCoverage("crop-doctor");
const recMeta = getFeatureCoverage("crop-recommendation");
const aiMeta = getFeatureCoverage("ai-advisor");
const settingsMeta = getFeatureCoverage("language-settings");
const iotMeta = getFeatureCoverage("automated-iot-valve-control");

export const AGRONOMY_GUIDES: FeatureGuide[] = [
  {
    featureId: soilMeta.id,
    slug: soilMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: soilMeta.name,
    shortSummary: {
      en: "Interpret Soil Health Card NPK & pH levels, get balanced fertilizer recommendations, and follow scientific KVK soil sampling steps.",
      hi: "मृदा स्वास्थ्य कार्ड के NPK व pH मान समझें, संतुलित खाद सलाह देखें और KVK मिट्टी नमूना विधि सीखें।",
    },
    category: "soil-weather",
    audiences: ["crop-grower", "first-time-farmer"],
    status: soilMeta.status,
    statusNote: soilMeta.statusNote,
    route: soilMeta.route,
    iconName: "FlaskConical",
    estimatedMinutes: 5,
    quickGuide: {
      summary: {
        en: "Select your crop and Soil Health Card ratings (Low/Medium/High for N, P, K and pH) on /soil-health to review fertilizer balance.",
        hi: "/soil-health पर अपनी फसल और मृदा स्वास्थ्य कार्ड की श्रेणी (कम/मध्यम/अधिक NPK व pH) चुनें।",
      },
      essentialSteps: {
        en: [
          "Collect a composite soil sample (8–10 V-shaped 15 cm pits) and test at your KVK.",
          "Open /soil-health and pick your crop, N, P, K, pH, and Organic Carbon status.",
          "Review organic amendments (FYM, green manure) alongside split Urea/NPK timing.",
        ],
        hi: [
          "खेत के 8–10 स्थानों से 15 सेमी गहरा V-आकार नमूना लेकर KVK में जांच कराएं।",
          "/soil-health पर फसल और N, P, K, pH व जैविक कार्बन स्तर चुनें।",
          "रासायनिक खाद के साथ गोबर खाद/हरी खाद और विभाजित यूरिया सलाह पढ़ें।",
        ],
      },
    },
    whatItDoes: soilMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers holding a Soil Health Card or KVK lab report who want to avoid excessive Urea spending and improve soil organic carbon.",
      hi: "मृदा स्वास्थ्य कार्ड या KVK रिपोर्ट वाले किसान जो अनावश्यक यूरिया खर्च घटाकर मिट्टी उपजाऊ बनाना चाहते हैं।",
    },
    howItWorks: {
      en: "You select crop, farm area, and Low/Medium/High nutrient bands. The guide provides ICAR-aligned pH and organic carbon principles and calls the assistant advisory stream when backend connectivity is available.",
      hi: "आप फसल, क्षेत्रफल और कम/मध्यम/अधिक पोषक स्तर चुनते हैं। टूल ICAR आधारित pH व जैविक कार्बन सिद्धांत दिखाता है और सर्वर उपलब्ध होने पर सलाह देता है।",
    },
    requiredInformation: {
      en: [
        "Planned crop and field area (acres/hectares)",
        "Lab values or status bands for Nitrogen (N), Phosphorus (P), Potassium (K), Soil pH, and Organic Carbon",
      ],
      hi: [
        "अगली फसल का नाम और खेत का क्षेत्रफल",
        "नाइट्रोजन (N), फास्फोरस (P), पोटाश (K), pH और जैविक कार्बन की लैब रिपोर्ट",
      ],
    },
    steps: [
      {
        id: "soil-step-1",
        title: {
          en: "Select your crop and enter Soil Health Card ratings",
          hi: "फसल चुनें और मृदा कार्ड के स्तर दर्ज करें",
        },
        instruction: {
          en: "Open /soil-health, select your target crop, and tap Low, Medium, or High for N, P, K, and Organic Carbon along with your Soil pH range.",
          hi: "/soil-health खोलें, अपनी फसल चुनें और N, P, K, जैविक कार्बन व pH का स्तर चुनें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/soil-health-calculator.webp",
          alt: {
            en: "KisaanBuddy Soil Health form showing NPK, pH, and Organic Carbon controls",
            hi: "KisaanBuddy मृदा स्वास्थ्य पेज जिसमें NPK, pH और जैविक कार्बन विकल्प दिख रहे हैं",
          },
          caption: {
            en: "Match each button to the exact rating printed on your government Soil Health Card.",
            hi: "अपने सरकारी मृदा स्वास्थ्य कार्ड में दर्ज श्रेणी के अनुसार विकल्प चुनें।",
          },
          annotations: [
            {
              id: "soil-npk",
              xPct: 26,
              yPct: 86,
              label: { en: "Crop & Area + NPK Selectors", hi: "फसल व क्षेत्र + NPK विकल्प" },
              description: {
                en: "Choose your crop, enter acres, or upload a Soil Health Card photo above to inspect Low/Medium/High parameters.",
                hi: "फसल और एकड़ चुनें या ऊपर मृदा स्वास्थ्य कार्ड अपलोड करें और N/P/K/pH स्तर भरें।",
              },
            },
          ],
        },
      },
      {
        id: "soil-step-2",
        title: {
          en: "Combine organic matter with split fertilizer application",
          hi: "जैविक खाद और विभाजित उर्वरक मात्रा अपनाएं",
        },
        instruction: {
          en: "Follow the advisory output to pair FYM/vermicompost or green manure (Dhaincha) with split Nitrogen doses rather than applying all Urea at once.",
          hi: "एक साथ सारा यूरिया डालने के बजाय गोबर खाद/हरी खाद के साथ विभाजित नाइट्रोजन मात्रा का पालन करें।",
        },
      },
    ],
    interpretingResults: {
      en: "If your soil pH is below 6.0 (acidic) or above 8.0 (alkaline), crops cannot absorb NPK efficiently until lime or gypsum reclamation is addressed as advised by your KVK.",
      hi: "अगर pH 6.0 से कम (अम्लीय) या 8.0 से अधिक (क्षारीय) है, तो KVK की सलाह अनुसार चूना या जिप्सम सुधारे बिना खाद का पूरा लाभ नहीं मिलता।",
    },
    importantTerms: ["npk", "soil-ph", "organic-carbon", "kvk"],
    dataSources: {
      en: ["Soil Health Card Scheme & ICAR soil fertility guidelines (soilhealth.dac.gov.in)"],
      hi: ["मृदा स्वास्थ्य कार्ड योजना व ICAR उर्वरता मानक (soilhealth.dac.gov.in)"],
    },
    commonMistakes: {
      en: [
        "Guessing NPK status visually without getting a KVK lab test every 2–3 years.",
        "Over-applying Urea when Phosphorus, Potassium, or Zinc is actually deficient.",
      ],
      hi: [
        "लैब जांच कराए बिना केवल अंदाजे से NPK का स्तर चुनना।",
        "फास्फोरस, पोटाश या जिंक की कमी होने पर भी केवल यूरिया बढ़ाते जाना।",
      ],
    },
    troubleshooting: {
      en: [
        "If AI advisory streaming fails due to offline backend, rely on the Soil Health Card lab recommendations and our KVK sampling guide.",
      ],
      hi: [
        "यदि नेटवर्क या बैकएंड बंद होने से सलाह स्ट्रीम न हो, तो सीधे KVK मृदा कार्ड की अनुशंसा अपनाएं।",
      ],
    },
    limitations: {
      en: [
        "Browser calculators cannot measure soil chemistry—lab testing at a KVK/block soil lab is required for exact dosages.",
      ],
      hi: [
        "वेब टूल मिट्टी की रासायनिक जांच नहीं कर सकता—सटीक मात्रा के लिए KVK लैब जांच अनिवार्य है।",
      ],
    },
    relatedFaqIds: ["faq-soil-1", "faq-soil-2", "faq-soil-3", "faq-soil-4", "faq-soil-5"],
    relatedArticleSlugs: ["soil-sampling-kvk-guide", "balanced-npk-and-organic-carbon"],
    practiceMode: {
      title: {
        en: "Practice Mode: Sample Soil Health Card Interpretation",
        hi: "अभ्यास मोड: उदाहरण मृदा स्वास्थ्य कार्ड समझें",
      },
      description: {
        en: "Practice reading a sample Soil Health Card reading without making any live API call.",
        hi: "बिना किसी सर्वर कॉल के एक उदाहरण मृदा कार्ड रिपोर्ट पढ़ना सीखें।",
      },
      sampleInputs: [
        { label: { en: "Nitrogen (N)", hi: "नाइट्रोजन (N)" }, value: "Low (< 280 kg/ha)" },
        { label: { en: "Soil pH", hi: "मिट्टी pH" }, value: "8.3 (Alkaline)" },
        { label: { en: "Organic Carbon (OC)", hi: "जैविक कार्बन" }, value: "0.42% (Low)" },
      ],
      simulatedOutcome: {
        en: "Prioritize 5–8 t/acre well-rotted FYM or Dhaincha green manure to raise OC, consult KVK for gypsum rate on alkaline pH > 8.0, and split Nitrogen.",
        hi: "जैविक कार्बन बढ़ाने के लिए सड़ी गोबर खाद/ढैंचा उपयोग करें, pH > 8.0 हेतु KVK से जिप्सम मात्रा पूछें और नाइट्रोजन विभाजित करके दें।",
      },
      disclaimer: {
        en: "Educational demonstration only—consult your official Soil Health Card and KVK agronomist for field dosing.",
        hi: "केवल सीखने का उदाहरण—खेत में मात्रा डालने से पहले अपने कार्ड और KVK से पुष्टि करें।",
      },
    },
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/soil-health/SoilHealthClient.tsx and soil-health-guide-i18n.ts",
  },
  {
    featureId: satMeta.id,
    slug: satMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: satMeta.name,
    shortSummary: {
      en: "Outline your field boundary on the GIS map to inspect Sentinel-2 NDVI vegetation vigor and Sentinel-1 radar moisture when available.",
      hi: "GIS नक्शे पर खेत की सीमा चुनकर उपलब्ध होने पर Sentinel-2 हरियाली (NDVI) और रडार नमी देखें।",
    },
    category: "soil-weather",
    audiences: ["crop-grower"],
    status: satMeta.status,
    statusNote: satMeta.statusNote,
    route: satMeta.route,
    iconName: "Layers",
    estimatedMinutes: 4,
    quickGuide: {
      summary: {
        en: "Draw your field polygon on /satellite to request Copernicus Sentinel observations (requires live STAC & backend connectivity).",
        hi: "/satellite पर अपने खेत का क्षेत्र चुनकर Copernicus उपग्रह डेटा देखें (लाइव STAC व बैकएंड आवश्यक)।",
      },
      essentialSteps: {
        en: [
          "Open /satellite and zoom to your village/field.",
          "Mark at least 3 boundary corners around your field.",
          "Check NDVI vigor and cloud-cover notes when observations return.",
        ],
        hi: [
          "/satellite खोलें और नक्शे को अपने खेत पर ले जाएं।",
          "खेत के चारों ओर कम से कम 3 कोने चिह्नित करें।",
          "डेटा आने पर NDVI हरियाली और बादल सूचना जांचें।",
        ],
      },
    },
    whatItDoes: satMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers and agronomists monitoring uneven crop growth patches across medium or large plots.",
      hi: "वे किसान जो बड़े या मध्यम खेतों में फसल की असमान बढ़वार की निगरानी करना चाहते हैं।",
    },
    howItWorks: {
      en: "Uses Leaflet GIS map coordinates to query backend/Planetary Computer STAC Sentinel-2 optical and Sentinel-1 SAR radar imagery. Optical indices require clear skies; outages or cloud cover report unavailable honestly.",
      hi: "Leaflet GIS नक्शे के निर्देशांक लेकर Sentinel-2 और Sentinel-1 डेटा मांगता है। ऑप्टिकल NDVI के लिए साफ आसमान ज़रूरी है; सेवा न मिलने पर नकली डेटा नहीं बनता।",
    },
    requiredInformation: {
      en: [
        "Approximate field location or GPS coordinates",
        "Polygon boundary with at least 3 corners",
      ],
      hi: [
        "खेत की लोकेशन या GPS निर्देशांक",
        "कम से कम 3 कोनों वाली खेत की सीमा",
      ],
    },
    steps: [
      {
        id: "sat-step-1",
        title: {
          en: "Locate your field and draw its boundary",
          hi: "नक्शे पर खेत खोजें और सीमा बनाएं",
        },
        instruction: {
          en: "Open /satellite, navigate to your farmland on the map, and adjust or draw the polygon corners around your field.",
          hi: "/satellite खोलें, नक्शे पर अपने खेत की जगह चुनें और सीमा के कोने सेट करें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/satellite-map.webp",
          alt: {
            en: "KisaanBuddy Satellite Farm Intelligence GIS map workspace",
            hi: "KisaanBuddy उपग्रह खेत विश्लेषण GIS नक्शा",
          },
          caption: {
            en: "Field polygon coordinates drive Copernicus Sentinel-2 and Sentinel-1 queries.",
            hi: "खेत के पॉलीगॉन निर्देशांकों के आधार पर उपग्रह जांच होती है।",
          },
          annotations: [
            {
              id: "sat-banner",
              xPct: 88,
              yPct: 29,
              label: { en: "STAC Source Header", hi: "STAC स्रोत सूचना" },
              description: {
                en: "Displays Copernicus Sentinel-2 & Sentinel-1 Planetary Computer STAC status.",
                hi: "Sentinel-2 व Sentinel-1 STAC कनेक्शन स्थिति दिखाता है।",
              },
            },
            {
              id: "sat-canvas",
              xPct: 50,
              yPct: 72,
              label: { en: "Interactive Field Map", hi: "इंटरैक्टिव खेत नक्शा" },
              description: {
                en: "Mark field boundary points to compute area and request observations.",
                hi: "क्षेत्रफल और उपग्रह अवलोकन के लिए खेत के कोने चिह्नित करें।",
              },
            },
          ],
        },
      },
      {
        id: "sat-step-2",
        title: {
          en: "Inspect NDVI and confirm anomalies in the field",
          hi: "NDVI देखें और खेत में जाकर कारण जांचें",
        },
        instruction: {
          en: "Compare low-NDVI zones against actual field conditions—low greenness can stem from water stress, weeds, nutrient deficiency, or recent harvest.",
          hi: "कम NDVI वाले हिस्से की जांच खेत में जाकर करें—यह सूखा, पोषक कमी, कीट या कटाई के कारण भी हो सकता है।",
        },
      },
    ],
    interpretingResults: {
      en: "Satellite indices show canopy vigor or moisture signals only—they cannot identify a specific pest or disease without on-ground scouting.",
      hi: "उपग्रह सूचकांक केवल हरियाली या नमी का संकेत देते हैं—रोग या कीट की पुष्टि खेत देखकर ही होती है।",
    },
    importantTerms: ["ndvi"],
    dataSources: {
      en: ["Microsoft Planetary Computer STAC (Copernicus Sentinel-2 & Sentinel-1)"],
      hi: ["Microsoft Planetary Computer STAC (Copernicus Sentinel-2 एवं Sentinel-1)"],
    },
    commonMistakes: {
      en: [
        "Drawing polygons that cover roads, rooftops, or neighboring ponds, which skews field averages.",
        "Assuming low NDVI during monsoon clouds means crop failure without checking cloud-mask dates.",
      ],
      hi: [
        "सीमा में सड़क, घर या तालाब शामिल कर देना जिससे औसत बदल जाता है।",
        "मानसून के बादलों के समय कम रीडिंग देखकर बिना तारीख जांचे फसल खराब मान लेना।",
      ],
    },
    troubleshooting: {
      en: [
        "If satellite observations report unavailable, check again later or during clearer sky windows; external STAC passes update periodically.",
      ],
      hi: [
        "यदि उपग्रह डेटा अस्थायी रूप से अनुपलब्ध दिखे, तो कुछ समय बाद या साफ मौसम में पुनः प्रयास करें।",
      ],
    },
    limitations: {
      en: [
        "Small fragmented plots (<0.25 acres) may span very few 10 m Sentinel-2 pixels.",
        "Depends on external STAC/backend availability.",
      ],
      hi: [
        "बहुत छोटे खेतों (<0.25 एकड़) में 10 मीटर पिक्सेल रिज़ॉल्यूशन सीमित हो सकता है।",
        "बाहरी STAC/बैकएंड सेवा पर निर्भर है।",
      ],
    },
    relatedFaqIds: ["faq-sat-clouds", "faq-sat-scouting"],
    relatedArticleSlugs: ["understanding-ndvi-and-satellite-limitations"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/satellite/SatelliteClient.tsx and backend/services/satellite_service.py",
  },
  {
    featureId: doctorMeta.id,
    slug: doctorMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: doctorMeta.name,
    shortSummary: {
      en: "Upload a leaf photo or describe symptoms for ICAR-referenced management guidance and KVK escalation.",
      hi: "पत्ती की फोटो या लक्षण दर्ज कर ICAR आधारित प्रबंधन जानकारी और KVK विशेषज्ञ सहायता देखें।",
    },
    category: "crop-care",
    audiences: ["crop-grower", "first-time-farmer"],
    status: doctorMeta.status,
    statusNote: doctorMeta.statusNote,
    route: doctorMeta.route,
    iconName: "Bug",
    estimatedMinutes: 5,
    quickGuide: {
      summary: {
        en: "Select your crop on /disease, upload one clear daylight leaf photo, and always verify uncertain results with your KVK.",
        hi: "/disease पर अपनी फसल चुनें, दिन की रोशनी में एक साफ़ पत्ती की फोटो डालें और संदेह होने पर KVK से पुष्टि करें।",
      },
      essentialSteps: {
        en: [
          "Open /disease and pick your crop.",
          "Upload a clear close-up photo of one affected leaf (or type symptoms).",
          "Check confidence, PHI waiting days, and KVK Directory before spraying.",
        ],
        hi: [
          "/disease खोलें और अपनी फसल चुनें।",
          "प्रभावित पत्ती की साफ़ नजदीकी फोटो डालें (या लक्षण लिखें)।",
          "दवा छिड़काव से पहले विश्वास स्तर, PHI दिन और KVK सलाह जांचें।",
        ],
      },
    },
    whatItDoes: doctorMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers spotting leaf spots, rust, powdery mildew, or pest damage who want structured reference guidance before purchasing inputs.",
      hi: "पत्तों पर धब्बे, रतुआ, चूर्णिल आसिता या कीट प्रकोप देखने वाले किसान जो दवा खरीदने से पहले सही संदर्भ देखना चाहते हैं।",
    },
    howItWorks: {
      en: "When an image is uploaded, `/api/disease/predict` forwards it to the backend vision service; if offline, it returns an honest 503 error rather than guessing. Without an image, it performs a non-vision ICAR text search marked `status: uncertain` at 0.50 confidence.",
      hi: "फोटो अपलोड करने पर `/api/disease/predict` बैकएंड विज़न सेवा को भेजता है; सर्वर बंद होने पर यह अनुमान लगाने के बजाय 503 त्रुटि दिखाता है। बिना फोटो के केवल ICAR टेक्स्ट खोज `uncertain` स्थिति के साथ दिखती है।",
    },
    requiredInformation: {
      en: [
        "Crop name (e.g., Tomato, Potato, Wheat, Rice, Cotton)",
        "A well-lit, focused photo of the affected leaf (single leaf, minimal glare)",
        "Short symptom description (e.g., yellow halo spots, white powder, curling)",
      ],
      hi: [
        "फसल का नाम (जैसे टमाटर, आलू, गेहूं, धान, कपास)",
        "प्रभावित पत्ती की साफ़ और अच्छी रोशनी वाली फोटो",
        "लक्षणों का संक्षिप्त विवरण (जैसे पीले धब्बे, सफेद पाउडर, पत्ती मुड़ना)",
      ],
    },
    steps: [
      {
        id: "doctor-step-1",
        title: {
          en: "Select your crop and take a focused leaf photo",
          hi: "फसल चुनें और पत्ती की साफ़ फोटो लें",
        },
        instruction: {
          en: "Open /disease, choose your crop from the common crops list, and upload or capture a close-up photo of the affected leaf in natural daylight.",
          hi: "/disease खोलें, फसल चुनें और दिन की प्राकृतिक रोशनी में प्रभावित पत्ती की नजदीकी साफ़ फोटो अपलोड करें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/crop-doctor-upload.webp",
          alt: {
            en: "KisaanBuddy Crop Doctor interface showing crop selector and leaf image upload",
            hi: "KisaanBuddy फसल डॉक्टर पेज जिसमें फसल चयन और पत्ती फोटो अपलोड दिख रहा है",
          },
          caption: {
            en: "Fill the frame with one affected leaf against a plain background when possible.",
            hi: "संभव हो तो साफ़ पृष्ठभूमि पर एक प्रभावित पत्ती की नजदीकी फोटो लें।",
          },
          annotations: [
            {
              id: "cd-crops",
              xPct: 34,
              yPct: 62,
              label: { en: "Crop Hint Selector", hi: "फसल चयन बटन" },
              description: {
                en: "Selecting your crop narrows ICAR advisory matching.",
                hi: "फसल चुनने से रोग और उपचार संदर्भ अधिक सटीक होता है।",
              },
            },
            {
              id: "cd-upload",
              xPct: 50,
              yPct: 92,
              label: { en: "Leaf Photo & Symptom Input", hi: "पत्ती फोटो और लक्षण बॉक्स" },
              description: {
                en: "Upload a clear leaf image (vision requires backend online) or describe symptoms.",
                hi: "साफ़ पत्ती की फोटो डालें या लक्षण लिखें।",
              },
            },
          ],
        },
      },
      {
        id: "doctor-step-2",
        title: {
          en: "Check confidence and verify with KVK before spraying",
          hi: "विश्वसनीयता और KVK सलाह जांचकर ही छिड़काव करें",
        },
        instruction: {
          en: "Inspect the cultural, biological, and CIBRC-aligned chemical tabs, check pre-harvest interval (PHI) days, and use Request Expert Review or KVK Directory whenever confidence is uncertain.",
          hi: "सांस्कृतिक, जैविक और रासायनिक टैब देखें, कटाई पूर्व अंतराल (PHI दिन) जांचें, और संदेह होने पर KVK निर्देशिका या विशेषज्ञ समीक्षा का उपयोग करें।",
        },
      },
    ],
    interpretingResults: {
      en: "Never treat any automated label as a substitute for field scouting or an agronomist check. Always observe Pre-Harvest Interval (PHI) days and CIBRC label dosage on product packaging.",
      hi: "किसी भी स्वचालित पहचान को खेत निरीक्षण या कृषि वैज्ञानिक की जगह न मानें। हमेशा पैकेट पर दर्ज मात्रा और कटाई पूर्व अंतराल (PHI) का पालन करें।",
    },
    importantTerms: ["phi-days", "cibrc", "kvk"],
    dataSources: {
      en: [
        "ICAR crop protection advisories & CIBRC registered formulations",
        "FastAPI vision inference server when online (fails closed with 503 if offline)",
      ],
      hi: [
        "ICAR फसल सुरक्षा मार्गदर्शन व CIBRC अनुमोदित दवा संदर्भ",
        "ऑनलाइन होने पर FastAPI विज़न मॉडल (ऑफ़लाइन होने पर 503 त्रुटि)",
      ],
    },
    commonMistakes: {
      en: [
        "Uploading blurry, backlit, or distant whole-field photos.",
        "Spraying chemical fungicides without confirming whether symptoms are nutrient deficiency or fungal infection.",
      ],
      hi: [
        "धुंधली, कम रोशनी या पूरे खेत की दूर से ली गई फोटो डालना।",
        "पोषक तत्व की कमी और फफूंद रोग में अंतर किए बिना रासायनिक दवा छिड़कना।",
      ],
    },
    troubleshooting: {
      en: [
        "If Crop Doctor displays that the vision inference server is offline, do not guess—use the KVK Directory modal or call Kisan Call Center (1800-180-1551).",
      ],
      hi: [
        "अगर विज़न सर्वर ऑफ़लाइन दिखे, तो अनुमान न लगाएं—KVK निर्देशिका या किसान कॉल सेंटर (1800-180-1551) से सलाह लें।",
      ],
    },
    limitations: {
      en: [
        "Supports common modeled crops only; unmodeled crops or mixed stresses may return 'uncertain'.",
        "Offline vision inference is never simulated in the browser.",
      ],
      hi: [
        "केवल प्रशिक्षित फसलों के लिए विज़न पहचान उपलब्ध है; अन्य फसलों में 'uncertain' परिणाम आ सकता है।",
        "सर्वर ऑफ़लाइन होने पर ब्राउज़र में कभी नकली AI पहचान नहीं दिखाई जाती।",
      ],
    },
    relatedFaqIds: ["faq-doctor-offline", "faq-doctor-photo", "faq-doctor-phi"],
    relatedArticleSlugs: ["safe-leaf-photography-and-ipm-basics"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/disease/DiseaseClient.tsx and src/app/api/disease/predict/route.ts",
  },
  {
    featureId: recMeta.id,
    slug: recMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: recMeta.name,
    shortSummary: {
      en: "Evaluate crop suitability by combining farm profile, soil NPK/pH values, weather, and optional satellite inputs.",
      hi: "खेत प्रोफ़ाइल, मिट्टी NPK/pH, मौसम और उपग्रह जानकारी के आधार पर उपयुक्त फसल विकल्प जांचें।",
    },
    category: "crop-care",
    audiences: ["crop-grower"],
    status: recMeta.status,
    statusNote: recMeta.statusNote,
    route: recMeta.route,
    iconName: "Sprout",
    estimatedMinutes: 5,
    quickGuide: {
      summary: {
        en: "Enter your district, sowing season, and soil N/P/K/pH values on /crop-predictor, then run suitability analysis when backend is online.",
        hi: "/crop-predictor पर जिला, बुवाई मौसम और मिट्टी के N/P/K/pH मान भरकर उपयुक्त फसल जांचें।",
      },
      essentialSteps: {
        en: [
          "Open /crop-predictor and fill Farm Profile (district, acreage, irrigation, season).",
          "Adjust Soil Parameters (N, P, K, pH) to match your Soil Health Card.",
          "Click 'Analyze My Farm' and review ranked recommendations against local market demand.",
        ],
        hi: [
          "/crop-predictor खोलें और खेत प्रोफ़ाइल (जिला, रकबा, सिंचाई, मौसम) भरें।",
          "अपने मृदा स्वास्थ्य कार्ड के अनुसार N, P, K और pH मान सेट करें।",
          "'Analyze My Farm' दबाएं और स्थानीय मंडी मांग के साथ परिणाम देखें।",
        ],
      },
    },
    whatItDoes: recMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers planning Kharif, Rabi, or Zaid crop diversification using Soil Health Card numbers.",
      hi: "खरीफ, रबी या जायद मौसम से पहले फसल चयन और विविधीकरण की योजना बना रहे किसान।",
    },
    howItWorks: {
      en: "Collects farm profile, weather, optional polygon NDVI, and NPK/pH parameters, then queries `/api/ml/*` and `/api/farmer/recommendations`. Saving past analyses requires login.",
      hi: "खेत विवरण, मौसम, वैकल्पिक उपग्रह व मिट्टी मान एकत्र कर `/api/ml/*` से विश्लेषण करता है। परिणाम सहेजने के लिए लॉगिन आवश्यक है।",
    },
    requiredInformation: {
      en: [
        "District/state, irrigation source, and sowing season (Kharif/Rabi/Zaid)",
        "Soil N, P, K, and pH readings from your Soil Health Card",
      ],
      hi: [
        "जिला/राज्य, सिंचाई साधन और बुवाई मौसम (खरीफ/रबी/जायद)",
        "मृदा स्वास्थ्य कार्ड से N, P, K और pH मान",
      ],
    },
    steps: [
      {
        id: "rec-step-1",
        title: {
          en: "Fill Farm Profile and Soil Nutrient Parameters",
          hi: "खेत प्रोफ़ाइल और मिट्टी के पोषक मान भरें",
        },
        instruction: {
          en: "Open /crop-predictor, choose your location and season, and enter soil N, P, K, and pH values.",
          hi: "/crop-predictor खोलें, अपना स्थान व मौसम चुनें और मिट्टी के N, P, K व pH मान दर्ज करें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/crop-recommendation-form.webp",
          alt: {
            en: "KisaanBuddy Crop Predictor page with farm profile and soil inputs",
            hi: "KisaanBuddy फसल सलाहकार पेज जिसमें खेत और मिट्टी इनपुट दिख रहे हैं",
          },
          caption: {
            en: "Accurate Soil Health Card inputs produce more meaningful suitability rankings than default slider values.",
            hi: "डिफ़ॉल्ट मानों के बजाय अपने असली मृदा कार्ड के आंकड़े भरें।",
          },
          annotations: [
            {
              id: "rec-profile",
              xPct: 26,
              yPct: 88,
              label: { en: "Farm Profile & Location", hi: "खेत प्रोफ़ाइल व स्थान" },
              description: {
                en: "Set state, district, village, soil parameters, and irrigation details.",
                hi: "राज्य, जिला, गांव, मिट्टी और सिंचाई विवरण चुनें।",
              },
            },
          ],
        },
      },
      {
        id: "rec-step-2",
        title: {
          en: "Run analysis and verify against water and mandi demand",
          hi: "विश्लेषण चलाएं और पानी व मंडी मांग से मिलान करें",
        },
        instruction: {
          en: "Click Analyze My Farm. Review ranked options alongside water availability, seed supply at your KVK, and local mandi demand.",
          hi: "Analyze My Farm दबाएं और परिणामों को पानी की उपलब्धता, बीज व स्थानीय मंडी मांग से मिलाकर निर्णय लें।",
        },
      },
    ],
    interpretingResults: {
      en: "Crop recommendations are decision-support inputs, not yield guarantees. Verify local seed suitability and canal/borewell water supply before sowing.",
      hi: "फसल सलाह केवल निर्णय सहायता है, उपज की गारंटी नहीं। बुवाई से पहले स्थानीय बीज व सिंचाई उपलब्धता अवश्य जांचें।",
    },
    importantTerms: ["npk", "soil-ph", "kvk"],
    commonMistakes: {
      en: [
        "Leaving placeholder default NPK numbers unchanged instead of entering your real KVK test report.",
      ],
      hi: [
        "अपनी असली मिट्टी जांच रिपोर्ट के बिना डिफ़ॉल्ट NPK मानों पर ही विश्लेषण कर देना।",
      ],
    },
    troubleshooting: {
      en: [
        "If analysis returns a backend connection error, confirm internet connectivity or consult your district KVK crop calendar.",
      ],
      hi: [
        "यदि विश्लेषण में बैकएंड त्रुटि आए, तो इंटरनेट जांचें या अपने जिले के KVK फसल कैलेंडर से सलाह लें।",
      ],
    },
    limitations: {
      en: [
        "Requires live backend ML/advisory services; offline predictions are never simulated.",
      ],
      hi: [
        "लाइव विश्लेषण के लिए बैकएंड सेवा आवश्यक है; ब्राउज़र में नकली परिणाम नहीं बनते।",
      ],
    },
    relatedFaqIds: ["faq-rec-accuracy", "faq-soil-1"],
    relatedArticleSlugs: ["balanced-npk-and-organic-carbon"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/crop-predictor/CropPredictorClient.tsx",
  },
  {
    featureId: aiMeta.id,
    slug: aiMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: aiMeta.name,
    shortSummary: {
      en: "Ask farming questions by typing or voice in Indian languages when the live AI advisor backend is online.",
      hi: "लाइव AI सर्वर उपलब्ध होने पर भारतीय भाषाओं में बोलकर या लिखकर खेती के सवाल पूछें।",
    },
    category: "crop-care",
    audiences: ["first-time-farmer", "crop-grower", "worker"],
    status: aiMeta.status,
    statusNote: aiMeta.statusNote,
    route: aiMeta.route,
    iconName: "Mic",
    estimatedMinutes: 3,
    quickGuide: {
      summary: {
        en: "Open /chatbot, type or tap the mic to ask a clear crop question, and verify critical chemical doses with KVK.",
        hi: "/chatbot खोलें, लिखकर या माइक दबाकर प्रश्न पूछें, और दवा की मात्रा की पुष्टि KVK से करें।",
      },
      essentialSteps: {
        en: [
          "Open /chatbot and pick your preferred response language.",
          "Type a clear question with crop name and location (or use the mic).",
          "Save helpful answers locally or open the Helpline Directory if offline.",
        ],
        hi: [
          "/chatbot खोलें और अपनी भाषा चुनें।",
          "फसल और जिले के नाम के साथ साफ़ सवाल लिखें या बोलें।",
          "ऑफ़लाइन होने पर हेल्पलाइन निर्देशिका या नॉलेज हब का उपयोग करें।",
        ],
      },
    },
    whatItDoes: aiMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers seeking conversational explanations in Hindi, Kannada, English, or other supported regional languages.",
      hi: "हिन्दी, कन्नड़, अंग्रेज़ी या अन्य भारतीय भाषाओं में सरल बातचीत के ज़रिए कृषि जानकारी चाहने वाले किसान।",
    },
    howItWorks: {
      en: "Streams queries to `/api/chat/*` backed by configured Gemini/Sarvam providers. If the backend is unreachable, it informs you honestly without inventing responses.",
      hi: "`/api/chat/*` के माध्यम से Gemini/Sarvam बैकएंड से जुड़ता है। सर्वर न मिलने पर यह नकली उत्तर बनाने के बजाय साफ़ सूचना देता है।",
    },
    requiredInformation: {
      en: [
        "Your crop, growth stage, and specific question",
        "Microphone permission only if recording voice queries",
      ],
      hi: [
        "फसल का नाम, अवस्था और आपका स्पष्ट सवाल",
        "केवल बोलकर पूछने पर माइक्रोफोन अनुमति",
      ],
    },
    steps: [
      {
        id: "ai-step-1",
        title: {
          en: "Choose a topic or type/speak your question",
          hi: "विषय चुनें या अपना प्रश्न लिखें/बोलें",
        },
        instruction: {
          en: "Open /chatbot. Pick a starter card or enter your question in the bottom composer. Use the language menu to set your voice/text preference.",
          hi: "/chatbot खोलें। नीचे दिए बॉक्स में प्रश्न लिखें या माइक से बोलें, और भाषा विकल्प सेट करें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/ai-advisor-chat.webp",
          alt: {
            en: "KisaanBuddy AI Farm Advisor chat and voice workspace",
            hi: "KisaanBuddy AI कृषि सलाहकार चैट और आवाज पृष्ठ",
          },
          caption: {
            en: "Always include your crop name and district for clearer contextual answers.",
            hi: "बेहतर उत्तर के लिए हमेशा फसल और जिले का नाम लिखें।",
          },
          annotations: [
            {
              id: "ai-composer",
              xPct: 52,
              yPct: 84,
              label: { en: "Text, Voice & Photo Composer", hi: "टेक्स्ट, माइक व फोटो बॉक्स" },
              description: {
                en: "Type in your language, record audio, or attach a crop photo.",
                hi: "अपनी भाषा में लिखें, बोलें या पत्ती की फोटो जोड़ें।",
              },
            },
          ],
        },
      },
      {
        id: "ai-step-2",
        title: {
          en: "Bookmark useful answers and double-check pesticide doses",
          hi: "उपयोगी उत्तर सहेजें और दवा की मात्रा की पुष्टि करें",
        },
        instruction: {
          en: "Save important guidance in Saved Answers and always verify chemical spray concentrations on the CIBRC label or with your KVK.",
          hi: "जरूरी जानकारी Saved Answers में सहेजें और रासायनिक दवा की मात्रा हमेशा पैकेट लेबल या KVK से मिलाएं।",
        },
      },
    ],
    interpretingResults: {
      en: "AI responses are advisory guidance—never apply banned chemicals or unverified mixtures, and verify local weather before spraying.",
      hi: "AI उत्तर केवल मार्गदर्शक सलाह हैं—प्रतिबंधित रसायन या अनजाने मिश्रण कभी न छिड़कें।",
    },
    commonMistakes: {
      en: [
        "Asking vague questions like 'my crop is sick' without mentioning the crop name, symptoms, or state.",
      ],
      hi: [
        "फसल का नाम और लक्षण बताए बिना अधूरा प्रश्न पूछना।",
      ],
    },
    troubleshooting: {
      en: [
        "If the AI server cannot be reached, use KisaanBuddy's offline-safe Knowledge Hub guides or call 1800-180-1551.",
      ],
      hi: [
        "यदि AI सर्वर उपलब्ध न हो, तो नॉलेज हब गाइड पढ़ें या किसान कॉल सेंटर 1800-180-1551 पर बात करें।",
      ],
    },
    limitations: {
      en: [
        "Depends on live Gemini/Sarvam backend availability.",
        "Voice transcription quality drops in heavy wind or background engine noise.",
      ],
      hi: [
        "लाइव Gemini/Sarvam बैकएंड की उपलब्धता पर निर्भर।",
        "तेज हवा या ट्रैक्टर शोर में आवाज पहचान प्रभावित हो सकती है।",
      ],
    },
    relatedFaqIds: ["faq-ai-offline", "faq-start-language"],
    relatedArticleSlugs: ["safe-leaf-photography-and-ipm-basics"],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/chatbot/ChatbotClient.tsx and backend/api/chatbot.py",
  },
  {
    featureId: settingsMeta.id,
    slug: settingsMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: settingsMeta.name,
    shortSummary: {
      en: "Switch between 11 Indian languages + Hinglish, toggle light/dark appearance, and export personal farm records.",
      hi: "11 भारतीय भाषाओं व हिंग्लिश में बदलें, लाइट/डार्क मोड चुनें और अपने रिकॉर्ड डाउनलोड करें।",
    },
    category: "records-account",
    audiences: ["first-time-farmer", "worker", "crop-grower"],
    status: settingsMeta.status,
    statusNote: settingsMeta.statusNote,
    route: settingsMeta.route,
    iconName: "Settings",
    estimatedMinutes: 2,
    quickGuide: {
      summary: {
        en: "Use the header/footer Globe button anytime without logging in, or open /settings when signed in to export JSON farm records.",
        hi: "बिना लॉगिन के हेडर/फुटर के ग्लोब बटन से भाषा बदलें, या लॉगिन करके /settings से डेटा डाउनलोड करें।",
      },
      essentialSteps: {
        en: [
          "Click the Globe icon in the top bar or footer to pick any of 11 languages.",
          "Tap the Sun/Moon icon to switch Light or Dark mode.",
          "Sign in and open /settings to export your farm profile as JSON.",
        ],
        hi: [
          "ऊपरी बार या फुटर में ग्लोब बटन से 11 भाषाओं में से चुनें।",
          "लाइट या डार्क थीम के लिए सूर्य/चांद आइकन दबाएं।",
          "लॉगिन करके /settings से अपना प्रोफ़ाइल डेटा डाउनलोड करें।",
        ],
      },
    },
    whatItDoes: settingsMeta.workflowSummary,
    whoShouldUse: {
      en: "Every visitor customizing reading language or screen contrast, plus registered farmers exporting records.",
      hi: "अपनी भाषा व थीम बदलने वाले सभी उपयोगकर्ता और डेटा निर्यात करने वाले पंजीकृत किसान।",
    },
    howItWorks: {
      en: "Language selection is stored for your active browsing session (`sessionStorage.kisaanbuddy_session_lang`), theme uses `localStorage.kisaanbuddy-theme`, and `/settings` itself is guarded by `AuthGate`.",
      hi: "भाषा चयन `sessionStorage` में सक्रिय सत्र के लिए सहेजा जाता है, थीम `localStorage` में रहती है, और `/settings` पेज `AuthGate` से सुरक्षित है।",
    },
    requiredInformation: {
      en: ["No login needed for header/footer language & theme; login required for /settings"],
      hi: ["हेडर/फुटर भाषा व थीम के लिए लॉगिन ज़रूरी नहीं; /settings के लिए लॉगिन आवश्यक है"],
    },
    steps: [
      {
        id: "set-step-1",
        title: {
          en: "Switch language & theme from any page",
          hi: "किसी भी पेज से भाषा और थीम बदलें",
        },
        instruction: {
          en: "Use the Globe button in the top header, mobile drawer, or footer to pick Hindi, Kannada, English, or 8 other regional languages. Use the Theme Toggle for high-contrast daylight or dark mode.",
          hi: "हेडर, मोबाइल मेन्यू या फुटर में ग्लोब बटन से हिन्दी, कन्नड़, अंग्रेज़ी या अन्य क्षेत्रीय भाषा चुनें और थीम बटन से लाइट/डार्क मोड बदलें।",
        },
      },
    ],
    interpretingResults: {
      en: "If a Knowledge Hub guide is not yet fully translated into your chosen language, an honest notice informs you and shows verified English content.",
      hi: "यदि किसी भाग का पूरा अनुवाद आपकी भाषा में अभी तैयार नहीं है, तो साफ़ सूचना के साथ अंग्रेज़ी सामग्री दिखाई जाती है।",
    },
    commonMistakes: {
      en: [
        "Expecting language choice to persist across completely new browser sessions when session-scoped selection resets.",
      ],
      hi: [
        "नया ब्राउज़र सत्र शुरू होने पर सत्र-आधारित भाषा के अपने-आप पुराने सत्र जैसा रहने की उम्मीद करना।",
      ],
    },
    troubleshooting: {
      en: [
        "If /settings opens /login, use the Globe button in the header or footer—no login is needed to switch language.",
      ],
      hi: [
        "यदि /settings पर लॉगिन दिखे, तो भाषा बदलने के लिए हेडर या फुटर का ग्लोब बटन इस्तेमाल करें।",
      ],
    },
    limitations: {
      en: [
        "Full /settings route requires authentication via AuthGate.",
      ],
      hi: [
        "पूरे /settings पेज के लिए लॉगिन आवश्यक है।",
      ],
    },
    relatedFaqIds: ["faq-start-language", "faq-start-guest"],
    relatedArticleSlugs: [],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/settings/SettingsClient.tsx and src/lib/language.tsx",
  },
  {
    featureId: iotMeta.id,
    slug: iotMeta.guideSlug,
    tutorialVersion: "2.1.0",
    featureName: iotMeta.name,
    shortSummary: {
      en: "Informational reference explaining why remote valve automation is currently unavailable without paired ESP32 field hardware.",
      hi: "यह जानकारी बताती है कि बिना जुड़े हुए ESP32 हार्डवेयर के रिमोट वाल्व ऑटोमेशन अभी क्यों उपलब्ध नहीं है।",
    },
    category: "soil-weather",
    audiences: ["crop-grower"],
    status: iotMeta.status,
    statusNote: iotMeta.statusNote,
    route: iotMeta.route,
    iconName: "FlaskConical",
    estimatedMinutes: 2,
    quickGuide: {
      summary: {
        en: "Automated irrigation valve control is disabled for general web users because it requires physically paired ESP32 relay hardware.",
        hi: "स्वचालित सिंचाई वाल्व नियंत्रण सामान्य वेब उपयोगकर्ताओं के लिए बंद है क्योंकि इसके लिए खेत में जुड़ा ESP32 हार्डवेयर आवश्यक है।",
      },
      essentialSteps: {
        en: [
          "Do not expect remote pump/valve switches from a standard web account.",
          "Use the Weather section on /crop-predictor and /soil-health for manual irrigation planning instead.",
        ],
        hi: [
          "सामान्य वेब खाते से रिमोट वाल्व स्विचिंग की उम्मीद न करें।",
          "सिंचाई निर्णय के लिए /crop-predictor (मौसम अनुभाग) और /soil-health का उपयोग करें।",
        ],
      },
    },
    whatItDoes: iotMeta.workflowSummary,
    whoShouldUse: {
      en: "Farmers evaluating hardware prerequisites before expecting remote pump or valve control inside KisaanBuddy.",
      hi: "वे किसान जो जानना चाहते हैं कि ऐप से रिमोट सिंचाई वाल्व नियंत्रण के लिए क्या हार्डवेयर आवश्यक है।",
    },
    howItWorks: {
      en: "Public web accounts do not have remote solenoid valve relays enabled. Under KisaanBuddy's Reality-First policy, unavailable controls cannot be triggered from Knowledge Hub links.",
      hi: "सार्वजनिक वेब खातों के लिए रिमोट वाल्व रिले सक्रिय नहीं हैं। Reality-First नीति के तहत बंद सुविधाओं को ट्यूटोरियल से चालू नहीं किया जा सकता।",
    },
    requiredInformation: {
      en: ["Physical ESP32 soil sensor & relay hardware installed at the farm (not provided via web signup)"],
      hi: ["खेत में स्थापित वास्तविक ESP32 सेंसर व रिले हार्डवेयर (वेब साइनअप से स्वतः उपलब्ध नहीं)"],
    },
    steps: [
      {
        id: "iot-step-1",
        title: {
          en: "Review current hardware prerequisites",
          hi: "हार्डवेयर आवश्यकताएं समझें",
        },
        instruction: {
          en: "Without a physically paired sensor gateway, no live soil moisture or valve switching occurs. Use the Weather section on /crop-predictor and /soil-health for manual irrigation planning instead.",
          hi: "बिना जुड़े हुए हार्डवेयर के लाइव सेंसर रीडिंग या वाल्व स्विचिंग नहीं होती। सामान्य सिंचाई योजना के लिए /crop-predictor (मौसम अनुभाग) और /soil-health का उपयोग करें।",
        },
        screenshotVersion: "v2.1",
        screenshot: {
          src: "/images/learn/tutorials/soil-monitor-hardware.webp",
          alt: {
            en: "KisaanBuddy Soil Monitor hardware telemetry screen",
            hi: "KisaanBuddy मृदा मॉनिटर हार्डवेयर स्क्रीन",
          },
          caption: {
            en: "Telemetry requires an online paired ESP32 device; remote valve actuation remains unavailable.",
            hi: "सेंसर रीडिंग के लिए ऑनलाइन ESP32 डिवाइस आवश्यक है; रिमोट वाल्व नियंत्रण बंद है।",
          },
        },
      },
    ],
    interpretingResults: {
      en: "If you do not own paired ESP32 hardware, treat automated valve control as unavailable and rely on manual irrigation scheduling.",
      hi: "यदि आपके पास जुड़ा हुआ ESP32 हार्डवेयर नहीं है, तो इसे अनुपलब्ध मानें और सामान्य मौसम व मिट्टी सलाह से सिंचाई तय करें।",
    },
    commonMistakes: {
      en: ["Assuming creating a web account automatically connects physical soil probes to your field."],
      hi: ["यह मान लेना कि केवल खाता बनाने से खेत में सेंसर अपने-आप जुड़ जाएंगे।"],
    },
    troubleshooting: {
      en: ["For manual soil nutrient calculation without hardware, use the Soil Health guide and calculator."],
      hi: ["बिना हार्डवेयर के खाद व मिट्टी सलाह के लिए 'मृदा स्वास्थ्य' टूल का उपयोग करें।"],
    },
    limitations: {
      en: [
        "Direct feature activation is intentionally disabled in the Knowledge Hub while this capability requires unavailable field hardware.",
      ],
      hi: [
        "फील्ड हार्डवेयर न होने के कारण इस सुविधा का सीधा लॉन्च बटन नॉलेज हब में बंद रखा गया है।",
      ],
    },
    relatedFaqIds: ["faq-iot-hardware"],
    relatedArticleSlugs: [],
    lastVerified: "2026-12-25",
    sourceNotes: "Verified against frontend-next/src/app/soil-monitor/SoilMonitorClient.tsx and AGENTS.md",
  },
];
