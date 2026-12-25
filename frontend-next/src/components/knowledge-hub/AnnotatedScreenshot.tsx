"use client";

import React, { useState } from "react";
import Image from "next/image";
import { Eye, Info } from "lucide-react";
import { useLanguage } from "@/lib/language";
import {
  resolveLocalizedText,
  type LocalizedText,
  type ScreenshotAnnotation,
} from "@/lib/knowledge-hub/types";

interface AnnotatedScreenshotProps {
  src: string;
  alt: LocalizedText;
  caption?: LocalizedText;
  version?: string;
  annotations?: ScreenshotAnnotation[];
  priority?: boolean;
}

/**
 * Responsive annotated screenshot viewer using percentage-based marker coordinates
 * plus a keyboard-accessible numbered legend underneath for mobile and screen readers.
 */
export function AnnotatedScreenshot({
  src,
  alt,
  caption,
  version,
  annotations = [],
  priority = false,
}: AnnotatedScreenshotProps) {
  const { lang } = useLanguage();
  const [activeId, setActiveId] = useState<string | null>(
    annotations[0]?.id ?? null
  );

  const altText = resolveLocalizedText(alt, lang).value;
  const captionText = caption ? resolveLocalizedText(caption, lang).value : "";
  const activeAnnotation = annotations.find((a) => a.id === activeId) || null;

  return (
    <figure className="rounded-2xl overflow-hidden border border-border bg-muted/30">
      <div className="relative w-full aspect-[16/9] bg-stone-100 dark:bg-stone-900 overflow-hidden">
        <Image
          src={src}
          alt={altText}
          fill
          priority={priority}
          sizes="(max-width: 768px) 100vw, 896px"
          className="object-cover object-top"
        />

        {annotations.map((ann, index) => {
          const isSelected = ann.id === activeId;
          const label = resolveLocalizedText(ann.label, lang).value;
          return (
            <button
              key={ann.id}
              type="button"
              onClick={() => setActiveId(ann.id)}
              aria-pressed={isSelected}
              aria-label={`${index + 1}. ${label}`}
              style={{
                left: `${Math.min(94, Math.max(6, ann.xPct))}%`,
                top: `${Math.min(90, Math.max(10, ann.yPct))}%`,
              }}
              className={`absolute -translate-x-1/2 -translate-y-1/2 w-7 h-7 sm:w-8 sm:h-8 rounded-full text-xs font-extrabold flex items-center justify-center shadow-md border-2 transition-transform focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-emerald-500 cursor-pointer ${
                isSelected
                  ? "bg-emerald-700 text-white border-white scale-110 z-20"
                  : "bg-white/95 dark:bg-stone-900/95 text-emerald-800 dark:text-emerald-300 border-emerald-700 dark:border-emerald-400 hover:scale-105 z-10"
              }`}
            >
              {index + 1}
            </button>
          );
        })}

        {version && (
          <span className="absolute bottom-2 right-2 rounded-md bg-black/70 px-2 py-0.5 text-[10px] font-semibold text-white">
            UI {version}
          </span>
        )}
      </div>

      {/* Active Callout & Accessible Numbered Legend */}
      {(annotations.length > 0 || captionText) && (
        <figcaption className="p-3.5 sm:p-4 bg-card border-t border-border space-y-2.5">
          {captionText && (
            <p className="text-xs text-muted-foreground flex items-start gap-2">
              <Eye className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" aria-hidden="true" />
              <span>{captionText}</span>
            </p>
          )}

          {annotations.length > 0 && (
            <div className="space-y-2">
              <div className="flex flex-wrap gap-1.5" role="group" aria-label="Highlighted interface elements">
                {annotations.map((ann, index) => {
                  const isSelected = ann.id === activeId;
                  return (
                    <button
                      key={ann.id}
                      type="button"
                      onClick={() => setActiveId(ann.id)}
                      aria-pressed={isSelected}
                      className={`inline-flex items-center gap-1.5 min-h-[34px] px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition-colors cursor-pointer ${
                        isSelected
                          ? "bg-emerald-700 text-white border-emerald-700"
                          : "bg-background text-foreground border-border hover:border-emerald-500"
                      }`}
                    >
                      <span className="font-extrabold">{index + 1}.</span>
                      <span>{resolveLocalizedText(ann.label, lang).value}</span>
                    </button>
                  );
                })}
              </div>

              {activeAnnotation && (
                <div
                  role="status"
                  className="rounded-xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50/70 dark:bg-emerald-950/30 px-3 py-2 text-xs text-emerald-950 dark:text-emerald-200 flex items-start gap-2"
                >
                  <Info className="w-3.5 h-3.5 text-emerald-700 dark:text-emerald-400 shrink-0 mt-0.5" aria-hidden="true" />
                  <span>
                    <strong>
                      {resolveLocalizedText(activeAnnotation.label, lang).value}:
                    </strong>{" "}
                    {resolveLocalizedText(activeAnnotation.description, lang).value}
                  </span>
                </div>
              )}
            </div>
          )}
        </figcaption>
      )}
    </figure>
  );
}
