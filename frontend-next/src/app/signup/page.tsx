import type { Metadata } from 'next';
import SignupClient from './SignupClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/signup',
  title: 'Create Farmer Account | KisaanBuddy',
  description: 'Register for a KisaanBuddy farmer account using mobile OTP verification.',
  follow: true,
});

export default function SignupPage() {
  return <SignupClient />;
}
