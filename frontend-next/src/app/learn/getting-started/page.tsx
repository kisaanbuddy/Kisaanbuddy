import type { Metadata } from "next";
import { buildPublicMetadata } from "@/lib/seo";
import { LEARNING_PATHWAYS, buildBreadcrumbJsonLd } from "@/lib/knowledge-hub";
import { GettingStartedClient } from "@/components/knowledge-hub/GettingStartedClient";

export const metadata: Metadata = buildPublicMetadata({
  path: "/learn/getting-started",
  title: "Getting Started — KisaanBuddy Knowledge Hub",
  description:
    "Learn how to select your language, explore KisaanBuddy without logging in, check mandi rates, and follow audience-specific farming journeys.",
});

export default function GettingStartedPage() {
  const breadcrumbSchema = buildBreadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: "Learn & Help", path: "/learn" },
    { name: "Getting Started", path: "/learn/getting-started" },
  ]);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbSchema) }}
      />
      <GettingStartedClient pathways={LEARNING_PATHWAYS} />
    </>
  );
}
