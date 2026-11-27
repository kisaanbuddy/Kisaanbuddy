import { Metadata } from "next";
import { ExpertDashboardClient } from "./ExpertDashboardClient";
import { buildNoIndexMetadata } from "@/lib/seo";

export const metadata: Metadata = buildNoIndexMetadata({
  path: "/expert-dashboard",
  title: "Agricultural Expert & KVK Advisory Portal | KisaanBuddy",
  description:
    "Human expert diagnostic review portal for participating agronomists, plant pathologists, and Krishi Vigyan Kendra scientists.",
});

export default function ExpertDashboardPage() {
  return <ExpertDashboardClient />;
}
