import type { Metadata } from 'next';
import { TermsClient } from './TermsClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/terms',
  title: 'Terms & Conditions — Marketplace & Platform | KisaanBuddy',
  description:
    'Official Terms and Conditions for KisaanBuddy covering platform governance, agricultural marketplace rules, reality-first standards, and user duties.',
});

export default function TermsPage() {
  return <TermsClient />;
}
