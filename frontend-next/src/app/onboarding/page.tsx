import type { Metadata } from 'next';
import OnboardingClient from './OnboardingClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/onboarding',
  title: 'Farm Profile Setup | KisaanBuddy',
  description: 'Guided onboarding for configuring your KisaanBuddy language, location, and primary crop.',
});

export default function OnboardingPage() {
  return <OnboardingClient />;
}
