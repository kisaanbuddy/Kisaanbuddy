import type { Metadata } from 'next';
import { CookieClient } from './CookieClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/cookie-policy',
  title: 'Cookie Policy & Privacy Preferences | KisaanBuddy',
  description:
    'Cookie Policy for KisaanBuddy detailing essential session storage, language preferences, analytics telemetry, and Google AdSense advertising disclosures.',
});

export default function CookiePolicyPage() {
  return <CookieClient />;
}
