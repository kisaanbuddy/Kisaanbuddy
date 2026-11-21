import type { Metadata } from 'next';
import { WorldClassHomePage } from '@/components/home/WorldClassHomePage';

export const metadata: Metadata = {
  title: 'KisaanBuddy — Smarter Farming Starts Here. | Indian Agriculture Platform',
  description:
    'Get crop advice, weather updates and mandi prices – all in one place. Your trusted farming companion.',
  alternates: {
    canonical: '/',
  },
  openGraph: {
    title: 'KisaanBuddy — Smarter Farming Starts Here.',
    description:
      'Get crop advice, weather updates and mandi prices – all in one place. Your trusted farming companion.',
    url: '/',
    type: 'website',
  },
};

export default function LandingPage() {
  return <WorldClassHomePage />;
}
