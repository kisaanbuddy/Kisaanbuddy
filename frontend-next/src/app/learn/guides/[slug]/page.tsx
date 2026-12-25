import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { buildPublicMetadata } from "@/lib/seo";
import {
  FEATURE_GUIDES,
  buildBreadcrumbJsonLd,
  getArticlesBySlugs,
  getFaqsByIds,
  getGlossaryTermsByIds,
  getGuideBySlug,
  toArticleSummary,
  toGuideSummary,
} from "@/lib/knowledge-hub";
import { GuideDetailClient } from "@/components/knowledge-hub/GuideDetailClient";

export function generateStaticParams() {
  return FEATURE_GUIDES.map((guide) => ({ slug: guide.slug }));
}

export function generateMetadata({
  params,
}: {
  params: { slug: string };
}): Metadata {
  const guide = getGuideBySlug(params.slug);
  if (!guide) {
    return buildPublicMetadata({
      path: "/learn/guides",
      title: "Feature Guide Not Found — KisaanBuddy Knowledge Hub",
      description: "Browse KisaanBuddy feature guides.",
    });
  }
  return buildPublicMetadata({
    path: `/learn/guides/${guide.slug}`,
    title: `${guide.featureName.en} Guide — KisaanBuddy Knowledge Hub`,
    description: guide.shortSummary.en,
  });
}

export default function GuideDetailPage({
  params,
}: {
  params: { slug: string };
}) {
  const guide = getGuideBySlug(params.slug);
  if (!guide) {
    notFound();
  }

  const breadcrumbSchema = buildBreadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: "Learn & Help", path: "/learn" },
    { name: "Feature Guides", path: "/learn/guides" },
    { name: guide.featureName.en, path: `/learn/guides/${guide.slug}` },
  ]);

  const relatedFaqs = getFaqsByIds(guide.relatedFaqIds);
  const relatedArticles = getArticlesBySlugs(guide.relatedArticleSlugs).map(toArticleSummary);
  const glossaryTerms = getGlossaryTermsByIds(guide.importantTerms);
  const candidateGuides = FEATURE_GUIDES.filter(
    (g) => g.slug !== guide.slug && g.status !== "unavailable"
  ).map(toGuideSummary);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbSchema) }}
      />
      <GuideDetailClient
        guide={guide}
        relatedFaqs={relatedFaqs}
        relatedArticles={relatedArticles}
        glossaryTerms={glossaryTerms}
        candidateNextGuides={candidateGuides}
      />
    </>
  );
}
