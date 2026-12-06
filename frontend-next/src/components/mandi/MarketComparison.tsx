"use client";
import { useState } from "react";
import { ArrowRight, Calculator, X } from "lucide-react";
import { MarketObservation, SellingInputs, sellingEstimate, money, dateLabel } from "@/lib/digital-mandi";

export function MarketComparison({ rows, remove, text }: { rows: MarketObservation[]; remove: (id: number) => void; text: (en: string, hi: string) => string }) {
  const [quantity, setQuantity] = useState("20");
  const [costs, setCosts] = useState<Record<number, Partial<Record<keyof SellingInputs, string>>>>({});
  const fields = [["rate", "Expected price / quintal", "अनुमानित भाव / क्विंटल"], ["transport", "Transport total", "कुल परिवहन"], ["loading", "Loading & unloading", "लोडिंग व उतराई"], ["commission", "Market charges total", "कुल मंडी शुल्क"], ["other", "Other expenses", "अन्य खर्च"]] as const;
  const values = (row: MarketObservation): SellingInputs => ({ quantity: Number(quantity), rate: Number(costs[row.id]?.rate ?? row.modal_price), transport: Number(costs[row.id]?.transport ?? 0), loading: Number(costs[row.id]?.loading ?? 0), commission: Number(costs[row.id]?.commission ?? 0), other: Number(costs[row.id]?.other ?? 0) });
  const results = rows.map(row => ({ row, result: sellingEstimate(values(row)) }));
  const max = Math.max(...results.map(r => r.result?.net ?? -Infinity));
  const mixedDates = new Set(rows.map(row => row.arrival_date)).size > 1;
  return <section className="dm-section" aria-labelledby="comparison-title">
    <div className="dm-section-heading"><div><span className="dm-eyebrow">{text("SELLING PLANNER", "बिक्री योजना")}</span><h2 id="comparison-title">{text("Compare what you take home", "खर्च के बाद मिलने वाली राशि की तुलना")}</h2></div><Calculator size={24} /></div>
    <p className="dm-muted">{text("Compare the same crop, variety and unit. Every cost is your editable estimate; zero means no cost has been entered. Reported prices are not purchase offers.", "एक ही फसल, किस्म और इकाई की तुलना करें। हर खर्च आपका संपादन योग्य अनुमान है; शून्य का अर्थ खर्च दर्ज नहीं है। मंडी भाव खरीद प्रस्ताव नहीं है।")}</p>
    <label className="dm-quantity">{text("Quantity (quintals)", "मात्रा (क्विंटल)")}<input aria-label={text("Quantity in quintals", "मात्रा क्विंटल में")} type="number" min="0.01" step="0.01" value={quantity} onChange={e => setQuantity(e.target.value)} /></label>
    {mixedDates && <p className="dm-warning" role="status">{text("These prices were reported on different dates. The highest estimate does not mean the best price available today. Confirm current prices before choosing a mandi.", "ये भाव अलग-अलग तारीखों पर दर्ज हुए हैं। सबसे अधिक अनुमान का अर्थ आज का सबसे अच्छा उपलब्ध भाव नहीं है। मंडी चुनने से पहले वर्तमान भाव की पुष्टि करें।")}</p>}
    {!rows.length ? <div className="dm-empty"><Calculator /><h3>{text("Choose markets to compare", "तुलना के लिए मंडियाँ चुनें")}</h3><p>{text("Use Compare on a price card. Add up to four markets for the same crop and variety.", "भाव कार्ड पर तुलना चुनें। एक ही फसल और किस्म की चार मंडियाँ जोड़ सकते हैं।")}</p></div> : <div className="dm-compare-grid">{results.map(({ row, result }) => <article className={`dm-compare-card ${rows.length > 1 && result?.net === max ? "dm-best" : ""}`} key={row.id}>
      <div className="dm-section-heading"><h3>{row.mandi}</h3><button type="button" className="dm-icon" aria-label={`${text("Remove", "हटाएँ")} ${row.mandi}`} onClick={() => remove(row.id)}><X size={18} /></button></div>
      <p>{row.name} · {row.variety || text("Variety unavailable", "किस्म उपलब्ध नहीं")}</p><p className="dm-muted">{row.district}, {row.state}</p>
      <div className="dm-reference"><span>{text("Reported modal", "दर्ज मोडल भाव")} <b>{money(row.modal_price)}</b></span><span>{text("Min / max", "न्यूनतम / अधिकतम")} {money(row.min_price)} / {money(row.max_price)}</span><span>{dateLabel(row.arrival_date)} · {row.distance_km == null ? text("Distance unavailable", "दूरी उपलब्ध नहीं") : `${row.distance_km.toFixed(1)} km`}</span></div>
      {fields.map(([key, en, hi]) => <label key={key}>{text(en, hi)} (₹)<input type="number" min="0" step="0.01" value={costs[row.id]?.[key] ?? (key === "rate" ? String(row.modal_price) : "0")} onChange={e => setCosts(c => ({ ...c, [row.id]: { ...c[row.id], [key]: e.target.value } }))} /></label>)}
      {result ? <div className="dm-net"><span>{text("Estimated gross", "अनुमानित सकल राशि")}<b>{money(result.gross)}</b></span><span>{text("Total expenses", "कुल खर्च")}<b>{money(result.expenses)}</b></span><div><span>{text("Estimated net earnings", "अनुमानित शुद्ध कमाई")}</span><strong>{money(result.net)}</strong></div>{rows.length > 1 && result.net === max && <small><ArrowRight size={14} />{text("Highest estimate with your inputs", "आपके इनपुट के अनुसार सबसे अधिक अनुमान")}</small>}</div> : <p role="alert">{text("Enter a positive quantity and price, and non-negative costs.", "मात्रा और भाव शून्य से अधिक तथा खर्च शून्य या अधिक दर्ज करें।")}</p>}
      {row.is_stale && <p className="dm-warning">{text("Older observation. Confirm the selling price locally.", "पुराना भाव। बिक्री भाव मंडी में पुष्टि करें।")}</p>}
    </article>)}</div>}
  </section>;
}
