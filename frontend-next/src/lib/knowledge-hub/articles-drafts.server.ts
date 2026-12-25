import type { BlogArticle } from "./types";

/**
 * INTERNAL DRAFT REGISTRY — SERVER ONLY.
 * Never import this file from client components, client-shared barrels, or search indexes.
 * Draft articles remain unpublished until references, limitations, and translations are verified.
 */
export const DRAFT_ARTICLES: BlogArticle[] = [
  {
    slug: "draft-livestock-dairy-housing-notes",
    title: {
      en: "[DRAFT] Dairy Cattle & Goat Housing Basics",
      hi: "[ड्राफ्ट] डेयरी पशु और बकरी आवास की बुनियादी बातें",
    },
    summary: {
      en: "Internal editorial draft candidate from backend knowledge notes — pending veterinary review and reference verification.",
      hi: "आंतरिक संपादकीय ड्राफ्ट — पशु चिकित्सा समीक्षा और संदर्भ सत्यापन शेष है।",
    },
    category: "crop-care",
    status: "draft",
    authorAttribution: {
      en: "KisaanBuddy Editorial Draft",
      hi: "KisaanBuddy संपादकीय ड्राफ्ट",
    },
    reviewedBy: "Pending verification",
    publishedAt: "",
    updatedAt: "2026-12-25",
    readingMinutes: 3,
    sections: [
      {
        heading: {
          en: "Pending Review",
          hi: "समीक्षा शेष",
        },
        paragraphs: {
          en: [
            "This draft must not be publicly listed, indexed, or accessible until references are verified.",
          ],
          hi: [
            "संदर्भ सत्यापित होने तक यह ड्राफ्ट सार्वजनिक नहीं किया जाएगा।",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Unverified draft.",
      hi: "असत्यापित ड्राफ्ट।",
    },
    references: [],
    relatedGuideSlugs: [],
    relatedFaqIds: [],
    tags: ["draft", "livestock"],
  },
  {
    slug: "draft-pesticide-rotation-notes",
    title: {
      en: "[DRAFT] CIBRC Pesticide Label & Resistance Notes",
      hi: "[ड्राफ्ट] कीटनाशक लेबल और प्रतिरोध प्रबंधन नोट्स",
    },
    summary: {
      en: "Internal draft awaiting CIBRC label cross-check before publication.",
      hi: "प्रकाशन से पहले CIBRC लेबल जांच के लिए प्रतीक्षारत ड्राफ्ट।",
    },
    category: "crop-care",
    status: "draft",
    authorAttribution: {
      en: "KisaanBuddy Editorial Draft",
      hi: "KisaanBuddy संपादकीय ड्राफ्ट",
    },
    reviewedBy: "Pending verification",
    publishedAt: "",
    updatedAt: "2026-12-25",
    readingMinutes: 3,
    sections: [
      {
        heading: {
          en: "Pending CIBRC Verification",
          hi: "CIBRC सत्यापन शेष",
        },
        paragraphs: {
          en: [
            "Kept in draft state until specific formulation labels are verified.",
          ],
          hi: [
            "विशिष्ट फ़ॉर्मूलेशन लेबल सत्यापित होने तक ड्राफ्ट स्थिति में रखा गया।",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Unverified draft.",
      hi: "असत्यापित ड्राफ्ट।",
    },
    references: [],
    relatedGuideSlugs: [],
    relatedFaqIds: [],
    tags: ["draft", "cibrc"],
  },
];
