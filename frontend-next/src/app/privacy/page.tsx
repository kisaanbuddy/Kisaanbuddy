import type { Metadata } from 'next';
import { PrivacyClient } from './PrivacyClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/privacy',
  title: 'Privacy Policy & Farmer Data Protection | KisaanBuddy',
  description:
    'Read KisaanBuddy Privacy Policy on farm data, crop photos, voice inputs, location privacy, DPDP Act alignment, and Google AdSense disclosures.',
});

export default function PrivacyPolicyPage() {
  return <PrivacyClient />;
}
