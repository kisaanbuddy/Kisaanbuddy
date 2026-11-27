import type { Metadata } from 'next';
import { TaskHub } from '@/components/farmer/TaskHub';
import { buildPublicMetadata, CANONICAL_ORIGIN } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/fasal',
  title: 'Fasal Hub — Crop Care, Weather & Soil Tools | KisaanBuddy',
  description:
    'Access crop disease diagnosis, hyper-local weather alerts, crop suitability advice, soil health cards, and Khet Diary tools in one Fasal hub.',
});

export default function FasalPage() {
  const collectionSchema = {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: 'KisaanBuddy Fasal (Crop Care) Hub',
    url: `${CANONICAL_ORIGIN}/fasal`,
    description:
      'Central crop care hub linking Indian farmers to AI disease detection, weather forecasts, crop prediction, soil health advisories, and farm record-keeping.',
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(collectionSchema) }}
      />
      <TaskHub kind="fasal" />
    </>
  );
}
