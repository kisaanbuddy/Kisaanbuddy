import type { Lang } from "@/lib/language";
import type { FeatureId } from "./feature-matrix";

export interface LocalizedText {
  en: string;
  hi: string;
  kn?: string;
}

export interface LocalizedList {
  en: string[];
  hi: string[];
  kn?: string[];
}

export type FeatureStatus = "operational" | "conditional" | "unavailable";

export type KnowledgeCategory =
  | "getting-started"
  | "mandi-markets"
  | "crop-care"
  | "soil-weather"
  | "labour-schemes"
  | "records-account";

export type AudienceId =
  | "first-time-farmer"
  | "crop-grower"
  | "marketplace-user"
  | "worker";

export interface ScreenshotAnnotation {
  id: string;
  xPct: number;
  yPct: number;
  label: LocalizedText;
  description: LocalizedText;
}

export interface GuideStep {
  id: string;
  title: LocalizedText;
  quickSummary?: LocalizedText;
  instruction: LocalizedText;
  expandedExplanation?: LocalizedText;
  tip?: LocalizedText;
  troubleshootingTip?: LocalizedText;
  uiTarget?: LocalizedText;
  screenshotVersion?: string;
  screenshot?: {
    src: string;
    alt: LocalizedText;
    caption?: LocalizedText;
    annotations?: ScreenshotAnnotation[];
  };
}

export interface PracticeScenario {
  title: LocalizedText;
  description: LocalizedText;
  sampleInputs: Array<{
    label: LocalizedText;
    value: string;
  }>;
  simulatedOutcome: LocalizedText;
  disclaimer: LocalizedText;
}

export interface FeatureGuide {
  featureId: FeatureId;
  slug: string;
  tutorialVersion: string;
  featureName: LocalizedText;
  shortSummary: LocalizedText;
  category: KnowledgeCategory;
  audiences: AudienceId[];
  status: FeatureStatus;
  statusNote: LocalizedText;
  route: string;
  iconName:
    | "TrendingUp"
    | "CloudSun"
    | "Store"
    | "Users"
    | "Landmark"
    | "BookOpen"
    | "FlaskConical"
    | "Layers"
    | "Bug"
    | "Sprout"
    | "Mic"
    | "LayoutDashboard"
    | "Settings";
  estimatedMinutes: number;
  quickGuide: {
    summary: LocalizedText;
    essentialSteps: LocalizedList;
  };
  whatItDoes: LocalizedText;
  whoShouldUse: LocalizedText;
  howItWorks: LocalizedText;
  requiredInformation: LocalizedList;
  steps: GuideStep[];
  interpretingResults: LocalizedText;
  importantTerms?: string[];
  dataSources?: LocalizedList;
  commonMistakes: LocalizedList;
  troubleshooting: LocalizedList;
  limitations: LocalizedList;
  relatedFaqIds: string[];
  relatedArticleSlugs: string[];
  practiceMode?: PracticeScenario;
  lastVerified: string;
  sourceNotes: string;
}

export interface FaqItem {
  id: string;
  category: KnowledgeCategory;
  question: LocalizedText;
  answer: LocalizedText;
  relatedGuideSlug?: string;
  sourceNote?: string;
  tags: string[];
}

export interface ArticleReference {
  label: string;
  institution: string;
  url: string;
}

export interface ArticleSection {
  heading: LocalizedText;
  paragraphs: LocalizedList;
}

export interface BlogArticle {
  slug: string;
  title: LocalizedText;
  summary: LocalizedText;
  category: KnowledgeCategory;
  status: "published" | "draft";
  authorAttribution: LocalizedText;
  reviewedBy: string;
  publishedAt: string;
  updatedAt: string;
  readingMinutes: number;
  coverImage?: {
    src: string;
    alt: LocalizedText;
    attribution: string;
  };
  sections: ArticleSection[];
  keyTakeaways?: LocalizedList;
  agriculturalLimitations: LocalizedText;
  references: ArticleReference[];
  relatedGuideSlugs: string[];
  relatedFaqIds: string[];
  importantTerms?: string[];
  tags: string[];
}

export interface GlossaryTerm {
  id: string;
  term: LocalizedText;
  shortDef: LocalizedText;
  detailedNote: LocalizedText;
  aliases: string[];
  category: KnowledgeCategory;
  relatedGuideSlug?: string;
  sourceNote: string;
}

export interface LearningPathway {
  id: AudienceId;
  title: LocalizedText;
  subtitle: LocalizedText;
  description: LocalizedText;
  recommendedSteps: Array<{
    type: "getting-started" | "guide" | "faq" | "blog";
    label: LocalizedText;
    href: string;
  }>;
}

export interface LocalizedResolution<T> {
  value: T;
  usedFallback: boolean;
  resolvedLang: "en" | "hi" | "kn";
}

export function resolveLocalizedText(
  text: LocalizedText,
  lang: Lang | string
): LocalizedResolution<string> {
  if (lang === "hi" && text.hi?.trim()) {
    return { value: text.hi, usedFallback: false, resolvedLang: "hi" };
  }
  if (lang === "kn") {
    if (text.kn?.trim()) {
      return { value: text.kn, usedFallback: false, resolvedLang: "kn" };
    }
    return { value: text.en, usedFallback: true, resolvedLang: "en" };
  }
  if (lang === "en") {
    return { value: text.en, usedFallback: false, resolvedLang: "en" };
  }
  if (lang === "hi_en" && text.hi?.trim()) {
    return { value: text.hi, usedFallback: true, resolvedLang: "hi" };
  }
  return { value: text.en, usedFallback: true, resolvedLang: "en" };
}

export function resolveLocalizedList(
  list: LocalizedList,
  lang: Lang | string
): LocalizedResolution<string[]> {
  if (lang === "hi" && list.hi?.length) {
    return { value: list.hi, usedFallback: false, resolvedLang: "hi" };
  }
  if (lang === "kn") {
    if (list.kn?.length) {
      return { value: list.kn, usedFallback: false, resolvedLang: "kn" };
    }
    return { value: list.en, usedFallback: true, resolvedLang: "en" };
  }
  if (lang === "en") {
    return { value: list.en, usedFallback: false, resolvedLang: "en" };
  }
  return { value: list.en, usedFallback: true, resolvedLang: "en" };
}
