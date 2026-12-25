import type { BlogArticle } from "./types";

/**
 * Reviewed, reference-verified articles safe for public listing, client search,
 * RSC payloads, and sitemap indexing.
 * Unreviewed drafts live strictly in `articles-drafts.server.ts`.
 */
export const PUBLISHED_ARTICLES: BlogArticle[] = [
  {
    slug: "reading-mandi-prices-modal-vs-msp",
    title: {
      en: "How to Read APMC Mandi Prices: Minimum, Modal, Maximum & MSP Explained",
      hi: "APMC à¤®à¤‚à¤¡à¥€ à¤­à¤¾à¤µ à¤•à¥ˆà¤¸à¥‡ à¤ªà¤¢à¤¼à¥‡à¤‚: à¤¨à¥à¤¯à¥‚à¤¨à¤¤à¤®, à¤®à¥‰à¤¡à¤², à¤…à¤§à¤¿à¤•à¤¤à¤® à¤”à¤° MSP à¤•à¤¾ à¤¸à¤¹à¥€ à¤®à¤¤à¤²à¤¬",
      kn: "APMC à²®à²‚à²¡à²¿ à²¦à²°à²—à²³à²¨à³à²¨à³ à²“à²¦à³à²µà³à²¦à³ à²¹à³‡à²—à³†: à²•à²¨à²¿à²·à³à² , à²®à²¾à²¦à²°à²¿, à²—à²°à²¿à²·à³à²  à²®à²¤à³à²¤à³ MSP à²µà²¿à²µà²°à²£à³†",
    },
    summary: {
      en: "Understand what Modal Price means in daily APMC auctions, how it compares with statutory MSP, and why moisture and grading affect actual farmer realization.",
      hi: "à¤¦à¥ˆà¤¨à¤¿à¤• à¤®à¤‚à¤¡à¥€ à¤¨à¥€à¤²à¤¾à¤®à¥€ à¤®à¥‡à¤‚ à¤®à¥‰à¤¡à¤² à¤­à¤¾à¤µ à¤•à¤¾ à¤…à¤¸à¤²à¥€ à¤…à¤°à¥à¤¥ à¤¸à¤®à¤à¥‡à¤‚, à¤¸à¤°à¤•à¤¾à¤°à¥€ MSP à¤¸à¥‡ à¤¤à¥à¤²à¤¨à¤¾ à¤•à¤°à¥‡à¤‚ à¤”à¤° à¤œà¤¾à¤¨à¥‡à¤‚ à¤•à¤¿ à¤¨à¤®à¥€ à¤µ à¤—à¥à¤°à¥‡à¤¡à¤¿à¤‚à¤— à¤¬à¤¿à¤•à¥à¤°à¥€ à¤®à¥‚à¤²à¥à¤¯ à¤•à¥‹ à¤•à¥ˆà¤¸à¥‡ à¤ªà¥à¤°à¤­à¤¾à¤µà¤¿à¤¤ à¤•à¤°à¤¤à¥€ à¤¹à¥ˆà¥¤",
    },
    category: "mandi-markets",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Market Research Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤¬à¤¾à¤œà¤¾à¤° à¤…à¤¨à¥à¤¸à¤‚à¤§à¤¾à¤¨ à¤¦à¤²",
      kn: "KisaanBuddy à²¸à²‚à²ªà²¾à²¦à²•à³€à²¯ à²®à²¤à³à²¤à³ à²®à²¾à²°à³à²•à²Ÿà³à²Ÿà³† à²¸à²‚à²¶à³‹à²§à²¨à²¾ à²¤à²‚à²¡",
    },
    reviewedBy: "AGMARKNET & CACP MSP Framework Documentation",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    coverImage: {
      src: "/images/mandi/grain-market-mandi.webp",
      alt: {
        en: "Harvested grain sacks stacked at an Indian agricultural mandi",
        hi: "à¤­à¤¾à¤°à¤¤à¥€à¤¯ à¤•à¥ƒà¤·à¤¿ à¤®à¤‚à¤¡à¥€ à¤®à¥‡à¤‚ à¤°à¤–à¥€ à¤…à¤¨à¤¾à¤œ à¤•à¥€ à¤¬à¥‹à¤°à¤¿à¤¯à¤¾à¤‚",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    keyTakeaways: {
      en: [
        "Modal Price represents the most common auction rate per quintal (100 kg) for Fair Average Quality grain.",
        "Always subtract transport, cleaning, and weighment charges before comparing distant mandis with MSP centres.",
      ],
      hi: [
        "à¤®à¥‰à¤¡à¤² à¤­à¤¾à¤µ à¤ªà¥à¤°à¤¤à¤¿ à¤•à¥à¤µà¤¿à¤‚à¤Ÿà¤² (100 à¤•à¤¿à¤—à¥à¤°à¤¾) à¤¸à¤¾à¤®à¤¾à¤¨à¥à¤¯ à¤…à¤šà¥à¤›à¥€ à¤—à¥à¤£à¤µà¤¤à¥à¤¤à¤¾ à¤•à¥€ à¤‰à¤ªà¤œ à¤•à¤¾ à¤¸à¤¬à¤¸à¥‡ à¤†à¤® à¤¨à¥€à¤²à¤¾à¤®à¥€ à¤­à¤¾à¤µ à¤¹à¥‹à¤¤à¤¾ à¤¹à¥ˆà¥¤",
        "à¤¦à¥‚à¤° à¤•à¥€ à¤®à¤‚à¤¡à¥€ à¤”à¤° MSP à¤•à¥‡à¤‚à¤¦à¥à¤° à¤•à¥€ à¤¤à¥à¤²à¤¨à¤¾ à¤•à¤°à¤¤à¥‡ à¤¸à¤®à¤¯ à¤­à¤¾à¤¡à¤¼à¤¾, à¤¸à¤«à¤¾à¤ˆ à¤µ à¤¤à¥à¤²à¤¾à¤ˆ à¤–à¤°à¥à¤š à¤…à¤µà¤¶à¥à¤¯ à¤˜à¤Ÿà¤¾à¤à¤‚à¥¤",
      ],
    },
    sections: [
      {
        heading: {
          en: "Why Three Prices Appear for the Same Crop",
          hi: "à¤à¤• à¤¹à¥€ à¤«à¤¸à¤² à¤•à¥‡ à¤¤à¥€à¤¨ à¤…à¤²à¤— à¤­à¤¾à¤µ à¤•à¥à¤¯à¥‹à¤‚ à¤¦à¤¿à¤–à¤¤à¥‡ à¤¹à¥ˆà¤‚?",
        },
        paragraphs: {
          en: [
            "Every daily APMC or eNAM price bulletin reports three figures per quintal (100 kg): Minimum Price, Modal Price, and Maximum Price. Farmers often look only at the Maximum Price, which can create unrealistic expectations at the mandi gate.",
            "The Modal Price is the most frequent trading rate of the dayâ€”meaning the largest volume of FAQ (Fair Average Quality) grain sold at that figure. Using Modal Price gives a much safer baseline before hiring transport.",
          ],
          hi: [
            "à¤¦à¥ˆà¤¨à¤¿à¤• APMC à¤”à¤° eNAM à¤°à¤¿à¤ªà¥‹à¤°à¥à¤Ÿ à¤®à¥‡à¤‚ à¤ªà¥à¤°à¤¤à¤¿ à¤•à¥à¤µà¤¿à¤‚à¤Ÿà¤² (100 à¤•à¤¿à¤—à¥à¤°à¤¾) à¤¤à¥€à¤¨ à¤¦à¤°à¥‡à¤‚ à¤†à¤¤à¥€ à¤¹à¥ˆà¤‚: à¤¨à¥à¤¯à¥‚à¤¨à¤¤à¤®, à¤®à¥‰à¤¡à¤² à¤”à¤° à¤…à¤§à¤¿à¤•à¤¤à¤®à¥¤ à¤•à¤ˆ à¤•à¤¿à¤¸à¤¾à¤¨ à¤•à¥‡à¤µà¤² à¤…à¤§à¤¿à¤•à¤¤à¤® à¤­à¤¾à¤µ à¤¦à¥‡à¤–à¤•à¤° à¤®à¤‚à¤¡à¥€ à¤¨à¤¿à¤•à¤² à¤ªà¤¡à¤¼à¤¤à¥‡ à¤¹à¥ˆà¤‚, à¤œà¤¿à¤¸à¤¸à¥‡ à¤®à¤‚à¤¡à¥€ à¤®à¥‡à¤‚ à¤‰à¤®à¥à¤®à¥€à¤¦ à¤¸à¥‡ à¤•à¤® à¤•à¥€à¤®à¤¤ à¤®à¤¿à¤² à¤¸à¤•à¤¤à¥€ à¤¹à¥ˆà¥¤",
            "à¤®à¥‰à¤¡à¤² à¤­à¤¾à¤µ à¤¦à¤¿à¤¨ à¤•à¤¾ à¤¸à¤¬à¤¸à¥‡ à¤†à¤® à¤¨à¥€à¤²à¤¾à¤®à¥€ à¤­à¤¾à¤µ à¤¹à¥‹à¤¤à¤¾ à¤¹à¥ˆâ€”à¤…à¤°à¥à¤¥à¤¾à¤¤ à¤¸à¤¾à¤®à¤¾à¤¨à¥à¤¯ à¤…à¤šà¥à¤›à¥€ à¤—à¥à¤£à¤µà¤¤à¥à¤¤à¤¾ (FAQ) à¤•à¥€ à¤…à¤§à¤¿à¤•à¤¾à¤‚à¤¶ à¤‰à¤ªà¤œ à¤‡à¤¸à¥€ à¤­à¤¾à¤µ à¤ªà¤° à¤¬à¤¿à¤•à¤¤à¥€ à¤¹à¥ˆà¥¤ à¤•à¤¿à¤°à¤¾à¤¯à¤¾ à¤”à¤° à¤¬à¤¿à¤•à¥à¤°à¥€ à¤¨à¤¿à¤°à¥à¤£à¤¯ à¤•à¥‡ à¤²à¤¿à¤ à¤®à¥‰à¤¡à¤² à¤­à¤¾à¤µ à¤¸à¤¬à¤¸à¥‡ à¤­à¤°à¥‹à¤¸à¥‡à¤®à¤‚à¤¦ à¤†à¤§à¤¾à¤° à¤¹à¥ˆà¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Comparing Mandi Modal Rates Against MSP",
          hi: "à¤®à¤‚à¤¡à¥€ à¤®à¥‰à¤¡à¤² à¤­à¤¾à¤µ à¤•à¥€ à¤¸à¤°à¤•à¤¾à¤°à¥€ MSP à¤¸à¥‡ à¤¤à¥à¤²à¤¨à¤¾",
        },
        paragraphs: {
          en: [
            "Minimum Support Price (MSP) is announced by the Government of India based on CACP recommendations for notified crops. When local mandi modal prices fall below MSP and government procurement centres are open in your district, registering for MSP procurement can protect net returns.",
            "Always factor in cleaning, weighbridge, gunny-bag, and transport charges when comparing a distant mandi's higher price against your nearest procurement centre.",
          ],
          hi: [
            "à¤¨à¥à¤¯à¥‚à¤¨à¤¤à¤® à¤¸à¤®à¤°à¥à¤¥à¤¨ à¤®à¥‚à¤²à¥à¤¯ (MSP) à¤­à¤¾à¤°à¤¤ à¤¸à¤°à¤•à¤¾à¤° à¤¦à¥à¤µà¤¾à¤°à¤¾ CACP à¤•à¥€ à¤¸à¤¿à¤«à¤¾à¤°à¤¿à¤¶à¥‹à¤‚ à¤ªà¤° à¤…à¤§à¤¿à¤¸à¥‚à¤šà¤¿à¤¤ à¤«à¤¸à¤²à¥‹à¤‚ à¤•à¥‡ à¤²à¤¿à¤ à¤˜à¥‹à¤·à¤¿à¤¤ à¤•à¤¿à¤¯à¤¾ à¤œà¤¾à¤¤à¤¾ à¤¹à¥ˆà¥¤ à¤¯à¤¦à¤¿ à¤¸à¥à¤¥à¤¾à¤¨à¥€à¤¯ à¤®à¤‚à¤¡à¥€ à¤•à¤¾ à¤®à¥‰à¤¡à¤² à¤­à¤¾à¤µ MSP à¤¸à¥‡ à¤¨à¥€à¤šà¥‡ à¤¹à¥ˆ à¤”à¤° à¤†à¤ªà¤•à¥‡ à¤œà¤¿à¤²à¥‡ à¤®à¥‡à¤‚ à¤¸à¤°à¤•à¤¾à¤°à¥€ à¤–à¤°à¥€à¤¦ à¤•à¥‡à¤‚à¤¦à¥à¤° à¤–à¥à¤²à¤¾ à¤¹à¥ˆ, à¤¤à¥‹ MSP à¤–à¤°à¥€à¤¦ à¤•à¤¾ à¤µà¤¿à¤•à¤²à¥à¤ª à¤²à¤¾à¤­à¤¦à¤¾à¤¯à¤• à¤¹à¥‹ à¤¸à¤•à¤¤à¤¾ à¤¹à¥ˆà¥¤",
            "à¤¦à¥‚à¤° à¤•à¥€ à¤®à¤‚à¤¡à¥€ à¤•à¤¾ à¤Šà¤à¤šà¤¾ à¤­à¤¾à¤µ à¤¦à¥‡à¤–à¤¤à¥‡ à¤¸à¤®à¤¯ à¤¸à¤«à¤¾à¤ˆ, à¤¤à¥à¤²à¤¾à¤ˆ, à¤¬à¥‹à¤°à¥€ à¤”à¤° à¤­à¤¾à¤¡à¤¼à¥‡ à¤•à¤¾ à¤–à¤°à¥à¤š à¤˜à¤Ÿà¤¾à¤•à¤° à¤¹à¥€ à¤¶à¥à¤¦à¥à¤§ à¤®à¥à¤¨à¤¾à¤«à¥‡ à¤•à¥€ à¤¤à¥à¤²à¤¨à¤¾ à¤•à¤°à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Published mandi rates are historical or reported market snapshots, not guaranteed buy offers. Final auction price depends on physical grain inspection, moisture limits, and APMC rules.",
      hi: "à¤ªà¥à¤°à¤•à¤¾à¤¶à¤¿à¤¤ à¤®à¤‚à¤¡à¥€ à¤­à¤¾à¤µ à¤°à¤¿à¤ªà¥‹à¤°à¥à¤Ÿ à¤•à¤¿à¤ à¤—à¤ à¤¬à¤¾à¤œà¤¾à¤° à¤†à¤‚à¤•à¤¡à¤¼à¥‡ à¤¹à¥ˆà¤‚, à¤•à¥‹à¤ˆ à¤—à¤¾à¤°à¤‚à¤Ÿà¥€à¤¡ à¤–à¤°à¥€à¤¦ à¤…à¤¨à¥à¤¬à¤‚à¤§ à¤¨à¤¹à¥€à¤‚à¥¤ à¤…à¤‚à¤¤à¤¿à¤® à¤•à¥€à¤®à¤¤ à¤­à¥Œà¤¤à¤¿à¤• à¤œà¤¾à¤‚à¤š, à¤¨à¤®à¥€ à¤ªà¥à¤°à¤¤à¤¿à¤¶à¤¤ à¤”à¤° à¤®à¤‚à¤¡à¥€ à¤¨à¤¿à¤¯à¤®à¥‹à¤‚ à¤ªà¤° à¤¨à¤¿à¤°à¥à¤­à¤° à¤•à¤°à¤¤à¥€ à¤¹à¥ˆà¥¤",
    },
    references: [
      {
        label: "AGMARKNET Agricultural Marketing Information Network",
        institution: "Directorate of Marketing & Inspection, Govt. of India",
        url: "https://agmarknet.gov.in",
      },
      {
        label: "eNAM National Agriculture Market Portal",
        institution: "SFAC, Ministry of Agriculture & Farmers Welfare",
        url: "https://enam.gov.in",
      },
    ],
    relatedGuideSlugs: ["mandi-prices", "farm-marketplace"],
    relatedFaqIds: ["faq-mandi-modal", "faq-mandi-msp", "faq-mandi-units"],
    importantTerms: ["modal-price", "msp", "apmc-enam", "quintal"],
    tags: ["mandi", "msp", "agmarknet", "enam", "mandi bhav"],
  },
  {
    slug: "enam-registration-and-apmc-selling",
    title: {
      en: "Preparing Your Produce for eNAM and Local APMC Mandi Auctions",
      hi: "eNAM à¤”à¤° à¤¸à¥à¤¥à¤¾à¤¨à¥€à¤¯ APMC à¤®à¤‚à¤¡à¥€ à¤®à¥‡à¤‚ à¤‰à¤ªà¤œ à¤¬à¥‡à¤šà¤¨à¥‡ à¤•à¥€ à¤¤à¥ˆà¤¯à¤¾à¤°à¥€ à¤•à¥ˆà¤¸à¥‡ à¤•à¤°à¥‡à¤‚",
    },
    summary: {
      en: "Practical steps for eNAM farmer registration, basic grading, moisture drying, and weighment checks before selling harvest lots.",
      hi: "à¤«à¤¸à¤² à¤¬à¥‡à¤šà¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ eNAM à¤ªà¤‚à¤œà¥€à¤•à¤°à¤£, à¤¸à¤«à¤¾à¤ˆ-à¤—à¥à¤°à¥‡à¤¡à¤¿à¤‚à¤—, à¤¨à¤®à¥€ à¤¸à¥à¤–à¤¾à¤¨à¥‡ à¤”à¤° à¤¤à¥à¤²à¤¾à¤ˆ à¤œà¤¾à¤‚à¤š à¤•à¥‡ à¤µà¥à¤¯à¤¾à¤µà¤¹à¤¾à¤°à¤¿à¤• à¤•à¤¦à¤®à¥¤",
    },
    category: "mandi-markets",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Market Research Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤¬à¤¾à¤œà¤¾à¤° à¤…à¤¨à¥à¤¸à¤‚à¤§à¤¾à¤¨ à¤¦à¤²",
    },
    reviewedBy: "SFAC eNAM & APMC Marketing Guidelines",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    coverImage: {
      src: "/images/marketplace/vegetable-mandi.webp",
      alt: {
        en: "Sorted produce crates in an Indian wholesale mandi",
        hi: "à¤­à¤¾à¤°à¤¤à¥€à¤¯ à¤¥à¥‹à¤• à¤®à¤‚à¤¡à¥€ à¤®à¥‡à¤‚ à¤›à¤‚à¤Ÿà¥‡ à¤¹à¥à¤ à¤•à¥ƒà¤·à¤¿ à¤‰à¤¤à¥à¤ªà¤¾à¤¦",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    keyTakeaways: {
      en: [
        "Carry Aadhaar, bank passbook, and land records to your nearest eNAM-integrated APMC for unified registration.",
        "Sun-drying grain and removing chaff before arrival helps avoid heavy moisture and quality deductions.",
      ],
      hi: [
        "eNAM à¤ªà¤‚à¤œà¥€à¤•à¤°à¤£ à¤•à¥‡ à¤²à¤¿à¤ à¤¨à¤œà¤¦à¥€à¤•à¥€ APMC à¤®à¤‚à¤¡à¥€ à¤®à¥‡à¤‚ à¤†à¤§à¤¾à¤°, à¤¬à¥ˆà¤‚à¤• à¤ªà¤¾à¤¸à¤¬à¥à¤• à¤”à¤° à¤œà¤®à¥€à¤¨ à¤•à¥‡ à¤•à¤¾à¤—à¤œà¤¼à¤¾à¤¤ à¤²à¥‡ à¤œà¤¾à¤à¤‚à¥¤",
        "à¤®à¤‚à¤¡à¥€ à¤²à¥‡ à¤œà¤¾à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤…à¤¨à¤¾à¤œ à¤¸à¥à¤–à¤¾à¤¨à¥‡ à¤”à¤° à¤•à¤šà¤°à¤¾ à¤¸à¤¾à¤« à¤•à¤°à¤¨à¥‡ à¤¸à¥‡ à¤•à¤Ÿà¥Œà¤¤à¥€ à¤•à¤® à¤¹à¥‹à¤¤à¥€ à¤¹à¥ˆà¥¤",
      ],
    },
    sections: [
      {
        heading: {
          en: "Documents Needed for eNAM Registration",
          hi: "eNAM à¤ªà¤‚à¤œà¥€à¤•à¤°à¤£ à¤•à¥‡ à¤²à¤¿à¤ à¤†à¤µà¤¶à¥à¤¯à¤• à¤¦à¤¸à¥à¤¤à¤¾à¤µà¥‡à¤œà¤¼",
        },
        paragraphs: {
          en: [
            "Farmers can register through their nearest participating APMC mandi gate or the eNAM portal (enam.gov.in) using Aadhaar, a linked bank account (IFSC & account number) for direct settlement, and mobile number.",
          ],
          hi: [
            "à¤•à¤¿à¤¸à¤¾à¤¨ à¤…à¤ªà¤¨à¥‡ à¤¨à¤œà¤¦à¥€à¤•à¥€ eNAM à¤¸à¥‡ à¤œà¥à¤¡à¤¼à¥€ APMC à¤®à¤‚à¤¡à¥€ à¤¯à¤¾ enam.gov.in à¤ªà¥‹à¤°à¥à¤Ÿà¤² à¤ªà¤° à¤†à¤§à¤¾à¤°, à¤¬à¥ˆà¤‚à¤• à¤–à¤¾à¤¤à¤¾ à¤µà¤¿à¤µà¤°à¤£ (IFSC à¤¸à¤¹à¤¿à¤¤) à¤”à¤° à¤®à¥‹à¤¬à¤¾à¤‡à¤² à¤¨à¤‚à¤¬à¤° à¤•à¥‡ à¤¸à¤¾à¤¥ à¤ªà¤‚à¤œà¥€à¤•à¤°à¤£ à¤•à¤°à¤¾ à¤¸à¤•à¤¤à¥‡ à¤¹à¥ˆà¤‚à¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Reducing Gate Deductions Through Simple Grading",
          hi: "à¤¸à¤¾à¤«à¤¼ à¤—à¥à¤°à¥‡à¤¡à¤¿à¤‚à¤— à¤¸à¥‡ à¤®à¤‚à¤¡à¥€ à¤•à¤Ÿà¥Œà¤¤à¥€ à¤•à¤® à¤•à¤°à¤¨à¤¾",
        },
        paragraphs: {
          en: [
            "High moisture content, broken grains, or excess chaff reduce auction bids immediately. Cleaning produce on the farm and separating damaged lots from sound grain helps secure Modal or higher rates.",
          ],
          hi: [
            "à¤…à¤§à¤¿à¤• à¤¨à¤®à¥€, à¤Ÿà¥‚à¤Ÿà¥‡ à¤¦à¤¾à¤¨à¥‡ à¤¯à¤¾ à¤­à¥‚à¤¸à¤¾ à¤¹à¥‹à¤¨à¥‡ à¤ªà¤° à¤¨à¥€à¤²à¤¾à¤®à¥€ à¤¬à¥‹à¤²à¥€ à¤•à¤® à¤²à¤—à¤¤à¥€ à¤¹à¥ˆà¥¤ à¤–à¥‡à¤¤ à¤®à¥‡à¤‚ à¤¹à¥€ à¤¸à¤«à¤¾à¤ˆ à¤”à¤° à¤…à¤²à¤— à¤—à¥à¤°à¥‡à¤¡à¤¿à¤‚à¤— à¤•à¤°à¤¨à¥‡ à¤¸à¥‡ à¤¬à¥‡à¤¹à¤¤à¤° à¤­à¤¾à¤µ à¤®à¤¿à¤² à¤¸à¤•à¤¤à¤¾ à¤¹à¥ˆà¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "eNAM electronic bidding operates only at participating, eNAM-integrated APMC yards. Confirm locally whether your nearest mandi participates.",
      hi: "eNAM à¤‘à¤¨à¤²à¤¾à¤‡à¤¨ à¤¬à¥‹à¤²à¥€ à¤•à¥‡à¤µà¤² à¤œà¥à¤¡à¤¼à¥‡ à¤¹à¥à¤ APMC à¤¬à¤¾à¤œà¤¾à¤°à¥‹à¤‚ à¤®à¥‡à¤‚ à¤¹à¥€ à¤‰à¤ªà¤²à¤¬à¥à¤§ à¤¹à¥ˆà¥¤ à¤…à¤ªà¤¨à¥‡ à¤¨à¤œà¤¦à¥€à¤•à¥€ à¤®à¤‚à¤¡à¥€ à¤•à¤¾à¤°à¥à¤¯à¤¾à¤²à¤¯ à¤¸à¥‡ à¤ªà¥à¤·à¥à¤Ÿà¤¿ à¤•à¤°à¥‡à¤‚à¥¤",
    },
    references: [
      {
        label: "eNAM Farmer Registration Guide",
        institution: "SFAC, Ministry of Agriculture & Farmers Welfare",
        url: "https://enam.gov.in",
      },
    ],
    relatedGuideSlugs: ["mandi-prices", "khet-diary"],
    relatedFaqIds: ["faq-mandi-modal", "faq-mandi-unavailable"],
    importantTerms: ["apmc-enam", "modal-price", "quintal"],
    tags: ["enam", "apmc", "mandi", "grading"],
  },
  {
    slug: "soil-sampling-kvk-guide",
    title: {
      en: "Scientific Soil Sampling for Your Soil Health Card: Step-by-Step Field Protocol",
      hi: "à¤®à¥ƒà¤¦à¤¾ à¤¸à¥à¤µà¤¾à¤¸à¥à¤¥à¥à¤¯ à¤•à¤¾à¤°à¥à¤¡ à¤•à¥‡ à¤²à¤¿à¤ à¤µà¥ˆà¤œà¥à¤žà¤¾à¤¨à¤¿à¤• à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¤¾ à¤¨à¤®à¥‚à¤¨à¤¾ à¤•à¥ˆà¤¸à¥‡ à¤²à¥‡à¤‚",
      kn: "à²®à²£à³à²£à²¿à²¨ à²†à²°à³‹à²—à³à²¯ à²•à²¾à²°à³à²¡à³â€Œà²—à²¾à²—à²¿ à²µà³ˆà²œà³à²žà²¾à²¨à²¿à²• à²®à²£à³à²£à²¿à²¨ à²®à²¾à²¦à²°à²¿ à²¸à²‚à²—à³à²°à²¹à²£à³†",
    },
    summary: {
      en: "Why V-shaped 15 cm composite sampling at 8â€“10 field spots gives accurate KVK lab results and prevents wasteful fertilizer overuse.",
      hi: "à¤–à¥‡à¤¤ à¤•à¥‡ 8â€“10 à¤¸à¥à¤¥à¤¾à¤¨à¥‹à¤‚ à¤¸à¥‡ 15 à¤¸à¥‡à¤®à¥€ à¤—à¤¹à¤°à¥‡ V-à¤†à¤•à¤¾à¤° à¤•à¥‡ à¤¨à¤®à¥‚à¤¨à¥‡ à¤²à¥‡à¤¨à¥‡ à¤•à¥€ à¤¸à¤¹à¥€ à¤µà¤¿à¤§à¤¿, à¤œà¤¿à¤¸à¤¸à¥‡ KVK à¤²à¥ˆà¤¬ à¤œà¤¾à¤‚à¤š à¤¸à¤Ÿà¥€à¤• à¤†à¤¤à¥€ à¤¹à¥ˆ à¤”à¤° à¤–à¤¾à¤¦ à¤•à¤¾ à¤–à¤°à¥à¤š à¤¬à¤šà¤¤à¤¾ à¤¹à¥ˆà¥¤",
    },
    category: "soil-weather",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Agronomy Research Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤•à¥ƒà¤·à¤¿ à¤…à¤¨à¥à¤¸à¤‚à¤§à¤¾à¤¨ à¤¦à¤²",
    },
    reviewedBy: "ICAR & Soil Health Card Scheme Sampling Guidelines",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    coverImage: {
      src: "/images/soil/soil-ph-testing.webp",
      alt: {
        en: "Soil pH and nutrient testing preparation",
        hi: "à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¥‡ pH à¤”à¤° à¤ªà¥‹à¤·à¤• à¤¤à¤¤à¥à¤µ à¤ªà¤°à¥€à¤•à¥à¤·à¤£ à¤•à¥€ à¤¤à¥ˆà¤¯à¤¾à¤°à¥€",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    sections: [
      {
        heading: {
          en: "Collect a Composite Sample, Not a Single Corner Scoop",
          hi: "à¤•à¥‡à¤µà¤² à¤à¤• à¤•à¥‹à¤¨à¥‡ à¤¸à¥‡ à¤¨à¤¹à¥€à¤‚, à¤ªà¥‚à¤°à¥‡ à¤–à¥‡à¤¤ à¤¸à¥‡ à¤®à¤¿à¤¶à¥à¤°à¤¿à¤¤ à¤¨à¤®à¥‚à¤¨à¤¾ à¤²à¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "Taking soil from a single spot near a bund, tree, or manure heap skews laboratory readings. Under standard Soil Health Card sampling guidelines, clear surface grass at 8â€“10 zig-zag points across a uniform field.",
            "Dig a V-shaped pit about 15 cm (6 inches) deep and slice a uniform 1-inch layer from top to bottom of the pit wall. Collect all slices in a clean plastic bucket.",
          ],
          hi: [
            "à¤®à¥‡à¤¡à¤¼, à¤ªà¥‡à¤¡à¤¼ à¤¯à¤¾ à¤–à¤¾à¤¦ à¤•à¥‡ à¤¢à¥‡à¤° à¤•à¥‡ à¤ªà¤¾à¤¸ à¤à¤• à¤¹à¥€ à¤œà¤—à¤¹ à¤¸à¥‡ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤²à¥‡à¤¨à¥‡ à¤ªà¤° à¤œà¤¾à¤‚à¤š à¤°à¤¿à¤ªà¥‹à¤°à¥à¤Ÿ à¤—à¤²à¤¤ à¤†à¤¤à¥€ à¤¹à¥ˆà¥¤ à¤®à¤¾à¤¨à¤• à¤®à¥ƒà¤¦à¤¾ à¤¸à¥à¤µà¤¾à¤¸à¥à¤¥à¥à¤¯ à¤•à¤¾à¤°à¥à¤¡ à¤¨à¤¿à¤°à¥à¤¦à¥‡à¤¶à¥‹à¤‚ à¤•à¥‡ à¤…à¤¨à¥à¤¸à¤¾à¤°, à¤–à¥‡à¤¤ à¤®à¥‡à¤‚ 8â€“10 à¤Ÿà¥‡à¤¢à¤¼à¥‡-à¤®à¥‡à¤¢à¤¼à¥‡ à¤¸à¥à¤¥à¤¾à¤¨à¥‹à¤‚ à¤¸à¥‡ à¤Šà¤ªà¤°à¥€ à¤˜à¤¾à¤¸ à¤¸à¤¾à¤«à¤¼ à¤•à¤°à¥‡à¤‚à¥¤",
            "à¤²à¤—à¤­à¤— 15 à¤¸à¥‡à¤®à¥€ (6 à¤‡à¤‚à¤š) à¤—à¤¹à¤°à¤¾ V-à¤†à¤•à¤¾à¤° à¤•à¤¾ à¤—à¤¡à¥à¤¢à¤¾ à¤–à¥‹à¤¦à¥‡à¤‚ à¤”à¤° à¤•à¤¿à¤¨à¤¾à¤°à¥‡ à¤¸à¥‡ à¤Šà¤ªà¤° à¤¸à¥‡ à¤¨à¥€à¤šà¥‡ à¤¤à¤• 1 à¤‡à¤‚à¤š à¤®à¥‹à¤Ÿà¥€ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¥€ à¤ªà¤°à¤¤ à¤•à¤¾à¤Ÿà¤•à¤° à¤¸à¤¾à¤« à¤ªà¥à¤²à¤¾à¤¸à¥à¤Ÿà¤¿à¤• à¤•à¥€ à¤¬à¤¾à¤²à¥à¤Ÿà¥€ à¤®à¥‡à¤‚ à¤‡à¤•à¤Ÿà¥à¤ à¤¾ à¤•à¤°à¥‡à¤‚à¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Quartering, Shade-Drying & Submitting to Your KVK",
          hi: "à¤šà¤¾à¤° à¤­à¤¾à¤—à¥‹à¤‚ à¤®à¥‡à¤‚ à¤¬à¤¾à¤‚à¤Ÿà¤¨à¤¾, à¤›à¤¾à¤‚à¤µ à¤®à¥‡à¤‚ à¤¸à¥à¤–à¤¾à¤¨à¤¾ à¤”à¤° KVK à¤®à¥‡à¤‚ à¤œà¤®à¤¾ à¤•à¤°à¤¨à¤¾",
        },
        paragraphs: {
          en: [
            "Mix the collected soil on a clean sheet, divide into four equal quarters, discard two opposite quarters, and repeat until roughly 500 grams remain. Dry the sample in shadeâ€”never over a fire or in direct harsh sunâ€”and pack in a clean cloth bag with your name, mobile number, survey/khasra number, and planned crop.",
          ],
          hi: [
            "à¤ªà¥‚à¤°à¥€ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¥‹ à¤¸à¤¾à¤« à¤ªà¥à¤²à¤¾à¤¸à¥à¤Ÿà¤¿à¤• à¤¶à¥€à¤Ÿ à¤ªà¤° à¤®à¤¿à¤²à¤¾à¤à¤‚, à¤—à¥‹à¤² à¤«à¥ˆà¤²à¤¾à¤•à¤° 4 à¤¬à¤°à¤¾à¤¬à¤° à¤­à¤¾à¤— à¤•à¤°à¥‡à¤‚ à¤”à¤° à¤†à¤®à¤¨à¥‡-à¤¸à¤¾à¤®à¤¨à¥‡ à¤•à¥‡ 2 à¤­à¤¾à¤— à¤¹à¤Ÿà¤¾ à¤¦à¥‡à¤‚à¥¤ à¤²à¤—à¤­à¤— 500 à¤—à¥à¤°à¤¾à¤® à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤¬à¤šà¤¨à¥‡ à¤¤à¤• à¤¯à¤¹ à¤¦à¥‹à¤¹à¤°à¤¾à¤à¤‚à¥¤ à¤‡à¤¸à¥‡ à¤›à¤¾à¤‚à¤µ à¤®à¥‡à¤‚ à¤¸à¥à¤–à¤¾à¤à¤‚ (à¤§à¥‚à¤ª à¤¯à¤¾ à¤†à¤— à¤ªà¤° à¤¨à¤¹à¥€à¤‚) à¤”à¤° à¤¸à¥‚à¤¤à¥€ à¤¥à¥ˆà¤²à¥€ à¤®à¥‡à¤‚ à¤¨à¤¾à¤®, à¤®à¥‹à¤¬à¤¾à¤‡à¤² à¤¨à¤‚à¤¬à¤°, à¤–à¤¸à¤°à¤¾ à¤¨à¤‚à¤¬à¤° à¤µ à¤…à¤—à¤²à¥€ à¤«à¤¸à¤² à¤²à¤¿à¤–à¤•à¤° à¤¨à¤œà¤¦à¥€à¤•à¥€ KVK à¤¯à¤¾ à¤®à¥ƒà¤¦à¤¾ à¤ªà¥à¤°à¤¯à¥‹à¤—à¤¶à¤¾à¤²à¤¾ à¤®à¥‡à¤‚ à¤¦à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Avoid sampling immediately after applying chemical fertilizers or farmyard manure (wait 45â€“60 days). Lab testing at a certified KVK or block lab is essential; visual inspection alone cannot measure NPK or micronutrients.",
      hi: "à¤°à¤¾à¤¸à¤¾à¤¯à¤¨à¤¿à¤• à¤–à¤¾à¤¦ à¤¯à¤¾ à¤—à¥‹à¤¬à¤° à¤•à¥€ à¤–à¤¾à¤¦ à¤¡à¤¾à¤²à¤¨à¥‡ à¤•à¥‡ à¤¤à¥à¤°à¤‚à¤¤ à¤¬à¤¾à¤¦ à¤¨à¤®à¥‚à¤¨à¤¾ à¤¨ à¤²à¥‡à¤‚ (45â€“60 à¤¦à¤¿à¤¨ à¤°à¥à¤•à¥‡à¤‚)à¥¤ NPK à¤”à¤° à¤¸à¥‚à¤•à¥à¤·à¥à¤® à¤ªà¥‹à¤·à¤• à¤¤à¤¤à¥à¤µà¥‹à¤‚ à¤•à¥€ à¤¸à¤Ÿà¥€à¤• à¤®à¤¾à¤¤à¥à¤°à¤¾ à¤•à¥‡à¤µà¤² à¤ªà¥à¤°à¤®à¤¾à¤£à¤¿à¤¤ KVK à¤¯à¤¾ à¤¬à¥à¤²à¥‰à¤• à¤²à¥ˆà¤¬ à¤œà¤¾à¤‚à¤š à¤¸à¥‡ à¤¹à¥€ à¤ªà¤¤à¤¾ à¤šà¤²à¤¤à¥€ à¤¹à¥ˆà¥¤",
    },
    references: [
      {
        label: "Soil Health Card Portal",
        institution: "Department of Agriculture & Farmers Welfare, Govt. of India",
        url: "https://soilhealth.dac.gov.in",
      },
      {
        label: "Indian Council of Agricultural Research (ICAR)",
        institution: "ICAR",
        url: "https://icar.org.in",
      },
    ],
    relatedGuideSlugs: ["soil-health", "khet-diary"],
    relatedFaqIds: ["faq-soil-1", "faq-soil-2", "faq-soil-3", "faq-soil-4"],
    importantTerms: ["npk", "soil-ph", "organic-carbon", "kvk"],
    tags: ["soil health", "soil testing", "kvk", "npk"],
  },
  {
    slug: "balanced-npk-and-organic-carbon",
    title: {
      en: "Understanding NPK, Soil pH, and Organic Carbon on Your Soil Health Card",
      hi: "à¤®à¥ƒà¤¦à¤¾ à¤¸à¥à¤µà¤¾à¤¸à¥à¤¥à¥à¤¯ à¤•à¤¾à¤°à¥à¤¡ à¤®à¥‡à¤‚ NPK, pH à¤”à¤° à¤œà¥ˆà¤µà¤¿à¤• à¤•à¤¾à¤°à¥à¤¬à¤¨ à¤•à¥‹ à¤•à¥ˆà¤¸à¥‡ à¤¸à¤®à¤à¥‡à¤‚",
    },
    summary: {
      en: "Learn why Nitrogen, Phosphorus, Potassium, pH, and Organic Carbon work together and how 4R fertilizer practices reduce nutrient loss.",
      hi: "à¤¨à¤¾à¤‡à¤Ÿà¥à¤°à¥‹à¤œà¤¨, à¤«à¤¾à¤¸à¥à¤«à¥‹à¤°à¤¸, à¤ªà¥‹à¤Ÿà¤¾à¤¶, pH à¤”à¤° à¤œà¥ˆà¤µà¤¿à¤• à¤•à¤¾à¤°à¥à¤¬à¤¨ à¤•à¤¾ à¤¸à¤‚à¤¬à¤‚à¤§ à¤¸à¤®à¤à¥‡à¤‚ à¤”à¤° à¤œà¤¾à¤¨à¥‡à¤‚ à¤•à¤¿ à¤µà¤¿à¤­à¤¾à¤œà¤¿à¤¤ à¤–à¤¾à¤¦ à¤¦à¥‡à¤¨à¥‡ à¤¸à¥‡ à¤¨à¥à¤•à¤¸à¤¾à¤¨ à¤•à¥ˆà¤¸à¥‡ à¤°à¥à¤•à¤¤à¤¾ à¤¹à¥ˆà¥¤",
    },
    category: "soil-weather",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Agronomy Research Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤•à¥ƒà¤·à¤¿ à¤…à¤¨à¥à¤¸à¤‚à¤§à¤¾à¤¨ à¤¦à¤²",
    },
    reviewedBy: "ICAR Soil Fertility & 4R Nutrient Stewardship Guidelines",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 5,
    coverImage: {
      src: "/images/crops/indian-paddy-field.webp",
      alt: {
        en: "Green paddy crop field in India",
        hi: "à¤­à¤¾à¤°à¤¤ à¤®à¥‡à¤‚ à¤¹à¤°à¤¾-à¤­à¤°à¤¾ à¤§à¤¾à¤¨ à¤•à¤¾ à¤–à¥‡à¤¤",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    sections: [
      {
        heading: {
          en: "Why Urea Alone Cannot Fix Nutrient Imbalance",
          hi: "à¤•à¥‡à¤µà¤² à¤¯à¥‚à¤°à¤¿à¤¯à¤¾ à¤¡à¤¾à¤²à¤¨à¥‡ à¤¸à¥‡ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¥€ à¤•à¤®à¥€ à¤ªà¥‚à¤°à¥€ à¤•à¥à¤¯à¥‹à¤‚ à¤¨à¤¹à¥€à¤‚ à¤¹à¥‹à¤¤à¥€",
        },
        paragraphs: {
          en: [
            "Nitrogen (N) drives leafy growth, Phosphorus (P) supports roots and flowering, and Potassium (K) strengthens stems and grain filling. Applying excess Urea when P, K, or Zinc is deficient wastes money and increases lodging or pest susceptibility.",
            "Soil pH outside 6.5â€“7.5 locks up nutrients even when fertilizer is applied. Based on KVK reports, agricultural lime helps reclaim strongly acidic soil (<6.0), whereas gypsum supports alkaline/sodic soil (>8.0).",
          ],
          hi: [
            "à¤¨à¤¾à¤‡à¤Ÿà¥à¤°à¥‹à¤œà¤¨ (N) à¤ªà¤¤à¥à¤¤à¥‹à¤‚ à¤•à¥€ à¤¹à¤°à¤¿à¤¯à¤¾à¤²à¥€, à¤«à¤¾à¤¸à¥à¤«à¥‹à¤°à¤¸ (P) à¤œà¤¡à¤¼ à¤µ à¤«à¥‚à¤², à¤”à¤° à¤ªà¥‹à¤Ÿà¤¾à¤¶ (K) à¤¦à¤¾à¤¨à¥‡ à¤•à¤¾ à¤µà¤œà¤¨ à¤¬à¤¢à¤¼à¤¾à¤¤à¤¾ à¤¹à¥ˆà¥¤ à¤«à¤¾à¤¸à¥à¤«à¥‹à¤°à¤¸ à¤¯à¤¾ à¤œà¤¿à¤‚à¤• à¤•à¥€ à¤•à¤®à¥€ à¤¹à¥‹à¤¨à¥‡ à¤ªà¤° à¤•à¥‡à¤µà¤² à¤¯à¥‚à¤°à¤¿à¤¯à¤¾ à¤¬à¤¢à¤¼à¤¾à¤¨à¥‡ à¤¸à¥‡ à¤ªà¥ˆà¤¸à¤¾ à¤¬à¤°à¥à¤¬à¤¾à¤¦ à¤¹à¥‹à¤¤à¤¾ à¤¹à¥ˆà¥¤",
            "à¤¯à¤¦à¤¿ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¤¾ pH 6.5â€“7.5 à¤¸à¥‡ à¤¬à¤¾à¤¹à¤° à¤¹à¥‹ à¤¤à¥‹ à¤ªà¥Œà¤§à¥‡ à¤–à¤¾à¤¦ à¤•à¥‹ à¤ à¥€à¤• à¤¸à¥‡ à¤¸à¥‹à¤– à¤¨à¤¹à¥€à¤‚ à¤ªà¤¾à¤¤à¥‡à¥¤ KVK à¤°à¤¿à¤ªà¥‹à¤°à¥à¤Ÿ à¤•à¥‡ à¤†à¤§à¤¾à¤° à¤ªà¤° à¤…à¤®à¥à¤²à¥€à¤¯ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ (<6.0) à¤®à¥‡à¤‚ à¤šà¥‚à¤¨à¤¾ à¤”à¤° à¤•à¥à¤·à¤¾à¤°à¥€à¤¯ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ (>8.0) à¤®à¥‡à¤‚ à¤œà¤¿à¤ªà¥à¤¸à¤® à¤‰à¤ªà¤¯à¥‹à¤—à¥€ à¤¹à¥‹à¤¤à¤¾ à¤¹à¥ˆà¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Rebuilding Organic Carbon with FYM and Green Manure",
          hi: "à¤—à¥‹à¤¬à¤° à¤–à¤¾à¤¦ à¤”à¤° à¤¹à¤°à¥€ à¤–à¤¾à¤¦ à¤¸à¥‡ à¤œà¥ˆà¤µà¤¿à¤• à¤•à¤¾à¤°à¥à¤¬à¤¨ à¤¬à¤¢à¤¼à¤¾à¤¨à¤¾",
        },
        paragraphs: {
          en: [
            "Organic Carbon feeds beneficial soil microbes and improves moisture holding. Incorporating well-decomposed farmyard manure (FYM), vermicompost, or ploughing in Dhaincha/Sunhemp before flowering helps rebuild depleted soils.",
          ],
          hi: [
            "à¤œà¥ˆà¤µà¤¿à¤• à¤•à¤¾à¤°à¥à¤¬à¤¨ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¥‡ à¤²à¤¾à¤­à¤•à¤¾à¤°à¥€ à¤¸à¥‚à¤•à¥à¤·à¥à¤®à¤œà¥€à¤µà¥‹à¤‚ à¤”à¤° à¤¨à¤®à¥€ à¤§à¤¾à¤°à¤£ à¤•à¥à¤·à¤®à¤¤à¤¾ à¤•à¥‹ à¤¬à¤¢à¤¼à¤¾à¤¤à¤¾ à¤¹à¥ˆà¥¤ à¤…à¤šà¥à¤›à¥€ à¤¸à¤¡à¤¼à¥€ à¤—à¥‹à¤¬à¤° à¤–à¤¾à¤¦, à¤•à¥‡à¤‚à¤šà¥à¤† à¤–à¤¾à¤¦ à¤¯à¤¾ à¤«à¥‚à¤² à¤†à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤¢à¥ˆà¤‚à¤šà¤¾/à¤¸à¤¨à¤ˆ à¤•à¥‹ à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤®à¥‡à¤‚ à¤®à¤¿à¤²à¤¾à¤¨à¥‡ à¤¸à¥‡ à¤‰à¤°à¥à¤µà¤°à¤¤à¤¾ à¤¸à¥à¤§à¤°à¤¤à¥€ à¤¹à¥ˆà¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Exact kg/acre fertilizer, lime, gypsum, or zinc rates depend on crop variety, soil texture, and certified lab readings. Do not apply soil amendments without a Soil Health Card or KVK review.",
      hi: "à¤¸à¤¹à¥€ à¤–à¤¾à¤¦, à¤šà¥‚à¤¨à¤¾ à¤¯à¤¾ à¤œà¤¿à¤ªà¥à¤¸à¤® à¤•à¥€ à¤®à¤¾à¤¤à¥à¤°à¤¾ à¤†à¤ªà¤•à¥€ à¤«à¤¸à¤², à¤®à¤¿à¤Ÿà¥à¤Ÿà¥€ à¤•à¥‡ à¤ªà¥à¤°à¤•à¤¾à¤° à¤”à¤° à¤²à¥ˆà¤¬ à¤°à¤¿à¤ªà¥‹à¤°à¥à¤Ÿ à¤ªà¤° à¤¨à¤¿à¤°à¥à¤­à¤° à¤•à¤°à¤¤à¥€ à¤¹à¥ˆà¥¤ à¤¬à¤¿à¤¨à¤¾ à¤®à¥ƒà¤¦à¤¾ à¤œà¤¾à¤‚à¤š à¤•à¥‡ à¤…à¤§à¤¿à¤• à¤°à¤¸à¤¾à¤¯à¤¨ à¤¨ à¤¡à¤¾à¤²à¥‡à¤‚à¥¤",
    },
    references: [
      {
        label: "Soil Health Card Technical Manual",
        institution: "Department of Agriculture & Farmers Welfare, Govt. of India",
        url: "https://soilhealth.dac.gov.in",
      },
    ],
    relatedGuideSlugs: ["soil-health", "crop-recommendation"],
    relatedFaqIds: ["faq-soil-1", "faq-soil-3", "faq-soil-4", "faq-soil-5"],
    importantTerms: ["npk", "soil-ph", "organic-carbon"],
    tags: ["npk", "urea", "organic carbon", "soil health", "npk kya hai"],
  },
  {
    slug: "pm-kisan-kcc-pmfby-checklist",
    title: {
      en: "PM-KISAN, KCC & PMFBY: Essential Documents & Verification Checklist",
      hi: "à¤ªà¥€à¤à¤®-à¤•à¤¿à¤¸à¤¾à¤¨, KCC à¤”à¤° à¤«à¤¸à¤² à¤¬à¥€à¤®à¤¾ (PMFBY): à¤œà¤¼à¤°à¥‚à¤°à¥€ à¤¦à¤¸à¥à¤¤à¤¾à¤µà¥‡à¤œà¤¼ à¤”à¤° à¤œà¤¾à¤‚à¤š à¤¸à¥‚à¤šà¥€",
    },
    summary: {
      en: "A practical verification checklist for Aadhaar-bank seeding, e-KYC, land records, and seasonal cut-off dates before visiting a bank or CSC.",
      hi: "à¤¬à¥ˆà¤‚à¤• à¤¯à¤¾ CSC à¤œà¤¾à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤†à¤§à¤¾à¤°-à¤¬à¥ˆà¤‚à¤• à¤²à¤¿à¤‚à¤•à¤¿à¤‚à¤—, e-KYC, à¤œà¤®à¥€à¤¨ à¤•à¥‡ à¤•à¤¾à¤—à¤œà¤¼ à¤”à¤° à¤¸à¤®à¤¯-à¤¸à¥€à¤®à¤¾ à¤œà¤¾à¤‚à¤šà¤¨à¥‡ à¤•à¥€ à¤µà¥à¤¯à¤¾à¤µà¤¹à¤¾à¤°à¤¿à¤• à¤¸à¥‚à¤šà¥€à¥¤",
    },
    category: "labour-schemes",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Policy Reference Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤¯à¥‹à¤œà¤¨à¤¾ à¤¸à¤‚à¤¦à¤°à¥à¤­ à¤¦à¤²",
    },
    reviewedBy: "Official PM-KISAN, PMFBY & RBI KCC Public Circulars",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    coverImage: {
      src: "/images/crops/punjab-wheat-field.webp",
      alt: {
        en: "Healthy wheat crop field in India",
        hi: "à¤­à¤¾à¤°à¤¤ à¤®à¥‡à¤‚ à¤²à¤¹à¤²à¤¹à¤¾à¤¤à¤¾ à¤—à¥‡à¤¹à¥‚à¤‚ à¤•à¤¾ à¤–à¥‡à¤¤",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    sections: [
      {
        heading: {
          en: "Check Aadhaar Seeding and e-KYC Before Assuming Rejection",
          hi: "à¤†à¤µà¥‡à¤¦à¤¨ à¤…à¤¸à¥à¤µà¥€à¤•à¥ƒà¤¤ à¤®à¤¾à¤¨à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ e-KYC à¤”à¤° à¤†à¤§à¤¾à¤° à¤¸à¥€à¤¡à¤¿à¤‚à¤— à¤œà¤¾à¤‚à¤šà¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "Many held PM-KISAN instalments are caused by incomplete e-KYC or an Aadhaar-unlinked bank account rather than ineligibility. Confirm your beneficiary status directly on pmkisan.gov.in and ask your bank branch to verify NPCI Aadhaar mapper seeding.",
          ],
          hi: [
            "à¤ªà¥€à¤à¤®-à¤•à¤¿à¤¸à¤¾à¤¨ à¤•à¥€ à¤•à¤ˆ à¤°à¥à¤•à¥€ à¤¹à¥à¤ˆ à¤•à¤¿à¤¸à¥à¤¤à¥‹à¤‚ à¤•à¤¾ à¤•à¤¾à¤°à¤£ à¤…à¤ªà¤¾à¤¤à¥à¤°à¤¤à¤¾ à¤¨à¤¹à¥€à¤‚ à¤¬à¤²à¥à¤•à¤¿ à¤…à¤§à¥‚à¤°à¤¾ e-KYC à¤¯à¤¾ à¤¬à¥ˆà¤‚à¤• à¤–à¤¾à¤¤à¥‡ à¤¸à¥‡ à¤†à¤§à¤¾à¤° NPCI à¤®à¥ˆà¤ªà¤¿à¤‚à¤— à¤¨ à¤¹à¥‹à¤¨à¤¾ à¤¹à¥‹à¤¤à¤¾ à¤¹à¥ˆà¥¤ pmkisan.gov.in à¤ªà¤° à¤¸à¥à¤¥à¤¿à¤¤à¤¿ à¤œà¤¾à¤‚à¤šà¥‡à¤‚ à¤”à¤° à¤¬à¥ˆà¤‚à¤• à¤¶à¤¾à¤–à¤¾ à¤®à¥‡à¤‚ à¤†à¤§à¤¾à¤° à¤¸à¥€à¤¡à¤¿à¤‚à¤— à¤•à¥€ à¤ªà¥à¤·à¥à¤Ÿà¤¿ à¤•à¤°à¥‡à¤‚à¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Keep Crop-Wise Deadlines & Land Records Ready for PMFBY & KCC",
          hi: "à¤«à¤¸à¤² à¤¬à¥€à¤®à¤¾ à¤”à¤° KCC à¤•à¥‡ à¤²à¤¿à¤ à¤…à¤‚à¤¤à¤¿à¤® à¤¤à¤¿à¤¥à¤¿ à¤”à¤° à¤œà¤®à¥€à¤¨ à¤¦à¤¸à¥à¤¤à¤¾à¤µà¥‡à¤œà¤¼ à¤¤à¥ˆà¤¯à¤¾à¤° à¤°à¤–à¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "Pradhan Mantri Fasal Bima Yojana (PMFBY) requires enrolment before notified state cut-off dates (typically July for Kharif and December for Rabi), with sowing certificates and Aadhaar-linked bank details.",
            "For Kisan Credit Card (KCC), carry updated land records (Khasra/Khatauni), identity proof, and crop plan to your nearest commercial, RRB, or cooperative bank.",
          ],
          hi: [
            "à¤ªà¥à¤°à¤§à¤¾à¤¨à¤®à¤‚à¤¤à¥à¤°à¥€ à¤«à¤¸à¤² à¤¬à¥€à¤®à¤¾ à¤¯à¥‹à¤œà¤¨à¤¾ (PMFBY) à¤•à¥‡ à¤²à¤¿à¤ à¤°à¤¾à¤œà¥à¤¯ à¤•à¥€ à¤…à¤§à¤¿à¤¸à¥‚à¤šà¤¿à¤¤ à¤…à¤‚à¤¤à¤¿à¤® à¤¤à¤¿à¤¥à¤¿ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ (à¤†à¤®à¤¤à¥Œà¤° à¤ªà¤° à¤–à¤°à¥€à¤« à¤®à¥‡à¤‚ à¤œà¥à¤²à¤¾à¤ˆ à¤”à¤° à¤°à¤¬à¥€ à¤®à¥‡à¤‚ à¤¦à¤¿à¤¸à¤‚à¤¬à¤°) à¤¬à¥à¤µà¤¾à¤ˆ à¤ªà¥à¤°à¤®à¤¾à¤£ à¤”à¤° à¤¬à¥ˆà¤‚à¤• à¤µà¤¿à¤µà¤°à¤£ à¤•à¥‡ à¤¸à¤¾à¤¥ à¤¨à¤¾à¤®à¤¾à¤‚à¤•à¤¨ à¤†à¤µà¤¶à¥à¤¯à¤• à¤¹à¥‹à¤¤à¤¾ à¤¹à¥ˆà¥¤",
            "à¤•à¤¿à¤¸à¤¾à¤¨ à¤•à¥à¤°à¥‡à¤¡à¤¿à¤Ÿ à¤•à¤¾à¤°à¥à¤¡ (KCC) à¤•à¥‡ à¤²à¤¿à¤ à¤…à¤¦à¥à¤¯à¤¤à¤¨ à¤–à¤¸à¤°à¤¾/à¤–à¤¤à¥Œà¤¨à¥€, à¤ªà¤¹à¤šà¤¾à¤¨ à¤ªà¤¤à¥à¤° à¤”à¤° à¤«à¤¸à¤² à¤¯à¥‹à¤œà¤¨à¤¾ à¤•à¥‡ à¤¸à¤¾à¤¥ à¤¨à¤œà¤¦à¥€à¤•à¥€ à¤¬à¥ˆà¤‚à¤• à¤¶à¤¾à¤–à¤¾ à¤®à¥‡à¤‚ à¤¸à¤‚à¤ªà¤°à¥à¤• à¤•à¤°à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Scheme rules, interest subvention rates, and cut-off dates are governed by central and state notifications and may change. Confirm current terms at your bank, block agriculture office, or Common Service Centre (CSC).",
      hi: "à¤¯à¥‹à¤œà¤¨à¤¾à¤“à¤‚ à¤•à¥€ à¤ªà¤¾à¤¤à¥à¤°à¤¤à¤¾, à¤¬à¥à¤¯à¤¾à¤œ à¤›à¥‚à¤Ÿ à¤”à¤° à¤…à¤‚à¤¤à¤¿à¤® à¤¤à¤¿à¤¥à¤¿à¤¯à¤¾à¤‚ à¤•à¥‡à¤‚à¤¦à¥à¤° à¤µ à¤°à¤¾à¤œà¥à¤¯ à¤¸à¤°à¤•à¤¾à¤° à¤•à¥€ à¤…à¤§à¤¿à¤¸à¥‚à¤šà¤¨à¤¾à¤“à¤‚ à¤•à¥‡ à¤…à¤¨à¥à¤¸à¤¾à¤° à¤¬à¤¦à¤²à¤¤à¥€ à¤°à¤¹à¤¤à¥€ à¤¹à¥ˆà¤‚à¥¤ à¤¨à¤µà¥€à¤¨à¤¤à¤® à¤œà¤¾à¤¨à¤•à¤¾à¤°à¥€ à¤¬à¥ˆà¤‚à¤•, à¤¬à¥à¤²à¥‰à¤• à¤•à¥ƒà¤·à¤¿ à¤•à¤¾à¤°à¥à¤¯à¤¾à¤²à¤¯ à¤¯à¤¾ CSC à¤ªà¤° à¤ªà¥à¤·à¥à¤Ÿà¤¿ à¤•à¤°à¥‡à¤‚à¥¤",
    },
    references: [
      {
        label: "PM-KISAN Official Portal",
        institution: "Ministry of Agriculture & Farmers Welfare, Govt. of India",
        url: "https://pmkisan.gov.in",
      },
      {
        label: "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        institution: "Ministry of Agriculture & Farmers Welfare, Govt. of India",
        url: "https://pmfby.gov.in",
      },
    ],
    relatedGuideSlugs: ["government-schemes", "khet-diary"],
    relatedFaqIds: ["faq-schemes-apply", "faq-schemes-pmkisan", "faq-schemes-pmfby"],
    importantTerms: ["ekyc-dbt"],
    tags: ["pm-kisan", "pmfby", "kcc", "schemes"],
  },
  {
    slug: "pmksy-drip-irrigation-and-solar-pumps",
    title: {
      en: "Micro-Irrigation (PMKSY) & Solar Pump (PM-KUSUM) Guide for Farmers",
      hi: "à¤¡à¥à¤°à¤¿à¤ª à¤¸à¤¿à¤‚à¤šà¤¾à¤ˆ (PMKSY) à¤”à¤° à¤¸à¥‹à¤²à¤° à¤ªà¤‚à¤ª (PM-KUSUM) à¤¯à¥‹à¤œà¤¨à¤¾ à¤•à¥€ à¤œà¤¾à¤¨à¤•à¤¾à¤°à¥€",
    },
    summary: {
      en: "How drip and sprinkler irrigation cut water waste, and what documents are checked when applying under state horticulture or energy portals.",
      hi: "à¤¡à¥à¤°à¤¿à¤ª à¤µ à¤¸à¥à¤ªà¥à¤°à¤¿à¤‚à¤•à¤²à¤° à¤¸à¤¿à¤‚à¤šà¤¾à¤ˆ à¤¸à¥‡ à¤ªà¤¾à¤¨à¥€ à¤•à¥€ à¤¬à¤šà¤¤ à¤”à¤° à¤°à¤¾à¤œà¥à¤¯ à¤•à¥ƒà¤·à¤¿/à¤‰à¤¦à¥à¤¯à¤¾à¤¨à¤¿à¤•à¥€ à¤ªà¥‹à¤°à¥à¤Ÿà¤² à¤ªà¤° à¤†à¤µà¥‡à¤¦à¤¨ à¤•à¥‡ à¤²à¤¿à¤ à¤œà¤°à¥‚à¤°à¥€ à¤œà¤¾à¤¨à¤•à¤¾à¤°à¥€à¥¤",
    },
    category: "labour-schemes",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Policy Reference Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤¯à¥‹à¤œà¤¨à¤¾ à¤¸à¤‚à¤¦à¤°à¥à¤­ à¤¦à¤²",
    },
    reviewedBy: "PMKSY & MNRE PM-KUSUM Public Scheme Guidelines",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    sections: [
      {
        heading: {
          en: "Why Micro-Irrigation Matters Under PMKSY",
          hi: "PMKSY à¤•à¥‡ à¤¤à¤¹à¤¤ à¤¸à¥‚à¤•à¥à¤·à¥à¤® à¤¸à¤¿à¤‚à¤šà¤¾à¤ˆ à¤•à¥à¤¯à¥‹à¤‚ à¤²à¤¾à¤­à¤¦à¤¾à¤¯à¤• à¤¹à¥ˆ",
        },
        paragraphs: {
          en: [
            "Pradhan Mantri Krishi Sinchayee Yojana (PMKSY â€” Per Drop More Crop) supports drip and sprinkler adoption through state agriculture or horticulture departments, targeting higher water-use efficiency compared with open flood irrigation.",
          ],
          hi: [
            "à¤ªà¥à¤°à¤§à¤¾à¤¨à¤®à¤‚à¤¤à¥à¤°à¥€ à¤•à¥ƒà¤·à¤¿ à¤¸à¤¿à¤‚à¤šà¤¾à¤ˆ à¤¯à¥‹à¤œà¤¨à¤¾ (PMKSY â€” à¤ªà¤° à¤¡à¥à¤°à¥‰à¤ª à¤®à¥‹à¤° à¤•à¥à¤°à¥‰à¤ª) à¤°à¤¾à¤œà¥à¤¯ à¤•à¥ƒà¤·à¤¿ à¤¯à¤¾ à¤‰à¤¦à¥à¤¯à¤¾à¤¨à¤¿à¤•à¥€ à¤µà¤¿à¤­à¤¾à¤—à¥‹à¤‚ à¤•à¥‡ à¤®à¤¾à¤§à¥à¤¯à¤® à¤¸à¥‡ à¤¡à¥à¤°à¤¿à¤ª à¤µ à¤¸à¥à¤ªà¥à¤°à¤¿à¤‚à¤•à¤²à¤° à¤ªà¤° à¤¸à¤¹à¤¾à¤¯à¤¤à¤¾ à¤ªà¥à¤°à¤¦à¤¾à¤¨ à¤•à¤°à¤¤à¥€ à¤¹à¥ˆ, à¤œà¤¿à¤¸à¤¸à¥‡ à¤–à¥à¤²à¥‡ à¤¬à¤¹à¤¾à¤µ à¤•à¥€ à¤¤à¥à¤²à¤¨à¤¾ à¤®à¥‡à¤‚ à¤ªà¤¾à¤¨à¥€ à¤•à¥€ à¤¬à¤šà¤¤ à¤¹à¥‹à¤¤à¥€ à¤¹à¥ˆà¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Checking State Nodal Portals for PM-KUSUM",
          hi: "PM-KUSUM à¤¸à¥‹à¤²à¤° à¤ªà¤‚à¤ª à¤•à¥‡ à¤²à¤¿à¤ à¤°à¤¾à¤œà¥à¤¯ à¤ªà¥‹à¤°à¥à¤Ÿà¤² à¤œà¤¾à¤‚à¤šà¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "PM-KUSUM solar pump applications open in state-notified windows through your State Nodal Agency (SNA) or agriculture department. Always apply only on official state .gov.in portalsâ€”never pay unofficial middlemen claiming instant approvals.",
          ],
          hi: [
            "PM-KUSUM à¤¸à¥‹à¤²à¤° à¤ªà¤‚à¤ª à¤•à¥‡ à¤†à¤µà¥‡à¤¦à¤¨ à¤°à¤¾à¤œà¥à¤¯ à¤•à¥€ à¤¨à¤¿à¤°à¥à¤§à¤¾à¤°à¤¿à¤¤ à¤à¤œà¥‡à¤‚à¤¸à¥€ (SNA) à¤¯à¤¾ à¤•à¥ƒà¤·à¤¿ à¤µà¤¿à¤­à¤¾à¤— à¤•à¥€ à¤†à¤§à¤¿à¤•à¤¾à¤°à¤¿à¤• .gov.in à¤µà¥‡à¤¬à¤¸à¤¾à¤‡à¤Ÿ à¤ªà¤° à¤¤à¤¯ à¤¸à¤®à¤¯ à¤®à¥‡à¤‚ à¤–à¥à¤²à¤¤à¥‡ à¤¹à¥ˆà¤‚à¥¤ à¤•à¤¿à¤¸à¥€ à¤…à¤¨à¤œà¤¾à¤¨ à¤à¤œà¥‡à¤‚à¤Ÿ à¤•à¥‹ à¤¨à¤•à¤¦ à¤ªà¥ˆà¤¸à¥‡ à¤¨ à¤¦à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Subsidy percentages, farmer category caps, and active application windows vary by state and financial year. Verify current rules on pmksy.gov.in or your district horticulture/agriculture office.",
      hi: "à¤¸à¤¬à¥à¤¸à¤¿à¤¡à¥€ à¤¦à¤°à¥‡à¤‚, à¤ªà¤¾à¤¤à¥à¤°à¤¤à¤¾ à¤¸à¥€à¤®à¤¾à¤à¤‚ à¤”à¤° à¤†à¤µà¥‡à¤¦à¤¨ à¤¤à¤¿à¤¥à¤¿à¤¯à¤¾à¤‚ à¤°à¤¾à¤œà¥à¤¯ à¤µ à¤µà¤¿à¤¤à¥à¤¤ à¤µà¤°à¥à¤· à¤•à¥‡ à¤…à¤¨à¥à¤¸à¤¾à¤° à¤¬à¤¦à¤²à¤¤à¥€ à¤¹à¥ˆà¤‚à¥¤ à¤œà¤¿à¤²à¤¾ à¤‰à¤¦à¥à¤¯à¤¾à¤¨à¤¿à¤•à¥€/à¤•à¥ƒà¤·à¤¿ à¤•à¤¾à¤°à¥à¤¯à¤¾à¤²à¤¯ à¤¯à¤¾ pmksy.gov.in à¤¸à¥‡ à¤ªà¥à¤·à¥à¤Ÿà¤¿ à¤•à¤°à¥‡à¤‚à¥¤",
    },
    references: [
      {
        label: "PMKSY Official Portal",
        institution: "Department of Agriculture & Farmers Welfare, Govt. of India",
        url: "https://pmksy.gov.in",
      },
    ],
    relatedGuideSlugs: ["government-schemes", "weather-intelligence"],
    relatedFaqIds: ["faq-schemes-apply"],
    tags: ["pmksy", "pm-kusum", "drip irrigation", "schemes"],
  },
  {
    slug: "reading-weather-forecasts-spray-irrigation",
    title: {
      en: "Using Daily Weather Forecasts for Safe Spraying, Irrigation, and Urea Timing",
      hi: "à¤¸à¥à¤°à¤•à¥à¤·à¤¿à¤¤ à¤›à¤¿à¤¡à¤¼à¤•à¤¾à¤µ, à¤¸à¤¿à¤‚à¤šà¤¾à¤ˆ à¤”à¤° à¤¯à¥‚à¤°à¤¿à¤¯à¤¾ à¤•à¥‡ à¤²à¤¿à¤ à¤¦à¥ˆà¤¨à¤¿à¤• à¤®à¥Œà¤¸à¤® à¤ªà¥‚à¤°à¥à¤µà¤¾à¤¨à¥à¤®à¤¾à¤¨ à¤•à¤¾ à¤‰à¤ªà¤¯à¥‹à¤—",
    },
    summary: {
      en: "Avoid fertilizer leaching and chemical drift by matching field operations to wind speed, temperature, and 3-day rain probability.",
      hi: "à¤¹à¤µà¤¾ à¤•à¥€ à¤—à¤¤à¤¿, à¤¤à¤¾à¤ªà¤®à¤¾à¤¨ à¤”à¤° à¤¬à¤¾à¤°à¤¿à¤¶ à¤•à¥‡ à¤…à¤¨à¥à¤®à¤¾à¤¨ à¤•à¥‡ à¤…à¤¨à¥à¤¸à¤¾à¤° à¤¸à¤¿à¤‚à¤šà¤¾à¤ˆ, à¤¯à¥‚à¤°à¤¿à¤¯à¤¾ à¤”à¤° à¤•à¥€à¤Ÿà¤¨à¤¾à¤¶à¤• à¤›à¤¿à¤¡à¤¼à¤•à¤¾à¤µ à¤•à¤¾ à¤¸à¤¹à¥€ à¤¸à¤®à¤¯ à¤šà¥à¤¨à¥‡à¤‚à¥¤",
    },
    category: "soil-weather",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Agronomy Research Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤•à¥ƒà¤·à¤¿ à¤…à¤¨à¥à¤¸à¤‚à¤§à¤¾à¤¨ à¤¦à¤²",
    },
    reviewedBy: "KisaanBuddy Agro-Meteorology Reference",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    coverImage: {
      src: "/images/weather/monsoon-farmland.webp",
      alt: {
        en: "Monsoon clouds above green Indian farmland",
        hi: "à¤¹à¤°à¥‡ à¤­à¤¾à¤°à¤¤à¥€à¤¯ à¤–à¥‡à¤¤à¥‹à¤‚ à¤•à¥‡ à¤Šà¤ªà¤° à¤®à¤¾à¤¨à¤¸à¥‚à¤¨ à¤•à¥‡ à¤¬à¤¾à¤¦à¤²",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    sections: [
      {
        heading: {
          en: "Wind Speed and Rain Windows for Foliar Sprays",
          hi: "à¤¦à¤µà¤¾ à¤›à¤¿à¤¡à¤¼à¤•à¤¾à¤µ à¤•à¥‡ à¤²à¤¿à¤ à¤¹à¤µà¤¾ à¤”à¤° à¤¬à¤¾à¤°à¤¿à¤¶ à¤•à¥€ à¤œà¤¾à¤‚à¤š",
        },
        paragraphs: {
          en: [
            "Spraying in high wind causes chemical drift onto neighboring fields and uneven pest coverage, while rain shortly after spraying washes active ingredients off leaves. Early morning or calm late afternoon hours with low wind (<10 km/h) and dry forecast windows are preferred.",
          ],
          hi: [
            "à¤¤à¥‡à¤œ à¤¹à¤µà¤¾ à¤®à¥‡à¤‚ à¤›à¤¿à¤¡à¤¼à¤•à¤¾à¤µ à¤•à¤°à¤¨à¥‡ à¤¸à¥‡ à¤¦à¤µà¤¾ à¤‰à¤¡à¤¼à¤•à¤° à¤¦à¥‚à¤¸à¤°à¥‡ à¤–à¥‡à¤¤à¥‹à¤‚ à¤®à¥‡à¤‚ à¤šà¤²à¥€ à¤œà¤¾à¤¤à¥€ à¤¹à¥ˆ à¤”à¤° à¤¬à¤¾à¤°à¤¿à¤¶ à¤†à¤¨à¥‡ à¤ªà¤° à¤ªà¤¤à¥à¤¤à¤¿à¤¯à¥‹à¤‚ à¤¸à¥‡ à¤§à¥à¤² à¤œà¤¾à¤¤à¥€ à¤¹à¥ˆà¥¤ à¤¶à¤¾à¤‚à¤¤ à¤¸à¥à¤¬à¤¹ à¤¯à¤¾ à¤¶à¤¾à¤® à¤•à¤¾ à¤¸à¤®à¤¯ (à¤§à¥€à¤®à¥€ à¤¹à¤µà¤¾ à¤µ à¤¸à¥‚à¤–à¤¾ à¤®à¥Œà¤¸à¤®) à¤¸à¤¬à¤¸à¥‡ à¤¸à¥à¤°à¤•à¥à¤·à¤¿à¤¤ à¤°à¤¹à¤¤à¤¾ à¤¹à¥ˆà¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Scheduling Urea and Field Drainage Before Heavy Rain",
          hi: "à¤­à¤¾à¤°à¥€ à¤¬à¤¾à¤°à¤¿à¤¶ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤¯à¥‚à¤°à¤¿à¤¯à¤¾ à¤°à¥‹à¤•à¤¨à¥‡ à¤”à¤° à¤œà¤² à¤¨à¤¿à¤•à¤¾à¤¸à¥€ à¤•à¥€ à¤¤à¥ˆà¤¯à¤¾à¤°à¥€",
        },
        paragraphs: {
          en: [
            "Never broadcast soluble nitrogen (Urea) right before expected heavy downpours, as runoff carries fertilizer away from crop roots. Clearing surface drainage furrows beforehand prevents waterlogging stress.",
          ],
          hi: [
            "à¤­à¤¾à¤°à¥€ à¤¬à¤¾à¤°à¤¿à¤¶ à¤•à¥‡ à¤…à¤¨à¥à¤®à¤¾à¤¨ à¤¸à¥‡ à¤ à¥€à¤• à¤ªà¤¹à¤²à¥‡ à¤¯à¥‚à¤°à¤¿à¤¯à¤¾ à¤¨ à¤¡à¤¾à¤²à¥‡à¤‚, à¤µà¤°à¤¨à¤¾ à¤ªà¤¾à¤¨à¥€ à¤•à¥‡ à¤¸à¤¾à¤¥ à¤–à¤¾à¤¦ à¤¬à¤¹ à¤œà¤¾à¤¤à¥€ à¤¹à¥ˆà¥¤ à¤ªà¤¹à¤²à¥‡ à¤¸à¥‡ à¤–à¥‡à¤¤ à¤•à¥€ à¤œà¤² à¤¨à¤¿à¤•à¤¾à¤¸à¥€ à¤¨à¤¾à¤²à¤¿à¤¯à¤¾à¤‚ à¤¸à¤¾à¤« à¤°à¤–à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "District/grid forecasts may not capture sudden localized hail or convective showers. Always observe local sky and wind conditions at the field.",
      hi: "à¤œà¤¿à¤²à¤¾-à¤¸à¥à¤¤à¤°à¥€à¤¯ à¤ªà¥‚à¤°à¥à¤µà¤¾à¤¨à¥à¤®à¤¾à¤¨ à¤•à¤­à¥€-à¤•à¤­à¥€ à¤¬à¤¹à¥à¤¤ à¤¸à¥à¤¥à¤¾à¤¨à¥€à¤¯ à¤†à¤‚à¤§à¥€ à¤¯à¤¾ à¤“à¤²à¤¾à¤µà¥ƒà¤·à¥à¤Ÿà¤¿ à¤¨à¤¹à¥€à¤‚ à¤ªà¤•à¤¡à¤¼ à¤ªà¤¾à¤¤à¥‡; à¤–à¥‡à¤¤ à¤ªà¤° à¤µà¤¾à¤¸à¥à¤¤à¤µà¤¿à¤• à¤¹à¤µà¤¾ à¤”à¤° à¤¬à¤¾à¤¦à¤² à¤…à¤µà¤¶à¥à¤¯ à¤¦à¥‡à¤–à¥‡à¤‚à¥¤",
    },
    references: [
      {
        label: "India Meteorological Department â€” Agromet Advisories",
        institution: "IMD, Ministry of Earth Sciences, Govt. of India",
        url: "https://mausam.imd.gov.in",
      },
    ],
    relatedGuideSlugs: ["weather-intelligence", "crop-doctor"],
    relatedFaqIds: ["faq-weather-spray", "faq-weather-urea", "faq-weather-wind"],
    importantTerms: ["spray-window"],
    tags: ["weather", "mausam", "spray", "urea", "irrigation"],
  },
  {
    slug: "safe-leaf-photography-and-ipm-basics",
    title: {
      en: "Integrated Pest Management (IPM) Basics & Clear Leaf Photography for Diagnosis",
      hi: "à¤¸à¤®à¥‡à¤•à¤¿à¤¤ à¤•à¥€à¤Ÿ à¤ªà¥à¤°à¤¬à¤‚à¤§à¤¨ (IPM) à¤•à¥‡ à¤¨à¤¿à¤¯à¤® à¤”à¤° à¤°à¥‹à¤— à¤ªà¤¹à¤šà¤¾à¤¨ à¤•à¥‡ à¤²à¤¿à¤ à¤¸à¤¾à¤«à¤¼ à¤ªà¤¤à¥à¤¤à¥€ à¤«à¥‹à¤Ÿà¥‹ à¤•à¥ˆà¤¸à¥‡ à¤²à¥‡à¤‚",
    },
    summary: {
      en: "Why field scouting, cultural hygiene, biological options, and CIBRC label safety come before chemical spraysâ€”plus how to capture usable leaf photos.",
      hi: "à¤°à¤¾à¤¸à¤¾à¤¯à¤¨à¤¿à¤• à¤›à¤¿à¤¡à¤¼à¤•à¤¾à¤µ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤–à¥‡à¤¤ à¤¨à¤¿à¤°à¥€à¤•à¥à¤·à¤£, à¤œà¥ˆà¤µà¤¿à¤• à¤µà¤¿à¤•à¤²à¥à¤ª à¤”à¤° CIBRC à¤¸à¥à¤°à¤•à¥à¤·à¤¾ à¤¨à¤¿à¤¯à¤® à¤•à¥à¤¯à¥‹à¤‚ à¤œà¤¼à¤°à¥‚à¤°à¥€ à¤¹à¥ˆà¤‚, à¤”à¤° à¤¸à¤¾à¤«à¤¼ à¤«à¥‹à¤Ÿà¥‹ à¤•à¥ˆà¤¸à¥‡ à¤–à¥€à¤‚à¤šà¥‡à¤‚à¥¤",
    },
    category: "crop-care",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Crop Protection Research Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤«à¤¸à¤² à¤¸à¥à¤°à¤•à¥à¤·à¤¾ à¤¦à¤²",
    },
    reviewedBy: "ICAR IPM Framework & CIBRC Safety Guidelines",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 5,
    coverImage: {
      src: "/images/crop-doctor/powdery-mildew-leaf.webp",
      alt: {
        en: "Close-up of crop leaf with visible fungal mildew",
        hi: "à¤ªà¤¤à¥à¤¤à¥€ à¤ªà¤° à¤«à¤«à¥‚à¤‚à¤¦ à¤°à¥‹à¤— à¤•à¥‡ à¤¸à¥à¤ªà¤·à¥à¤Ÿ à¤²à¤•à¥à¤·à¤£à¥‹à¤‚ à¤•à¥€ à¤¨à¤œà¤¦à¥€à¤•à¥€ à¤¤à¤¸à¥à¤µà¥€à¤°",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    sections: [
      {
        heading: {
          en: "Capturing a Focused Leaf Photo in Natural Daylight",
          hi: "à¤ªà¥à¤°à¤¾à¤•à¥ƒà¤¤à¤¿à¤• à¤¦à¤¿à¤¨ à¤•à¥€ à¤°à¥‹à¤¶à¤¨à¥€ à¤®à¥‡à¤‚ à¤¸à¤¾à¤«à¤¼ à¤ªà¤¤à¥à¤¤à¥€ à¤«à¥‹à¤Ÿà¥‹ à¤–à¥€à¤‚à¤šà¤¨à¤¾",
        },
        paragraphs: {
          en: [
            "Blurred, distant, or backlit images make accurate identification impossible for both agronomists and vision tools. Hold one symptomatic leaf steady against a plain surface in bright indirect daylight and ensure spots or powder are sharp.",
          ],
          hi: [
            "à¤§à¥à¤‚à¤§à¤²à¥€, à¤¦à¥‚à¤° à¤¸à¥‡ à¤¯à¤¾ à¤‰à¤²à¥à¤Ÿà¥€ à¤°à¥‹à¤¶à¤¨à¥€ à¤®à¥‡à¤‚ à¤²à¥€ à¤—à¤ˆ à¤«à¥‹à¤Ÿà¥‹ à¤¸à¥‡ à¤µà¥ˆà¤œà¥à¤žà¤¾à¤¨à¤¿à¤• à¤”à¤° à¤¸à¥‰à¤«à¥à¤Ÿà¤µà¥‡à¤¯à¤° à¤¦à¥‹à¤¨à¥‹à¤‚ à¤¸à¤¹à¥€ à¤ªà¤¹à¤šà¤¾à¤¨ à¤¨à¤¹à¥€à¤‚ à¤•à¤° à¤ªà¤¾à¤¤à¥‡à¥¤ à¤¸à¤¾à¤«à¤¼ à¤¦à¤¿à¤¨ à¤•à¥€ à¤°à¥‹à¤¶à¤¨à¥€ à¤®à¥‡à¤‚ à¤à¤• à¤ªà¥à¤°à¤­à¤¾à¤µà¤¿à¤¤ à¤ªà¤¤à¥à¤¤à¥€ à¤•à¥€ à¤¨à¤œà¤¦à¥€à¤•à¥€ à¤”à¤° à¤¸à¤¾à¤«à¤¼ à¤¤à¤¸à¥à¤µà¥€à¤° à¤²à¥‡à¤‚à¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Follow IPM Order: Cultural -> Biological -> CIBRC Label Chemical",
          hi: "IPM à¤•à¥à¤°à¤®: à¤¸à¤¸à¥à¤¯ à¤•à¥à¤°à¤¿à¤¯à¤¾à¤à¤‚ -> à¤œà¥ˆà¤µà¤¿à¤• à¤¨à¤¿à¤¯à¤‚à¤¤à¥à¤°à¤£ -> CIBRC à¤…à¤¨à¥à¤®à¥‹à¤¦à¤¿à¤¤ à¤¦à¤µà¤¾",
        },
        paragraphs: {
          en: [
            "Start with field sanitation, removing severely infected leaves, balanced irrigation, and pheromone/sticky traps before escalating to biological controls or CIBRC-registered formulations. Always observe Pre-Harvest Interval (PHI) days.",
          ],
          hi: [
            "à¤¶à¥à¤°à¥à¤†à¤¤ à¤–à¥‡à¤¤ à¤•à¥€ à¤¸à¤«à¤¾à¤ˆ, à¤°à¥‹à¤—à¤—à¥à¤°à¤¸à¥à¤¤ à¤ªà¤¤à¥à¤¤à¤¿à¤¯à¥‹à¤‚ à¤•à¥‹ à¤¹à¤Ÿà¤¾à¤¨à¥‡ à¤”à¤° à¤œà¥ˆà¤µà¤¿à¤• à¤‰à¤ªà¤¾à¤¯à¥‹à¤‚ à¤¸à¥‡ à¤•à¤°à¥‡à¤‚à¥¤ à¤°à¤¾à¤¸à¤¾à¤¯à¤¨à¤¿à¤• à¤¦à¤µà¤¾ à¤•à¥€ à¤œà¤¼à¤°à¥‚à¤°à¤¤ à¤¹à¥‹à¤¨à¥‡ à¤ªà¤° à¤•à¥‡à¤µà¤² CIBRC à¤…à¤¨à¥à¤®à¥‹à¤¦à¤¿à¤¤ à¤¦à¤µà¤¾ à¤”à¤° à¤•à¤Ÿà¤¾à¤ˆ à¤ªà¥‚à¤°à¥à¤µ à¤…à¤‚à¤¤à¤°à¤¾à¤² (PHI) à¤•à¤¾ à¤ªà¤¾à¤²à¤¨ à¤•à¤°à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Digital images cannot replace laboratory microscopy or KVK field verification for root rots, viral complexes, or overlapping nutrient deficiencies.",
      hi: "à¤œà¤¡à¤¼ à¤¸à¤¡à¤¼à¤¨, à¤µà¤¾à¤¯à¤°à¤¸ à¤¯à¤¾ à¤®à¤¿à¤²à¥€-à¤œà¥à¤²à¥€ à¤ªà¥‹à¤·à¤• à¤•à¤®à¤¿à¤¯à¥‹à¤‚ à¤•à¥€ à¤…à¤‚à¤¤à¤¿à¤® à¤ªà¥à¤·à¥à¤Ÿà¤¿ à¤•à¥‡à¤µà¤² à¤«à¥‹à¤Ÿà¥‹ à¤¸à¥‡ à¤¨à¤¹à¥€à¤‚ à¤¹à¥‹ à¤¸à¤•à¤¤à¥€â€”à¤¸à¤‚à¤¦à¥‡à¤¹ à¤¹à¥‹à¤¨à¥‡ à¤ªà¤° KVK à¤µà¤¿à¤¶à¥‡à¤·à¤œà¥à¤ž à¤¸à¥‡ à¤œà¤¾à¤‚à¤š à¤•à¤°à¤¾à¤à¤‚à¥¤",
    },
    references: [
      {
        label: "Directorate of Plant Protection, Quarantine & Storage (CIBRC)",
        institution: "Ministry of Agriculture & Farmers Welfare, Govt. of India",
        url: "https://ppqs.gov.in",
      },
    ],
    relatedGuideSlugs: ["crop-doctor", "ai-advisor"],
    relatedFaqIds: ["faq-doctor-offline", "faq-doctor-photo", "faq-doctor-phi"],
    importantTerms: ["phi-days", "cibrc", "kvk"],
    tags: ["crop doctor", "ipm", "cibrc", "leaf photo"],
  },
  {
    slug: "understanding-ndvi-and-satellite-limitations",
    title: {
      en: "Understanding Satellite NDVI & Why Cloud Cover and Field Checks Matter",
      hi: "à¤‰à¤ªà¤—à¥à¤°à¤¹ NDVI à¤¸à¥‚à¤šà¤•à¤¾à¤‚à¤• à¤•à¥à¤¯à¤¾ à¤¹à¥ˆ à¤”à¤° à¤¬à¤¾à¤¦à¤²à¥‹à¤‚ à¤µ à¤–à¥‡à¤¤ à¤œà¤¾à¤‚à¤š à¤•à¥€ à¤­à¥‚à¤®à¤¿à¤•à¤¾ à¤•à¥à¤¯à¥‹à¤‚ à¤®à¤¹à¤¤à¥à¤µà¤ªà¥‚à¤°à¥à¤£ à¤¹à¥ˆ",
    },
    summary: {
      en: "Learn what Copernicus Sentinel-2 NDVI and Sentinel-1 radar moisture showâ€”and what satellite pixels cannot tell you without walking the field.",
      hi: "Copernicus Sentinel-2 à¤¹à¤°à¤¿à¤¯à¤¾à¤²à¥€ (NDVI) à¤”à¤° à¤°à¤¡à¤¾à¤° à¤¨à¤®à¥€ à¤•à¤¾ à¤¸à¤¹à¥€ à¤®à¤¤à¤²à¤¬ à¤¸à¤®à¤à¥‡à¤‚ à¤”à¤° à¤œà¤¾à¤¨à¥‡à¤‚ à¤•à¤¿ à¤–à¥‡à¤¤ à¤®à¥‡à¤‚ à¤œà¤¾à¤•à¤° à¤œà¤¾à¤‚à¤š à¤•à¥à¤¯à¥‹à¤‚ à¤œà¤¼à¤°à¥‚à¤°à¥€ à¤¹à¥ˆà¥¤",
    },
    category: "soil-weather",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & GIS Research Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ GIS à¤…à¤¨à¥à¤¸à¤‚à¤§à¤¾à¤¨ à¤¦à¤²",
    },
    reviewedBy: "Copernicus Sentinel Documentation & SatelliteClient Implementation",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    sections: [
      {
        heading: {
          en: "What NDVI Measuresâ€”and What It Does Not",
          hi: "NDVI à¤•à¥à¤¯à¤¾ à¤®à¤¾à¤ªà¤¤à¤¾ à¤¹à¥ˆ à¤”à¤° à¤•à¥à¤¯à¤¾ à¤¨à¤¹à¥€à¤‚ à¤¬à¤¤à¤¾ à¤¸à¤•à¤¤à¤¾",
        },
        paragraphs: {
          en: [
            "NDVI compares near-infrared and red light reflected by crop leaves to highlight dense healthy green canopy versus bare soil or stressed patches. However, weeds can also raise NDVI, and low NDVI cannot distinguish nitrogen deficiency from pest damage on its own.",
          ],
          hi: [
            "NDVI à¤ªà¤¤à¥à¤¤à¤¿à¤¯à¥‹à¤‚ à¤¸à¥‡ à¤ªà¤°à¤¾à¤µà¤°à¥à¤¤à¤¿à¤¤ à¤ªà¥à¤°à¤•à¤¾à¤¶ à¤•à¥‡ à¤†à¤§à¤¾à¤° à¤ªà¤° à¤¹à¤°à¥€ à¤«à¤¸à¤² à¤˜à¤¨à¤¤à¥à¤µ à¤¦à¤¿à¤–à¤¾à¤¤à¤¾ à¤¹à¥ˆ, à¤²à¥‡à¤•à¤¿à¤¨ à¤–à¤°à¤ªà¤¤à¤µà¤¾à¤° à¤¸à¥‡ à¤­à¥€ à¤¯à¤¹ à¤…à¤§à¤¿à¤• à¤¦à¤¿à¤– à¤¸à¤•à¤¤à¤¾ à¤¹à¥ˆ à¤”à¤° à¤•à¤® NDVI à¤•à¤¾ à¤¸à¤Ÿà¥€à¤• à¤•à¤¾à¤°à¤£ (à¤ªà¤¾à¤¨à¥€ à¤•à¤®à¥€, à¤–à¤¾à¤¦ à¤•à¤®à¥€ à¤¯à¤¾ à¤•à¥€à¤Ÿ) à¤–à¥‡à¤¤ à¤®à¥‡à¤‚ à¤œà¤¾à¤•à¤° à¤¹à¥€ à¤ªà¤¤à¤¾ à¤šà¤²à¤¤à¤¾ à¤¹à¥ˆà¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Cloud Cover and Small Plot Resolution Limits",
          hi: "à¤¬à¤¾à¤¦à¤² à¤”à¤° à¤›à¥‹à¤Ÿà¥‡ à¤–à¥‡à¤¤à¥‹à¤‚ à¤•à¥€ à¤°à¤¿à¤œà¤¼à¥‰à¤²à¥à¤¯à¥‚à¤¶à¤¨ à¤¸à¥€à¤®à¤¾à¤à¤‚",
        },
        paragraphs: {
          en: [
            "Sentinel-2 optical imagery uses 10-meter pixels and is blocked by thick monsoon clouds. Draw polygons tightly inside your field bundsâ€”avoiding roads or treesâ€”and treat unavailable periods honestly.",
          ],
          hi: [
            "Sentinel-2 à¤®à¥‡à¤‚ 10 à¤®à¥€à¤Ÿà¤° à¤ªà¤¿à¤•à¥à¤¸à¥‡à¤² à¤¹à¥‹à¤¤à¥‡ à¤¹à¥ˆà¤‚ à¤”à¤° à¤˜à¤¨à¥‡ à¤¬à¤¾à¤¦à¤²à¥‹à¤‚ à¤®à¥‡à¤‚ à¤‘à¤ªà¥à¤Ÿà¤¿à¤•à¤² à¤¡à¥‡à¤Ÿà¤¾ à¤°à¥à¤• à¤œà¤¾à¤¤à¤¾ à¤¹à¥ˆà¥¤ à¤¨à¤•à¥à¤¶à¥‡ à¤ªà¤° à¤¸à¥€à¤®à¤¾ à¤•à¥‡à¤µà¤² à¤…à¤ªà¤¨à¥‡ à¤–à¥‡à¤¤ à¤•à¥€ à¤®à¥‡à¤¡à¤¼ à¤•à¥‡ à¤…à¤‚à¤¦à¤° à¤¹à¥€ à¤¬à¤¨à¤¾à¤à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Satellite observations depend on external STAC/backend availability and periodic orbital revisit intervals; they never replace physical field scouting.",
      hi: "à¤‰à¤ªà¤—à¥à¤°à¤¹ à¤¡à¥‡à¤Ÿà¤¾ à¤¬à¤¾à¤¹à¤°à¥€ STAC à¤¸à¥‡à¤µà¤¾ à¤”à¤° à¤‰à¤ªà¤—à¥à¤°à¤¹ à¤ªà¤¾à¤¸ à¤•à¥‡ à¤¸à¤®à¤¯ à¤ªà¤° à¤¨à¤¿à¤°à¥à¤­à¤° à¤•à¤°à¤¤à¤¾ à¤¹à¥ˆ; à¤¯à¤¹ à¤ªà¥à¤°à¤¤à¥à¤¯à¤•à¥à¤· à¤–à¥‡à¤¤ à¤¨à¤¿à¤°à¥€à¤•à¥à¤·à¤£ à¤•à¤¾ à¤µà¤¿à¤•à¤²à¥à¤ª à¤¨à¤¹à¥€à¤‚ à¤¹à¥ˆà¥¤",
    },
    references: [
      {
        label: "Copernicus Sentinel-2 Overview",
        institution: "European Space Agency (ESA)",
        url: "https://dataspace.copernicus.eu",
      },
    ],
    relatedGuideSlugs: ["satellite-monitoring", "crop-recommendation"],
    relatedFaqIds: ["faq-sat-clouds", "faq-sat-scouting"],
    importantTerms: ["ndvi"],
    tags: ["satellite", "ndvi", "sentinel", "gis"],
  },
  {
    slug: "khet-diary-cost-tracking-and-kcc",
    title: {
      en: "Keeping a Season-by-Season Farm Ledger for Net Profit & KCC Reviews",
      hi: "à¤¶à¥à¤¦à¥à¤§ à¤®à¥à¤¨à¤¾à¤«à¥‡ à¤”à¤° KCC à¤¬à¥ˆà¤‚à¤• à¤¸à¤®à¥€à¤•à¥à¤·à¤¾ à¤•à¥‡ à¤²à¤¿à¤ à¤®à¥Œà¤¸à¤®à¥€ à¤–à¥‡à¤¤ à¤¬à¤¹à¥€à¤–à¤¾à¤¤à¤¾ à¤•à¥ˆà¤¸à¥‡ à¤°à¤–à¥‡à¤‚",
    },
    summary: {
      en: "Track seed, fertilizer, diesel, irrigation, and wage expenses by crop cycle to calculate true per-acre returns and organize bank/insurance records.",
      hi: "à¤¬à¥€à¤œ, à¤–à¤¾à¤¦, à¤¡à¥€à¤œà¤², à¤¸à¤¿à¤‚à¤šà¤¾à¤ˆ à¤”à¤° à¤®à¤œà¤¦à¥‚à¤°à¥€ à¤•à¤¾ à¤«à¤¸à¤²à¤µà¤¾à¤° à¤¹à¤¿à¤¸à¤¾à¤¬ à¤°à¤–à¤•à¤° à¤ªà¥à¤°à¤¤à¤¿ à¤à¤•à¤¡à¤¼ à¤µà¤¾à¤¸à¥à¤¤à¤µà¤¿à¤• à¤®à¥à¤¨à¤¾à¤«à¤¾ à¤”à¤° à¤¬à¥ˆà¤‚à¤•/à¤¬à¥€à¤®à¤¾ à¤°à¤¿à¤•à¥‰à¤°à¥à¤¡ à¤¤à¥ˆà¤¯à¤¾à¤° à¤•à¤°à¥‡à¤‚à¥¤",
    },
    category: "records-account",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Farm Records Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤•à¥ƒà¤·à¤¿ à¤¹à¤¿à¤¸à¤¾à¤¬ à¤¦à¤²",
    },
    reviewedBy: "KisaanBuddy Khet Diary Guide (khet-diary-guide-i18n.ts)",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 3,
    sections: [
      {
        heading: {
          en: "Capturing Hidden Costs Beyond Seed and Urea",
          hi: "à¤¬à¥€à¤œ à¤”à¤° à¤–à¤¾à¤¦ à¤•à¥‡ à¤…à¤²à¤¾à¤µà¤¾ à¤›à¥‹à¤Ÿà¥‡ à¤–à¤°à¥à¤š à¤­à¥€ à¤²à¤¿à¤–à¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "Farmers often remember bulk fertilizer bills but overlook diesel leases, sprayer repairs, hired weeding days, and mandi transport. Logging every expense in Khet Diary reveals which crop actually delivers higher net income per acre.",
          ],
          hi: [
            "à¤…à¤•à¥à¤¸à¤° à¤•à¤¿à¤¸à¤¾à¤¨ à¤–à¤¾à¤¦-à¤¬à¥€à¤œ à¤•à¤¾ à¤¬à¤¡à¤¼à¤¾ à¤–à¤°à¥à¤š à¤¯à¤¾à¤¦ à¤°à¤–à¤¤à¥‡ à¤¹à¥ˆà¤‚ à¤²à¥‡à¤•à¤¿à¤¨ à¤¡à¥€à¤œà¤², à¤¨à¤¿à¤°à¤¾à¤ˆ à¤®à¤œà¤¦à¥‚à¤°à¥€ à¤”à¤° à¤®à¤‚à¤¡à¥€ à¤­à¤¾à¤¡à¤¼à¤¾ à¤²à¤¿à¤–à¤¨à¤¾ à¤­à¥‚à¤² à¤œà¤¾à¤¤à¥‡ à¤¹à¥ˆà¤‚à¥¤ à¤¹à¤° à¤›à¥‹à¤Ÿà¥‡-à¤¬à¤¡à¤¼à¥‡ à¤–à¤°à¥à¤š à¤•à¥€ à¤ªà¥à¤°à¤µà¤¿à¤·à¥à¤Ÿà¤¿ à¤…à¤¸à¤²à¥€ à¤ªà¥à¤°à¤¤à¤¿ à¤à¤•à¤¡à¤¼ à¤®à¥à¤¨à¤¾à¤«à¤¾ à¤¦à¤¿à¤–à¤¾à¤¤à¥€ à¤¹à¥ˆà¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Khet Diary records assist farmer budgeting and documentation; banks and insurers verify official receipts and land documents under their own rules.",
      hi: "à¤–à¥‡à¤¤ à¤¡à¤¾à¤¯à¤°à¥€ à¤¬à¤œà¤Ÿ à¤”à¤° à¤°à¤¿à¤•à¥‰à¤°à¥à¤¡ à¤°à¤–à¤¨à¥‡ à¤®à¥‡à¤‚ à¤®à¤¦à¤¦ à¤•à¤°à¤¤à¥€ à¤¹à¥ˆ; à¤¬à¥ˆà¤‚à¤• à¤”à¤° à¤¬à¥€à¤®à¤¾ à¤•à¤‚à¤ªà¤¨à¤¿à¤¯à¤¾à¤‚ à¤…à¤ªà¤¨à¥‡ à¤¨à¤¿à¤¯à¤®à¥‹à¤‚ à¤•à¥‡ à¤…à¤¨à¥à¤¸à¤¾à¤° à¤®à¥‚à¤² à¤°à¤¸à¥€à¤¦à¥‹à¤‚ à¤µ à¤œà¤®à¥€à¤¨ à¤•à¤¾à¤—à¤œà¤¼à¥‹à¤‚ à¤•à¤¾ à¤¸à¤¤à¥à¤¯à¤¾à¤ªà¤¨ à¤•à¤°à¤¤à¥€ à¤¹à¥ˆà¤‚à¥¤",
    },
    references: [
      {
        label: "NABARD / KCC Farmer Credit Overview",
        institution: "National Bank for Agriculture and Rural Development",
        url: "https://www.nabard.org",
      },
    ],
    relatedGuideSlugs: ["khet-diary", "account-dashboard"],
    relatedFaqIds: ["faq-diary-entries", "faq-diary-reports", "faq-diary-kcc", "faq-diary-profit"],
    tags: ["khet diary", "kcc", "profit", "ledger"],
  },
  {
    slug: "machinery-reference-vs-live-listings",
    title: {
      en: "How to Compare Farm Tractors & Implements Safely: Specs vs Verified Listings",
      hi: "à¤Ÿà¥à¤°à¥ˆà¤•à¥à¤Ÿà¤° à¤µ à¤•à¥ƒà¤·à¤¿ à¤¯à¤‚à¤¤à¥à¤° à¤¸à¥à¤°à¤•à¥à¤·à¤¿à¤¤ à¤°à¥‚à¤ª à¤¸à¥‡ à¤•à¥ˆà¤¸à¥‡ à¤šà¥à¤¨à¥‡à¤‚: à¤¤à¤•à¤¨à¥€à¤•à¥€ à¤•à¥ˆà¤Ÿà¤²à¥‰à¤— à¤¬à¤¨à¤¾à¤® à¤…à¤¸à¤²à¥€ à¤²à¤¿à¤¸à¥à¤Ÿà¤¿à¤‚à¤—",
    },
    summary: {
      en: "Learn why KisaanBuddy separates manufacturer HP/PTO reference specs from live dealer/farmer stock, and what to inspect before paying.",
      hi: "à¤œà¤¾à¤¨à¥‡à¤‚ à¤•à¤¿ KisaanBuddy à¤•à¤‚à¤ªà¤¨à¥€ à¤•à¥‡ HP/PTO à¤°à¥‡à¤«à¤°à¥‡à¤‚à¤¸ à¤•à¥ˆà¤Ÿà¤²à¥‰à¤— à¤•à¥‹ à¤…à¤¸à¤²à¥€ à¤¡à¥€à¤²à¤° à¤¸à¥à¤Ÿà¥‰à¤• à¤¸à¥‡ à¤…à¤²à¤— à¤•à¥à¤¯à¥‹à¤‚ à¤°à¤–à¤¤à¤¾ à¤¹à¥ˆ à¤”à¤° à¤–à¤°à¥€à¤¦à¤¨à¥‡/à¤•à¤¿à¤°à¤¾à¤ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤•à¥à¤¯à¤¾ à¤œà¤¾à¤‚à¤šà¥‡à¤‚à¥¤",
    },
    category: "mandi-markets",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Marketplace Integrity Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤®à¤¾à¤°à¥à¤•à¥‡à¤Ÿà¤ªà¥à¤²à¥‡à¤¸ à¤¸à¤¤à¥à¤¯à¤¤à¤¾ à¤¦à¤²",
    },
    reviewedBy: "KisaanBuddy Editorial & Data Sources Policy (/editorial-policy)",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 4,
    coverImage: {
      src: "/images/farmers/farmer-field-tending.webp",
      alt: {
        en: "Farmers working in agricultural field",
        hi: "à¤–à¥‡à¤¤ à¤®à¥‡à¤‚ à¤•à¤¾à¤°à¥à¤¯ à¤•à¤°à¤¤à¥‡ à¤­à¤¾à¤°à¤¤à¥€à¤¯ à¤•à¤¿à¤¸à¤¾à¤¨",
      },
      attribution: "Verified KisaanBuddy repository asset (IMAGE-SOURCES.md)",
    },
    sections: [
      {
        heading: {
          en: "Checking HP, PTO Power, and Implement Compatibility",
          hi: "HP, PTO à¤¶à¤•à¥à¤¤à¤¿ à¤”à¤° à¤‰à¤ªà¤•à¤°à¤£ à¤®à¤¿à¤²à¤¾à¤¨ à¤œà¤¾à¤‚à¤šà¤¨à¤¾",
        },
        paragraphs: {
          en: [
            "Before renting or buying a rotavator, zero-till drill, or laser leveller, verify your tractor's PTO horsepower and hydraulic lift capacity in the Reference Catalogue so the implement matches your soil and tractor safely.",
          ],
          hi: [
            "à¤°à¥‹à¤Ÿà¤¾à¤µà¥‡à¤Ÿà¤°, à¤œà¤¼à¥€à¤°à¥‹-à¤Ÿà¤¿à¤² à¤¡à¥à¤°à¤¿à¤² à¤¯à¤¾ à¤²à¥‡à¤œà¤° à¤²à¥‡à¤µà¤²à¤° à¤²à¥‡à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤°à¥‡à¤«à¤°à¥‡à¤‚à¤¸ à¤•à¥ˆà¤Ÿà¤²à¥‰à¤— à¤®à¥‡à¤‚ à¤…à¤ªà¤¨à¥‡ à¤Ÿà¥à¤°à¥ˆà¤•à¥à¤Ÿà¤° à¤•à¥€ PTO à¤¶à¤•à¥à¤¤à¤¿ à¤”à¤° à¤²à¤¿à¤«à¥à¤Ÿ à¤•à¥à¤·à¤®à¤¤à¤¾ à¤•à¤¾ à¤®à¤¿à¤²à¤¾à¤¨ à¤œà¤¼à¤°à¥‚à¤° à¤•à¤°à¥‡à¤‚à¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Always Inspect Live Listings Before Any Payment",
          hi: "à¤•à¤¿à¤¸à¥€ à¤­à¥€ à¤­à¥à¤—à¤¤à¤¾à¤¨ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤®à¤¶à¥€à¤¨ à¤•à¥€ à¤ªà¥à¤°à¤¤à¥à¤¯à¤•à¥à¤· à¤œà¤¾à¤‚à¤š à¤•à¤°à¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "Because KisaanBuddy does not run online payments or escrow, inspect machinery physically, verify ownership/RC papers, and confirm local dealer contact details before transferring money.",
          ],
          hi: [
            "KisaanBuddy à¤ªà¤° à¤‘à¤¨à¤²à¤¾à¤‡à¤¨ à¤­à¥à¤—à¤¤à¤¾à¤¨ à¤ªà¥à¤°à¤£à¤¾à¤²à¥€ à¤¨à¤¹à¥€à¤‚ à¤¹à¥ˆ, à¤‡à¤¸à¤²à¤¿à¤ à¤ªà¥ˆà¤¸à¥‡ à¤¦à¥‡à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤®à¤¶à¥€à¤¨ à¤•à¥€ à¤ªà¥à¤°à¤¤à¥à¤¯à¤•à¥à¤· à¤œà¤¾à¤‚à¤š à¤”à¤° à¤•à¤¾à¤—à¤œà¤¼à¥‹à¤‚ à¤•à¤¾ à¤¸à¤¤à¥à¤¯à¤¾à¤ªà¤¨ à¤…à¤µà¤¶à¥à¤¯ à¤•à¤°à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "Reference machinery models are informational specifications only and do not represent guaranteed local stock or dealer pricing.",
      hi: "à¤°à¥‡à¤«à¤°à¥‡à¤‚à¤¸ à¤®à¤¶à¥€à¤¨à¤°à¥€ à¤®à¥‰à¤¡à¤² à¤•à¥‡à¤µà¤² à¤¤à¤•à¤¨à¥€à¤•à¥€ à¤œà¤¾à¤¨à¤•à¤¾à¤°à¥€ à¤•à¥‡ à¤²à¤¿à¤ à¤¹à¥ˆà¤‚â€”à¤¯à¥‡ à¤…à¤ªà¤¨à¥‡-à¤†à¤ª à¤¸à¥à¤¥à¤¾à¤¨à¥€à¤¯ à¤¬à¤¿à¤•à¥à¤°à¥€ à¤¯à¤¾ à¤•à¤¿à¤°à¤¾à¤¯à¤¾ à¤‰à¤ªà¤²à¤¬à¥à¤§à¤¤à¤¾ à¤•à¥€ à¤—à¤¾à¤°à¤‚à¤Ÿà¥€ à¤¨à¤¹à¥€à¤‚ à¤¦à¥‡à¤¤à¥‡à¥¤",
    },
    references: [
      {
        label: "KisaanBuddy Editorial & Data Sources Policy",
        institution: "KisaanBuddy",
        url: "https://www.kisaanbuddy.com/editorial-policy",
      },
    ],
    relatedGuideSlugs: ["farm-marketplace", "government-schemes"],
    relatedFaqIds: ["faq-market-catalog-vs-listing", "faq-market-payment", "faq-market-safety"],
    tags: ["marketplace", "tractor", "tractor rent", "machinery"],
  },
  {
    slug: "agrilabour-fair-wages-and-hiring-guide",
    title: {
      en: "Hiring Farm Crews & Registering as Agricultural Labour: Clear Terms Checklist",
      hi: "à¤–à¥‡à¤¤ à¤®à¤œà¤¦à¥‚à¤° à¤¸à¤‚à¤ªà¤°à¥à¤• à¤”à¤° à¤ªà¤‚à¤œà¥€à¤•à¤°à¤£: à¤•à¤¾à¤® à¤¶à¥à¤°à¥‚ à¤•à¤°à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤§à¥à¤¯à¤¾à¤¨ à¤°à¤–à¤¨à¥‡ à¤¯à¥‹à¤—à¥à¤¯ à¤¬à¤¾à¤¤à¥‡à¤‚",
    },
    summary: {
      en: "How farmers and seasonal labour crews can use AgriLabour categories and state wage benchmarks to confirm clear terms before harvest or transplanting.",
      hi: "à¤°à¥‹à¤ªà¤¾à¤ˆ à¤¯à¤¾ à¤•à¤Ÿà¤¾à¤ˆ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ à¤•à¤¿à¤¸à¤¾à¤¨ à¤”à¤° à¤¶à¥à¤°à¤®à¤¿à¤• à¤µà¤°à¥à¤— AgriLabour à¤¶à¥à¤°à¥‡à¤£à¤¿à¤¯à¥‹à¤‚ à¤”à¤° à¤°à¤¾à¤œà¥à¤¯ à¤®à¤œà¤¦à¥‚à¤°à¥€ à¤®à¤¾à¤¨à¤•à¥‹à¤‚ à¤•à¤¾ à¤‰à¤ªà¤¯à¥‹à¤— à¤•à¤°à¤•à¥‡ à¤¸à¥à¤ªà¤·à¥à¤Ÿ à¤¶à¤°à¥à¤¤à¥‡à¤‚ à¤•à¥ˆà¤¸à¥‡ à¤¤à¤¯ à¤•à¤°à¥‡à¤‚à¥¤",
    },
    category: "labour-schemes",
    status: "published",
    authorAttribution: {
      en: "KisaanBuddy Editorial & Rural Workforce Team",
      hi: "KisaanBuddy à¤¸à¤‚à¤ªà¤¾à¤¦à¤•à¥€à¤¯ à¤à¤µà¤‚ à¤—à¥à¤°à¤¾à¤®à¥€à¤£ à¤¶à¥à¤°à¤® à¤¦à¤²",
    },
    reviewedBy: "WorkerConnect Module & State Wage Benchmark Reference",
    publishedAt: "2026-12-25",
    updatedAt: "2026-12-25",
    readingMinutes: 3,
    sections: [
      {
        heading: {
          en: "Specify Exact Operations, Dates, and Crew Size",
          hi: "à¤¸à¤Ÿà¥€à¤• à¤•à¤¾à¤°à¥à¤¯, à¤¤à¤¾à¤°à¥€à¤– à¤”à¤° à¤®à¤œà¤¦à¥‚à¤°à¥‹à¤‚ à¤•à¥€ à¤¸à¤‚à¤–à¥à¤¯à¤¾ à¤ªà¤¹à¤²à¥‡ à¤¤à¤¯ à¤•à¤°à¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "Using standardized AgriLabour categoriesâ€”such as Paddy Transplanting, Weeding, Spraying, or Harvestingâ€”avoids confusion about tools, working hours, and piece-rate versus daily wage expectations.",
          ],
          hi: [
            "à¤§à¤¾à¤¨ à¤°à¥‹à¤ªà¤¾à¤ˆ, à¤¨à¤¿à¤°à¤¾à¤ˆ, à¤›à¤¿à¤¡à¤¼à¤•à¤¾à¤µ à¤¯à¤¾ à¤•à¤Ÿà¤¾à¤ˆ à¤œà¥ˆà¤¸à¥€ à¤¸à¥à¤ªà¤·à¥à¤Ÿ à¤¶à¥à¤°à¥‡à¤£à¥€ à¤šà¥à¤¨à¤¨à¥‡ à¤¸à¥‡ à¤•à¤¾à¤® à¤•à¥‡ à¤˜à¤‚à¤Ÿà¥‡, à¤”à¤œà¤¾à¤° à¤”à¤° à¤¦à¥ˆà¤¨à¤¿à¤• à¤¬à¤¨à¤¾à¤® à¤ à¥‡à¤•à¤¾ à¤®à¤œà¤¦à¥‚à¤°à¥€ à¤•à¥‹ à¤²à¥‡à¤•à¤° à¤­à¥à¤°à¤® à¤¨à¤¹à¥€à¤‚ à¤°à¤¹à¤¤à¤¾à¥¤",
          ],
        },
      },
      {
        heading: {
          en: "Confirm Travel, Meals, and Wage Benchmarks Upfront",
          hi: "à¤†à¤µà¤¾à¤—à¤®à¤¨, à¤­à¥‹à¤œà¤¨ à¤”à¤° à¤®à¤œà¤¦à¥‚à¤°à¥€ à¤®à¤¾à¤¨à¤• à¤ªà¤¹à¤²à¥‡ à¤¸à¥‡ à¤¸à¥à¤ªà¤·à¥à¤Ÿ à¤•à¤°à¥‡à¤‚",
        },
        paragraphs: {
          en: [
            "Before finalizing a crew over phone, check the Wage Benchmarks tab on /worker-connect and agree explicitly on daily/acre rates, accommodation or transport, and payment schedule.",
          ],
          hi: [
            "à¤«à¥‹à¤¨ à¤ªà¤° à¤¬à¤¾à¤¤ à¤ªà¤•à¥à¤•à¥€ à¤•à¤°à¤¨à¥‡ à¤¸à¥‡ à¤ªà¤¹à¤²à¥‡ /worker-connect à¤ªà¤° à¤°à¤¾à¤œà¥à¤¯ à¤®à¤œà¤¦à¥‚à¤°à¥€ à¤®à¤¾à¤¨à¤• à¤¦à¥‡à¤–à¥‡à¤‚ à¤”à¤° à¤­à¥à¤—à¤¤à¤¾à¤¨ à¤•à¤¾ à¤¤à¤°à¥€à¤•à¤¾, à¤ à¤¹à¤°à¤¨à¥‡ à¤¯à¤¾ à¤†à¤¨à¥‡-à¤œà¤¾à¤¨à¥‡ à¤•à¥€ à¤µà¥à¤¯à¤µà¤¸à¥à¤¥à¤¾ à¤ªà¤¹à¤²à¥‡ à¤¤à¤¯ à¤•à¤° à¤²à¥‡à¤‚à¥¤",
          ],
        },
      },
    ],
    agriculturalLimitations: {
      en: "AgriLabour connects farmers and workers directly with zero commission; KisaanBuddy does not verify work contracts or mediate payment disputes.",
      hi: "AgriLabour à¤¬à¤¿à¤¨à¤¾ à¤•à¤®à¥€à¤¶à¤¨ à¤•à¥‡ à¤¸à¥€à¤§à¤¾ à¤¸à¤‚à¤ªà¤°à¥à¤• à¤®à¤‚à¤š à¤¹à¥ˆ; KisaanBuddy à¤•à¤¾à¤°à¥à¤¯ à¤…à¤¨à¥à¤¬à¤‚à¤§ à¤¯à¤¾ à¤­à¥à¤—à¤¤à¤¾à¤¨ à¤µà¤¿à¤µà¤¾à¤¦ à¤•à¥€ à¤—à¤¾à¤°à¤‚à¤Ÿà¥€ à¤¨à¤¹à¥€à¤‚ à¤²à¥‡à¤¤à¤¾à¥¤",
    },
    references: [
      {
        label: "Ministry of Labour & Employment â€” Minimum Wages Reference",
        institution: "Government of India",
        url: "https://labour.gov.in",
      },
    ],
    relatedGuideSlugs: ["worker-connect", "government-schemes"],
    relatedFaqIds: ["faq-worker-register", "faq-worker-wages", "faq-worker-safety"],
    tags: ["worker", "agrilabour", "mazdoor", "wages"],
  },
];
