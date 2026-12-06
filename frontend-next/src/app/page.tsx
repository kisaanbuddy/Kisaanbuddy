import type { Metadata } from 'next';
import { WorldClassHomePage } from '@/components/home/WorldClassHomePage';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/',
  title: 'KisaanBuddy — AI Farming, Mandi Prices & Agri Platform India',
  description:
    'AI crop disease diagnosis, live APMC mandi prices, contextual farm weather alerts, soil health cards, and verified agri services for Indian farmers on KisaanBuddy.',
  ogTitle: 'KisaanBuddy — AI Farming, Mandi Prices & Agri Platform India',
  ogDescription:
    'AI crop disease diagnosis, live APMC mandi prices, contextual farm weather alerts, soil health cards, and verified agri services for Indian farmers.',
});

export default function LandingPage() {
  return <WorldClassHomePage />;
}
