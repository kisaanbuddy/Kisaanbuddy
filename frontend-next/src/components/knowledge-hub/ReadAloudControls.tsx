"use client";

import React from "react";
import { Pause, Play, Square, Volume2 } from "lucide-react";
import { useLanguage } from "@/lib/language";
import { useReadAloud } from "@/lib/knowledge-hub/voice-reader";

export function ReadAloudControls({
  text,
  label,
}: {
  text: string;
  label?: string;
}) {
  const { lang } = useLanguage();
  const { speechState, voiceMessage, play, pause, resume, stop } = useReadAloud(
    text,
    lang
  );

  const isHi = lang === "hi";

  return (
    <div className="rounded-xl border border-border bg-background/70 px-3.5 py-2.5 space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="inline-flex items-center gap-2 text-xs font-bold text-foreground">
          <Volume2 className="w-4 h-4 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
          <span>{label || (isHi ? "सुनकर समझें (Read Aloud)" : "Listen to This Guide")}</span>
        </span>

        <div className="flex items-center gap-1.5">
          {speechState === "playing" ? (
            <button
              type="button"
              onClick={pause}
              className="inline-flex items-center gap-1.5 min-h-[38px] px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold transition-colors cursor-pointer"
            >
              <Pause className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{isHi ? "रोकें" : "Pause"}</span>
            </button>
          ) : speechState === "paused" ? (
            <button
              type="button"
              onClick={resume}
              className="inline-flex items-center gap-1.5 min-h-[38px] px-3 py-1.5 rounded-lg bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold transition-colors cursor-pointer"
            >
              <Play className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{isHi ? "जारी रखें" : "Resume"}</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={play}
              className="inline-flex items-center gap-1.5 min-h-[38px] px-3 py-1.5 rounded-lg bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold transition-colors cursor-pointer"
            >
              <Play className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{isHi ? "सुनें" : "Play"}</span>
            </button>
          )}

          {(speechState === "playing" || speechState === "paused") && (
            <button
              type="button"
              onClick={stop}
              aria-label={isHi ? "पढ़ना बंद करें" : "Stop reading aloud"}
              className="inline-flex items-center gap-1 min-h-[38px] px-2.5 py-1.5 rounded-lg border border-border bg-card hover:bg-muted text-foreground text-xs font-semibold transition-colors cursor-pointer"
            >
              <Square className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{isHi ? "बंद" : "Stop"}</span>
            </button>
          )}
        </div>
      </div>

      {voiceMessage && (
        <p role="status" aria-live="polite" className="text-[11px] text-amber-800 dark:text-amber-300">
          {voiceMessage}
        </p>
      )}
    </div>
  );
}
