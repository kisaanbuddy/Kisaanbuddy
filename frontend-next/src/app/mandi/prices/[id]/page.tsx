import { Suspense } from "react";
import MarketDetail from "@/components/mandi/MarketDetail";
export const metadata = { title: "Crop market observation | KisaanBuddy", description: "Dated wholesale prices, comparable markets and reported price history." };
export default function Page({ params }: { params: { id: string } }) { return <Suspense fallback={<p>Loading market details…</p>}><MarketDetail id={params.id} /></Suspense>; }
