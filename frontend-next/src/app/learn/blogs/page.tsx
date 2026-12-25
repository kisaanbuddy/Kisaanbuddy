import type { Metadata } from "next";
import { buildPublicMetadata } from "@/lib/seo";
import {
  AGRICULTURAL_GLOSSARY,
  buildBreadcrumbJsonLd,
  getArticleSummaries,
} from "@/lib/knowledge-hub";
import { BlogsExplorerClient } from "@/components/knowledge-hub/BlogsExplorerClient";

export const metadata: Metadata = buildPublicMetadata({
  path: "/learn/blogs",
  title: "Agricultural Blogs & Field Guides — KisaanBuddy Knowledge Hub",
  description:
    "Reference-verified agricultural articles on mandi price reading, soil sampling for Soil Health Cards, and government farmer scheme checklists.",
});

export default function BlogsExplorerPage() {
  const breadcrumbSchema = buildBreadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: "Learn & Help", path: "/learn" },
    { name: "Agri Blogs", path: "/learn/blogs" },
  ]);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbSchema) }}
      />
      <BlogsExplorerClient
        articles={getArticleSummaries()}
        glossaryTerms={AGRICULTURAL_GLOSSARY}
      />
    </>
  );
}
