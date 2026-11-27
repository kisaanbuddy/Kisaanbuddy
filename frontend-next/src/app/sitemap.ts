import { MetadataRoute } from 'next';
import { canonicalUrl } from '@/lib/seo';

export default function sitemap(): MetadataRoute.Sitemap {
  const pages = [
    { path: '/', priority: 1.0, changeFrequency: 'daily' as const },
    { path: '/weather', priority: 0.9, changeFrequency: 'daily' as const },
    { path: '/mandi', priority: 0.9, changeFrequency: 'daily' as const },
    { path: '/marketplace', priority: 0.8, changeFrequency: 'daily' as const },
    { path: '/worker-connect', priority: 0.8, changeFrequency: 'daily' as const },
    { path: '/disease', priority: 0.8, changeFrequency: 'weekly' as const },
    { path: '/soil-health', priority: 0.8, changeFrequency: 'weekly' as const },
    { path: '/schemes', priority: 0.8, changeFrequency: 'weekly' as const },
    { path: '/crop-predictor', priority: 0.7, changeFrequency: 'weekly' as const },
    { path: '/chatbot', priority: 0.7, changeFrequency: 'weekly' as const },
    { path: '/khet-diary', priority: 0.7, changeFrequency: 'weekly' as const },
    { path: '/fasal', priority: 0.7, changeFrequency: 'weekly' as const },
    { path: '/madad', priority: 0.7, changeFrequency: 'weekly' as const },
    { path: '/satellite', priority: 0.7, changeFrequency: 'weekly' as const },
    { path: '/soil-monitor', priority: 0.6, changeFrequency: 'weekly' as const },
    { path: '/features', priority: 0.6, changeFrequency: 'monthly' as const },
    { path: '/about', priority: 0.6, changeFrequency: 'monthly' as const },
    { path: '/founders', priority: 0.5, changeFrequency: 'monthly' as const },
    { path: '/impact', priority: 0.5, changeFrequency: 'monthly' as const },
    { path: '/contact', priority: 0.5, changeFrequency: 'monthly' as const },
    { path: '/privacy', priority: 0.3, changeFrequency: 'monthly' as const },
    { path: '/terms', priority: 0.3, changeFrequency: 'monthly' as const },
    { path: '/disclaimer', priority: 0.3, changeFrequency: 'monthly' as const },
    { path: '/cookie-policy', priority: 0.3, changeFrequency: 'monthly' as const },
    { path: '/editorial-policy', priority: 0.3, changeFrequency: 'monthly' as const },
  ];

  return pages.map((page) => ({
    url: canonicalUrl(page.path),
    lastModified: new Date(),
    changeFrequency: page.changeFrequency,
    priority: page.priority,
  }));
}
