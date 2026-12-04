import type { Metadata } from 'next';
import { Suspense } from 'react';
import MandiClient from './MandiClient';

export const metadata: Metadata = {
  title: 'Digital Mandi — Reported Market Prices | मंडी भाव',
  description: 'Explore dated AGMARKNET observations, compare equivalent crop varieties, estimate selling costs and save price alerts.',
  alternates: {
    canonical: 'https://www.kisaanbuddy.com/mandi',
  },
  openGraph: {
    title: 'Digital Mandi — Reported Market Prices | मंडी भाव',
    description: 'Explore dated AGMARKNET observations, compare equivalent crop varieties, estimate selling costs and save price alerts.',
    url: 'https://www.kisaanbuddy.com/mandi',
    type: 'website',
  },
};

export default function MandiPage() {
  const webAppSchema = {
    "@context": "https://schema.org",
    "@type": "WebApplication",
    "name": "KisaanBuddy Digital Mandi",
    "url": "https://www.kisaanbuddy.com/mandi",
    "applicationCategory": "BusinessApplication",
    "operatingSystem": "All",
    "browserRequirements": "Requires JavaScript. Requires HTML5.",
    "description": "Reported agricultural market observations with source dates, comparisons and farmer-entered selling estimates."
  };

  return (
    <div className="space-y-6">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(webAppSchema) }}
      />
      <Suspense fallback={
        <div className="min-h-[400px] flex items-center justify-center">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      }>
        <MandiClient />
      </Suspense>
    </div>
  );
}
