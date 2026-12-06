import type { Metadata } from 'next';
import { Suspense } from 'react';
import WorkerConnectClient from './WorkerConnectClient';
import { Users, Briefcase, ShieldCheck, IndianRupee, HeartHandshake, CheckCircle2 } from 'lucide-react';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/worker-connect',
  title: 'AgriLabour — Farm Workers & Labour | कृषि मजदूर | KisaanBuddy',
  description:
    'Hire agricultural workers, harvesting teams, and tractor operators near you or post farm jobs directly on KisaanBuddy AgriLabour with zero commission.',
});

export default function WorkerConnectPage() {
  const webAppSchema = {
    '@context': 'https://schema.org',
    '@type': 'WebApplication',
    name: 'KisaanBuddy AgriLabour Worker Connect',
    url: 'https://www.kisaanbuddy.com/worker-connect',
    applicationCategory: 'BusinessApplication',
    operatingSystem: 'All',
    browserRequirements: 'Requires JavaScript. Requires HTML5.',
    description:
      'Multilingual Agricultural Employment & Labor Exchange. Connects farm owners with verified agricultural workers, harvesting gangs, and tractor operators across Indian rural districts.',
    provider: {
      '@type': 'Organization',
      name: 'KisaanBuddy',
      url: 'https://www.kisaanbuddy.com',
    },
  };

  const faqSchema = {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: [
      {
        '@type': 'Question',
        name: 'Is there any commission or middleman fee on AgriLabour Worker Connect?',
        acceptedAnswer: {
          '@type': 'Answer',
          text: 'No. KisaanBuddy charges 0% commission. Farm owners and agricultural laborers communicate and negotiate daily wage terms directly with complete transparency.',
        },
      },
      {
        '@type': 'Question',
        name: 'How is worker and farmer phone number privacy protected?',
        acceptedAnswer: {
          '@type': 'Answer',
          text: 'Personal mobile numbers remain hidden on public profiles. Contact details are securely revealed only when both parties mutually accept a contact or job application request.',
        },
      },
      {
        '@type': 'Question',
        name: 'What farm operations are covered under Worker Connect?',
        acceptedAnswer: {
          '@type': 'Answer',
          text: 'The platform covers Paddy transplanting, Wheat harvesting, Sugarcane cutting, Cotton picking, Tractor tillage and laser leveling, Drone/HTP spraying, and general farm maintenance.',
        },
      },
    ],
  };

  return (
    <div className="space-y-10">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(webAppSchema) }}
      />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(faqSchema) }}
      />

      {/* Crawlable Semantic Overview (sr-only so interactive tool is first) */}
      <section className="sr-only">
        <h1>AgriLabour: Verified Farm Labor Network & Rural Employment Directory</h1>
        <p>
          KisaanBuddy AgriLabour directly links farm owners with skilled daily wage laborers, tractor operators, and harvesting crews without commission or middleman fees.
        </p>
      </section>

      {/* Interactive Agricultural Labor Marketplace Tabs & Listings */}
      <Suspense
        fallback={
          <div className="min-h-[400px] flex items-center justify-center">
            <div className="h-8 w-8 animate-spin rounded-full border-2 border-emerald-600 border-t-transparent" />
          </div>
        }
      >
        <WorkerConnectClient />
      </Suspense>
    </div>
  );
}
