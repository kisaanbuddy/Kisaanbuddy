import { NextResponse } from "next/server";

/** One server-side source of truth. Never replace an empty/error response with prices. */
export async function proxyMandi(request: Request, path: string) {
  const base = process.env.BACKEND_API_URL || process.env.NEXT_PUBLIC_API_URL ||
    (process.env.NODE_ENV === "production" ? "https://krishiai-api.onrender.com" : "http://127.0.0.1:8000");
  const url = new URL(request.url);
  if (!/^[a-zA-Z0-9/_-]+$/.test(path)) return NextResponse.json({ detail: "Invalid route" }, { status: 400 });
  // Protect cookie-authenticated mutations against cross-origin form submissions.
  if (!["GET", "HEAD"].includes(request.method)) {
    const origin = request.headers.get("origin");
    if (origin && origin !== url.origin) return NextResponse.json({ detail: "Origin not allowed" }, { status: 403 });
  }
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 20000);
  try {
    const headers = new Headers({ "Content-Type": "application/json" });
    for (const name of ["cookie", "authorization", "x-csrf-token", "origin", "referer", "sec-fetch-site"]) {
      const value = request.headers.get(name); if (value) headers.set(name, value);
    }
    const response = await fetch(`${base.replace(/\/$/, "")}/api/mandi/${path}${url.search}`, {
      method: request.method, headers, cache: "no-store", signal: controller.signal,
      body: ["GET", "HEAD"].includes(request.method) ? undefined : await request.text(),
    });
    const content = await response.text();
    return new NextResponse(content || null, { status: response.status,
      headers: { "Content-Type": response.headers.get("content-type") || "application/json", "Cache-Control": "private, no-store" } });
  } catch {
    return NextResponse.json({ detail: "Market service is unavailable. Please retry. No substitute prices are shown." }, { status: 503 });
  } finally { clearTimeout(timer); }
}
