import type { Metadata } from "next"
import ImpactClient from "./ImpactClient"
import { buildPublicMetadata } from "@/lib/seo"

export const metadata: Metadata = buildPublicMetadata({
  path: "/impact",
  title: "Verified Impact & Data Provenance | KisaanBuddy",
  description:
    "Explore KisaanBuddy verified agricultural platform metrics, CFMTTI machinery testing catalog, AgriLabour registry, and Reality-First roadmap.",
})

export default function ImpactPage() {
  return <ImpactClient />
}
