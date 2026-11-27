import type { Metadata } from 'next';
import { EditorialPolicyClient } from './EditorialPolicyClient';
import { buildPublicMetadata } from '@/lib/seo';

export const metadata: Metadata = buildPublicMetadata({
  path: '/editorial-policy',
  title: 'Editorial & Data Sources Policy | KisaanBuddy',
  description:
    'Explore KisaanBuddy Reality-First editorial policy: verified agricultural data provenance, reference catalog separation, and correction standards.',
});

export default function EditorialPolicyPage() {
  return <EditorialPolicyClient />;
}
