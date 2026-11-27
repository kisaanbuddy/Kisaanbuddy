import type { Metadata } from 'next';
import ReportsClient from './ReportsClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/reports',
  title: 'Farm Reports & Analytics | KisaanBuddy',
  description: 'Private farm expense, yield, and agronomic summary reports for your account.',
});

export default function ReportsPage() {
  return <ReportsClient />;
}
