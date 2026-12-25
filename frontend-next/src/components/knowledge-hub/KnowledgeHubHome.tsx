"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Bookmark,
  BookOpen,
  CheckCircle2,
  Compass,
  FileText,
  HelpCircle,
  History,
  Phone,
  RotateCcw,
  Search,
  ShieldCheck,
  Sparkles,
  X,
} from "lucide-react";
import { useLanguage } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";
import { useKnowledgeLearning } from "@/lib/knowledge-hub/learning-store";
import {
  resolveLocalizedText,
  type FaqItem,
  type KnowledgeCategory,
  type LearningPathway,
} from "@/lib/knowledge-hub/types";
import type { ArticleSummary, GuideSummary } from "@/lib/knowledge-hub/summaries";
import type { UnifiedSearchResult } from "@/lib/knowledge-hub/search";
import { LearnSubNav } from "./LearnSubNav";
import { GuideIcon, StatusBadge } from "./LearnIcons";

const CATEGORIES: Array<KnowledgeCategory | "all"> = [
  "all",
  "getting-started",
  "mandi-markets",
  "crop-care",
  "soil-weather",
  "labour-schemes",
  "records-account",
];

const SUGGESTED_QUERIES = [
  "mandi bhav",
  "tractor rent",
  "mausam",
  "npk kya hai",
  "mazdoor",
  "pm-kisan",
];

interface KnowledgeHubHomeProps {
  guides: GuideSummary[];
  articles: ArticleSummary[];
  pathways: LearningPathway[];
  previewFaqs: FaqItem[];
  totalFaqs: number;
  totalGlossary: number;
}

export function KnowledgeHubHome({
  guides,
  articles,
  pathways,
  previewFaqs,
  totalFaqs,
}: KnowledgeHubHomeProps) {
  const { lang } = useLanguage();
  const { copy } = getKnowledgeHubCopy(lang);
  const isHi = lang === "hi";

  const [query, setQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<KnowledgeCategory | "all">("all");
  const [searchResults, setSearchResults] = useState<UnifiedSearchResult[]>([]);
  const [searchReady, setSearchReady] = useState(false);

  const { state: learningState, hydrated, resetHistory } = useKnowledgeLearning();
  const isFiltering = Boolean(query.trim() || selectedCategory !== "all");

  useEffect(() => {
    if (!isFiltering) {
      setSearchResults([]);
      return;
    }
    let cancelled = false;
    import("@/lib/knowledge-hub/search").then(({ searchKnowledgeHub }) => {
      if (cancelled) return;
      setSearchResults(searchKnowledgeHub(query, selectedCategory));
      setSearchReady(true);
    });
    return () => {
      cancelled = true;
    };
  }, [isFiltering, query, selectedCategory]);

  const guideBySlug = useMemo(
    () => new Map(guides.map((g) => [g.slug, g])),
    [guides]
  );
  const articleBySlug = useMemo(
    () => new Map(articles.map((a) => [a.slug, a])),
    [articles]
  );

  const groupedResults = useMemo(() => {
    const groups: Record<UnifiedSearchResult["kind"], UnifiedSearchResult[]> = {
      guide: [],
      faq: [],
      blog: [],
      glossary: [],
    };
    for (const r of searchResults) {
      groups[r.kind].push(r);
    }
    return groups;
  }, [searchResults]);

  const continueGuides = useMemo(() => {
    return Object.entries(learningState.tutorialProgress)
      .filter(([, rec]) => rec.stepIndex > 0 && !rec.completed)
      .map(([slug, rec]) => ({ guide: guideBySlug.get(slug), rec }))
      .filter((item): item is { guide: GuideSummary; rec: typeof item.rec } => Boolean(item.guide));
  }, [learningState.tutorialProgress, guideBySlug]);

  const bookmarkedGuides = useMemo(() => {
    return learningState.bookmarkedSlugs
      .map((slug) => guideBySlug.get(slug))
      .filter((g): g is GuideSummary => Boolean(g));
  }, [learningState.bookmarkedSlugs, guideBySlug]);

  const recentItems = useMemo(() => {
    return learningState.recentlyViewed
      .slice(0, 4)
      .map((entry) => {
        if (entry.kind === "guide") {
          const g = guideBySlug.get(entry.slug);
          return g
            ? {
                key: `g:${g.slug}`,
                title: g.featureName,
                href: `/learn/guides/${g.slug}`,
                tag: copy.tabs.guides,
              }
            : null;
        }
        const a = articleBySlug.get(entry.slug);
        return a
          ? {
              key: `b:${a.slug}`,
              title: a.title,
              href: `/learn/blogs/${a.slug}`,
              tag: copy.tabs.blogs,
            }
          : null;
      })
      .filter((x): x is NonNullable<typeof x> => Boolean(x));
  }, [learningState.recentlyViewed, guideBySlug, articleBySlug, copy.tabs.guides, copy.tabs.blogs]);

  const hasLearningActivity =
    hydrated &&
    (continueGuides.length > 0 ||
      bookmarkedGuides.length > 0 ||
      recentItems.length > 0 ||
      learningState.completedSlugs.length > 0);

  return (
    <div className="w-full max-w-7xl mx-auto space-y-10 pb-12">
      <LearnSubNav />

      {/* Hero Section + Unified Search */}
      <section className="rounded-3xl border border-emerald-900/10 dark:border-stone-800 bg-gradient-to-br from-emerald-50/90 via-white to-stone-50 dark:from-emerald-950/30 dark:via-stone-900 dark:to-stone-950 p-5 sm:p-8 lg:p-10 shadow-xs space-y-6">
        <div className="max-w-3xl space-y-3">
          <div className="inline-flex items-center gap-2 rounded-full border border-emerald-600/25 bg-emerald-600/10 px-3 py-1 text-xs font-bold text-emerald-800 dark:text-emerald-300">
            <BookOpen className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{copy.brandName}</span>
          </div>
          <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-stone-900 dark:text-white">
            {copy.tagline}
          </h1>
          <p className="text-sm sm:text-base text-stone-600 dark:text-stone-300 leading-relaxed">
            {copy.sections.quickStartSubtitle}
          </p>
        </div>

        {/* Unified Search Form */}
        <form
          role="search"
          aria-label={copy.brandName}
          onSubmit={(e) => e.preventDefault()}
          className="space-y-3"
        >
          <div className="flex flex-col sm:flex-row gap-2.5">
            <div className="relative flex-1 min-w-0">
              <Search
                className="w-4 h-4 text-stone-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
                aria-hidden="true"
              />
              <label htmlFor="kb-unified-search" className="sr-only">
                {copy.searchPlaceholder}
              </label>
              <input
                id="kb-unified-search"
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder={copy.searchPlaceholder}
                className="w-full min-h-[48px] rounded-xl border border-stone-300 dark:border-stone-700 bg-white dark:bg-stone-900 pl-10 pr-10 py-2.5 text-sm text-stone-900 dark:text-white placeholder:text-stone-400 focus:outline-none focus:ring-2 focus:ring-emerald-600"
              />
              {query && (
                <button
                  type="button"
                  onClick={() => setQuery("")}
                  aria-label={copy.clearSearch}
                  className="absolute right-2 top-1/2 -translate-y-1/2 min-h-[36px] min-w-[36px] flex items-center justify-center rounded-lg text-stone-500 hover:bg-stone-100 dark:hover:bg-stone-800"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>
            <Link
              href="/learn/getting-started"
              className="inline-flex items-center justify-center gap-2 min-h-[48px] px-5 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-sm font-bold shadow-xs transition-colors shrink-0"
            >
              <Compass className="w-4 h-4" aria-hidden="true" />
              <span>{copy.actions.startJourney}</span>
            </Link>
          </div>

          {/* Suggested Farmer Queries */}
          <div className="flex flex-wrap items-center gap-1.5 text-xs">
            <span className="text-muted-foreground font-medium mr-1">
              {isHi ? "उदाहरण खोज:" : "Try:"}
            </span>
            {SUGGESTED_QUERIES.map((sq) => (
              <button
                key={sq}
                type="button"
                onClick={() => setQuery(sq)}
                className="px-2.5 py-1 rounded-lg bg-white/80 dark:bg-stone-900 border border-border text-[11px] font-semibold text-foreground hover:border-emerald-500 cursor-pointer"
              >
                {sq}
              </button>
            ))}
          </div>

          {/* Category Filter Chips */}
          <div
            role="group"
            aria-label="Filter Knowledge Hub by topic"
            className="flex flex-wrap gap-2 pt-1"
          >
            {CATEGORIES.map((cat) => {
              const active = selectedCategory === cat;
              return (
                <button
                  key={cat}
                  type="button"
                  onClick={() => setSelectedCategory(cat)}
                  aria-pressed={active}
                  className={`min-h-[40px] px-3.5 py-1.5 rounded-full text-xs font-semibold border transition-colors cursor-pointer ${
                    active
                      ? "bg-emerald-700 text-white border-emerald-700"
                      : "bg-white dark:bg-stone-900 text-stone-700 dark:text-stone-300 border-stone-200 dark:border-stone-700 hover:border-emerald-500"
                  }`}
                >
                  {copy.categoryLabels[cat]}
                </button>
              );
            })}
          </div>
        </form>

        {/* Live Categorised Search Results */}
        {isFiltering && (
          <div
            aria-live="polite"
            className="rounded-2xl border border-border bg-card p-4 sm:p-5 space-y-4"
          >
            <div className="flex items-center justify-between gap-2">
              <p className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                {searchResults.length}{" "}
                {isHi ? "परिणाम मिले" : "matching results"}
              </p>
              <button
                type="button"
                onClick={() => {
                  setQuery("");
                  setSelectedCategory("all");
                }}
                className="text-xs font-semibold text-emerald-700 dark:text-emerald-400 hover:underline cursor-pointer"
              >
                {copy.clearSearch}
              </button>
            </div>

            {!searchReady ? (
              <p className="text-xs text-muted-foreground py-3">
                {isHi ? "खोज परिणाम लोड हो रहे हैं..." : "Loading search index..."}
              </p>
            ) : searchResults.length === 0 ? (
              <div className="py-5 text-center space-y-2">
                <p className="text-sm font-bold text-foreground">
                  {copy.noResultsTitle}
                </p>
                <p className="text-xs text-muted-foreground">
                  {copy.noResultsBody}
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {(
                  [
                    { key: "guide", label: copy.tabs.guides },
                    { key: "faq", label: copy.tabs.faq },
                    { key: "blog", label: copy.tabs.blogs },
                    { key: "glossary", label: isHi ? "कृषि शब्दावली" : "Glossary" },
                  ] as const
                ).map((group) => {
                  const items = groupedResults[group.key];
                  if (items.length === 0) return null;
                  return (
                    <div key={group.key} className="space-y-2">
                      <h2 className="text-xs font-extrabold uppercase tracking-wider text-emerald-800 dark:text-emerald-300">
                        {group.label} ({items.length})
                      </h2>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        {items.slice(0, 4).map((res) => (
                          <Link
                            key={res.id}
                            href={res.href}
                            className="flex flex-col justify-between gap-2 rounded-xl border border-border bg-background/60 p-3.5 hover:border-emerald-600/50 transition-colors"
                          >
                            <div className="space-y-1">
                              <div className="flex items-center justify-between gap-2">
                                <span className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                                  {copy.categoryLabels[res.category]}
                                </span>
                                {res.status && (
                                  <StatusBadge
                                    status={res.status}
                                    label={copy.statusLabels[res.status]}
                                  />
                                )}
                              </div>
                              <h3 className="text-sm font-bold text-foreground line-clamp-2">
                                {resolveLocalizedText(res.title, lang).value}
                              </h3>
                              <p className="text-xs text-muted-foreground line-clamp-2">
                                {resolveLocalizedText(res.snippet, lang).value}
                              </p>
                            </div>
                          </Link>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}
      </section>

      {/* Personal Learning Layer (Local, Guest-Safe, Zero Auth Required) */}
      {hasLearningActivity && (
        <section className="surface-card space-y-4 border-emerald-500/30">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <History className="w-5 h-5 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
              <h2 className="text-lg font-extrabold text-foreground">
                {isHi ? "आपकी सीखने की प्रगति" : "Your Local Learning Progress"}
              </h2>
              {learningState.completedSlugs.length > 0 && (
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 dark:bg-emerald-950 px-2.5 py-0.5 text-[11px] font-bold text-emerald-800 dark:text-emerald-300">
                  <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>
                    {learningState.completedSlugs.length}{" "}
                    {isHi ? "पूर्ण" : "completed"}
                  </span>
                </span>
              )}
            </div>

            <button
              type="button"
              onClick={resetHistory}
              className="inline-flex items-center gap-1.5 min-h-[36px] px-3 py-1 rounded-lg border border-border bg-background hover:bg-muted text-xs font-semibold text-muted-foreground hover:text-foreground cursor-pointer"
            >
              <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{isHi ? "इतिहास साफ़ करें" : "Reset Learning History"}</span>
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {continueGuides.length > 0 && (
              <div className="rounded-xl border border-border bg-background/60 p-3.5 space-y-2">
                <h3 className="text-xs font-extrabold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                  {isHi ? "जहाँ छोड़ा था वहाँ से जारी रखें" : "Continue Learning"}
                </h3>
                <ul className="space-y-1.5">
                  {continueGuides.slice(0, 3).map(({ guide, rec }) => (
                    <li key={guide.slug}>
                      <Link
                        href={`/learn/guides/${guide.slug}`}
                        className="flex items-center justify-between text-xs font-semibold text-foreground hover:text-emerald-700"
                      >
                        <span className="truncate">
                          {resolveLocalizedText(guide.featureName, lang).value}
                        </span>
                        <span className="text-[11px] text-muted-foreground shrink-0 ml-2">
                          {isHi ? `चरण ${rec.stepIndex + 1}` : `Step ${rec.stepIndex + 1}`}
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {bookmarkedGuides.length > 0 && (
              <div className="rounded-xl border border-border bg-background/60 p-3.5 space-y-2">
                <h3 className="text-xs font-extrabold uppercase tracking-wider text-emerald-700 dark:text-emerald-400 flex items-center gap-1">
                  <Bookmark className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>{isHi ? "बुकमार्क गाइड" : "Bookmarked Guides"}</span>
                </h3>
                <ul className="space-y-1.5">
                  {bookmarkedGuides.slice(0, 3).map((guide) => (
                    <li key={guide.slug}>
                      <Link
                        href={`/learn/guides/${guide.slug}`}
                        className="block text-xs font-semibold text-foreground hover:text-emerald-700 truncate"
                      >
                        {resolveLocalizedText(guide.featureName, lang).value}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {recentItems.length > 0 && (
              <div className="rounded-xl border border-border bg-background/60 p-3.5 space-y-2">
                <h3 className="text-xs font-extrabold uppercase tracking-wider text-muted-foreground">
                  {isHi ? "हाल ही में देखा गया" : "Recently Viewed"}
                </h3>
                <ul className="space-y-1.5">
                  {recentItems.map((item) => (
                    <li key={item.key}>
                      <Link
                        href={item.href}
                        className="flex items-center justify-between text-xs font-semibold text-foreground hover:text-emerald-700"
                      >
                        <span className="truncate">
                          {resolveLocalizedText(item.title, lang).value}
                        </span>
                        <span className="text-[10px] text-muted-foreground shrink-0 ml-2">
                          {item.tag}
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </section>
      )}

      {/* Audience-Specific Learning Pathways */}
      <section className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
          <div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-foreground">
              {copy.sections.pathwaysTitle}
            </h2>
            <p className="text-xs sm:text-sm text-muted-foreground mt-0.5">
              {copy.sections.pathwaysSubtitle}
            </p>
          </div>
          <Link
            href="/learn/getting-started"
            className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline"
          >
            <span>{copy.actions.startJourney}</span>
            <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {pathways.map((pathway) => (
            <div
              key={pathway.id}
              className="surface-card flex flex-col justify-between gap-4"
            >
              <div className="space-y-2">
                <span className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                  <Sparkles className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>{resolveLocalizedText(pathway.subtitle, lang).value}</span>
                </span>
                <h3 className="text-lg font-bold text-foreground">
                  {resolveLocalizedText(pathway.title, lang).value}
                </h3>
                <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                  {resolveLocalizedText(pathway.description, lang).value}
                </p>
              </div>

              <ul className="space-y-2 pt-2 border-t border-border">
                {pathway.recommendedSteps.map((step) => (
                  <li key={step.href}>
                    <Link
                      href={step.href}
                      className="flex items-center justify-between gap-2 min-h-[40px] rounded-lg px-2.5 py-1.5 text-xs font-semibold text-foreground hover:bg-muted transition-colors"
                    >
                      <span>{resolveLocalizedText(step.label, lang).value}</span>
                      <ArrowRight
                        className="w-3.5 h-3.5 text-emerald-600 shrink-0"
                        aria-hidden="true"
                      />
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      {/* Featured Feature Guides */}
      <section className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-2">
          <div>
            <h2 className="text-xl sm:text-2xl font-extrabold text-foreground">
              {copy.sections.featuredGuidesTitle}
            </h2>
            <p className="text-xs sm:text-sm text-muted-foreground mt-0.5">
              {copy.sections.featuredGuidesSubtitle}
            </p>
          </div>
          <Link
            href="/learn/guides"
            className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline"
          >
            <span>
              {copy.actions.viewAllGuides} ({guides.length})
            </span>
            <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
          </Link>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {guides.slice(0, 6).map((guide) => (
            <Link
              key={guide.slug}
              href={`/learn/guides/${guide.slug}`}
              className="surface-card flex flex-col justify-between gap-4 group"
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div className="w-10 h-10 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 flex items-center justify-center text-emerald-700 dark:text-emerald-400 shrink-0">
                    <GuideIcon name={guide.iconName} className="w-5 h-5" />
                  </div>
                  <StatusBadge
                    status={guide.status}
                    label={copy.statusLabels[guide.status]}
                  />
                </div>
                <div className="space-y-1">
                  <h3 className="text-base font-bold text-foreground group-hover:text-emerald-700 dark:group-hover:text-emerald-400 transition-colors">
                    {resolveLocalizedText(guide.featureName, lang).value}
                  </h3>
                  <p className="text-xs text-muted-foreground leading-relaxed">
                    {resolveLocalizedText(guide.shortSummary, lang).value}
                  </p>
                </div>
              </div>

              <div className="flex items-center justify-between pt-3 border-t border-border text-xs font-bold text-emerald-700 dark:text-emerald-400">
                <span>{copy.actions.readGuide}</span>
                <ArrowRight
                  className="w-4 h-4 group-hover:translate-x-0.5 transition-transform"
                  aria-hidden="true"
                />
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Common Farmer Questions & Verified Articles Split */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 surface-card space-y-4">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <HelpCircle className="w-5 h-5 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
              <h2 className="text-lg font-extrabold text-foreground">
                {copy.sections.popularFaqsTitle}
              </h2>
            </div>
            <Link
              href="/learn/faq"
              className="text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline shrink-0"
            >
              {copy.actions.viewAllFaqs} ({totalFaqs})
            </Link>
          </div>
          <p className="text-xs text-muted-foreground">
            {copy.sections.popularFaqsSubtitle}
          </p>
          <ul className="divide-y divide-border">
            {previewFaqs.map((faq) => (
              <li key={faq.id} className="py-3 first:pt-1 last:pb-0">
                <Link
                  href={`/learn/faq?category=${faq.category}#${faq.id}`}
                  className="group flex items-start justify-between gap-3"
                >
                  <div className="space-y-1">
                    <p className="text-xs sm:text-sm font-bold text-foreground group-hover:text-emerald-700 dark:group-hover:text-emerald-400 transition-colors">
                      {resolveLocalizedText(faq.question, lang).value}
                    </p>
                    <p className="text-xs text-muted-foreground line-clamp-2">
                      {resolveLocalizedText(faq.answer, lang).value}
                    </p>
                  </div>
                  <ArrowRight
                    className="w-4 h-4 text-muted-foreground group-hover:text-emerald-600 shrink-0 mt-0.5"
                    aria-hidden="true"
                  />
                </Link>
              </li>
            ))}
          </ul>
        </div>

        <div className="lg:col-span-5 surface-card space-y-4">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <FileText className="w-5 h-5 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
              <h2 className="text-lg font-extrabold text-foreground">
                {copy.sections.articlesTitle}
              </h2>
            </div>
            <Link
              href="/learn/blogs"
              className="text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline shrink-0"
            >
              {copy.actions.viewAllBlogs} ({articles.length})
            </Link>
          </div>
          <p className="text-xs text-muted-foreground">
            {copy.sections.articlesSubtitle}
          </p>
          <div className="space-y-3">
            {articles.slice(0, 4).map((article) => (
              <Link
                key={article.slug}
                href={`/learn/blogs/${article.slug}`}
                className="block rounded-xl border border-border bg-background/60 p-3.5 hover:border-emerald-600/50 transition-colors space-y-1"
              >
                <div className="flex items-center justify-between gap-2 text-[11px] text-muted-foreground">
                  <span>{article.publishedAt}</span>
                  <span>
                    {article.readingMinutes} {isHi ? "मिनट" : "min read"}
                  </span>
                </div>
                <h3 className="text-sm font-bold text-foreground line-clamp-2">
                  {resolveLocalizedText(article.title, lang).value}
                </h3>
                <p className="text-xs text-muted-foreground line-clamp-2">
                  {resolveLocalizedText(article.summary, lang).value}
                </p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Reality-First Trust & Helpline Banner */}
      <section className="rounded-2xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50/70 dark:bg-emerald-950/30 p-5 sm:p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="flex items-start gap-3 max-w-2xl">
          <ShieldCheck
            className="w-6 h-6 text-emerald-700 dark:text-emerald-400 shrink-0 mt-0.5"
            aria-hidden="true"
          />
          <div className="space-y-1">
            <h2 className="text-sm sm:text-base font-bold text-emerald-950 dark:text-emerald-200">
              {copy.sections.trustTitle}
            </h2>
            <p className="text-xs sm:text-sm text-emerald-900/90 dark:text-emerald-300 leading-relaxed">
              {copy.sections.trustBody}
            </p>
          </div>
        </div>
        <a
          href="tel:18001801551"
          className="inline-flex items-center gap-2 min-h-[44px] px-4 py-2 rounded-xl bg-white dark:bg-stone-900 border border-emerald-300 dark:border-emerald-800 text-xs sm:text-sm font-bold text-emerald-900 dark:text-emerald-200 shadow-2xs hover:bg-emerald-100/60 transition-colors shrink-0"
        >
          <Phone className="w-4 h-4 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
          <span>Kisan Call Center: 1800-180-1551</span>
        </a>
      </section>
    </div>
  );
}
