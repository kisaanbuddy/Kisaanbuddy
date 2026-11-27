import type { Metadata } from 'next';
import CropsClient from './CropsClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/crops',
  title: 'My Field Plots & Crops | KisaanBuddy',
  description: 'Manage your personal farm field plots, sowing dates, and crop growth progress.',
});

export default function CropsPage() {
  return <CropsClient />;
}
