import type { Metadata } from 'next';
import LoginClient from './LoginClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/login',
  title: 'Farmer Login & Portal Access | KisaanBuddy',
  description: 'Secure mobile OTP and email verification portal for Indian farmers.',
  follow: true,
});

export default function LoginPage() {
  return <LoginClient />;
}
