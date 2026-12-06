"use client";
import Image from "next/image";
import { useState } from "react";
import { getCropVisual } from "@/lib/mandi-catalog";
export function MarketPhoto({ commodity, priority = false }: { commodity: string; priority?: boolean }) {
  const visual = getCropVisual(commodity); const [failed, setFailed] = useState(false);
  return <div className="dm-photo">{visual && !failed ? <Image src={visual.image} alt={visual.imageAlt} fill sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw" className="object-cover" priority={priority} onError={() => setFailed(true)} /> : <span>Crop photograph unavailable</span>}</div>;
}
