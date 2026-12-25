"use client";

import React, { useEffect, useMemo } from "react";
import Link from "next/link";
import Image from "next/image";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  BookMarked,
  CheckCircle2,
  Clock,
  ExternalLink,
  ShieldCheck,
} from "lucide-react";
import { useLanguage } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";
import { useKnowledgeLearning } from "@/lib/knowledge-hub/learning-store";
import {
  resolveLocalizedList,
  resolveLocalizedText,
  type BlogArticle,
  type FaqItem,
  type GlossaryTerm,
} from "@/lib/knowledge-hub/types";
import type { GuideSummary } from "@/lib/knowledge-hub/summaries";
import { LearnSubNav } from "./LearnSubNav";
import { ReadAloudControls } from "./ReadAloudControls";

export function BlogArticleClient({
  article,
  relatedGuides,
  relatedFaqs,
  glossaryTerms,
}: {
  article: BlogArticle;
  relatedGuides: GuideSummary[];
  relatedFaqs: FaqItem[];
  glossaryTerms: GlossaryTerm[];
}) {
  const { lang } = useLanguage();
  const { copy } = getKnowledgeHubCopy(lang);
  const { recordView } = useKnowledgeLearning();

  useEffect(() => {
    recordView("blog", article.slug);
  }, [article.slug, recordView]);

  const titleRes = resolveLocalizedText(article.title, lang);
  const summaryRes = resolveLocalizedText(article.summary, lang);
  const authorRes = resolveLocalizedText(article.authorAttribution, lang);
  const limitsRes = resolveLocalizedText(article.agriculturalLimitations, lang);

  const takeaways = article.keyTakeaways
    ? resolveLocalizedList(article.keyTakeaways, lang).value
    : [];

  const readAloudText = useMemo(() => {
    const parts = [titleRes.value, summaryRes.value];
    for (const sec of article.sections) {
      parts.push(resolveLocalizedText(sec.heading, lang).value);
      parts.push(...resolveLocalizedList(sec.paragraphs, lang).value);
    }
    return parts.join(". ");
  }, [article.sections, lang, summaryRes.value, titleRes.value]);

  return (
    <div className="w-full max-w-4xl mx-auto space-y-8 pb-12">
      <LearnSubNav showPartialNotice={titleRes.usedFallback} />

      <Link
        href="/learn/blogs"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline min-h-[36px]"
      >
        <ArrowLeft className="w-4 h-4" aria-hidden="true" />
        <span>{copy.actions.backToBlogs}</span>
      </Link>

      <article className="space-y-8">
        <header className="surface-card space-y-4">
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-3 py-1 font-bold text-emerald-800 dark:text-emerald-300">
              <ShieldCheck className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{copy.blogTemplate.editorialBadge}</span>
            </span>
            <span className="text-muted-foreground">
              {copy.categoryLabels[article.category]}
            </span>
          </div>

          <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-foreground leading-tight">
            {titleRes.value}
          </h1>

          <p className="text-sm sm:text-base text-muted-foreground leading-relaxed">
            {summaryRes.value}
          </p>

          <ReadAloudControls
            text={readAloudText}
            label={lang === "hi" ? "लेख सुनें (Read Aloud)" : "Listen to This Article"}
          />

          <div className="flex flex-wrap items-center gap-x-5 gap-y-2 pt-3 border-t border-border text-xs text-muted-foreground">
            <span>
              <strong>{authorRes.value}</strong>
            </span>
            <span>
              {copy.blogTemplate.reviewedBy}: {article.reviewedBy}
            </span>
            <span>
              {copy.blogTemplate.publishedLabel}: {article.publishedAt}
            </span>
            <span>
              {copy.blogTemplate.updatedLabel}: {article.updatedAt}
            </span>
            <span className="inline-flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" aria-hidden="true" />
              <span>
                {article.readingMinutes} {lang === "hi" ? "मिनट" : "min"}
              </span>
            </span>
          </div>

          {article.coverImage && (
            <figure className="rounded-2xl overflow-hidden border border-border bg-muted/40">
              <div className="relative h-64 sm:h-80 w-full">
                <Image
                  src={article.coverImage.src}
                  alt={resolveLocalizedText(article.coverImage.alt, lang).value}
                  fill
                  sizes="(max-width: 768px) 100vw, 896px"
                  className="object-cover"
                />
              </div>
              <figcaption className="px-4 py-2 text-[11px] text-muted-foreground bg-background border-t border-border">
                {article.coverImage.attribution}
              </figcaption>
            </figure>
          )}
        </header>

        {/* Key Takeaways */}
        {takeaways.length > 0 && (
          <section className="rounded-2xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50/60 dark:bg-emerald-950/30 p-5 space-y-2.5">
            <h2 className="text-sm sm:text-base font-bold text-emerald-950 dark:text-emerald-200 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
              <span>{lang === "hi" ? "मुख्य निष्कर्ष" : "Practical Takeaways"}</span>
            </h2>
            <ul className="space-y-1.5 text-xs sm:text-sm text-emerald-950/90 dark:text-emerald-100/90">
              {takeaways.map((point, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span aria-hidden="true" className="text-emerald-700 dark:text-emerald-400 font-bold">•</span>
                  <span>{point}</span>
                </li>
              ))}
            </ul>
          </section>
        )}

        {/* Body Sections */}
        <div className="surface-card space-y-6">
          {article.sections.map((section) => (
            <section key={section.heading.en} className="space-y-3">
              <h2 className="text-lg sm:text-xl font-bold text-foreground">
                {resolveLocalizedText(section.heading, lang).value}
              </h2>
              {resolveLocalizedList(section.paragraphs, lang).value.map(
                (para, idx) => (
                  <p
                    key={idx}
                    className="text-sm sm:text-base text-muted-foreground leading-relaxed"
                  >
                    {para}
                  </p>
                )
              )}
            </section>
          ))}
        </div>

        {/* Agronomic Limitations */}
        <section className="rounded-2xl border border-amber-300/80 dark:border-amber-900 bg-amber-50/70 dark:bg-amber-950/30 p-5 space-y-2">
          <h2 className="text-sm sm:text-base font-bold text-amber-950 dark:text-amber-200 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-amber-700 dark:text-amber-400" aria-hidden="true" />
            <span>{copy.blogTemplate.limitationsHeading}</span>
          </h2>
          <p className="text-xs sm:text-sm text-amber-950/90 dark:text-amber-200/90 leading-relaxed">
            {limitsRes.value}
          </p>
        </section>

        {/* Key Glossary Terms */}
        {glossaryTerms.length > 0 && (
          <section className="surface-card space-y-3">
            <h2 className="text-base font-bold text-foreground flex items-center gap-2">
              <BookMarked className="w-4 h-4 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
              <span>{lang === "hi" ? "संबंधित कृषि शब्दावली" : "Key Agricultural Terms"}</span>
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {glossaryTerms.map((term) => (
                <Link
                  key={term.id}
                  href={`/learn/blogs#glossary-${term.id}`}
                  className="rounded-xl border border-border p-3 hover:border-emerald-500 transition-colors space-y-1"
                >
                  <p className="text-xs font-bold text-foreground">
                    {resolveLocalizedText(term.term, lang).value}
                  </p>
                  <p className="text-[11px] text-muted-foreground leading-relaxed">
                    {resolveLocalizedText(term.shortDef, lang).value}
                  </p>
                </Link>
              ))}
            </div>
          </section>
        )}

        {/* Verified References */}
        {article.references.length > 0 && (
          <section className="surface-card space-y-3">
            <h2 className="text-base font-bold text-foreground">
              {copy.blogTemplate.referencesHeading}
            </h2>
            <ul className="space-y-2 text-xs sm:text-sm">
              {article.references.map((ref) => (
                <li key={ref.url} className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <span className="font-semibold text-foreground">{ref.label}</span>
                    <span className="text-muted-foreground"> — {ref.institution}</span>
                  </div>
                  <a
                    href={ref.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 font-bold text-emerald-700 dark:text-emerald-400 hover:underline"
                  >
                    <span>{ref.url}</span>
                    <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
                  </a>
                </li>
              ))}
            </ul>
          </section>
        )}

        {/* Related Guides & FAQs */}
        {(relatedGuides.length > 0 || relatedFaqs.length > 0) && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {relatedGuides.length > 0 && (
              <section className="surface-card space-y-3">
                <h2 className="text-base font-bold text-foreground">
                  {copy.blogTemplate.relatedGuidesHeading}
                </h2>
                <ul className="space-y-2">
                  {relatedGuides.map((g) => (
                    <li key={g.slug}>
                      <Link
                        href={`/learn/guides/${g.slug}`}
                        className="flex items-center justify-between gap-2 rounded-xl border border-border p-3 hover:border-emerald-500 transition-colors"
                      >
                        <span className="text-xs font-bold text-foreground">
                          {resolveLocalizedText(g.featureName, lang).value}
                        </span>
                        <ArrowRight className="w-4 h-4 text-emerald-600 shrink-0" aria-hidden="true" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </section>
            )}

            {relatedFaqs.length > 0 && (
              <section className="surface-card space-y-3">
                <h2 className="text-base font-bold text-foreground">
                  {copy.blogTemplate.relatedFaqsHeading}
                </h2>
                <ul className="space-y-2">
                  {relatedFaqs.map((faq) => (
                    <li key={faq.id}>
                      <Link
                        href={`/learn/faq?category=${faq.category}#${faq.id}`}
                        className="block rounded-xl border border-border p-3 hover:border-emerald-500 transition-colors"
                      >
                        <p className="text-xs font-bold text-foreground">
                          {resolveLocalizedText(faq.question, lang).value}
                        </p>
                      </Link>
                    </li>
                  ))}
                </ul>
              </section>
            )}
          </div>
        )}
      </article>
    </div>
  );
}
