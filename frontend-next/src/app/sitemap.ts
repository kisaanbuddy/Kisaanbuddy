import { MetadataRoute } from 'next';
import { canonicalUrl } from '@/lib/seo';
import { FEATURE_GUIDES, getPublishedArticles } from '@/lib/knowledge-hub';

export default function sitemap(): MetadataRoute.Sitemap {
  const learnPages = [
    { url: '/learn', changeScore: 0.9, changefreq: 'weekly' as const },
    { url: '/learn/getting-started', changeScore: 0.8, changefreq: 'weekly' as const },
    { url: '/learn/guides', changeScore: 0.8, changefreq: 'weekly' as const },
    { url: '/learn/faq', changeScore: 0.8, changefreq: 'weekly' as const },
    { url: '/learn/blogs', changeScore: 0.8, changefreq: 'weekly' as const },
    ...FEATURE_GUIDES.map((g) => ({
      url: `/learn/guides/${g.slug}`,
      changeScore: 0.7,
      changefreq: 'weekly' as const,
    })),
    ...getPublishedArticles().map((a) => ({
      url: `/learn/blogs/${a.slug}`,
      changeScore: 0.7,
      changefreq: 'monthly' as const,
    })),
  ];

  const pages = [
    { url: '', changeScore: 1.0, changefreq: 'daily' as const },
    ...learnPages,
    { url: '/mandi', changeScore: 0.9, changefreq: 'daily' as const },
    { url: '/marketplace', changeScore: 0.8, changefreq: 'daily' as const },
    { url: '/worker-connect', changeScore: 0.8, changefreq: 'daily' as const },
    { url: '/disease', changeScore: 0.8, changefreq: 'weekly' as const },
    { url: '/soil-health', changeScore: 0.8, changefreq: 'weekly' as const },
    { url: '/schemes', changeScore: 0.8, changefreq: 'weekly' as const },
    { url: '/crop-predictor', changeScore: 0.7, changefreq: 'weekly' as const },
    { url: '/chatbot', changeScore: 0.7, changefreq: 'weekly' as const },
    { url: '/khet-diary', changeScore: 0.7, changefreq: 'weekly' as const },
    { url: '/features', changeScore: 0.6, changefreq: 'monthly' as const },
    { url: '/about', changeScore: 0.6, changefreq: 'monthly' as const },
    { url: '/founders', changeScore: 0.5, changefreq: 'monthly' as const },
    { url: '/impact', changeScore: 0.5, changefreq: 'monthly' as const },
    { url: '/contact', changeScore: 0.5, changefreq: 'monthly' as const },
    { url: '/privacy', changeScore: 0.3, changefreq: 'monthly' as const },
    { url: '/terms', changeScore: 0.3, changefreq: 'monthly' as const },
    { url: '/disclaimer', changeScore: 0.3, changefreq: 'monthly' as const },
    { url: '/cookie-policy', changeScore: 0.3, changefreq: 'monthly' as const },
    { url: '/editorial-policy', changeScore: 0.3, changefreq: 'monthly' as const },
  ];

  return pages.map((page) => ({
    url: canonicalUrl(page.url || '/'),
    lastModified: new Date(),
    changeFrequency: page.changefreq,
    priority: page.changeScore,
  }));
}
