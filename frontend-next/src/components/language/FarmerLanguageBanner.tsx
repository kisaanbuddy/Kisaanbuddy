'use client';

import React from 'react';
import {
  PRIMARY_FARMER_LANGS,
  SELECTABLE_LANGS,
  type Lang,
  type LanguageMeta,
} from '@/lib/language';
import { Globe, X, Sparkles } from 'lucide-react';

interface FarmerLanguageBannerProps {
  currentLang: Lang;
  onSelect: (lang: Lang) => void;
  onOpenModal: () => void;
  onDismiss: () => void;
}

export function FarmerLanguageBanner({
  currentLang,
  onSelect,
  onOpenModal,
  onDismiss,
}: FarmerLanguageBannerProps) {
  // Primary 8 languages displayed as quick pills
  const quickLangs = PRIMARY_FARMER_LANGS;

  return (
    <aside
      role="region"
      aria-label="भाषा चयन / Language Selection"
      className="relative z-40 w-full bg-gradient-to-r from-emerald-950 via-emerald-900 to-teal-950 text-white border-b border-emerald-800/80 shadow-xs transition-all animate-in fade-in slide-in-from-top-1 duration-200"
    >
      <div className="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 py-2 sm:py-2.5">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-2 sm:gap-4">
          
          {/* Left: Multilingual Greeting & Prompt */}
          <div className="flex items-center gap-2 shrink-0 text-xs sm:text-sm font-medium">
            <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-emerald-800 text-emerald-200 shrink-0">
              🌱
            </span>
            <div className="flex items-center gap-1.5 flex-wrap">
              <span className="font-bold text-emerald-100">अपनी भाषा चुनें</span>
              <span className="text-emerald-400/80 text-xs font-normal">/</span>
              <span className="text-emerald-200/90 text-xs font-normal">Choose language</span>
            </div>
          </div>

          {/* Center: Language Quick Pills */}
          <div className="flex items-center gap-1.5 flex-wrap justify-center sm:justify-start overflow-x-auto py-0.5 no-scrollbar max-w-full">
            {quickLangs.map((item: LanguageMeta) => {
              const isSelected = currentLang === item.code;
              return (
                <button
                  key={item.code}
                  type="button"
                  onClick={() => onSelect(item.code)}
                  className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                    isSelected
                      ? 'bg-white text-emerald-950 font-bold shadow-xs scale-105 ring-2 ring-emerald-400'
                      : 'bg-emerald-800/60 hover:bg-emerald-700/80 text-emerald-100 border border-emerald-700/60 active:scale-95'
                  }`}
                  aria-pressed={isSelected}
                  title={`${item.native} (${item.en})`}
                >
                  <span className="font-bold text-[11px] opacity-75">{item.scriptChar}</span>
                  <span>{item.native}</span>
                </button>
              );
            })}

            {/* More Languages Button */}
            <button
              type="button"
              onClick={onOpenModal}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-semibold bg-teal-800/80 hover:bg-teal-700 text-teal-100 border border-teal-600/60 transition-all cursor-pointer active:scale-95"
              title="अन्य भाषाएं देखें / More regional languages"
            >
              <Globe className="w-3 h-3 text-teal-300" />
              <span>अन्य भाषाएं / More</span>
            </button>
          </div>

          {/* Right: Dismiss / Close Button */}
          <div className="flex items-center shrink-0 self-end sm:self-center">
            <button
              type="button"
              onClick={onDismiss}
              className="p-1 rounded-lg text-emerald-300 hover:text-white hover:bg-emerald-800/60 transition-colors cursor-pointer"
              aria-label="भाषा सूचना बंद करें / Dismiss language notification"
              title="बंद करें / Dismiss"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

        </div>
      </div>
    </aside>
  );
}
