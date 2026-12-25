import { FEATURE_GUIDES } from "./guides";
import { ALL_FAQS } from "./faqs";
import { PUBLISHED_ARTICLES } from "./articles-published";
import { AGRICULTURAL_GLOSSARY } from "./glossary";
import type { FeatureGuide, KnowledgeCategory } from "./types";

const SEARCH_ALIASES: Record<string, string[]> = {
  "mandi bhav": ["mandi", "modal price", "apmc", "मंडी भाव"],
  bhav: ["mandi", "price", "msp", "भाव"],
  mausam: ["weather", "rain", "spray", "मौसम"],
  baarish: ["weather", "rain", "monsoon", "बारिश"],
  barish: ["weather", "rain", "monsoon", "बारिश"],
  fasal: ["crop", "disease", "crop doctor", "फसल"],
  bimari: ["disease", "crop doctor", "pest", "रोग"],
  mazdoor: ["worker", "agrilabour", "labour", "मजदूर"],
  majdoor: ["worker", "agrilabour", "labour", "मजदूर"],
  "tractor rent": ["marketplace", "machinery", "tractor", "ट्रैक्टर"],
  "npk kya hai": ["npk", "soil", "fertilizer", "urea"],
  mitti: ["soil", "npk", "ph", "kvk", "मिट्टी"],
  yojana: ["schemes", "pm-kisan", "pmfby", "kcc", "योजना"],
  khad: ["soil", "npk", "fertilizer", "urea", "खाद"],
};

function normalizeSearchQuery(raw: string): string {
  return raw
    .trim()
    .toLowerCase()
    .replace(/[?!.,'"]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function expandSearchTokens(normalized: string): string[] {
  if (!normalized) return [];
  const terms = new Set<string>([normalized]);
  for (const word of normalized.split(" ")) {
    if (word.length >= 2) terms.add(word);
  }
  for (const [alias, expansions] of Object.entries(SEARCH_ALIASES)) {
    if (normalized.includes(alias)) {
      expansions.forEach((e) => terms.add(e.toLowerCase()));
    }
  }
  return Array.from(terms);
}

export interface UnifiedSearchResult {
  kind: "guide" | "faq" | "blog" | "glossary";
  id: string;
  title: { en: string; hi: string; kn?: string };
  snippet: { en: string; hi: string; kn?: string };
  href: string;
  category: KnowledgeCategory;
  status?: FeatureGuide["status"];
}

/**
 * Unified search across feature guides, FAQs, published blogs, and agricultural glossary.
 * Draft articles are never indexed or returned.
 */
export function searchKnowledgeHub(
  rawQuery: string,
  categoryFilter: KnowledgeCategory | "all" = "all"
): UnifiedSearchResult[] {
  const normalized = normalizeSearchQuery(rawQuery);
  const tokens = expandSearchTokens(normalized);
  const publishedArticles = PUBLISHED_ARTICLES.filter(
    (article) => article.status === "published"
  );

  const matchesCategory = (cat: KnowledgeCategory) =>
    categoryFilter === "all" || cat === categoryFilter;

  const scoreMatch = (primaryText: string, secondaryText: string): number => {
    if (!normalized) return 1;
    const p = primaryText.toLowerCase();
    const s = secondaryText.toLowerCase();
    if (p.includes(normalized)) return 20;
    if (s.includes(normalized)) return 12;

    let tokenScore = 0;
    for (const token of tokens) {
      if (p.includes(token)) tokenScore += 6;
      else if (s.includes(token)) tokenScore += 3;
    }
    return tokenScore;
  };

  const results: Array<{ score: number; item: UnifiedSearchResult }> = [];

  for (const guide of FEATURE_GUIDES) {
    if (!matchesCategory(guide.category)) continue;
    const primary = `${guide.featureName.en} ${guide.featureName.hi} ${guide.featureName.kn || ""} ${guide.slug}`;
    const secondary = [
      guide.shortSummary.en,
      guide.shortSummary.hi,
      guide.route,
      ...guide.requiredInformation.en,
      ...guide.requiredInformation.hi,
    ].join(" ");

    const score = scoreMatch(primary, secondary);
    if (score > 0) {
      results.push({
        score: score + 2,
        item: {
          kind: "guide",
          id: `guide:${guide.slug}`,
          title: guide.featureName,
          snippet: guide.shortSummary,
          href: `/learn/guides/${guide.slug}`,
          category: guide.category,
          status: guide.status,
        },
      });
    }
  }

  for (const faq of ALL_FAQS) {
    if (!matchesCategory(faq.category)) continue;
    const primary = `${faq.question.en} ${faq.question.hi} ${faq.question.kn || ""}`;
    const secondary = `${faq.answer.en} ${faq.answer.hi} ${faq.answer.kn || ""} ${faq.tags.join(" ")}`;
    const score = scoreMatch(primary, secondary);
    if (score > 0) {
      results.push({
        score,
        item: {
          kind: "faq",
          id: `faq:${faq.id}`,
          title: faq.question,
          snippet: faq.answer,
          href: `/learn/faq?category=${faq.category}&q=${encodeURIComponent(
            normalized || faq.tags[0] || ""
          )}#${faq.id}`,
          category: faq.category,
        },
      });
    }
  }

  for (const article of publishedArticles) {
    if (!matchesCategory(article.category)) continue;
    const primary = `${article.title.en} ${article.title.hi} ${article.title.kn || ""}`;
    const secondary = `${article.summary.en} ${article.summary.hi} ${article.tags.join(" ")}`;
    const score = scoreMatch(primary, secondary);
    if (score > 0) {
      results.push({
        score,
        item: {
          kind: "blog",
          id: `blog:${article.slug}`,
          title: article.title,
          snippet: article.summary,
          href: `/learn/blogs/${article.slug}`,
          category: article.category,
        },
      });
    }
  }

  for (const term of AGRICULTURAL_GLOSSARY) {
    if (!matchesCategory(term.category)) continue;
    const primary = `${term.term.en} ${term.term.hi} ${term.aliases.join(" ")}`;
    const secondary = `${term.shortDef.en} ${term.shortDef.hi}`;
    const score = scoreMatch(primary, secondary);
    if (score > 0) {
      results.push({
        score,
        item: {
          kind: "glossary",
          id: `glossary:${term.id}`,
          title: term.term,
          snippet: term.shortDef,
          href: `/learn/blogs#glossary-${term.id}`,
          category: term.category,
        },
      });
    }
  }

  return results.sort((a, b) => b.score - a.score).map((r) => r.item);
}
