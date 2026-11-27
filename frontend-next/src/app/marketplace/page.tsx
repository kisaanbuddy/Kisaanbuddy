import type { Metadata } from 'next';
import { Suspense } from 'react';
import MarketplaceClient from './MarketplaceClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/marketplace',
  title: 'Krishi Marketplace — Farm Equipment & Produce | किसान बाज़ार',
  description:
    'Connect with verified agricultural buyers, trade harvest produce, and compare authentic tractor and farm machinery models across India on KisaanBuddy.',
});

export default function MarketplacePage() {
  const marketplaceSchema = {
    '@context': 'https://schema.org',
    '@type': 'CollectionPage',
    name: 'KisaanBuddy Krishi Marketplace',
    url: 'https://www.kisaanbuddy.com/marketplace',
    description:
      'Multilingual Indian agricultural marketplace connecting farmers directly with institutional commodity buyers, custom hiring centers, and tractor dealerships.',
    provider: {
      '@type': 'Organization',
      name: 'KisaanBuddy',
      url: 'https://www.kisaanbuddy.com',
    },
    about: [
      { '@type': 'Thing', name: 'Farm Equipment Rental and Sale' },
      { '@type': 'Thing', name: 'Direct Farm Produce Trading' },
      { '@type': 'Thing', name: 'Verified Agricultural Buyers' },
    ],
  };

  return (
    <div className="space-y-8">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(marketplaceSchema) }}
      />

      {/* Crawlable Semantic SEO Overview Header */}
      <section className="sr-only">
        <h1>KisaanBuddy Agricultural Marketplace & Farm Machinery Hub</h1>
        <p>
          Welcome to KisaanBuddy Marketplace — a dedicated digital trading platform for Indian agriculture. 
          Our marketplace provides three core services for kisan brothers across all Indian states:
        </p>
        <h2>1. Verified Institutional Buyers & Direct Produce Trading</h2>
        <p>
          Sell wheat, paddy, pulses, mustard, soybeans, onions, and fresh vegetables directly to verified millers, exporters, and wholesale buyers at competitive mandi-benchmarked prices with transparent payments.
        </p>
        <h2>2. Farm Machinery & Tractor Hiring (Custom Hiring Centers)</h2>
        <p>
          Browse, rent, or buy verified agricultural machinery including Mahindra, Swaraj, John Deere, and Sonalika tractors, combine harvesters, laser levellers, rotavators, seed drills, and power sprayers with local availability.
        </p>
        <h2>3. Farm Inputs & Equipment Specifications</h2>
        <p>
          Inspect technical HP ratings, PTO specifications, implement compatibilities, and manufacturer warranty information verified under official agricultural engineering benchmarks.
        </p>
      </section>

      <Suspense
        fallback={
          <div className="min-h-[450px] flex flex-col items-center justify-center gap-3">
            <div className="h-9 w-9 animate-spin rounded-full border-3 border-emerald-600 border-t-transparent" />
            <span className="text-xs text-muted-foreground font-medium">Loading Krishi Marketplace...</span>
          </div>
        }
      >
        <MarketplaceClient />
      </Suspense>
    </div>
  );
}
