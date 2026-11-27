'use client';

import React, { useMemo } from 'react';
import { Globe, X } from 'lucide-react';
import { useLanguage, PRIMARY_FARMER_LANGS, type Lang } from '@/lib/language';
import { LanguageSelectionModal } from './LanguageSelectionModal';

const BOT_UA_PATTERN =
  /bot|crawler|spider|crawling|googlebot|bingbot|slurp|duckduckbot|baiduspider|yandex|lighthouse|pagespeed|headless|prerender/i;

function isAutomatedVisitor(): boolean {
  if (typeof window === 'undefined' || typeof navigator === 'undefined') {
    return true;
  }
  if (navigator.webdriver) {
    return true;
  }
  return BOT_UA_PATTERN.test(navigator.userAgent || '');
}

export function LanguageGate({ children }: { children: React.ReactNode }) {
  const {
    isReady,
    isLanguageSelected,
    lang,
    setLang,
    isLanguageModalOpen,
    openLanguageModal,
    closeLanguageModal,
  } = useLanguage();

  const shouldShowLanguageBanner = useMemo(() => {
    if (!isReady || isLanguageSelected) return false;
    return !isAutomatedVisitor();
  }, [isReady, isLanguageSelected]);

  const quickLangs: Lang[] = ['hi', 'en', 'kn', 'mr', 'te', 'ta'];

  return (
    <>
      {children}

      {shouldShowLanguageBanner && (
        <aside
          aria-label="Language selection bar"
          className="fixed bottom-16 md:bottom-4 left-3 right-3 md:left-auto md:right-4 z-40 max-w-md rounded-2xl border border-emerald-200 dark:border-emerald-800 bg-white/95 dark:bg-stone-900/95 backdrop-blur-md shadow-xl p-3 text-stone-900 dark:text-stone-100"
        >
          <div className="flex items-start justify-between gap-2 mb-2">
            <div className="flex items-center gap-2 min-w-0">
              <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400">
                <Globe className="h-4 w-4" />
              </span>
              <div className="min-w-0">
                <p className="text-xs font-bold leading-tight truncate">
                  अपनी भाषा चुनें / Choose Language
                </p>
                <p className="text-[11px] text-stone-500 dark:text-stone-400 leading-tight">
                  11 भारतीय भाषाएं उपलब्ध हैं
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setLang(lang)}
              aria-label="Keep current language and dismiss"
              className="rounded-lg p-1 text-stone-400 hover:bg-stone-100 hover:text-stone-700 dark:hover:bg-stone-800 dark:hover:text-stone-200 transition-colors"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            {quickLangs.map((code) => {
              const meta = PRIMARY_FARMER_LANGS.find((l) => l.code === code);
              if (!meta) return null;
              const active = lang === code;
              return (
                <button
                  key={code}
                  type="button"
                  onClick={() => setLang(code)}
                  className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition-colors cursor-pointer ${
                    active
                      ? 'bg-emerald-700 text-white'
                      : 'bg-stone-100 dark:bg-stone-800 text-stone-700 dark:text-stone-200 hover:bg-emerald-50 dark:hover:bg-emerald-950/60 hover:text-emerald-800'
                  }`}
                >
                  {meta.native}
                </button>
              );
            })}
            <button
              type="button"
              onClick={() => openLanguageModal()}
              className="rounded-lg border border-emerald-600/30 px-2.5 py-1 text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:bg-emerald-50 dark:hover:bg-emerald-950/40 transition-colors cursor-pointer"
            >
              + More
            </button>
          </div>
        </aside>
      )}

      <LanguageSelectionModal
        isOpen={isLanguageModalOpen}
        onClose={closeLanguageModal}
        currentLang={lang}
        onSelect={(selectedLang) => {
          setLang(selectedLang);
        }}
      />
    </>
  );
}
