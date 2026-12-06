"use client";
import { useEffect, useMemo, useState } from "react";
import { LineChart, Line, CartesianGrid, Tooltip, XAxis, YAxis, ResponsiveContainer } from "recharts";
import { MarketObservation, PriceHistory, mandiRequest, queryString, seriesQuery, dateLabel, money } from "@/lib/digital-mandi";

export function MarketHistory({ row, text }: { row: MarketObservation; text: (en: string, hi: string) => string }) {
  const [data, setData] = useState<PriceHistory | null>(null), [error, setError] = useState("");
  const [range, setRange] = useState(30), [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController(); setData(null); setError("");
    mandiRequest<PriceHistory>(`historical-prices?${queryString({ ...seriesQuery(row), days: 365 })}`, { signal: controller.signal })
      .then(d => { setData(d); setRange(d.available_intervals?.includes(30) ? 30 : d.available_intervals?.[0] || 365); })
      .catch(e => { if (!controller.signal.aborted) setError(e.message); });
    return () => controller.abort();
  }, [row, retry]);
  const points = useMemo(() => {
    const points = data?.observations || []; const latest = points.at(-1)?.date;
    if (!latest) return [];
    const cutoff = Date.parse(latest) - (range - 1) * 86400000;
    return points.filter(p => Date.parse(p.date) >= cutoff);
  }, [data, range]);
  return <section className="dm-section"><div className="dm-section-heading"><h2>{text("Price history", "भाव का इतिहास")}</h2><div className="dm-range">{(data?.available_intervals || []).map(days => <button type="button" key={days} className={days === range ? "active" : ""} aria-pressed={days === range} onClick={() => setRange(days)}>{days === 365 ? text("1 Year", "1 वर्ष") : `${days} ${text("Days", "दिन")}`}</button>)}</div></div>
    <p className="dm-muted">{row.name} · {row.variety || "—"} · {row.mandi} · {text("₹ / quintal. Periods end at the latest reported observation; missing dates are not filled.", "₹ / क्विंटल। अवधि नवीनतम दर्ज भाव पर समाप्त होती है; अनुपलब्ध तारीखें नहीं भरी गई हैं।")}</p>
    {error ? <div role="alert" className="dm-empty"><p>{error}</p><button type="button" className="dm-button" onClick={() => setRetry(n => n + 1)}>{text("Retry history", "दोबारा लोड करें")}</button></div> : !data ? <div className="dm-skeleton dm-chart" aria-label="Loading history" /> : points.length < 2 ? <div className="dm-empty"><h3>{text("Not enough history for a trend", "रुझान के लिए पर्याप्त इतिहास नहीं")}</h3><p>{text("At least two dated observations for this exact crop, variety and market are needed.", "इस फसल, किस्म और मंडी के कम से कम दो तारीख वाले भाव चाहिए।")}</p></div> : <div className="dm-chart" role="img" aria-label={`${text("Modal price history", "मोडल भाव इतिहास")}: ${row.name}, ${row.mandi}`}><ResponsiveContainer width="100%" height="100%"><LineChart data={points} margin={{ top: 18, right: 12, left: 0, bottom: 5 }}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="date" tickFormatter={v => dateLabel(v).replace(/ \d{4}$/, "")} minTickGap={30} /><YAxis width={65} domain={["auto", "auto"]} tickFormatter={v => `₹${v}`} /><Tooltip labelFormatter={v => dateLabel(String(v))} formatter={v => [money(Number(v)), text("Modal price", "मोडल भाव")]} /><Line type="linear" dataKey="modal_price" stroke="#087f5b" strokeWidth={2.5} dot={{ r: 3 }} isAnimationActive={false} /></LineChart></ResponsiveContainer></div>}
    {points.length > 0 && <details className="dm-history-table"><summary>{text("View dated observations", "तारीख अनुसार भाव देखें")}</summary><div className="dm-table-scroll"><table><thead><tr><th>{text("Date", "तारीख")}</th><th>{text("Minimum", "न्यूनतम")}</th><th>{text("Modal", "मोडल")}</th><th>{text("Maximum", "अधिकतम")}</th></tr></thead><tbody>{points.slice().reverse().map(p => <tr key={p.date}><td>{dateLabel(p.date)}</td><td>{money(p.min_price)}</td><td>{money(p.modal_price)}</td><td>{money(p.max_price)}</td></tr>)}</tbody></table></div></details>}
  </section>;
}
