import type { Metadata } from 'next';
import FoundersClient from './FoundersClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/founders',
  title: 'Meet the Founders | KisaanBuddy',
  description:
    'Meet the founders and engineering team behind KisaanBuddy, building practical, Reality-First agricultural technology for Indian farmers.',
});

export default function FoundersPage() {
  return <FoundersClient />;
}
