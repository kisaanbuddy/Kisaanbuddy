"use client";

import React from "react";
import { Info } from "lucide-react";
import { useLanguage } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";

/**
 * Renders an honest partial-translation notice on Knowledge Hub routes when the
 * active language falls back to English for untranslated sections.
 * Primary Knowledge Hub navigation lives in CompactInternalHeader to avoid duplicate tab bars.
 */
export function LearnSubNav({
  showPartialNotice = false,
}: {
  showPartialNotice?: boolean;
}) {
  const { lang } = useLanguage();
  const { copy, isPartialTranslation } = getKnowledgeHubCopy(lang);

  if (!isPartialTranslation && !showPartialNotice) {
    return null;
  }

  return (
    <div
      role="note"
      className="flex items-start gap-2.5 rounded-xl border border-amber-300/80 dark:border-amber-800/80 bg-amber-50/80 dark:bg-amber-950/30 px-3.5 py-2.5 text-xs text-amber-950 dark:text-amber-200"
    >
      <Info
        className="w-4 h-4 shrink-0 mt-0.5 text-amber-700 dark:text-amber-400"
        aria-hidden="true"
      />
      <span>{copy.fallbackNotice}</span>
    </div>
  );
}
