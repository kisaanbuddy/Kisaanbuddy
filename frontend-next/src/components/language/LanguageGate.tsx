'use client';

import React, { useState, useEffect } from 'react';
import { useLanguage } from '@/lib/language';
import { LanguageSelectionModal } from './LanguageSelectionModal';
import { FarmerLanguageBanner } from './FarmerLanguageBanner';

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

  const [isBannerDismissed, setIsBannerDismissed] = useState(false);

  useEffect(() => {
    try {
      if (sessionStorage.getItem('kisaanbuddy_lang_banner_dismissed') === 'true') {
        setIsBannerDismissed(true);
      }
    } catch {}
  }, []);

  const handleDismissBanner = () => {
    setIsBannerDismissed(true);
    try {
      sessionStorage.setItem('kisaanbuddy_lang_banner_dismissed', 'true');
    } catch {}
  };

  // Non-blocking banner: Displayed only on client after storage check if no language was explicitly selected
  const showBanner = isReady && !isLanguageSelected && !isBannerDismissed;

  return (
    <>
      {showBanner && (
        <FarmerLanguageBanner
          currentLang={lang}
          onSelect={(selectedLang) => {
            setLang(selectedLang);
          }}
          onOpenModal={openLanguageModal}
          onDismiss={handleDismissBanner}
        />
      )}
      {children}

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
