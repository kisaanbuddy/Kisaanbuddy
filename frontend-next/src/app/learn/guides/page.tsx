import type { Metadata } from "next";
import { buildPublicMetadata } from "@/lib/seo";
import { buildBreadcrumbJsonLd, getGuideSummaries } from "@/lib/knowledge-hub";
import { GuidesExplorerClient } from "@/components/knowledge-hub/GuidesExplorerClient";

export const metadata: Metadata = buildPublicMetadata({
  path: "/learn/guides",
  title: "Feature Guides — KisaanBuddy Knowledge Hub",
  description:
    "Step-by-step guides for Mandi Prices, Weather, Farm Marketplace, AgriLabour, Government Schemes, Khet Diary, and Crop Doctor.",
});

export default function GuidesExplorerPage() {
  const breadcrumbSchema = buildBreadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: "Learn & Help", path: "/learn" },
    { name: "Feature Guides", path: "/learn/guides" },
  ]);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbSchema) }}
      />
      <GuidesExplorerClient guides={getGuideSummaries()} />
    </>
  );
}
