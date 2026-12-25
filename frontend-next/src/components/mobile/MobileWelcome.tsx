"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { X, ArrowRight, MessageCircle } from "lucide-react";
import { getWhatsAppBusinessUrl } from "@/components/announcement/AnnouncementPopup";
import { usePathname } from "next/navigation";
import { useLanguage } from "@/lib/language";
import { MOBILE_SERVICES } from "./MobileServiceDirectory";

import { SERVICE_PHOTOS } from "@/lib/service-photos";

function FeaturePhoto({ serviceKey }: { serviceKey: string }) {
  const [failed, setFailed] = useState(false);
  const photo = SERVICE_PHOTOS[serviceKey];
  if (!photo || failed) return null;
  // Bundled, attributed documentary photographs; no third-party image request.
  // eslint-disable-next-line @next/next/no-img-element
  return <img className="kb-welcome-photo" src={photo.src} alt="" width={500} height={280} loading="lazy" decoding="async" onError={() => setFailed(true)}/>;
}

export const MOBILE_WELCOME_KEY = "kisaanbuddy_mobile_services_seen_v3";
export const WELCOME_SERVICES = ["mandi", "workers", "marketplace"].map(key => MOBILE_SERVICES.find(service => service.key === key)!).filter(Boolean);
const FEATURE_COPY: Record<string, {hi: [string, string, string]; en: [string, string, string]}> = {
  mandi: { hi: ["मंडी भाव", "अपनी फसल और मंडी के भाव देखें।", "मंडी भाव देखें"], en: ["Mandi prices", "Explore prices for your crop and mandi.", "Explore mandi prices"] },
  workers: { hi: ["AgriLabour", "खेती के काम के लिए मजदूर खोजें या काम ढूँढें।", "AgriLabour खोलें"], en: ["AgriLabour", "Find farm workers or explore farm work.", "Explore AgriLabour"] },
  marketplace: { hi: ["Farmer Market", "फसल और कृषि उपकरणों की लिस्टिंग देखें।", "मार्केट खोलें"], en: ["Farmer Market", "Explore crop and farm equipment listings.", "Explore the market"] },
};
export const WELCOME_SERVICE_KEYS: string[] = WELCOME_SERVICES.map(service => service.key);
export function shouldShowWelcome(input: { ready: boolean; languageSelected: boolean; languageOpen: boolean; seen: boolean; pathname: string }) {
  return input.ready && input.languageSelected && !input.languageOpen && !input.seen && !/^\/(admin|login|signup|reset-password|learn)(?:\/|$)/.test(input.pathname);
}

function ServicesWelcome() {
  const { lang, isReady, isLanguageSelected, isLanguageModalOpen } = useLanguage();
  const pathname = usePathname() || "/";
  const dialog = useRef<HTMLDialogElement>(null);
  const seen = useRef(false);
  const hi = lang === "hi";
  useEffect(() => {
    let stored = false;
    try { stored = sessionStorage.getItem(MOBILE_WELCOME_KEY) === "true"; } catch { /* Per-mount ref still prevents repeat prompts. */ }
    if (!shouldShowWelcome({ready:isReady, languageSelected:isLanguageSelected, languageOpen:isLanguageModalOpen, seen:seen.current || stored, pathname})) return;
    const modal = dialog.current;
    if (!modal) return;
    const previous = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const oldOverflow = document.body.style.overflow;
    let opened = false;
    const restore = () => { if (!opened) return; document.body.style.overflow = oldOverflow; if (previous?.isConnected) previous.focus(); opened = false; };
    // Defer one task so Strict Mode's setup/cleanup probe cannot consume the welcome.
    const timer = window.setTimeout(() => {
      modal.showModal(); opened = true;
      document.body.style.overflow = "hidden";
      seen.current = true;
      try { sessionStorage.setItem(MOBILE_WELCOME_KEY,"true"); } catch { /* Storage is optional. */ }
    }, 0);
    modal.addEventListener("close",restore);
    return () => { window.clearTimeout(timer); modal.removeEventListener("close",restore); modal.close(); restore(); };
  }, [isReady,isLanguageSelected,isLanguageModalOpen,pathname]);
  const close = () => dialog.current?.close();
  return <dialog ref={dialog} className="kb-welcome-dialog" aria-labelledby="mobile-welcome-title" aria-describedby="mobile-welcome-description" onClick={e=>{if(e.target === e.currentTarget) close();}}>
    <div className="kb-welcome-heading"><div><p className="kb-eyebrow">KISAANBUDDY</p><h2 id="mobile-welcome-title">{hi ? "आज किस काम में मदद चाहिए?" : "What can we help with today?"}</h2></div><button type="button" autoFocus onClick={close} className="kb-icon-button" aria-label={hi ? "बंद करें" : "Close services"}><X size={22}/></button></div>
    <p id="mobile-welcome-description">{hi ? "मंडी भाव, खेती के लिए मजदूर और आपका अपना मार्केट।" : "Prices, people and a marketplace for your farm."}</p>
    <div className="kb-welcome-grid">{WELCOME_SERVICES.map((service,index)=>{
      const {key}=service; const Icon=service.icon; const [title, description, action] = FEATURE_COPY[key][hi ? "hi" : "en"];
      return <Link key={key} href={service.href} onClick={close} style={{animationDelay: `${index * 75}ms`}}>
        <FeaturePhoto serviceKey={key}/>
        <span className="kb-welcome-content"><span className="kb-welcome-label"><Icon size={22} aria-hidden="true"/><strong>{title}</strong></span>
        <span className="kb-welcome-description">{description}</span>
        <span className="kb-welcome-action">{action}<ArrowRight size={17} aria-hidden="true"/></span></span>
      </Link>;
    })}</div>
    <aside className="kb-welcome-whatsapp" aria-label="KisaanBuddy on WhatsApp">
      <MessageCircle size={30} aria-hidden="true"/>
      <div><strong>{hi ? "KisaanBuddy अब WhatsApp पर भी!" : "KisaanBuddy is also on WhatsApp!"}</strong><p>{hi ? "खेती से जुड़ा अपना सवाल WhatsApp पर भेजें।" : "Send your farming questions on WhatsApp."}</p></div>
      <a href={getWhatsAppBusinessUrl().url} target="_blank" rel="noopener noreferrer">{hi ? "WhatsApp पर बात करें" : "Chat on WhatsApp"}<ArrowRight size={18} aria-hidden="true"/></a>
    </aside>
    <details className="kb-welcome-credits"><summary>{hi ? "असली तस्वीरें · स्रोत और श्रेय" : "Real photographs · Sources & credits"}</summary>
      <p>{hi ? "तस्वीरें सेवाओं को समझाने के लिए हैं; इनमें दिख रहे लोग या मशीनें उपलब्ध लिस्टिंग नहीं हैं।" : "Photos illustrate services; the people and equipment shown are not available listings."}</p>
      <p>{hi ? "दिखाने के लिए आकार/फ्रेम बदला गया है। स्रोत जाँच: 29 नवंबर 2026।" : "Resized/framed for display. Sources reviewed: 29 November 2026."}</p>
      <ul>{Object.entries(SERVICE_PHOTOS).filter(([key]) => WELCOME_SERVICE_KEYS.includes(key)).map(([key, photo]) => <li key={key}><a href={photo.source} target="_blank" rel="noopener noreferrer">{photo.title}</a> — {photo.author} · <a href={photo.licenseUrl} target="_blank" rel="noopener noreferrer">{photo.license}</a></li>)}</ul>
    </details>
    <Link href="/features" className="kb-all-services" onClick={close}>{hi ? "सभी सेवाएँ देखें" : "View all services"}<ArrowRight size={18}/></Link>
    <button type="button" onClick={close} className="kb-welcome-later">{hi ? "बाद में · वेबसाइट देखें" : "Maybe later · Continue browsing"}</button>
  </dialog>;
}
/** Feature introduction on both mobile and desktop, without changing page layouts. */
export function ResponsiveWelcome() {
  return <ServicesWelcome/>;
}
