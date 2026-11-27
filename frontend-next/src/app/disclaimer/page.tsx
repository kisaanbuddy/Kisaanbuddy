import type { Metadata } from 'next';
import { DisclaimerClient } from './DisclaimerClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/disclaimer',
  title: 'Legal & Agricultural Disclaimer | KisaanBuddy',
  description:
    'Review KisaanBuddy agricultural and legal disclaimer for AI crop diagnosis, mandi rates, weather advisories, and independent non-governmental status.',
});

export default function DisclaimerPage() {
  return <DisclaimerClient />;
}
