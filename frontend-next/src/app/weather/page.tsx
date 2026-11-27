import type { Metadata } from 'next';
import { Suspense } from 'react';
import WeatherClient from './WeatherClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/weather',
  title: 'Farm Weather Forecast & Spray Advisory | KisaanBuddy',
  description:
    'Get hyper-local farm weather forecasts, rain alerts, humidity, wind speeds, and crop spraying advisories across India on KisaanBuddy.',
});

export default function WeatherPage() {
  const webAppSchema = {
    "@context": "https://schema.org",
    "@type": "WebApplication",
    "name": "KisaanBuddy Farm Weather Forecast",
    "url": "https://www.kisaanbuddy.com/weather",
    "applicationCategory": "BusinessApplication",
    "operatingSystem": "All",
    "browserRequirements": "Requires JavaScript. Requires HTML5. Requires location access.",
    "description": "Hyper-local Farm Weather Forecasting Tool. Get real-time agricultural weather forecasts, humidity, wind speed, and tailored spray advisories."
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
        <WeatherClient />
      </Suspense>
    </div>
  );
}
