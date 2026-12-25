"use client";

import React from "react";
import Link from "next/link";
import {
  ArrowRight,
  CheckCircle2,
  Compass,
  Globe,
  Smartphone,
  Sparkles,
  UserCheck,
  Wifi,
} from "lucide-react";
import { useLanguage, LANG_NAMES } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";
import { resolveLocalizedText, type LearningPathway } from "@/lib/knowledge-hub/types";
import { LearnSubNav } from "./LearnSubNav";

export function GettingStartedClient({
  pathways,
}: {
  pathways: LearningPathway[];
}) {
  const { lang, openLanguageModal } = useLanguage();
  const { copy } = getKnowledgeHubCopy(lang);

  const isHi = lang === "hi";

  const quickSteps = [
    {
      icon: Globe,
      title: isHi ? "1. अपनी भाषा चुनें" : "1. Choose Your Language",
      body: isHi
        ? "KisaanBuddy हिन्दी, कन्नड़, अंग्रेज़ी सहित 11 भारतीय भाषाओं और हिंग्लिश में उपलब्ध है। नीचे दिए बटन से कभी भी भाषा बदलें।"
        : "KisaanBuddy supports English, Hindi, Kannada, and 8 more Indian regional languages plus Hinglish. Switch anytime using the button below.",
      action: (
        <button
          type="button"
          onClick={() => openLanguageModal()}
          className="inline-flex items-center gap-2 min-h-[44px] px-4 py-2 rounded-xl border border-emerald-300 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950/50 text-xs font-bold text-emerald-900 dark:text-emerald-200 hover:bg-emerald-100 transition-colors cursor-pointer"
        >
          <Globe className="w-4 h-4" aria-hidden="true" />
          <span>
            {isHi ? "भाषा बदलें" : "Change Language"} ({LANG_NAMES[lang]})
          </span>
        </button>
      ),
    },
    {
      icon: Smartphone,
      title: isHi ? "2. बिना लॉगिन सार्वजनिक टूल आज़माएं" : "2. Explore Public Tools as a Guest",
      body: isHi
        ? "मंडी भाव, मौसम, मार्केटप्लेस, AgriLabour, सरकारी योजनाएं और नॉलेज हब खोलने के लिए खाता बनाना ज़रूरी नहीं है।"
        : "You do not need an account to browse Mandi Prices, Weather, Marketplace, AgriLabour, Government Schemes, Soil Health calculator, or Knowledge Hub.",
      action: (
        <Link
          href="/mandi"
          className="inline-flex items-center gap-1.5 min-h-[44px] px-4 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold transition-colors"
        >
          <span>{isHi ? "मंडी भाव देखें" : "Open Mandi Prices"}</span>
          <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
        </Link>
      ),
    },
    {
      icon: UserCheck,
      title: isHi ? "3. व्यक्तिगत रिकॉर्ड के लिए खाता बनाएं" : "3. Sign In Only When Saving Farm Records",
      body: isHi
        ? "डैशबोर्ड, मेरा खेत प्रोफ़ाइल, रिपोर्ट्स और स्थायी खेत डायरी प्रविष्टियां सहेजने के लिए मुफ़्त खाता बनाएं।"
        : "Create a free account only when you want to save personal fields, track Khet Diary entries permanently, or open your Farmer Dashboard.",
      action: (
        <Link
          href="/signup"
          className="inline-flex items-center gap-1.5 min-h-[44px] px-4 py-2 rounded-xl border border-border bg-card hover:bg-muted text-foreground text-xs font-bold transition-colors"
        >
          <span>{isHi ? "मुफ़्त खाता बनाएं" : "Create Free Account"}</span>
          <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
        </Link>
      ),
    },
    {
      icon: Wifi,
      title: isHi ? "4. धीमे नेटवर्क पर भरोसेमंद उपयोग" : "4. Designed for Rural Networks",
      body: isHi
        ? "यदि लाइव मंडी, मौसम या फसल डॉक्टर सर्वर से संपर्क न हो पाए, तो KisaanBuddy नकली आंकड़े बनाने के बजाय साफ़ सूचना देता है।"
        : "When mobile data drops or an upstream service is offline, KisaanBuddy tells you honestly instead of showing fabricated prices or fake diagnoses.",
      action: (
        <Link
          href="/learn/guides"
          className="inline-flex items-center gap-1.5 min-h-[44px] px-4 py-2 rounded-xl border border-border bg-card hover:bg-muted text-foreground text-xs font-bold transition-colors"
        >
          <span>{copy.actions.viewAllGuides}</span>
          <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
        </Link>
      ),
    },
  ];

  return (
    <div className="w-full max-w-7xl mx-auto space-y-10 pb-12">
      <LearnSubNav />

      <section className="rounded-3xl border border-emerald-900/10 dark:border-stone-800 bg-gradient-to-br from-emerald-50/80 via-white to-stone-50 dark:from-emerald-950/30 dark:via-stone-900 dark:to-stone-950 p-6 sm:p-8 space-y-3">
        <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-800 dark:text-emerald-300">
          <Compass className="w-4 h-4" aria-hidden="true" />
          <span>{copy.tabs.gettingStarted}</span>
        </div>
        <h1 className="text-2xl sm:text-4xl font-extrabold text-foreground">
          {isHi
            ? "KisaanBuddy पर अपनी शुरुआत करें"
            : "Getting Started on KisaanBuddy"}
        </h1>
        <p className="text-sm sm:text-base text-muted-foreground max-w-2xl leading-relaxed">
          {isHi
            ? "चाहे आप पहली बार स्मार्टफोन उपयोग कर रहे हों, मंडी भाव देखना चाहते हों, या खेती का काम तलाश रहे हों—नीचे दिए आसान चरणों से शुरू करें।"
            : "Whether you are checking mandi rates on a budget phone, registering as an AgriLabour worker, or logging crop costs, follow these simple steps."}
        </p>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {quickSteps.map((step) => {
          const Icon = step.icon;
          return (
            <div
              key={step.title}
              className="surface-card flex flex-col justify-between gap-4"
            >
              <div className="space-y-2.5">
                <div className="w-10 h-10 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 flex items-center justify-center text-emerald-700 dark:text-emerald-400">
                  <Icon className="w-5 h-5" aria-hidden="true" />
                </div>
                <h2 className="text-lg font-bold text-foreground">{step.title}</h2>
                <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                  {step.body}
                </p>
              </div>
              <div>{step.action}</div>
            </div>
          );
        })}
      </section>

      {/* Audience-Specific Journeys */}
      <section className="space-y-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-extrabold text-foreground">
            {copy.sections.pathwaysTitle}
          </h2>
          <p className="text-xs sm:text-sm text-muted-foreground mt-0.5">
            {copy.sections.pathwaysSubtitle}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {pathways.map((pathway) => (
            <div
              key={pathway.id}
              className="surface-card space-y-4 flex flex-col justify-between"
            >
              <div className="space-y-2">
                <div className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                  <Sparkles className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>{resolveLocalizedText(pathway.subtitle, lang).value}</span>
                </div>
                <h3 className="text-lg font-bold text-foreground">
                  {resolveLocalizedText(pathway.title, lang).value}
                </h3>
                <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                  {resolveLocalizedText(pathway.description, lang).value}
                </p>
              </div>

              <ol className="space-y-2 pt-3 border-t border-border">
                {pathway.recommendedSteps.map((step) => (
                  <li key={step.href}>
                    <Link
                      href={step.href}
                      className="flex items-center justify-between gap-2 min-h-[42px] rounded-lg px-3 py-2 text-xs font-semibold bg-background/70 border border-border hover:border-emerald-500 transition-colors"
                    >
                      <span className="flex items-center gap-2">
                        <CheckCircle2
                          className="w-3.5 h-3.5 text-emerald-600 shrink-0"
                          aria-hidden="true"
                        />
                        <span>{resolveLocalizedText(step.label, lang).value}</span>
                      </span>
                      <ArrowRight className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                    </Link>
                  </li>
                ))}
              </ol>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
