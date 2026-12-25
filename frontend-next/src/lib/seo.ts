import type { Metadata } from 'next';

export const CANONICAL_ORIGIN = 'https://www.kisaanbuddy.com';

/**
 * Returns a normalized canonical URL on the preferred HTTPS + www production host.
 * Strips query strings, fragments, and trailing slashes (except root).
 */
export function canonicalUrl(path: string = '/'): string {
  const cleanPath = path.split('?')[0].split('#')[0].replace(/\/+$/, '');
  if (!cleanPath || cleanPath === '/') {
    return CANONICAL_ORIGIN;
  }
  const withLeadingSlash = cleanPath.startsWith('/') ? cleanPath : `/${cleanPath}`;
  return `${CANONICAL_ORIGIN}${withLeadingSlash}`;
}

interface PublicMetadataOptions {
  path: string;
  title: string;
  description: string;
  ogTitle?: string;
  ogDescription?: string;
  keywords?: string[];
}

/**
 * Builds consistent SEO metadata for indexable public pages.
 */
export function buildPublicMetadata({
  path,
  title,
  description,
  ogTitle,
  ogDescription,
  keywords,
}: PublicMetadataOptions): Metadata {
  const url = canonicalUrl(path);
  const resolvedOgTitle = ogTitle || title;
  const resolvedOgDesc = ogDescription || description;

  return {
    title,
    description,
    ...(keywords ? { keywords } : {}),
    robots: {
      index: true,
      follow: true,
    },
    alternates: {
      canonical: url,
    },
    openGraph: {
      title: resolvedOgTitle,
      description: resolvedOgDesc,
      url,
      type: 'website',
      siteName: 'KisaanBuddy',
      images: [
        {
          url: '/logo.png',
          width: 1200,
          height: 630,
          alt: resolvedOgTitle,
        },
      ],
    },
    twitter: {
      card: 'summary_large_image',
      title: resolvedOgTitle,
      description: resolvedOgDesc,
      images: ['/logo.png'],
    },
  };
}

interface NoIndexMetadataOptions {
  path: string;
  title: string;
  description: string;
  follow?: boolean;
}

/**
 * Builds consistent metadata for private, authenticated, or transactional pages
 * that must be excluded from search engine indexing without misleading homepage canonicals.
 */
export function buildNoIndexMetadata({
  path,
  title,
  description,
  follow = false,
}: NoIndexMetadataOptions): Metadata {
  const url = canonicalUrl(path);

  return {
    title,
    description,
    robots: {
      index: false,
      follow,
      nocache: true,
      googleBot: {
        index: false,
        follow,
        noimageindex: true,
      },
    },
    alternates: {
      canonical: url,
    },
  };
}
