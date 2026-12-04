"use client";
import Link from "next/link";
import { useEffect, useState, useCallback } from "react";
import { Bell, Bookmark, Trash2, Check } from "lucide-react";
import { useAuth } from "@/lib/auth";
import { WatchItem, MarketNotification, mandiRequest, money, dateLabel, safeSource } from "@/lib/digital-mandi";

export function MarketWatchlist({ text, browse }: { text: (en: string, hi: string) => string; browse: (item: WatchItem) => void }) {
  const { user, ready } = useAuth(); const [items, setItems] = useState<WatchItem[]>([]), [notifications, setNotifications] = useState<MarketNotification[]>([]);
  const [enabled, setEnabled] = useState(true), [error, setError] = useState(""), [loading, setLoading] = useState(true), [busy, setBusy] = useState(false);
  const load = useCallback(async () => {
    if (!user) return; setError("");
    try { const [w, n] = await Promise.all([mandiRequest<{ items: WatchItem[]; notifications_enabled: boolean }>("preferences/watchlist"), mandiRequest<{ items: MarketNotification[] }>("preferences/notifications")]); setItems(w.items); setEnabled(w.notifications_enabled); setNotifications(n.items); }
    catch (e) { setError((e as Error).message); } finally { setLoading(false); }
  }, [user]);
  useEffect(() => { void load(); if (!user) return; const interval = setInterval(() => void load(), 60000); return () => clearInterval(interval); }, [load, user]);
  async function change(path: string, method: string, body?: unknown) { setBusy(true); setError(""); try { await mandiRequest(path, { method, body: body === undefined ? undefined : JSON.stringify(body) }); await load(); } catch (e) { setError((e as Error).message); } finally { setBusy(false); } }
  if (!ready) return <section className="dm-section dm-empty" role="status"><Bookmark /><h2>{text("Checking your sign-in", "आपका साइन इन जाँच रहे हैं")}</h2><p>{text("Your saved markets will appear after the account service responds. You can keep browsing prices while it connects.", "खाता सेवा का जवाब आने पर आपकी सेव मंडियाँ दिखेंगी। इस दौरान आप मंडी भाव देख सकते हैं।")}</p></section>;
  if (!user) return <section className="dm-section dm-empty"><Bookmark /><h2>{text("Your markets, saved", "आपकी पसंदीदा मंडियाँ")}</h2><p>{text("Sign in to sync favourite crops, mandis and target-price alerts across devices.", "फसलें, मंडियाँ और लक्ष्य भाव अलर्ट सुरक्षित रखने के लिए साइन इन करें।")}</p><Link href="/login?next=%2Fmandi%3Fview%3Dwatchlist" className="dm-button dm-primary">{text("Sign in", "साइन इन")}</Link></section>;
  return <section className="dm-section"><div className="dm-section-heading"><h2>{text("Watchlist & price alerts", "वॉचलिस्ट और भाव अलर्ट")}</h2><button type="button" className="dm-button" onClick={() => void load()} disabled={busy}>{text("Refresh", "रिफ्रेश")}</button></div>
    <label className="dm-check"><input type="checkbox" checked={enabled} disabled={busy} onChange={e => void change("preferences/notifications/preferences", "PATCH", { enabled: e.target.checked })} />{text("In-app price notifications", "ऐप में भाव सूचनाएँ")}</label>
    <p className="dm-muted">{text("Targets use recent source-validated observations in ₹/quintal. Notifications appear here; no SMS or WhatsApp delivery is implied.", "लक्ष्य के लिए हाल के स्रोत-सत्यापित ₹/क्विंटल भाव उपयोग होते हैं। सूचनाएँ यहाँ दिखती हैं; SMS या WhatsApp भेजने का दावा नहीं है।")}</p>
    {error && <p role="alert" className="dm-error">{error}</p>}
    {loading ? <div className="dm-skeleton dm-chart" /> : !items.length ? <div className="dm-empty"><Bookmark /><p>{text("Save a crop or mandi to start your watchlist.", "शुरू करने के लिए कोई फसल या मंडी सेव करें।")}</p></div> : <div className="dm-watch-grid">{items.map(item => <WatchRow key={item.id} item={item} text={text} busy={busy} browse={browse} change={change} />)}</div>}
    <h3 className="dm-subheading"><Bell size={18} />{text("Notification inbox", "सूचनाएँ")}</h3>
    {!notifications.length ? <p className="dm-muted">{text("No target-price notifications yet.", "अभी कोई लक्ष्य भाव सूचना नहीं है।")}</p> : notifications.map(n => <article className="dm-notification" key={n.id}><div><strong>{n.commodity} · {n.variety} · {n.market_center}</strong><p>{money(n.modal_price)} / {text("quintal", "क्विंटल")} · {text("Target", "लक्ष्य")} {money(n.target_price)}</p><small>{text("Reported", "दर्ज तारीख")} {dateLabel(n.arrival_date)} · {safeSource(n.source_url) && <a href={safeSource(n.source_url)} target="_blank" rel="noopener noreferrer">{text("Source", "स्रोत")}</a>}</small></div>{!n.read_at ? <button className="dm-button" type="button" disabled={busy} onClick={() => void change(`preferences/notifications/${n.id}/read`, "POST")}><Check size={16} />{text("Mark read", "पढ़ लिया")}</button> : <span className="dm-muted">{text("Read", "पढ़ा गया")}</span>}</article>)}
  </section>;
}
function WatchRow({ item, text, busy, browse, change }: { item: WatchItem; text: (en: string, hi: string) => string; busy: boolean; browse: (item: WatchItem) => void; change: (path: string, method: string, body?: unknown) => Promise<void> }) {
  const [target, setTarget] = useState(item.target_price?.toString() || "");
  return <article className="dm-watch-card"><div className="dm-section-heading"><div><strong>{item.commodity || item.market_center}</strong><p className="dm-muted">{[item.variety, item.market_center, item.district, item.state].filter(Boolean).join(" · ")}</p></div><button type="button" className="dm-icon" disabled={busy} aria-label={`${text("Remove saved item", "सेव आइटम हटाएँ")} ${item.commodity || item.market_center}`} onClick={() => void change(`preferences/watchlist/${item.id}`, "DELETE")}><Trash2 size={18} /></button></div>
    <button type="button" className="dm-button" onClick={() => browse(item)}>{text("View prices", "भाव देखें")}</button>
    {item.commodity && item.variety ? <form onSubmit={e => { e.preventDefault(); void change(`preferences/watchlist/${item.id}`, "PATCH", { target_price: target === "" ? null : Number(target), alerts_enabled: true }); }}><label>{text("Target ₹ / quintal", "लक्ष्य ₹ / क्विंटल")}<input type="number" min="0.01" step="0.01" value={target} onChange={e => setTarget(e.target.value)} placeholder={text("No target set", "लक्ष्य नहीं चुना")} /></label><div className="dm-actions"><button type="submit" className="dm-button" disabled={busy}>{text("Save target", "लक्ष्य सेव करें")}</button><label className="dm-check"><input type="checkbox" checked={item.alerts_enabled} disabled={busy} onChange={e => void change(`preferences/watchlist/${item.id}`, "PATCH", { alerts_enabled: e.target.checked })} />{text("Alerts", "अलर्ट")}</label></div></form> : <p className="dm-muted">{text("Save an exact variety from a price card to set a target.", "लक्ष्य बनाने के लिए भाव कार्ड से निश्चित किस्म सेव करें।")}</p>}
  </article>;
}
