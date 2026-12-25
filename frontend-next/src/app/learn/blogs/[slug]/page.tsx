import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { buildPublicMetadata, canonicalUrl } from "@/lib/seo";
import {
  buildBlogPostingJsonLd,
  buildBreadcrumbJsonLd,
  getFaqsByIds,
  getGlossaryTermsByIds,
  getGuidesBySlugs,
  getPublishedArticleBySlug,
  getPublishedArticles,
  toGuideSummary,
} from "@/lib/knowledge-hub";
import { BlogArticleClient } from "@/components/knowledge-hub/BlogArticleClient";

export const dynamicParams = false;

export function generateStaticParams() {
  return getPublishedArticles().map((article) => ({ slug: article.slug }));
}

export function generateMetadata({
  params,
}: {
  params: { slug: string };
}): Metadata {
  const article = getPublishedArticleBySlug(params.slug);
  if (!article) {
    return {
      title: "Article Not Found — KisaanBuddy",
      robots: { index: false, follow: false },
    };
  }
  const baseMeta = buildPublicMetadata({
    path: `/learn/blogs/${article.slug}`,
    title: `${article.title.en} — KisaanBuddy Knowledge Hub`,
    description: article.summary.en,
    keywords: article.tags,
  });

  const url = canonicalUrl(`/learn/blogs/${article.slug}`);
  return {
    ...baseMeta,
    openGraph: {
      title: `${article.title.en} — KisaanBuddy Knowledge Hub`,
      description: article.summary.en,
      url,
      type: "article",
      publishedTime: article.publishedAt,
      modifiedTime: article.updatedAt,
      siteName: "KisaanBuddy",
      images: article.coverImage?.src
        ? [
            {
              url: article.coverImage.src,
              alt: article.coverImage.alt.en,
            },
          ]
        : baseMeta.openGraph?.images,
    },
  };
}

export default function BlogArticlePage({
  params,
}: {
  params: { slug: string };
}) {
  const article = getPublishedArticleBySlug(params.slug);
  if (!article) {
    notFound();
  }

  const breadcrumbSchema = buildBreadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: "Learn & Help", path: "/learn" },
    { name: "Agri Blogs", path: "/learn/blogs" },
    { name: article.title.en, path: `/learn/blogs/${article.slug}` },
  ]);
  const blogSchema = buildBlogPostingJsonLd(article);

  const relatedGuides = getGuidesBySlugs(article.relatedGuideSlugs).map(toGuideSummary);
  const relatedFaqs = getFaqsByIds(article.relatedFaqIds);
  const glossaryTerms = getGlossaryTermsByIds(article.importantTerms);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbSchema) }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(blogSchema) }}
      />
      <BlogArticleClient
        article={article}
        relatedGuides={relatedGuides}
        relatedFaqs={relatedFaqs}
        glossaryTerms={glossaryTerms}
      />
    </>
  );
}
