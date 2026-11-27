import type { Metadata } from "next";
import { FeaturesClient } from "./FeaturesClient";
import { buildPublicMetadata } from "@/lib/seo";

export const metadata: Metadata = buildPublicMetadata({
  path: "/features",
  title: "Platform Features — AI & Agri Tools | KisaanBuddy",
  description:
    "Explore KisaanBuddy tools: AI Farm Advisor, Crop Doctor, live Mandi Prices, Weather Advisory, Soil Health Card analysis, and AgriLabour.",
});

export default function FeaturesPage() {
  return <FeaturesClient />;
}

