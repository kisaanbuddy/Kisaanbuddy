import { proxyMandi } from "@/lib/mandi-proxy";
export const dynamic = "force-dynamic";
export function GET(request: Request) { return proxyMandi(request, "historical-prices"); }
