import type { Metadata } from "next"
import { Suspense } from "react"
import SatelliteClient from "./SatelliteClient"
import { buildPublicMetadata } from "@/lib/seo"

export const metadata: Metadata = buildPublicMetadata({
  path: "/satellite",
  title: "Satellite Farm Intelligence — NDVI & SAR | KisaanBuddy",
  description:
    "Live Copernicus Sentinel-2 multispectral NDVI and Sentinel-1 SAR radar moisture monitoring for your farmland on KisaanBuddy.",
})

export default function SatellitePage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-[400px] flex items-center justify-center">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      }
    >
      <SatelliteClient />
    </Suspense>
  )
}
