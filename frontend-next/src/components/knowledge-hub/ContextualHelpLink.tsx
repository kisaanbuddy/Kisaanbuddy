"use client";

import React from "react";
import Link from "next/link";
import { HelpCircle } from "lucide-react";
import { useLanguage } from "@/lib/language";

interface ContextualHelpLinkProps {
  guideSlug: string;
  labelEn?: string;
  labelHi?: string;
  hash?: string;
  className?: string;
}

/**
 * Compact, unobtrusive contextual help trigger linking directly to the relevant
 * KisaanBuddy Knowledge Hub guide without cluttering operational workflows.
 */
export function ContextualHelpLink({
  guideSlug,
  labelEn = "How to use this feature",
  labelHi = "इस सुविधा का उपयोग कैसे करें",
  hash = "",
  className = "",
}: ContextualHelpLinkProps) {
  const { lang } = useLanguage();
  const isHi = lang === "hi" || lang === "hi_en";
  const href = `/learn/guides/${guideSlug}${hash ? `#${hash}` : ""}`;

  return (
    <Link
      href={href}
      className={`inline-flex items-center gap-1.5 min-h-[36px] px-3 py-1.5 rounded-full border border-emerald-200 dark:border-emerald-800 bg-emerald-50/80 dark:bg-emerald-950/50 text-emerald-800 dark:text-emerald-300 text-xs font-semibold hover:border-emerald-500 transition-colors ${className}`}
    >
      <HelpCircle className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
      <span>{isHi ? labelHi : labelEn}</span>
    </Link>
  );
}
