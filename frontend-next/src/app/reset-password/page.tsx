import type { Metadata } from 'next';
import { Suspense } from 'react';
import ResetPasswordClient from './ResetPasswordClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/reset-password',
  title: 'Reset Password | KisaanBuddy',
  description: 'Set a new password for your KisaanBuddy account.',
});

export default function ResetPasswordPage() {
  return (
    <Suspense fallback={<div className="min-h-[50vh] flex items-center justify-center" />}>
      <ResetPasswordClient />
    </Suspense>
  );
}
