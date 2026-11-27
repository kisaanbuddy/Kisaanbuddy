import type { Metadata } from "next";
import SoilMonitorClient from "./SoilMonitorClient";
import { buildPublicMetadata } from "@/lib/seo";

export const metadata: Metadata = buildPublicMetadata({
  path: "/soil-monitor",
  title: "Smart Soil Monitor — Live IoT Sensor Data | KisaanBuddy",
  description:
    "Monitor live soil moisture, temperature, pH, and N-P-K readings from your connected KisaanBuddy ESP32 agricultural soil sensor.",
});

export default function SoilMonitorPage() {
  return <SoilMonitorClient />;
}
