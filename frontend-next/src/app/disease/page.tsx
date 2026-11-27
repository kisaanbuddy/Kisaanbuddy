import type { Metadata } from 'next';
import { Suspense } from 'react';
import DiseaseClient from './DiseaseClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/disease',
  title: 'Crop Leaf Disease Detection | फसल की बीमारी की पहचान',
  description:
    'Upload a photo of your crop leaf for instant pathogen diagnosis, ICAR-grounded organic remedies, and CIBRC treatment guidelines on KisaanBuddy.',
});

export default function DiseasePage() {
  const webAppSchema = {
    "@context": "https://schema.org",
    "@type": "WebApplication",
    "name": "KisaanBuddy AI Crop Leaf Disease Detector",
    "url": "https://www.kisaanbuddy.com/disease",
    "applicationCategory": "BusinessApplication",
    "operatingSystem": "All",
    "browserRequirements": "Requires JavaScript. Requires HTML5. Requires camera access.",
    "description": "AI-powered Crop Disease Detection Tool. Upload or capture photos of damaged crop leaves to instantly diagnose plant pathogens and receive remedy options."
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
        <DiseaseClient />
      </Suspense>
    </div>
  );
}
