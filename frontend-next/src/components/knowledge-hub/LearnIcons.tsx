"use client";

import React from "react";
import {
  TrendingUp,
  CloudSun,
  Store,
  Users,
  Landmark,
  BookOpen,
  FlaskConical,
  Layers,
  Bug,
  Sprout,
  Mic,
  LayoutDashboard,
  Settings,
  CheckCircle2,
  AlertCircle,
  Ban,
  type LucideIcon,
} from "lucide-react";
import type { FeatureGuide, FeatureStatus } from "@/lib/knowledge-hub/types";

const ICON_MAP: Record<FeatureGuide["iconName"], LucideIcon> = {
  TrendingUp,
  CloudSun,
  Store,
  Users,
  Landmark,
  BookOpen,
  FlaskConical,
  Layers,
  Bug,
  Sprout,
  Mic,
  LayoutDashboard,
  Settings,
};

export function GuideIcon({
  name,
  className = "w-5 h-5",
}: {
  name: FeatureGuide["iconName"];
  className?: string;
}) {
  const Icon = ICON_MAP[name] || BookOpen;
  return <Icon className={className} aria-hidden="true" />;
}

export function StatusBadge({
  status,
  label,
}: {
  status: FeatureStatus;
  label: string;
}) {
  if (status === "operational") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-300 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/60 px-2.5 py-1 text-[11px] font-bold text-emerald-800 dark:text-emerald-300">
        <CheckCircle2 className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>{label}</span>
      </span>
    );
  }
  if (status === "conditional") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-300 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/60 px-2.5 py-1 text-[11px] font-bold text-amber-900 dark:text-amber-300">
        <AlertCircle className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>{label}</span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-stone-300 dark:border-stone-700 bg-stone-100 dark:bg-stone-800 px-2.5 py-1 text-[11px] font-bold text-stone-700 dark:text-stone-300">
      <Ban className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
      <span>{label}</span>
    </span>
  );
}
