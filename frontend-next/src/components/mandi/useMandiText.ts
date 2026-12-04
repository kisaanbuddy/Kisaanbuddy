"use client";
import { useCallback, useEffect, useState } from "react";
import { useLanguage } from "@/lib/language";
import phrases from "./mandi-phrases.json";
export function useMandiText() {
  const { lang, translateDynamicBatch } = useLanguage();
  const [translated, setTranslated] = useState<Record<string,string>>({});
  useEffect(() => {
    let active=true; setTranslated({});
    if (lang === "en" || lang === "hi" || lang === "hi_en") return;
    (async () => {
      const results: Record<string,string> = {};
      for (let i=0;i<phrases.length;i+=25) {
        if (!active) return;
        const batch=phrases.slice(i,i+25);
        try { const output=await translateDynamicBatch(batch);batch.forEach((p,j)=>{ if(output[j]) results[p]=output[j]; }); if(active)setTranslated({...results}); } catch { /* Preserve readable English when translation is unavailable. */ }
      }
    })();
    return ()=>{active=false;};
    // Language service functions are recreated by the existing provider.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  },[lang]);
  const text=useCallback((en:string,hi:string)=>lang === "hi" || lang === "hi_en" ? hi : translated[en] || en,[lang,translated]);
  return {text,lang};
}
