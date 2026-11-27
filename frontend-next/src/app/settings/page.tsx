import type { Metadata } from 'next';
import SettingsClient from './SettingsClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/settings',
  title: 'Account & Farm Settings | KisaanBuddy',
  description: 'Manage your KisaanBuddy account preferences, language settings, and farm data export.',
});

export default function SettingsPage() {
  return <SettingsClient />;
}
