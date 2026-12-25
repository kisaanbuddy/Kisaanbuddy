import type { Metadata } from "next";
import { buildPublicMetadata } from "@/lib/seo";
import {
  ALL_FAQS,
  AGRICULTURAL_GLOSSARY,
  LEARNING_PATHWAYS,
  buildBreadcrumbJsonLd,
  getArticleSummaries,
  getGuideSummaries,
} from "@/lib/knowledge-hub";
import { KnowledgeHubHome } from "@/components/knowledge-hub/KnowledgeHubHome";

export const metadata: Metadata = buildPublicMetadata({
  path: "/learn",
  title: "Learn & Help — KisaanBuddy Knowledge Hub",
  description:
    "KisaanBuddy Knowledge Hub: interactive feature guides, first-time farmer onboarding, verified FAQs, and agricultural guides in English, Hindi, and Kannada.",
});

export default function LearnHubPage() {
  const breadcrumbSchema = buildBreadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: "Learn & Help", path: "/learn" },
  ]);
  const guides = getGuideSummaries();
  const articles = getArticleSummaries();

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbSchema) }}
      />
      <KnowledgeHubHome
        guides={guides}
        articles={articles}
        pathways={LEARNING_PATHWAYS}
        previewFaqs={ALL_FAQS.slice(0, 5)}
        totalFaqs={ALL_FAQS.length}
        totalGlossary={AGRICULTURAL_GLOSSARY.length}
      />
    </>
  );
}
