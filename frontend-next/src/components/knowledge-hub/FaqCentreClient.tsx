"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ArrowRight, ChevronDown, HelpCircle, Search, X } from "lucide-react";
import { useLanguage } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";
import {
  resolveLocalizedText,
  type FaqItem,
  type KnowledgeCategory,
} from "@/lib/knowledge-hub/types";
import { LearnSubNav } from "./LearnSubNav";

const FAQ_CATEGORIES: Array<KnowledgeCategory | "all"> = [
  "all",
  "getting-started",
  "mandi-markets",
  "crop-care",
  "soil-weather",
  "labour-schemes",
  "records-account",
];

export function FaqCentreClient({ faqs }: { faqs: FaqItem[] }) {
  const searchParams = useSearchParams();
  const { lang } = useLanguage();
  const { copy } = getKnowledgeHubCopy(lang);

  const initialCat =
    (searchParams?.get("category") as KnowledgeCategory | null) || "all";
  const initialQuery = searchParams?.get("q") || "";

  const [category, setCategory] = useState<KnowledgeCategory | "all">(
    FAQ_CATEGORIES.includes(initialCat) ? initialCat : "all"
  );
  const [query, setQuery] = useState(initialQuery);
  const [openIds, setOpenIds] = useState<Set<string>>(() => new Set([faqs[0]?.id].filter(Boolean)));

  useEffect(() => {
    const syncHash = () => {
      const hashId = window.location.hash.replace(/^#/, "");
      if (!hashId) return;
      const target = faqs.find((f) => f.id === hashId);
      if (target) {
        setOpenIds((prev) => {
          const next = new Set(prev);
          next.add(hashId);
          return next;
        });
      }
    };
    syncHash();
    window.addEventListener("hashchange", syncHash);
    return () => window.removeEventListener("hashchange", syncHash);
  }, [faqs]);

  const filteredFaqs = useMemo(() => {
    const q = query.trim().toLowerCase();
    return faqs.filter((faq) => {
      if (category !== "all" && faq.category !== category) return false;
      if (!q) return true;
      const hay = [
        faq.question.en,
        faq.question.hi,
        faq.question.kn || "",
        faq.answer.en,
        faq.answer.hi,
        faq.answer.kn || "",
        ...faq.tags,
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [faqs, category, query]);

  const toggleFaq = (id: string) => {
    setOpenIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  return (
    <div className="w-full max-w-5xl mx-auto space-y-8 pb-12">
      <LearnSubNav />

      <header className="space-y-2">
        <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
          <HelpCircle className="w-4 h-4" aria-hidden="true" />
          <span>{copy.tabs.faq}</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-foreground">
          {copy.sections.popularFaqsTitle}
        </h1>
        <p className="text-sm text-muted-foreground max-w-2xl">
          {copy.sections.popularFaqsSubtitle}
        </p>
      </header>

      {/* Search + Category Controls */}
      <div className="surface-card space-y-4">
        <div className="relative">
          <Search
            className="w-4 h-4 text-muted-foreground absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
            aria-hidden="true"
          />
          <label htmlFor="faq-search-input" className="sr-only">
            {copy.searchPlaceholder}
          </label>
          <input
            id="faq-search-input"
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

        <div className="flex flex-wrap gap-2" role="group" aria-label="Filter FAQs by category">
          {FAQ_CATEGORIES.map((cat) => {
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

      {/* Accessible WAI-ARIA Accordions */}
      {filteredFaqs.length === 0 ? (
        <div className="surface-card py-10 text-center space-y-2">
          <p className="text-base font-bold text-foreground">{copy.noResultsTitle}</p>
          <p className="text-xs text-muted-foreground">{copy.noResultsBody}</p>
        </div>
      ) : (
        <div className="space-y-3">
          {filteredFaqs.map((faq) => {
            const isOpen = openIds.has(faq.id);
            const buttonId = `faq-btn-${faq.id}`;
            const panelId = `faq-panel-${faq.id}`;
            return (
              <div
                key={faq.id}
                id={faq.id}
                className={`rounded-2xl border transition-colors ${
                  isOpen
                    ? "border-emerald-500/50 bg-card shadow-xs"
                    : "border-border bg-card/70 hover:border-emerald-500/30"
                }`}
              >
                <h2 className="m-0">
                  <button
                    id={buttonId}
                    type="button"
                    aria-expanded={isOpen}
                    aria-controls={panelId}
                    onClick={() => toggleFaq(faq.id)}
                    className="w-full min-h-[52px] flex items-center justify-between gap-4 px-5 py-4 text-left text-sm sm:text-base font-bold text-foreground cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary rounded-2xl"
                  >
                    <span>{resolveLocalizedText(faq.question, lang).value}</span>
                    <ChevronDown
                      className={`w-4 h-4 shrink-0 text-muted-foreground transition-transform duration-200 ${
                        isOpen ? "rotate-180 text-emerald-600" : ""
                      }`}
                      aria-hidden="true"
                    />
                  </button>
                </h2>
                <div
                  id={panelId}
                  role="region"
                  aria-labelledby={buttonId}
                  hidden={!isOpen}
                  className="px-5 pb-4 pt-0 space-y-3"
                >
                  <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                    {resolveLocalizedText(faq.answer, lang).value}
                  </p>
                  <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-border/70 text-[11px] text-muted-foreground">
                    <span>{copy.categoryLabels[faq.category]}</span>
                    {faq.relatedGuideSlug && (
                      <Link
                        href={`/learn/guides/${faq.relatedGuideSlug}`}
                        className="inline-flex items-center gap-1 font-bold text-emerald-700 dark:text-emerald-400 hover:underline"
                      >
                        <span>{copy.actions.readGuide}</span>
                        <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
                      </Link>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
