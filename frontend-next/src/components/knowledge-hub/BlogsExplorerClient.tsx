"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { ArrowRight, BookMarked, Clock, FileText, Search, ShieldCheck, X } from "lucide-react";
import { useLanguage } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";
import {
  resolveLocalizedText,
  type GlossaryTerm,
  type KnowledgeCategory,
} from "@/lib/knowledge-hub/types";
import type { ArticleSummary } from "@/lib/knowledge-hub/summaries";
import { LearnSubNav } from "./LearnSubNav";

const BLOG_CATEGORIES: Array<KnowledgeCategory | "all"> = [
  "all",
  "mandi-markets",
  "crop-care",
  "soil-weather",
  "labour-schemes",
  "records-account",
];

export function BlogsExplorerClient({
  articles,
  glossaryTerms,
}: {
  articles: ArticleSummary[];
  glossaryTerms: GlossaryTerm[];
}) {
  const { lang } = useLanguage();
  const { copy } = getKnowledgeHubCopy(lang);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState<KnowledgeCategory | "all">("all");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return articles.filter((article) => {
      if (category !== "all" && article.category !== category) return false;
      if (!q) return true;
      const hay = [
        article.title.en,
        article.title.hi,
        article.summary.en,
        article.summary.hi,
        ...article.tags,
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [articles, category, query]);

  const filteredGlossary = useMemo(() => {
    const q = query.trim().toLowerCase();
    return glossaryTerms.filter((term) => {
      if (category !== "all" && term.category !== category) return false;
      if (!q) return true;
      const hay = [
        term.term.en,
        term.term.hi,
        term.term.kn || "",
        term.shortDef.en,
        term.shortDef.hi,
        ...term.aliases,
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [glossaryTerms, category, query]);

  return (
    <div className="w-full max-w-7xl mx-auto space-y-8 pb-12">
      <LearnSubNav />

      <header className="space-y-2">
        <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
          <FileText className="w-4 h-4" aria-hidden="true" />
          <span>{copy.tabs.blogs}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-foreground">
          {copy.sections.articlesTitle}
        </h1>
        <p className="text-sm text-muted-foreground max-w-2xl">
          {copy.sections.articlesSubtitle}
        </p>
      </header>

      <div className="rounded-xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50/60 dark:bg-emerald-950/30 px-4 py-3 text-xs text-emerald-950 dark:text-emerald-200 flex items-center gap-2.5">
        <ShieldCheck className="w-4 h-4 text-emerald-700 dark:text-emerald-400 shrink-0" aria-hidden="true" />
        <span>{copy.blogTemplate.draftsExcludedNotice}</span>
      </div>

      {/* Search & Category Filter */}
      <div className="surface-card space-y-4">
        <div className="relative">
          <Search
            className="w-4 h-4 text-muted-foreground absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
            aria-hidden="true"
          />
          <label htmlFor="blogs-search-input" className="sr-only">
            {copy.searchPlaceholder}
          </label>
          <input
            id="blogs-search-input"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={copy.searchPlaceholder}
            className="input-base pl-10 pr-10 min-h-[44px]"
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery("")}
              aria-label={copy.clearSearch}
              className="absolute right-2 top-1/2 -translate-y-1/2 min-h-[34px] min-w-[34px] flex items-center justify-center rounded-lg text-muted-foreground hover:bg-muted"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>

        <div className="flex flex-wrap gap-2" role="group" aria-label="Filter articles by topic">
          {BLOG_CATEGORIES.map((cat) => {
            const active = category === cat;
            return (
              <button
                key={cat}
                type="button"
                onClick={() => setCategory(cat)}
                aria-pressed={active}
                className={`min-h-[40px] px-3.5 py-1.5 rounded-full text-xs font-semibold border transition-colors cursor-pointer ${
                  active
                    ? "bg-emerald-700 text-white border-emerald-700"
                    : "bg-background text-foreground border-border hover:border-emerald-500"
                }`}
              >
                {copy.categoryLabels[cat]}
              </button>
            );
          })}
        </div>
      </div>

      {/* Published Articles Grid */}
      {filtered.length === 0 ? (
        <div className="surface-card py-10 text-center space-y-2">
          <p className="text-base font-bold text-foreground">{copy.noResultsTitle}</p>
          <p className="text-xs text-muted-foreground">{copy.noResultsBody}</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filtered.map((article) => (
            <article
              key={article.slug}
              className="surface-card p-0 overflow-hidden flex flex-col justify-between"
            >
              <div>
                {article.coverImage && (
                  <div className="relative h-44 w-full bg-muted overflow-hidden">
                    <Image
                      src={article.coverImage.src}
                      alt={resolveLocalizedText(article.coverImage.alt, lang).value}
                      fill
                      sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
                      className="object-cover"
                    />
                  </div>
                )}
                <div className="p-5 space-y-2.5">
                  <div className="flex items-center justify-between gap-2 text-[11px] text-muted-foreground">
                    <span className="font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                      {copy.categoryLabels[article.category]}
                    </span>
                    <span className="inline-flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5" aria-hidden="true" />
                      <span>
                        {article.readingMinutes} {lang === "hi" ? "मिनट" : "min"}
                      </span>
                    </span>
                  </div>
                  <h2 className="text-base sm:text-lg font-bold text-foreground leading-snug">
                    {resolveLocalizedText(article.title, lang).value}
                  </h2>
                  <p className="text-xs text-muted-foreground leading-relaxed line-clamp-3">
                    {resolveLocalizedText(article.summary, lang).value}
                  </p>
                </div>
              </div>

              <div className="px-5 pb-5 pt-3 border-t border-border flex items-center justify-between gap-2">
                <span className="text-[11px] text-muted-foreground">
                  {article.publishedAt}
                </span>
                <Link
                  href={`/learn/blogs/${article.slug}`}
                  className="inline-flex items-center gap-1 text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline min-h-[36px]"
                >
                  <span>{copy.actions.readArticle}</span>
                  <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
                </Link>
              </div>
            </article>
          ))}
        </div>
      )}

      {/* Agricultural Glossary */}
      <section id="glossary" aria-labelledby="glossary-heading" className="space-y-4 pt-4 border-t border-border">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
            <BookMarked className="w-4 h-4" aria-hidden="true" />
            <span>{lang === "hi" ? "कृषि शब्दावली" : "Agricultural Glossary"}</span>
          </div>
          <h2 id="glossary-heading" className="text-xl sm:text-2xl font-extrabold text-foreground">
            {lang === "hi" ? "प्रमुख कृषि और मंडी शब्द" : "Essential Farming & Market Terms"}
          </h2>
          <p className="text-xs sm:text-sm text-muted-foreground max-w-2xl">
            {lang === "hi"
              ? "मंडी, मृदा परीक्षण, सिंचाई और सरकारी योजनाओं से जुड़े सत्यापित शब्दों की सरल व्याख्या।"
              : "Clear definitions for verified mandi, soil testing, crop protection, and government scheme terminology."}
          </p>
        </div>

        {filteredGlossary.length === 0 ? (
          <p className="text-xs text-muted-foreground">
            {lang === "hi"
              ? "इस विषय या खोज के लिए कोई शब्दावली पद नहीं मिला।"
              : "No glossary terms match the current search or topic filter."}
          </p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filteredGlossary.map((term) => (
              <div
                key={term.id}
                id={`glossary-${term.id}`}
                className="surface-card space-y-2 scroll-mt-24"
              >
                <div className="flex items-start justify-between gap-2">
                  <h3 className="text-sm font-bold text-foreground">
                    {resolveLocalizedText(term.term, lang).value}
                  </h3>
                  <span className="text-[10px] font-semibold text-emerald-700 dark:text-emerald-400 shrink-0">
                    {copy.categoryLabels[term.category]}
                  </span>
                </div>
                <p className="text-xs text-foreground/90 leading-relaxed">
                  {resolveLocalizedText(term.shortDef, lang).value}
                </p>
                <p className="text-[11px] text-muted-foreground leading-relaxed">
                  {resolveLocalizedText(term.detailedNote, lang).value}
                </p>
                <div className="pt-2 border-t border-border flex items-center justify-between gap-2 text-[11px]">
                  <span className="text-muted-foreground truncate" title={term.sourceNote}>
                    {term.sourceNote}
                  </span>
                  {term.relatedGuideSlug && (
                    <Link
                      href={`/learn/guides/${term.relatedGuideSlug}`}
                      className="font-bold text-emerald-700 dark:text-emerald-400 hover:underline shrink-0"
                    >
                      {copy.actions.readGuide}
                    </Link>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
