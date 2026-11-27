import type { Metadata } from 'next';
import OrdersClient from './OrdersClient';
import { buildNoIndexMetadata } from '@/lib/seo';

export const metadata: Metadata = buildNoIndexMetadata({
  path: '/orders',
  title: 'My Orders & Cart | KisaanBuddy',
  description: 'Manage your agricultural marketplace cart and placed orders on KisaanBuddy.',
});

export default function OrdersPage() {
  return <OrdersClient />;
}
