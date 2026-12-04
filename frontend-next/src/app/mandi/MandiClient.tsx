"use client";
import DigitalMandi from "@/components/mandi/DigitalMandi";
export interface MandiCrop {
  id: number
  name: string
  variety: string
  price: number
  unit: string
  mandi: string
  state: string
  district?: string
  category: string
  trend: "up" | "down" | "stable"
  change_percent: number
  min_price: number
  max_price: number
  modal_price: number
  arrival_tonnes: number
  arrival_date?: string
  is_stale?: boolean
  stale_warning?: string
  source_origin?: string
  source_url?: string
}
export default DigitalMandi;
