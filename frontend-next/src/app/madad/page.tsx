import type { Metadata } from 'next';
import { TaskHub } from '@/components/farmer/TaskHub';
import { buildPublicMetadata, CANONICAL_ORIGIN } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/madad',
  title: 'Madad Hub — Farm Labour, Machinery & Schemes | KisaanBuddy',
  description:
    'Find agricultural workers, rent or compare tractors and farm equipment, and check government subsidy schemes in one Madad support hub.',
});

export default function MadadPage() {
  const collectionSchema = {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: 'KisaanBuddy Madad (Help & Services) Hub',
    url: `${CANONICAL_ORIGIN}/madad`,
    description:
      'Agricultural support hub connecting Indian farmers to verified farm labour, tractor and machinery rentals, custom hiring services, and government schemes.',
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(collectionSchema) }}
      />
      <TaskHub kind="madad" />
    </>
  );
}
