import { MetadataRoute } from 'next';
import { CANONICAL_ORIGIN } from '@/lib/seo';

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: '*',
        allow: '/',
        // Only disallow JSON/backend API endpoints.
        // Private and auth pages are intentionally crawlable so Googlebot can observe
        // their noindex / X-Robots-Tag directives and drop them from search results.
        disallow: [
          '/api',
          '/api/*',
        ],
      },
    ],
    sitemap: `${CANONICAL_ORIGIN}/sitemap.xml`,
  };
}
