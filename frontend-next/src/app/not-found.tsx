import Link from "next/link";
import { Home, Leaf, TrendingUp, CloudSun, Mail } from "lucide-react";

export default function NotFound() {
  return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center text-center px-4 py-12">
      <span className="text-6xl font-black text-emerald-600 mb-2">404</span>
      <h1 className="text-2xl font-bold text-foreground mb-2">Page Not Found</h1>
      <p className="text-sm text-muted-foreground max-w-md mb-6">
        The agricultural advisory or tool page you are looking for does not exist or has been relocated.
      </p>
      <div className="flex flex-wrap items-center justify-center gap-3">
        <Link
          href="/"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-medium text-sm transition-colors shadow-sm"
        >
          <Home className="w-4 h-4" />
          Return to Home
        </Link>
        <Link
          href="/disease"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-border bg-card hover:bg-muted text-foreground font-medium text-sm transition-colors"
        >
          <Leaf className="w-4 h-4 text-emerald-600" />
          Crop Doctor
        </Link>
        <Link
          href="/mandi"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-border bg-card hover:bg-muted text-foreground font-medium text-sm transition-colors"
        >
          <TrendingUp className="w-4 h-4 text-emerald-600" />
          Mandi Prices
        </Link>
        <Link
          href="/weather"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-border bg-card hover:bg-muted text-foreground font-medium text-sm transition-colors"
        >
          <CloudSun className="w-4 h-4 text-emerald-600" />
          Farm Weather
        </Link>
        <Link
          href="/contact"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-border bg-card hover:bg-muted text-foreground font-medium text-sm transition-colors"
        >
          <Mail className="w-4 h-4 text-emerald-600" />
          Contact Us
        </Link>
      </div>
    </div>
  );
}
