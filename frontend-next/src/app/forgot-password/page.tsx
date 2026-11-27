import type { Metadata } from 'next';
import ForgotPasswordClient from './ForgotPasswordClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/forgot-password',
  title: 'Forgot Password | KisaanBuddy',
  description: 'Reset your KisaanBuddy account password securely.',
});

export default function ForgotPasswordPage() {
  return <ForgotPasswordClient />;
}
