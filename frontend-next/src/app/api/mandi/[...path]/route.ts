import { proxyMandi } from "@/lib/mandi-proxy";
export const dynamic = "force-dynamic";
function handler(request: Request, { params }: { params: { path: string[] } }) {
  return proxyMandi(request, params.path.join("/"));
}
export { handler as GET, handler as POST, handler as PATCH, handler as DELETE };
