"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { Lang } from "@/lib/language";

export type SpeechState = "idle" | "playing" | "paused" | "unsupported" | "unavailable";

const LANG_BCP47: Record<string, string> = {
  en: "en-IN",
  hi: "hi-IN",
  kn: "kn-IN",
  ta: "ta-IN",
  te: "te-IN",
  ml: "ml-IN",
  mr: "mr-IN",
  bn: "bn-IN",
  pa: "pa-IN",
  gu: "gu-IN",
  hi_en: "en-IN",
};

/**
 * Accessible browser speechSynthesis hook for Knowledge Hub guides & articles.
 * Never autoplays; gracefully reports unavailable voices or unsupported browsers.
 */
export function useReadAloud(text: string, lang: Lang | string) {
  const [speechState, setSpeechState] = useState<SpeechState>("idle");
  const [voiceMessage, setVoiceMessage] = useState<string | null>(null);
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);

  const stop = useCallback(() => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    try {
      window.speechSynthesis.cancel();
    } catch {
      // Ignore synthesis cancel failures
    }
    utteranceRef.current = null;
    setSpeechState("idle");
  }, []);

  useEffect(() => {
    return () => {
      stop();
    };
  }, [stop, text, lang]);

  const play = useCallback(() => {
    if (
      typeof window === "undefined" ||
      !("speechSynthesis" in window) ||
      typeof SpeechSynthesisUtterance === "undefined"
    ) {
      setSpeechState("unsupported");
      setVoiceMessage(
        lang === "hi"
          ? "इस ब्राउज़र में पढ़कर सुनाने की सुविधा उपलब्ध नहीं है।"
          : "Read-aloud is not supported in this browser."
      );
      return;
    }

    const cleanText = text.trim();
    if (!cleanText) return;

    const targetBcp = LANG_BCP47[lang] || "en-IN";
    const voices = window.speechSynthesis.getVoices();
    const langPrefix = targetBcp.split("-")[0].toLowerCase();
    const matchingVoice = voices.find((v) =>
      v.lang.toLowerCase().startsWith(langPrefix)
    );

    if (voices.length > 0 && !matchingVoice && lang !== "en") {
      setVoiceMessage(
        lang === "hi"
          ? "इस डिवाइस पर चुनी हुई भाषा की आवाज उपलब्ध नहीं है; डिफ़ॉल्ट आवाज का प्रयास किया जा रहा है।"
          : "A native voice for this language is not installed on this device; attempting system default voice."
      );
    } else {
      setVoiceMessage(null);
    }

    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(cleanText);
      utterance.lang = targetBcp;
      if (matchingVoice) {
        utterance.voice = matchingVoice;
      }
      utterance.rate = 0.95;

      utterance.onend = () => {
        setSpeechState("idle");
        utteranceRef.current = null;
      };
      utterance.onerror = () => {
        setSpeechState("unavailable");
        setVoiceMessage(
          lang === "hi"
            ? "इस डिवाइस पर आवाज चलाने में समस्या आई।"
            : "Audio voice playback could not start on this device."
        );
        utteranceRef.current = null;
      };

      utteranceRef.current = utterance;
      window.speechSynthesis.speak(utterance);
      setSpeechState("playing");
    } catch {
      setSpeechState("unavailable");
      setVoiceMessage(
        lang === "hi"
          ? "आवाज सुविधा अभी उपलब्ध नहीं है।"
          : "Speech synthesis is currently unavailable."
      );
    }
  }, [lang, text]);

  const pause = useCallback(() => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    if (speechState === "playing") {
      window.speechSynthesis.pause();
      setSpeechState("paused");
    }
  }, [speechState]);

  const resume = useCallback(() => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    if (speechState === "paused") {
      window.speechSynthesis.resume();
      setSpeechState("playing");
    }
  }, [speechState]);

  return {
    speechState,
    voiceMessage,
    play,
    pause,
    resume,
    stop,
  };
}
