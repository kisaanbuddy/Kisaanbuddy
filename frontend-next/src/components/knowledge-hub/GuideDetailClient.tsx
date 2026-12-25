"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Ban,
  Bookmark,
  BookmarkCheck,
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  ExternalLink,
  FlaskConical,
  HelpCircle,
  Info,
  Layers,
  RotateCcw,
  Wrench,
} from "lucide-react";
import { useLanguage } from "@/lib/language";
import { getKnowledgeHubCopy } from "@/lib/knowledge-hub/i18n";
import {
  resolveTutorialProgressForVersion,
  useKnowledgeLearning,
} from "@/lib/knowledge-hub/learning-store";
import {
  resolveLocalizedList,
  resolveLocalizedText,
  type FaqItem,
  type FeatureGuide,
  type GlossaryTerm,
} from "@/lib/knowledge-hub/types";
import type { ArticleSummary, GuideSummary } from "@/lib/knowledge-hub/summaries";
import { LearnSubNav } from "./LearnSubNav";
import { GuideIcon, StatusBadge } from "./LearnIcons";
import { AnnotatedScreenshot } from "./AnnotatedScreenshot";
import { ReadAloudControls } from "./ReadAloudControls";

type LearningLevel = "quick" | "walkthrough" | "detailed";

export function GuideDetailClient({
  guide,
  relatedFaqs,
  relatedArticles,
  glossaryTerms,
  candidateNextGuides,
}: {
  guide: FeatureGuide;
  relatedFaqs: FaqItem[];
  relatedArticles: ArticleSummary[];
  glossaryTerms: GlossaryTerm[];
  candidateNextGuides: GuideSummary[];
}) {
  const { lang } = useLanguage();
  const { copy } = getKnowledgeHubCopy(lang);
  const isHi = lang === "hi";

  const {
    state: learningState,
    hydrated,
    updateStep,
    restartTutorial,
    toggleBookmark,
    recordView,
  } = useKnowledgeLearning();

  const [activeLevel, setActiveLevel] = useState<LearningLevel>("walkthrough");
  const [currentStepIdx, setCurrentStepIdx] = useState(0);
  const [showExpandedStep, setShowExpandedStep] = useState(false);
  const [showPractice, setShowPractice] = useState(false);
  const [versionNoticeDismissed, setVersionNoticeDismissed] = useState(false);

  const progressInfo = useMemo(
    () =>
      resolveTutorialProgressForVersion(
        learningState,
        guide.slug,
        guide.tutorialVersion
      ),
    [learningState, guide.slug, guide.tutorialVersion]
  );

  // Record view once on mount for this guide
  useEffect(() => {
    recordView("guide", guide.slug);
  }, [guide.slug, recordView]);

  // Restore saved tutorial step cleanly after localStorage hydration
  useEffect(() => {
    if (!hydrated) return;
    const clamped = Math.min(
      Math.max(0, progressInfo.stepIndex),
      Math.max(0, guide.steps.length - 1)
    );
    setCurrentStepIdx(clamped);
  }, [hydrated, progressInfo.stepIndex, guide.steps.length]);

  const isBookmarked = learningState.bookmarkedSlugs.includes(guide.slug);
  const nextGuide = useMemo(() => {
    const completedSet = new Set(learningState.completedSlugs);
    return (
      candidateNextGuides.find(
        (g) => g.category === guide.category && !completedSet.has(g.slug)
      ) || candidateNextGuides.find((g) => !completedSet.has(g.slug))
    );
  }, [candidateNextGuides, guide.category, learningState.completedSlugs]);

  const featureNameRes = resolveLocalizedText(guide.featureName, lang);
  const summaryRes = resolveLocalizedText(guide.shortSummary, lang);
  const statusNoteRes = resolveLocalizedText(guide.statusNote, lang);
  const quickSummaryRes = resolveLocalizedText(guide.quickGuide.summary, lang);
  const quickStepsRes = resolveLocalizedList(guide.quickGuide.essentialSteps, lang);
  const whatRes = resolveLocalizedText(guide.whatItDoes, lang);
  const whoRes = resolveLocalizedText(guide.whoShouldUse, lang);
  const howRes = resolveLocalizedText(guide.howItWorks, lang);
  const reqRes = resolveLocalizedList(guide.requiredInformation, lang);
  const interpRes = resolveLocalizedText(guide.interpretingResults, lang);
  const mistakesRes = resolveLocalizedList(guide.commonMistakes, lang);
  const troubleRes = resolveLocalizedList(guide.troubleshooting, lang);
  const limitsRes = resolveLocalizedList(guide.limitations, lang);

  const hasFallback =
    featureNameRes.usedFallback || whatRes.usedFallback || howRes.usedFallback;

  const activeStep = guide.steps[currentStepIdx] || guide.steps[0];
  const totalSteps = guide.steps.length;
  const pctComplete =
    totalSteps > 0
      ? Math.round(
          ((progressInfo.completed ? totalSteps : currentStepIdx + 1) / totalSteps) *
            100
        )
      : 100;

  const readAloudText = useMemo(() => {
    const stepText = activeStep
      ? `${resolveLocalizedText(activeStep.title, lang).value}. ${
          resolveLocalizedText(activeStep.instruction, lang).value
        }`
      : "";
    return `${featureNameRes.value}. ${quickSummaryRes.value}. ${stepText}`;
  }, [activeStep, featureNameRes.value, lang, quickSummaryRes.value]);

  const handleGoStep = (nextIdx: number) => {
    const clamped = Math.min(Math.max(0, nextIdx), totalSteps - 1);
    const isNowCompleted = clamped === totalSteps - 1;
    setCurrentStepIdx(clamped);
    setShowExpandedStep(false);
    updateStep(guide.slug, clamped, guide.tutorialVersion, isNowCompleted);
  };

  const handleCompleteNow = () => {
    updateStep(guide.slug, totalSteps - 1, guide.tutorialVersion, true);
  };

  const handleRestart = () => {
    setCurrentStepIdx(0);
    setShowExpandedStep(false);
    restartTutorial(guide.slug, guide.tutorialVersion);
  };

  return (
    <div className="w-full max-w-5xl mx-auto space-y-6 pb-12">
      <LearnSubNav showPartialNotice={hasFallback} />

      <div className="flex flex-wrap items-center justify-between gap-2">
        <Link
          href="/learn/guides"
          className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline min-h-[36px]"
        >
          <ArrowLeft className="w-4 h-4" aria-hidden="true" />
          <span>{copy.actions.backToGuides}</span>
        </Link>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => toggleBookmark(guide.slug)}
            aria-pressed={isBookmarked}
            className={`inline-flex items-center gap-1.5 min-h-[38px] px-3 py-1.5 rounded-xl border text-xs font-bold transition-colors cursor-pointer ${
              isBookmarked
                ? "bg-emerald-50 dark:bg-emerald-950/60 border-emerald-400 dark:border-emerald-700 text-emerald-800 dark:text-emerald-300"
                : "bg-card border-border text-foreground hover:bg-muted"
            }`}
          >
            {isBookmarked ? (
              <BookmarkCheck className="w-4 h-4" aria-hidden="true" />
            ) : (
              <Bookmark className="w-4 h-4" aria-hidden="true" />
            )}
            <span>
              {isBookmarked
                ? isHi
                  ? "बुकमार्क किया गया"
                  : "Bookmarked"
                : isHi
                ? "बुकमार्क करें"
                : "Bookmark Guide"}
            </span>
          </button>

          <span className="text-xs text-muted-foreground inline-flex items-center gap-1.5">
            <Clock className="w-3.5 h-3.5" aria-hidden="true" />
            <span>
              {guide.estimatedMinutes} {copy.guideTemplate.minutesRead}
            </span>
          </span>
        </div>
      </div>

      {/* Header Card */}
      <header className="surface-card space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 flex items-center justify-center text-emerald-700 dark:text-emerald-400 shrink-0">
              <GuideIcon name={guide.iconName} className="w-6 h-6" />
            </div>
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-muted-foreground">
                {copy.categoryLabels[guide.category]} • v{guide.tutorialVersion}
              </span>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-foreground">
                {featureNameRes.value}
              </h1>
            </div>
          </div>

          <StatusBadge
            status={guide.status}
            label={copy.statusLabels[guide.status]}
          />
        </div>

        <p className="text-sm sm:text-base text-muted-foreground leading-relaxed">
          {summaryRes.value}
        </p>

        <ReadAloudControls text={readAloudText} />

        {/* Honest availability notice + safe CTA */}
        {guide.status === "unavailable" ? (
          <div
            role="alert"
            className="rounded-xl border border-stone-300 dark:border-stone-700 bg-stone-100 dark:bg-stone-800/80 p-4 space-y-2"
          >
            <div className="flex items-center gap-2 text-sm font-bold text-stone-900 dark:text-stone-100">
              <Ban className="w-4 h-4 shrink-0" aria-hidden="true" />
              <span>{copy.guideTemplate.unavailableBannerTitle}</span>
            </div>
            <p className="text-xs text-stone-700 dark:text-stone-300 leading-relaxed">
              {statusNoteRes.value} {copy.guideTemplate.unavailableBannerBody}
            </p>
            <button
              type="button"
              disabled
              aria-disabled="true"
              className="inline-flex items-center gap-2 min-h-[44px] px-4 py-2 rounded-xl bg-stone-300 dark:bg-stone-700 text-stone-600 dark:text-stone-400 text-xs font-bold cursor-not-allowed"
            >
              <Ban className="w-4 h-4" aria-hidden="true" />
              <span>{copy.actions.featureUnavailableBtn}</span>
            </button>
          </div>
        ) : (
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2 border-t border-border">
            <p className="text-xs text-muted-foreground flex items-start gap-2">
              <Info className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" aria-hidden="true" />
              <span>{statusNoteRes.value}</span>
            </p>
            <Link
              href={guide.route}
              className="inline-flex items-center justify-center gap-2 min-h-[44px] px-5 py-2.5 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs sm:text-sm font-bold shadow-xs transition-colors shrink-0"
            >
              <span>{copy.actions.openFeature}</span>
              <ExternalLink className="w-4 h-4" aria-hidden="true" />
            </Link>
          </div>
        )}
      </header>

      {/* Version Reset Notice */}
      {hydrated && progressInfo.wasResetForVersion && !versionNoticeDismissed && (
        <div
          role="status"
          className="rounded-xl border border-sky-300 dark:border-sky-800 bg-sky-50 dark:bg-sky-950/40 px-4 py-3 text-xs text-sky-950 dark:text-sky-200 flex items-center justify-between gap-3"
        >
          <span>
            {isHi
              ? `इस गाइड के चरण अपडेट हुए हैं (v${guide.tutorialVersion}), इसलिए ट्यूटोरियल प्रगति चरण 1 से ताज़ा की गई है।`
              : `This guide was updated to v${guide.tutorialVersion}, so your walkthrough starts fresh from Step 1.`}
          </span>
          <button
            type="button"
            onClick={() => setVersionNoticeDismissed(true)}
            className="font-bold underline shrink-0 cursor-pointer"
          >
            {isHi ? "ठीक है" : "Dismiss"}
          </button>
        </div>
      )}

      {/* Three Levels of Learning Selector */}
      <div
        role="tablist"
        aria-label={isHi ? "सीखने का स्तर चुनें" : "Choose learning level"}
        className="grid grid-cols-3 gap-2 rounded-2xl border border-border bg-card p-1.5"
      >
        {(
          [
            {
              id: "quick" as const,
              icon: BookOpen,
              label: isHi ? "त्वरित गाइड" : "Quick Guide",
              mobileLabel: isHi ? "त्वरित" : "Quick Guide",
            },
            {
              id: "walkthrough" as const,
              icon: Layers,
              label: isHi ? "स्टेप-बाय-स्टेप ट्यूटोरियल" : "Interactive Walkthrough",
              mobileLabel: isHi ? "ट्यूटोरियल" : "Walkthrough",
            },
            {
              id: "detailed" as const,
              icon: Info,
              label: isHi ? "विस्तृत जानकारी" : "Detailed Explanation",
              mobileLabel: isHi ? "विस्तार से" : "In Detail",
            },
          ] as const
        ).map((tab) => {
          const Icon = tab.icon;
          const active = activeLevel === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={active}
              aria-label={tab.label}
              onClick={() => setActiveLevel(tab.id)}
              className={`min-h-[44px] flex items-center justify-center gap-1 sm:gap-1.5 rounded-xl px-1.5 sm:px-3 py-2 text-[11px] sm:text-sm font-bold transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-600 ${
                active
                  ? "bg-emerald-700 text-white shadow-xs"
                  : "text-stone-600 dark:text-stone-300 hover:bg-muted"
              }`}
            >
              <Icon className="w-3.5 h-3.5 sm:w-4 sm:h-4 shrink-0" aria-hidden="true" />
              <span className="hidden sm:inline">{tab.label}</span>
              <span className="sm:hidden whitespace-nowrap">{tab.mobileLabel}</span>
            </button>
          );
        })}
      </div>

      {/* LEVEL 1: QUICK GUIDE */}
      {activeLevel === "quick" && (
        <section
          role="tabpanel"
          aria-label={isHi ? "त्वरित गाइड" : "Quick Guide"}
          className="surface-card space-y-5"
        >
          <div className="space-y-1.5">
            <h2 className="text-lg sm:text-xl font-extrabold text-foreground">
              {isHi ? "संक्षेप में समझें" : "Essential Quick Guide"}
            </h2>
            <p className="text-sm text-muted-foreground leading-relaxed">
              {quickSummaryRes.value}
            </p>
          </div>

          <ol className="space-y-3">
            {quickStepsRes.value.map((step, i) => (
              <li
                key={step}
                className="flex items-start gap-3 rounded-xl border border-border bg-background/60 p-3.5"
              >
                <span className="w-7 h-7 rounded-full bg-emerald-700 text-white text-xs font-extrabold flex items-center justify-center shrink-0">
                  {i + 1}
                </span>
                <span className="text-sm text-foreground leading-relaxed pt-0.5">
                  {step}
                </span>
              </li>
            ))}
          </ol>

          <div className="flex flex-wrap items-center gap-3 pt-2">
            <button
              type="button"
              onClick={() => setActiveLevel("walkthrough")}
              className="inline-flex items-center gap-2 min-h-[44px] px-4 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs sm:text-sm font-bold cursor-pointer"
            >
              <span>
                {isHi ? "इंटरैक्टिव ट्यूटोरियल शुरू करें" : "Start Interactive Walkthrough"}
              </span>
              <ArrowRight className="w-4 h-4" aria-hidden="true" />
            </button>
            <button
              type="button"
              onClick={() => setActiveLevel("detailed")}
              className="inline-flex items-center gap-2 min-h-[44px] px-4 py-2 rounded-xl border border-border bg-card hover:bg-muted text-foreground text-xs sm:text-sm font-semibold cursor-pointer"
            >
              <span>{isHi ? "विस्तृत विवरण पढ़ें" : "Read Detailed Explanation"}</span>
            </button>
          </div>
        </section>
      )}

      {/* LEVEL 2: INTERACTIVE WALKTHROUGH */}
      {activeLevel === "walkthrough" && activeStep && (
        <section
          role="tabpanel"
          aria-label={isHi ? "स्टेप-बाय-स्टेप ट्यूटोरियल" : "Interactive Walkthrough"}
          className="surface-card space-y-5"
        >
          {/* Progress Header */}
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="text-xs font-extrabold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                  {isHi
                    ? `चरण ${currentStepIdx + 1} / ${totalSteps}`
                    : `Step ${currentStepIdx + 1} of ${totalSteps}`}
                </span>
                {progressInfo.completed && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 dark:bg-emerald-950 px-2.5 py-0.5 text-[11px] font-bold text-emerald-800 dark:text-emerald-300">
                    <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
                    <span>{isHi ? "पूर्ण" : "Completed"}</span>
                  </span>
                )}
              </div>

              <div className="flex items-center gap-2">
                {hydrated && progressInfo.hasSavedProgress && currentStepIdx === 0 && progressInfo.stepIndex > 0 && (
                  <button
                    type="button"
                    onClick={() => handleGoStep(progressInfo.stepIndex)}
                    className="inline-flex items-center gap-1 min-h-[34px] px-2.5 py-1 rounded-lg bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-300 dark:border-emerald-800 text-xs font-bold text-emerald-800 dark:text-emerald-300 cursor-pointer"
                  >
                    <span>
                      {isHi
                        ? `चरण ${progressInfo.stepIndex + 1} से जारी रखें`
                        : `Resume Step ${progressInfo.stepIndex + 1}`}
                    </span>
                  </button>
                )}

                <button
                  type="button"
                  onClick={handleRestart}
                  className="inline-flex items-center gap-1 min-h-[34px] px-2.5 py-1 rounded-lg border border-border bg-background hover:bg-muted text-xs font-semibold text-foreground cursor-pointer"
                >
                  <RotateCcw className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>{isHi ? "फिर से शुरू करें" : "Restart"}</span>
                </button>
              </div>
            </div>

            <div
              role="progressbar"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={pctComplete}
              aria-label={isHi ? "ट्यूटोरियल प्रगति" : "Tutorial progress"}
              className="h-2 w-full rounded-full bg-muted overflow-hidden"
            >
              <div
                className="h-full bg-emerald-700 dark:bg-emerald-500 transition-all duration-300"
                style={{ width: `${pctComplete}%` }}
              />
            </div>

            {/* Step Pill Indicators */}
            <div className="flex flex-wrap gap-1.5 pt-1">
              {guide.steps.map((s, idx) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => handleGoStep(idx)}
                  aria-current={idx === currentStepIdx ? "step" : undefined}
                  className={`min-h-[34px] px-3 py-1 rounded-lg text-xs font-bold border transition-colors cursor-pointer ${
                    idx === currentStepIdx
                      ? "bg-emerald-700 text-white border-emerald-700"
                      : idx < currentStepIdx || progressInfo.completed
                      ? "bg-emerald-50 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800"
                      : "bg-background text-muted-foreground border-border hover:border-emerald-500"
                  }`}
                >
                  {isHi ? `चरण ${idx + 1}` : `Step ${idx + 1}`}
                </button>
              ))}
            </div>
          </div>

          {/* Active Step Body */}
          <div className="rounded-2xl border border-border bg-background/60 p-4 sm:p-5 space-y-4">
            <div className="space-y-1.5">
              <h2 className="text-lg sm:text-xl font-bold text-foreground">
                {currentStepIdx + 1}. {resolveLocalizedText(activeStep.title, lang).value}
              </h2>
              <p className="text-sm text-muted-foreground leading-relaxed">
                {resolveLocalizedText(activeStep.instruction, lang).value}
              </p>
            </div>

            {activeStep.tip && (
              <div className="rounded-xl border border-emerald-200 dark:border-emerald-800 bg-emerald-50/80 dark:bg-emerald-950/40 px-3.5 py-2.5 text-xs text-emerald-900 dark:text-emerald-200">
                <strong>{isHi ? "सुझाव:" : "Tip:"}</strong>{" "}
                {resolveLocalizedText(activeStep.tip, lang).value}
              </div>
            )}

            {activeStep.screenshot && (
              <AnnotatedScreenshot
                src={activeStep.screenshot.src}
                alt={activeStep.screenshot.alt}
                caption={activeStep.screenshot.caption}
                version={activeStep.screenshotVersion}
                annotations={activeStep.screenshot.annotations}
              />
            )}

            {/* Progressive Disclosure: Expanded Explanation & Contextual Troubleshooting */}
            {(activeStep.expandedExplanation || activeStep.troubleshootingTip) && (
              <div className="space-y-2">
                <button
                  type="button"
                  aria-expanded={showExpandedStep}
                  onClick={() => setShowExpandedStep((v) => !v)}
                  className="text-xs font-bold text-emerald-700 dark:text-emerald-400 hover:underline cursor-pointer"
                >
                  {showExpandedStep
                    ? isHi
                      ? "विस्तृत व्याख्या छुपाएं ▲"
                      : "Hide expanded explanation ▲"
                    : isHi
                    ? "और विस्तार से समझें ▼"
                    : "Show expanded explanation & troubleshooting ▼"}
                </button>

                {showExpandedStep && (
                  <div className="rounded-xl border border-border bg-card p-3.5 space-y-2 text-xs text-muted-foreground">
                    {activeStep.expandedExplanation && (
                      <p className="leading-relaxed">
                        {resolveLocalizedText(activeStep.expandedExplanation, lang).value}
                      </p>
                    )}
                    {activeStep.troubleshootingTip && (
                      <p className="leading-relaxed text-amber-900 dark:text-amber-300">
                        <strong>{isHi ? "समस्या समाधान:" : "If stuck:"}</strong>{" "}
                        {resolveLocalizedText(activeStep.troubleshootingTip, lang).value}
                      </p>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Step Controls: Previous / Next / Complete */}
          <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
            <button
              type="button"
              disabled={currentStepIdx === 0}
              onClick={() => handleGoStep(currentStepIdx - 1)}
              className="inline-flex items-center gap-1.5 min-h-[44px] px-4 py-2 rounded-xl border border-border bg-card hover:bg-muted text-foreground text-xs sm:text-sm font-semibold disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
            >
              <ChevronLeft className="w-4 h-4" aria-hidden="true" />
              <span>{isHi ? "पिछला चरण" : "Previous"}</span>
            </button>

            <div className="flex items-center gap-2">
              {currentStepIdx < totalSteps - 1 ? (
                <button
                  type="button"
                  onClick={() => handleGoStep(currentStepIdx + 1)}
                  className="inline-flex items-center gap-1.5 min-h-[44px] px-5 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs sm:text-sm font-bold cursor-pointer"
                >
                  <span>{isHi ? "अगला चरण" : "Next Step"}</span>
                  <ChevronRight className="w-4 h-4" aria-hidden="true" />
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleCompleteNow}
                  className="inline-flex items-center gap-1.5 min-h-[44px] px-5 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs sm:text-sm font-bold cursor-pointer"
                >
                  <CheckCircle2 className="w-4 h-4" aria-hidden="true" />
                  <span>
                    {progressInfo.completed
                      ? isHi
                        ? "गाइड पूर्ण हुई"
                        : "Guide Completed"
                      : isHi
                      ? "पूर्ण चिह्नित करें"
                      : "Mark Tutorial Complete"}
                  </span>
                </button>
              )}
            </div>
          </div>

          {/* Completion & Next Guide Recommendation */}
          {progressInfo.completed && nextGuide && (
            <div className="rounded-2xl border border-emerald-300 dark:border-emerald-800 bg-emerald-50/70 dark:bg-emerald-950/30 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="space-y-1">
                <p className="text-xs font-extrabold uppercase tracking-wider text-emerald-800 dark:text-emerald-300">
                  {isHi ? "ट्यूटोरियल पूर्ण — अगला सुझाव" : "Completed — Recommended Next Guide"}
                </p>
                <p className="text-sm font-bold text-foreground">
                  {resolveLocalizedText(nextGuide.featureName, lang).value}
                </p>
              </div>
              <Link
                href={`/learn/guides/${nextGuide.slug}`}
                className="inline-flex items-center gap-1.5 min-h-[42px] px-4 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold shrink-0"
              >
                <span>{copy.actions.readGuide}</span>
                <ArrowRight className="w-4 h-4" aria-hidden="true" />
              </Link>
            </div>
          )}

          {/* Optional Safe Practice Mode */}
          {guide.practiceMode && (
            <div className="rounded-2xl border border-border bg-card p-4 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <FlaskConical className="w-4 h-4 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
                  <h3 className="text-sm font-bold text-foreground">
                    {resolveLocalizedText(guide.practiceMode.title, lang).value}
                  </h3>
                </div>
                <button
                  type="button"
                  aria-expanded={showPractice}
                  onClick={() => setShowPractice((v) => !v)}
                  className="min-h-[36px] px-3 py-1 rounded-lg border border-emerald-500/40 bg-emerald-50/60 dark:bg-emerald-950/40 text-xs font-bold text-emerald-800 dark:text-emerald-300 cursor-pointer"
                >
                  {showPractice
                    ? isHi
                      ? "अभ्यास बंद करें"
                      : "Hide Practice Demo"
                    : isHi
                    ? "अभ्यास उदाहरण देखें"
                    : "Try Safe Practice Demo"}
                </button>
              </div>

              {showPractice && (
                <div className="space-y-3 pt-2 border-t border-border">
                  <p className="text-xs text-muted-foreground">
                    {resolveLocalizedText(guide.practiceMode.description, lang).value}
                  </p>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                    {guide.practiceMode.sampleInputs.map((inp) => (
                      <div
                        key={inp.value}
                        className="rounded-xl border border-border bg-background/70 p-3 space-y-0.5"
                      >
                        <div className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
                          {resolveLocalizedText(inp.label, lang).value}
                        </div>
                        <div className="text-xs font-bold text-foreground">
                          {inp.value}
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="rounded-xl border border-emerald-200 dark:border-emerald-800 bg-emerald-50/70 dark:bg-emerald-950/40 p-3 text-xs text-emerald-950 dark:text-emerald-200 font-semibold">
                    {resolveLocalizedText(guide.practiceMode.simulatedOutcome, lang).value}
                  </div>
                  <p className="text-[11px] text-amber-800 dark:text-amber-300">
                    {resolveLocalizedText(guide.practiceMode.disclaimer, lang).value}
                  </p>
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* LEVEL 3: DETAILED EXPLANATION */}
      {activeLevel === "detailed" && (
        <div
          role="tabpanel"
          aria-label={isHi ? "विस्तृत जानकारी" : "Detailed Explanation"}
          className="space-y-5"
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground">
                {copy.guideTemplate.whatItDoes}
              </h2>
              <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                {whatRes.value}
              </p>
            </section>

            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground">
                {copy.guideTemplate.whoShouldUse}
              </h2>
              <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                {whoRes.value}
              </p>
            </section>

            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground">
                {copy.guideTemplate.howItWorks}
              </h2>
              <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                {howRes.value}
              </p>
            </section>

            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground">
                {copy.guideTemplate.requiredInfo}
              </h2>
              <ul className="space-y-1.5 text-xs sm:text-sm text-muted-foreground">
                {reqRes.value.map((item) => (
                  <li key={item} className="flex items-start gap-2">
                    <CheckCircle2
                      className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5"
                      aria-hidden="true"
                    />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </section>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground">
                {copy.guideTemplate.interpretingResults}
              </h2>
              <p className="text-xs sm:text-sm text-muted-foreground leading-relaxed">
                {interpRes.value}
              </p>
            </section>

            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-600" aria-hidden="true" />
                <span>{copy.guideTemplate.commonMistakes}</span>
              </h2>
              <ul className="list-disc pl-5 space-y-1.5 text-xs sm:text-sm text-muted-foreground">
                {mistakesRes.value.map((m) => (
                  <li key={m}>{m}</li>
                ))}
              </ul>
            </section>

            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground flex items-center gap-2">
                <Wrench className="w-4 h-4 text-emerald-700 dark:text-emerald-400" aria-hidden="true" />
                <span>{copy.guideTemplate.troubleshooting}</span>
              </h2>
              <ul className="list-disc pl-5 space-y-1.5 text-xs sm:text-sm text-muted-foreground">
                {troubleRes.value.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </section>

            <section className="surface-card space-y-2 border-amber-300/70 dark:border-amber-900">
              <h2 className="text-base font-bold text-foreground">
                {copy.guideTemplate.limitations}
              </h2>
              <ul className="list-disc pl-5 space-y-1.5 text-xs sm:text-sm text-muted-foreground">
                {limitsRes.value.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </section>
          </div>

          {guide.dataSources && (
            <section className="surface-card space-y-2">
              <h2 className="text-base font-bold text-foreground">
                {isHi ? "सत्यापित डेटा स्रोत" : "Verified Data Sources"}
              </h2>
              <ul className="list-disc pl-5 space-y-1 text-xs sm:text-sm text-muted-foreground">
                {resolveLocalizedList(guide.dataSources, lang).value.map((src) => (
                  <li key={src}>{src}</li>
                ))}
              </ul>
            </section>
          )}
        </div>
      )}

      {/* Important Glossary Terms */}
      {glossaryTerms.length > 0 && (
        <section className="surface-card space-y-3">
          <h2 className="text-base font-bold text-foreground">
            {isHi ? "मुख्य कृषि शब्दावली" : "Key Terms Explained"}
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {glossaryTerms.map((term) => (
              <div
                key={term.id}
                className="rounded-xl border border-border bg-background/70 p-3 space-y-1"
              >
                <div className="text-xs font-bold text-emerald-800 dark:text-emerald-300">
                  {resolveLocalizedText(term.term, lang).value}
                </div>
                <p className="text-xs text-muted-foreground leading-relaxed">
                  {resolveLocalizedText(term.shortDef, lang).value}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Related FAQs & Articles */}
      {(relatedFaqs.length > 0 || relatedArticles.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {relatedFaqs.length > 0 && (
            <section className="surface-card space-y-3">
              <h2 className="text-base font-bold text-foreground flex items-center gap-2">
                <HelpCircle className="w-4 h-4 text-emerald-700" aria-hidden="true" />
                <span>{copy.guideTemplate.relatedFaqs}</span>
              </h2>
              <ul className="space-y-2.5">
                {relatedFaqs.map((faq) => (
                  <li key={faq.id}>
                    <Link
                      href={`/learn/faq?category=${faq.category}#${faq.id}`}
                      className="block rounded-xl border border-border p-3 hover:border-emerald-500 transition-colors space-y-1"
                    >
                      <p className="text-xs font-bold text-foreground">
                        {resolveLocalizedText(faq.question, lang).value}
                      </p>
                      <p className="text-xs text-muted-foreground line-clamp-2">
                        {resolveLocalizedText(faq.answer, lang).value}
                      </p>
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {relatedArticles.length > 0 && (
            <section className="surface-card space-y-3">
              <h2 className="text-base font-bold text-foreground">
                {copy.guideTemplate.relatedArticles}
              </h2>
              <ul className="space-y-2.5">
                {relatedArticles.map((article) => (
                  <li key={article.slug}>
                    <Link
                      href={`/learn/blogs/${article.slug}`}
                      className="flex items-center justify-between gap-2 rounded-xl border border-border p-3 hover:border-emerald-500 transition-colors"
                    >
                      <div className="space-y-1">
                        <p className="text-xs font-bold text-foreground">
                          {resolveLocalizedText(article.title, lang).value}
                        </p>
                        <p className="text-[11px] text-muted-foreground">
                          {article.publishedAt}
                        </p>
                      </div>
                      <ArrowRight className="w-4 h-4 shrink-0 text-emerald-600" aria-hidden="true" />
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
      )}

      <footer className="text-[11px] text-muted-foreground flex flex-wrap items-center justify-between gap-2 border-t border-border pt-4">
        <span>
          {copy.guideTemplate.lastVerifiedLabel}: {guide.lastVerified}
        </span>
        <span>{guide.sourceNotes}</span>
      </footer>
    </div>
  );
}
