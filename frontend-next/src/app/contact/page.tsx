import type { Metadata } from 'next';
import { ContactClient } from './ContactClient';
import { buildPublicMetadata, CANONICAL_ORIGIN } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/contact',
  title: 'Contact KisaanBuddy — Farmer Support & Inquiries',
  description:
    'Get in touch with the KisaanBuddy team for farmer support, data corrections, or agricultural partnerships via email or our contact form.',
});

export default function ContactPage() {
  const siteUrl = CANONICAL_ORIGIN;
  
  const contactPageSchema = {
    '@context': 'https://schema.org',
    '@type': 'ContactPage',
    'name': 'Contact KisaanBuddy',
    'url': `${siteUrl}/contact`,
    'description': 'Contact page for KisaanBuddy with co-founders emails, support details, and inquiry form.',
    'contactPoint': {
      '@type': 'ContactPoint',
      'email': 'info@kisaanbuddy.com',
      'contactType': 'customer support',
      'availableLanguage': ['English', 'Hindi', 'Kannada']
    }
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(contactPageSchema) }}
      />
      <ContactClient />
    </>
  );
}
