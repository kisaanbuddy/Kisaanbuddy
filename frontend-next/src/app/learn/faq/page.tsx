import type { Metadata } from "next";
import { Suspense } from "react";
import { buildPublicMetadata } from "@/lib/seo";
import {
  ALL_FAQS,
  buildBreadcrumbJsonLd,
  buildFaqPageJsonLd,
} from "@/lib/knowledge-hub";
import { FaqCentreClient } from "@/components/knowledge-hub/FaqCentreClient";

export const metadata: Metadata = buildPublicMetadata({
  path: "/learn/faq",
  title: "Frequently Asked Questions (FAQ) — KisaanBuddy Knowledge Hub",
  description:
    "Clear answers on mandi prices, reference vs live marketplace listings, AgriLabour registration, soil testing, weather spray windows, and account privacy.",
});

export default function FaqCentrePage() {
  const breadcrumbSchema = buildBreadcrumbJsonLd([
    { name: "Home", path: "/" },
    { name: "Learn & Help", path: "/learn" },
    { name: "FAQs", path: "/learn/faq" },
  ]);
  const faqSchema = buildFaqPageJsonLd(ALL_FAQS);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbSchema) }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(faqSchema) }}
      />
      <Suspense
        fallback={
          <div className="min-h-[360px] flex items-center justify-center">
            <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
          </div>
        }
      >
        <FaqCentreClient faqs={ALL_FAQS} />
      </Suspense>
    </>
  );
}
