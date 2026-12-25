import { FEATURE_GUIDES } from "./guides";
import { ALL_FAQS } from "./faqs";
import { PUBLISHED_ARTICLES } from "./articles-published";
import { LEARNING_PATHWAYS } from "./pathways";
import { AGRICULTURAL_GLOSSARY } from "./glossary";
import { toArticleSummary, toGuideSummary } from "./summaries";
import type {
  BlogArticle,
  FaqItem,
  FeatureGuide,
  GlossaryTerm,
  LearningPathway,
} from "./types";

export * from "./types";
export * from "./i18n";
export * from "./feature-matrix";
export * from "./learning-store";
export * from "./summaries";
export { searchKnowledgeHub, type UnifiedSearchResult } from "./search";
export { FEATURE_GUIDES } from "./guides";
export { ALL_FAQS } from "./faqs";
export { LEARNING_PATHWAYS } from "./pathways";
export { AGRICULTURAL_GLOSSARY } from "./glossary";

/**
 * Strictly returns only reviewed, published articles.
 * Draft articles live in `articles-drafts.server.ts` and are never exposed here.
 */
export function getPublishedArticles(): BlogArticle[] {
  return PUBLISHED_ARTICLES.filter((article) => article.status === "published");
}

export function getPublishedArticleBySlug(slug: string): BlogArticle | undefined {
  return PUBLISHED_ARTICLES.find(
    (article) => article.slug === slug && article.status === "published"
  );
}

export function getGuideSummaries() {
  return FEATURE_GUIDES.map(toGuideSummary);
}

export function getArticleSummaries() {
  return getPublishedArticles().map(toArticleSummary);
}

export function getGuideBySlug(slug: string): FeatureGuide | undefined {
  return FEATURE_GUIDES.find((guide) => guide.slug === slug);
}

export function getFaqsByIds(ids: string[]): FaqItem[] {
  const idSet = new Set(ids);
  return ALL_FAQS.filter((faq) => idSet.has(faq.id));
}

export function getGuidesBySlugs(slugs: string[]): FeatureGuide[] {
  const slugSet = new Set(slugs);
  return FEATURE_GUIDES.filter((guide) => slugSet.has(guide.slug));
}

export function getArticlesBySlugs(slugs: string[]): BlogArticle[] {
  const slugSet = new Set(slugs);
  return getPublishedArticles().filter((article) => slugSet.has(article.slug));
}

export function getGlossaryTermsByIds(ids: string[] = []): GlossaryTerm[] {
  const idSet = new Set(ids);
  return AGRICULTURAL_GLOSSARY.filter((g) => idSet.has(g.id));
}

export function getPathwayById(id: string): LearningPathway | undefined {
  return LEARNING_PATHWAYS.find((p) => p.id === id);
}

export function getRecommendedNextGuide(
  currentSlug: string,
  completedSlugs: string[] = []
): FeatureGuide | undefined {
  const current = getGuideBySlug(currentSlug);
  const completedSet = new Set(completedSlugs);
  if (current) {
    const sameCategory = FEATURE_GUIDES.find(
      (g) =>
        g.slug !== currentSlug &&
        g.category === current.category &&
        g.status !== "unavailable" &&
        !completedSet.has(g.slug)
    );
    if (sameCategory) return sameCategory;
  }
  return FEATURE_GUIDES.find(
    (g) =>
      g.slug !== currentSlug &&
      g.status !== "unavailable" &&
      !completedSet.has(g.slug)
  );
}
