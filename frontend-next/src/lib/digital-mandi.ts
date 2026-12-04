import { fetchWithAuth } from "./auth";

export interface MarketObservation {
  id: number; name: string; variety: string | null; mandi: string; district: string; state: string;
  category: string; unit: string; min_price: number; max_price: number; modal_price: number;
  arrival_date: string; arrival_tonnes?: number | null; arrival_quantity?: number | null; arrival_unit?: string;
  source_name?: string; source_url?: string; data_retrieval_timestamp?: string; retrieved_at?: string;
  is_stale?: boolean; change_percent?: number | null; previous_date?: string | null;
  distance_km?: number | null; latitude?: number | null; longitude?: number | null;
}
export interface Facets { commodities: string[]; varieties: string[]; states: string[]; districts: string[]; markets: string[]; categories: string[] }
export interface PricePage { crops: MarketObservation[]; total: number; page: number; limit: number; facets?: Facets; latest_reported_date?: string; latest_retrieved_at?: string; availability?: string; source?: string }
export interface HistoryPoint { date: string; modal_price: number; min_price: number; max_price: number; arrival_tonnes?: number | null }
export interface PriceHistory { observations: HistoryPoint[]; available_intervals: number[]; available: boolean; source_url?: string; latest_reported_date?: string }
export interface MarketLocation { market_center: string; market?: string; name?: string; state: string; district: string; latitude?: number | null; longitude?: number | null; distance_km?: number | null; address?: string | null; contact_phone?: string | null; source_url?: string; commodities?: string[]; latest_reported_date?: string }
export interface WatchItem { id: number; kind: "crop" | "mandi"; commodity?: string; variety?: string | null; state?: string; district?: string; market_center?: string; target_price: number | null; alerts_enabled: boolean }
export interface MarketNotification { id: number; commodity: string; variety?: string; market_center: string; state: string; district: string; modal_price: number; target_price: number; arrival_date: string; source_url?: string; read_at: string | null; created_at: string }
export const EMPTY_FACETS: Facets = { commodities: [], varieties: [], states: [], districts: [], markets: [], categories: [] };
export async function mandiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetchWithAuth(`/api/mandi/${path}`, { ...options, cache: "no-store" });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : response.status === 401 ? "Please sign in to save your preferences." : "Unable to complete the request. Please retry.");
  return data as T;
}
export function queryString(values: Record<string, string | number | undefined | null>) {
  const params = new URLSearchParams();
  Object.entries(values).forEach(([key, value]) => { if (value !== undefined && value !== null && value !== "") params.set(key, String(value)); });
  return params.toString();
}
export function seriesQuery(row: MarketObservation) {
  return { commodity: row.name, variety: row.variety || "", state: row.state, district: row.district, market: row.mandi };
}
export function money(value: number | null | undefined) { return value != null && Number.isFinite(value) ? `₹${value.toLocaleString("en-IN", { maximumFractionDigits: 2 })}` : "—"; }
export function dateLabel(value?: string | null) { if (!value) return "—"; const d = new Date(value.length === 10 ? `${value}T00:00:00` : value); return Number.isNaN(d.getTime()) ? "—" : d.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }); }
export function safeSource(url?: string | null) { try { return url && new URL(url).protocol === "https:" ? url : undefined; } catch { return undefined; } }
export function equivalent(a: MarketObservation, b: MarketObservation) {
  const norm = (v: string | null) => (v || "").trim().toLowerCase();
  return Boolean(norm(a.name) && norm(a.variety) && norm(b.variety) && norm(a.unit)) && norm(a.name) === norm(b.name) && norm(a.variety) === norm(b.variety) && norm(a.unit) === norm(b.unit);
}
export interface SellingInputs { quantity: number; rate: number; transport: number; loading: number; commission: number; other: number }
export function sellingEstimate(input: SellingInputs) {
  if (Object.values(input).some(v => !Number.isFinite(v) || v < 0) || input.quantity <= 0 || input.rate <= 0) return null;
  const gross = input.quantity * input.rate;
  const expenses = input.transport + input.loading + input.commission + input.other;
  if (![gross, expenses, gross - expenses].every(Number.isFinite)) return null;
  return { gross, expenses, net: gross - expenses };
}
