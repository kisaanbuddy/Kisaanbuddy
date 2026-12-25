"use client";

import { useCallback, useEffect, useState } from "react";

export const LEARNING_STORAGE_KEY = "kisaanbuddy_kb_learning_v1";
export const LEARNING_SCHEMA_VERSION = 1;

export interface TutorialProgressRecord {
  stepIndex: number;
  completed: boolean;
  tutorialVersion: string;
  updatedAt: string;
}

export interface RecentViewRecord {
  kind: "guide" | "blog";
  slug: string;
  viewedAt: string;
}

export interface KnowledgeLearningState {
  schemaVersion: number;
  tutorialProgress: Record<string, TutorialProgressRecord>;
  completedSlugs: string[];
  bookmarkedSlugs: string[];
  recentlyViewed: RecentViewRecord[];
}

const DEFAULT_STATE: KnowledgeLearningState = {
  schemaVersion: LEARNING_SCHEMA_VERSION,
  tutorialProgress: {},
  completedSlugs: [],
  bookmarkedSlugs: [],
  recentlyViewed: [],
};

const LEARNING_EVENT = "kisaanbuddy_kb_learning_changed";

function notifyLearningChanged() {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event(LEARNING_EVENT));
  }
}

export function loadLearningState(): KnowledgeLearningState {
  if (typeof window === "undefined") return DEFAULT_STATE;
  try {
    const raw = window.localStorage.getItem(LEARNING_STORAGE_KEY);
    if (!raw) return DEFAULT_STATE;
    const parsed = JSON.parse(raw) as Partial<KnowledgeLearningState>;
    if (!parsed || parsed.schemaVersion !== LEARNING_SCHEMA_VERSION) {
      return DEFAULT_STATE;
    }
    return {
      schemaVersion: LEARNING_SCHEMA_VERSION,
      tutorialProgress:
        parsed.tutorialProgress && typeof parsed.tutorialProgress === "object"
          ? parsed.tutorialProgress
          : {},
      completedSlugs: Array.isArray(parsed.completedSlugs)
        ? parsed.completedSlugs.filter((s) => typeof s === "string")
        : [],
      bookmarkedSlugs: Array.isArray(parsed.bookmarkedSlugs)
        ? parsed.bookmarkedSlugs.filter((s) => typeof s === "string")
        : [],
      recentlyViewed: Array.isArray(parsed.recentlyViewed)
        ? parsed.recentlyViewed.filter(
            (r) =>
              r &&
              (r.kind === "guide" || r.kind === "blog") &&
              typeof r.slug === "string"
          )
        : [],
    };
  } catch {
    return DEFAULT_STATE;
  }
}

export function saveLearningState(state: KnowledgeLearningState): boolean {
  if (typeof window === "undefined") return false;
  try {
    window.localStorage.setItem(LEARNING_STORAGE_KEY, JSON.stringify(state));
    notifyLearningChanged();
    return true;
  } catch {
    return false;
  }
}

export function resolveTutorialProgressForVersion(
  state: KnowledgeLearningState,
  slug: string,
  currentVersion: string
): {
  stepIndex: number;
  completed: boolean;
  wasResetForVersion: boolean;
  hasSavedProgress: boolean;
} {
  const existing = state.tutorialProgress[slug];
  if (!existing) {
    return {
      stepIndex: 0,
      completed: state.completedSlugs.includes(slug),
      wasResetForVersion: false,
      hasSavedProgress: false,
    };
  }
  if (existing.tutorialVersion !== currentVersion) {
    return {
      stepIndex: 0,
      completed: false,
      wasResetForVersion: true,
      hasSavedProgress: false,
    };
  }
  return {
    stepIndex: Math.max(0, existing.stepIndex),
    completed: existing.completed || state.completedSlugs.includes(slug),
    wasResetForVersion: false,
    hasSavedProgress: existing.stepIndex > 0 || existing.completed,
  };
}

export function updateTutorialStep(
  slug: string,
  stepIndex: number,
  tutorialVersion: string,
  completed: boolean
): void {
  const current = loadLearningState();
  const nextCompleted = completed
    ? Array.from(new Set([...current.completedSlugs, slug]))
    : current.completedSlugs;

  saveLearningState({
    ...current,
    completedSlugs: nextCompleted,
    tutorialProgress: {
      ...current.tutorialProgress,
      [slug]: {
        stepIndex: Math.max(0, stepIndex),
        completed,
        tutorialVersion,
        updatedAt: new Date().toISOString(),
      },
    },
  });
}

export function restartTutorialProgress(
  slug: string,
  tutorialVersion: string
): void {
  const current = loadLearningState();
  const nextProgress = { ...current.tutorialProgress };
  nextProgress[slug] = {
    stepIndex: 0,
    completed: false,
    tutorialVersion,
    updatedAt: new Date().toISOString(),
  };
  saveLearningState({
    ...current,
    completedSlugs: current.completedSlugs.filter((s) => s !== slug),
    tutorialProgress: nextProgress,
  });
}

export function toggleGuideBookmark(slug: string): boolean {
  const current = loadLearningState();
  const exists = current.bookmarkedSlugs.includes(slug);
  const nextBookmarks = exists
    ? current.bookmarkedSlugs.filter((s) => s !== slug)
    : [slug, ...current.bookmarkedSlugs];

  saveLearningState({
    ...current,
    bookmarkedSlugs: nextBookmarks,
  });
  return !exists;
}

export function recordRecentlyViewed(
  kind: "guide" | "blog",
  slug: string
): void {
  const current = loadLearningState();
  const filtered = current.recentlyViewed.filter(
    (item) => !(item.kind === kind && item.slug === slug)
  );
  const next = [
    { kind, slug, viewedAt: new Date().toISOString() },
    ...filtered,
  ].slice(0, 8);
  saveLearningState({
    ...current,
    recentlyViewed: next,
  });
}

export function resetLearningHistory(): void {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.removeItem(LEARNING_STORAGE_KEY);
    notifyLearningChanged();
  } catch {
    // Ignore storage removal errors
  }
}

export function useKnowledgeLearning() {
  const [state, setState] = useState<KnowledgeLearningState>(DEFAULT_STATE);
  const [hydrated, setHydrated] = useState(false);

  const sync = useCallback(() => {
    setState(loadLearningState());
    setHydrated(true);
  }, []);

  useEffect(() => {
    sync();
    window.addEventListener(LEARNING_EVENT, sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener(LEARNING_EVENT, sync);
      window.removeEventListener("storage", sync);
    };
  }, [sync]);

  return {
    state,
    hydrated,
    updateStep: updateTutorialStep,
    restartTutorial: restartTutorialProgress,
    toggleBookmark: toggleGuideBookmark,
    recordView: recordRecentlyViewed,
    resetHistory: resetLearningHistory,
  };
}
