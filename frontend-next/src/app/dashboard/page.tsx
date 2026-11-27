import type { Metadata } from 'next';
import DashboardClient from './DashboardClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/dashboard',
  title: 'Farmer Dashboard | KisaanBuddy',
  description: 'Personal farmer dashboard with field overview, tasks, weather alerts, and soil insights.',
});

export default function DashboardPage() {
  return <DashboardClient />;
}
