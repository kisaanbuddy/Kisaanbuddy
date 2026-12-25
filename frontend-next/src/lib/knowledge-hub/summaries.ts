import type {
  BlogArticle,
  FaqItem,
  FeatureGuide,
  FeatureStatus,
  KnowledgeCategory,
  LocalizedText,
} from "./types";

const BASE_ORIGIN = "https://www.kisaanbuddy.com";

export interface GuideSummary {
  featureId: FeatureGuide["featureId"];
  slug: string;
  tutorialVersion: string;
  featureName: LocalizedText;
  shortSummary: LocalizedText;
  category: KnowledgeCategory;
  status: FeatureStatus;
  statusNote: LocalizedText;
  route: string;
  iconName: FeatureGuide["iconName"];
  estimatedMinutes: number;
  stepCount: number;
}

export interface ArticleSummary {
  slug: string;
  title: LocalizedText;
  summary: LocalizedText;
  category: KnowledgeCategory;
  status: BlogArticle["status"];
  publishedAt: string;
  updatedAt: string;
  readingMinutes: number;
  coverImage?: BlogArticle["coverImage"];
  tags: string[];
}

export function toGuideSummary(guide: FeatureGuide): GuideSummary {
  return {
    featureId: guide.featureId,
    slug: guide.slug,
    tutorialVersion: guide.tutorialVersion,
    featureName: guide.featureName,
    shortSummary: guide.shortSummary,
    category: guide.category,
    status: guide.status,
    statusNote: guide.statusNote,
    route: guide.route,
    iconName: guide.iconName,
    estimatedMinutes: guide.estimatedMinutes,
    stepCount: guide.steps.length,
  };
}

export function toArticleSummary(article: BlogArticle): ArticleSummary {
  return {
    slug: article.slug,
    title: article.title,
    summary: article.summary,
    category: article.category,
    status: article.status,
    publishedAt: article.publishedAt,
    updatedAt: article.updatedAt,
    readingMinutes: article.readingMinutes,
    coverImage: article.coverImage,
    tags: article.tags,
  };
}

export function buildBreadcrumbJsonLd(
  items: Array<{ name: string; path: string }>
) {
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: items.map((item, idx) => ({
      "@type": "ListItem",
      position: idx + 1,
      name: item.name,
      item: item.path === "/" ? BASE_ORIGIN : `${BASE_ORIGIN}${item.path}`,
    })),
  };
}

export function buildBlogPostingJsonLd(article: BlogArticle) {
  const url = `${BASE_ORIGIN}/learn/blogs/${article.slug}`;
  return {
    "@context": "https://schema.org",
    "@type": "BlogPosting",
    headline: article.title.en,
    description: article.summary.en,
    datePublished: article.publishedAt,
    dateModified: article.updatedAt,
    inLanguage: article.title.kn ? ["en", "hi", "kn"] : ["en", "hi"],
    author: {
      "@type": "Organization",
      name: "KisaanBuddy",
      url: BASE_ORIGIN,
    },
    publisher: {
      "@type": "Organization",
      name: "KisaanBuddy",
      url: BASE_ORIGIN,
      logo: {
        "@type": "ImageObject",
        url: `${BASE_ORIGIN}/logo.png`,
      },
    },
    mainEntityOfPage: {
      "@type": "WebPage",
      "@id": url,
    },
    ...(article.coverImage?.src
      ? { image: [`${BASE_ORIGIN}${article.coverImage.src}`] }
      : {}),
  };
}

export function buildFaqPageJsonLd(faqs: FaqItem[]) {
  return {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: faqs.map((faq) => ({
      "@type": "Question",
      name: faq.question.en,
      acceptedAnswer: {
        "@type": "Answer",
        text: faq.answer.en,
      },
    })),
  };
}
