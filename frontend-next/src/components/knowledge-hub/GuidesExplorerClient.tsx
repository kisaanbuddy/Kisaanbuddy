"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import { ArrowRight, Ban, Bookmark, BookMarked, BookOpen, CheckCircle2, Clock, Search, X } from "lucide-react";
import { useLanguage } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";
import { useKnowledgeLearning } from "@/lib/knowledge-hub/learning-store";
import {
  resolveLocalizedText,
  type FeatureStatus,
  type KnowledgeCategory,
} from "@/lib/knowledge-hub/types";
import type { GuideSummary } from "@/lib/knowledge-hub/summaries";
import { LearnSubNav } from "./LearnSubNav";
import { GuideIcon, StatusBadge } from "./LearnIcons";

const CATEGORIES: Array<KnowledgeCategory | "all"> = [
  "all",
  "mandi-markets",
  "crop-care",
  "soil-weather",
  "labour-schemes",
  "records-account",
];

export function GuidesExplorerClient({ guides }: { guides: GuideSummary[] }) {
  const { lang } = useLanguage();
  const { copy } = getKnowledgeHubCopy(lang);
  const { state, hydrated } = useKnowledgeLearning();
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState<KnowledgeCategory | "all">("all");
  const [statusFilter, setStatusFilter] = useState<FeatureStatus | "all">("all");

  const statusCounts = useMemo(
    () => ({
      operational: guides.filter((g) => g.status === "operational").length,
      conditional: guides.filter((g) => g.status === "conditional").length,
      unavailable: guides.filter((g) => g.status === "unavailable").length,
    }),
    [guides]
  );

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return guides.filter((g) => {
      if (category !== "all" && g.category !== category) return false;
      if (statusFilter !== "all" && g.status !== statusFilter) return false;
      if (!q) return true;
      const hay = [
        g.featureName.en,
        g.featureName.hi,
        g.featureName.kn || "",
        g.shortSummary.en,
        g.shortSummary.hi,
        g.route,
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [guides, category, statusFilter, query]);

  return (
    <div className="w-full max-w-7xl mx-auto space-y-8 pb-12">
      <LearnSubNav />

      <header className="space-y-2">
        <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
          <BookOpen className="w-4 h-4" aria-hidden="true" />
          <span>{copy.tabs.guides}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-foreground">
          {copy.sections.featuredGuidesTitle}
        </h1>
        <p className="text-sm text-muted-foreground max-w-2xl">
          {copy.sections.featuredGuidesSubtitle}
        </p>
        <div className="flex flex-wrap items-center gap-2 pt-1 text-xs">
          <span className="rounded-full bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 px-2.5 py-1 font-semibold text-emerald-800 dark:text-emerald-300">
            {statusCounts.operational} {copy.statusLabels.operational}
          </span>
          <span className="rounded-full bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-800 px-2.5 py-1 font-semibold text-amber-800 dark:text-amber-300">
            {statusCounts.conditional} {copy.statusLabels.conditional}
          </span>
          <span className="rounded-full bg-muted border border-border px-2.5 py-1 font-semibold text-muted-foreground">
            {statusCounts.unavailable} {copy.statusLabels.unavailable}
          </span>
          <Link
            href="/learn/blogs#glossary"
            className="inline-flex items-center gap-1 rounded-full border border-border bg-card px-2.5 py-1 font-semibold text-foreground hover:border-emerald-500 transition-colors"
          >
            <BookMarked className="w-3.5 h-3.5 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
            <span>{lang === "hi" ? "कृषि शब्दावली" : "Glossary"}</span>
          </Link>
        </div>
      </header>

      {/* Search & Filters */}
      <div className="surface-card space-y-4">
        <div className="flex flex-col md:flex-row gap-3">
          <div className="relative flex-1 min-w-0">
            <Search
              className="w-4 h-4 text-muted-foreground absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
              aria-hidden="true"
            />
            <label htmlFor="guides-search-input" className="sr-only">
              {copy.searchPlaceholder}
            </label>
            <input
              id="guides-search-input"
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

          <div className="flex items-center gap-2">
            <label htmlFor="guides-status-select" className="text-xs font-semibold text-muted-foreground shrink-0">
              {lang === "hi" ? "स्थिति:" : "Status:"}
            </label>
            <select
              id="guides-status-select"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as FeatureStatus | "all")}
              className="select-base min-h-[44px] w-full md:w-56 text-xs font-semibold"
            >
              <option value="all">{copy.categoryLabels.all}</option>
              <option value="operational">{copy.statusLabels.operational}</option>
              <option value="conditional">{copy.statusLabels.conditional}</option>
              <option value="unavailable">{copy.statusLabels.unavailable}</option>
            </select>
          </div>
        </div>

        <div className="flex flex-wrap gap-2" role="group" aria-label="Filter guides by category">
          {CATEGORIES.map((cat) => {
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

      {/* Results Grid */}
      {filtered.length === 0 ? (
        <div className="surface-card py-10 text-center space-y-2">
          <p className="text-base font-bold text-foreground">{copy.noResultsTitle}</p>
          <p className="text-xs text-muted-foreground">{copy.noResultsBody}</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {filtered.map((guide) => (
            <article
              key={guide.slug}
              className="surface-card flex flex-col justify-between gap-4"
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

                <div className="space-y-1.5">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                    {copy.categoryLabels[guide.category]}
                  </span>
                  <h2 className="text-base font-bold text-foreground">
                    {resolveLocalizedText(guide.featureName, lang).value}
                  </h2>
                  <p className="text-xs text-muted-foreground leading-relaxed">
                    {resolveLocalizedText(guide.shortSummary, lang).value}
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-3 text-[11px] text-muted-foreground">
                  <span className="inline-flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5" aria-hidden="true" />
                    <span>
                      {guide.estimatedMinutes} {copy.guideTemplate.minutesRead}
                    </span>
                  </span>
                  <span>•</span>
                  <span>{guide.stepCount} {lang === "hi" ? "चरण" : "steps"}</span>
                  {hydrated && state.completedSlugs.includes(guide.slug) && (
                    <span className="inline-flex items-center gap-1 text-emerald-700 dark:text-emerald-400 font-semibold">
                      <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
                      <span>{lang === "hi" ? "पूर्ण" : "Completed"}</span>
                    </span>
                  )}
                  {hydrated && state.bookmarkedSlugs.includes(guide.slug) && (
                    <span className="inline-flex items-center gap-1 text-amber-700 dark:text-amber-400 font-semibold">
                      <Bookmark className="w-3.5 h-3.5" aria-hidden="true" />
                      <span>{lang === "hi" ? "सहेजा गया" : "Saved"}</span>
                    </span>
                  )}
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2 pt-3 border-t border-border">
                <Link
                  href={`/learn/guides/${guide.slug}`}
                  className="flex-1 inline-flex items-center justify-center gap-1.5 min-h-[42px] px-3 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold transition-colors"
                >
                  <span>{copy.actions.readGuide}</span>
                  <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
                </Link>
                {guide.status === "unavailable" ? (
                  <span
                    aria-disabled="true"
                    className="inline-flex items-center justify-center gap-1 min-h-[42px] px-3 py-2 rounded-xl border border-border bg-muted text-muted-foreground text-xs font-semibold cursor-not-allowed"
                  >
                    <Ban className="w-3.5 h-3.5" aria-hidden="true" />
                    <span>{copy.actions.featureUnavailableBtn}</span>
                  </span>
                ) : (
                  <Link
                    href={guide.route}
                    className="inline-flex items-center justify-center gap-1 min-h-[42px] px-3 py-2 rounded-xl border border-border bg-card hover:bg-muted text-foreground text-xs font-semibold transition-colors"
                  >
                    <span>{copy.actions.openFeature}</span>
                  </Link>
                )}
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
