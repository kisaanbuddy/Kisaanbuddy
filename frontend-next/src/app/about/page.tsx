import type { Metadata } from 'next';
import { AboutClient } from './AboutClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/about',
  title: 'About KisaanBuddy — Authentic Agritech for Indian Farms',
  description:
    'Learn how KisaanBuddy builds Reality-First agricultural tools, live AGMARKNET mandi rates, crop diagnostics, and vernacular weather intelligence in India.',
});

export default function AboutPage() {
  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://www.kisaanbuddy.com';

  const organizationSchema = {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: 'KisaanBuddy',
    url: siteUrl,
    logo: `${siteUrl}/logo.png`,
    description:
      'AI-powered smart agriculture platform designed to empower Indian farmers with intelligent crop diagnostics, live mandi rates, weather alerts, and soil nutrition advisories.',
    founder: [
      {
        '@type': 'Person',
        name: 'Aditya Ishwar',
        jobTitle: 'Founder & Head of Product',
      },
      {
        '@type': 'Person',
        name: 'Utkarsh Sinha',
        jobTitle: 'Co-Founder & Head of Operations',
      },
      {
        '@type': 'Person',
        name: 'Yash Singh',
        jobTitle: 'Co-Founder & Head of Technology',
      },
    ],
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(organizationSchema) }}
      />
      <AboutClient />
    </>
  );
}
