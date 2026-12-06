/** @type {import('next').NextConfig} */
const nextConfig = {
  compress: true,
  images: {
    formats: ['image/avif', 'image/webp'],
    remotePatterns: [
      { protocol: 'https', hostname: 'images.unsplash.com' },
      { protocol: 'https', hostname: 'plus.unsplash.com' },
      { protocol: 'https', hostname: 'cdn.shopify.com' },
      { protocol: 'https', hostname: 'machinepoint.in' },
    ],
  },
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
          {
            key: 'Content-Security-Policy',
            value: "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://pagead2.googlesyndication.com https://adservice.google.com https://tpc.googlesyndication.com https://googleads.g.doubleclick.net https://www.googletagservices.com https://va.vercel-scripts.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob: https://images.unsplash.com https://plus.unsplash.com https://cdn.shopify.com https://*.shopify.com https://machinepoint.in https://*.machinepoint.in https://pagead2.googlesyndication.com https://googleads.g.doubleclick.net https://tpc.googlesyndication.com https://*.tile.openstreetmap.org https://server.arcgisonline.com https://services.arcgisonline.com https://planetarycomputer.microsoft.com; connect-src 'self' https://pagead2.googlesyndication.com https://ep1.adtrafficquality.google https://*.adtrafficquality.google https://googleads.g.doubleclick.net https://krishiai-api.onrender.com https://api.bigdatacloud.net https://nominatim.openstreetmap.org https://planetarycomputer.microsoft.com https://archive-api.open-meteo.com; frame-src 'self' https://googleads.g.doubleclick.net https://pagead2.googlesyndication.com https://tpc.googlesyndication.com;"
          }
        ]
      }
    ];
  },
  async redirects() {
    return [
      {
        source: '/:path*',
        has: [{ type: 'host', value: 'kisaanbuddy.com' }],
        destination: 'https://www.kisaanbuddy.com/:path*',
        permanent: true,
      },
      {
        source: '/chat',
        destination: '/chatbot',
        permanent: true,
      },
      {
        source: '/chat/:path*',
        destination: '/chatbot',
        permanent: true,
      },
      {
        source: '/crop-doctor',
        destination: '/disease',
        permanent: true,
      },
      {
        source: '/iot',
        destination: '/soil-monitor',
        permanent: true,
      },
    ];
  },
  async rewrites() {
    const backendUrl =
      process.env.NEXT_PUBLIC_API_URL ||
      (process.env.NODE_ENV === 'production'
        ? 'https://krishiai-api.onrender.com'
        : 'http://127.0.0.1:8000')
    return [
      // Auth
      {
        source: '/api/auth/:path*/',
        destination: `${backendUrl}/api/auth/:path*/`
      },
      {
        source: '/api/auth/:path*',
        destination: `${backendUrl}/api/auth/:path*`
      },
      // Owner portal and published CMS content
      {
        source: '/api/admin/:path*',
        destination: `${backendUrl}/api/admin/:path*`
      },
      // Farmer Feedback & Reviews
      {
        source: '/api/feedback/:path*/',
        destination: `${backendUrl}/api/feedback/:path*/`
      },
      {
        source: '/api/feedback/:path*',
        destination: `${backendUrl}/api/feedback/:path*`
      },
      {
        source: '/api/content/:path*',
        destination: `${backendUrl}/api/content/:path*`
      },
      {
        source: '/api/media/:path*',
        destination: `${backendUrl}/api/media/:path*`
      },
      // Weather
      {
        source: '/api/weather/:path*/',
        destination: `${backendUrl}/api/weather/:path*/`
      },
      {
        source: '/api/weather/:path*',
        destination: `${backendUrl}/api/weather/:path*`
      },
      // ML
      {
        source: '/api/ml/:path*/',
        destination: `${backendUrl}/api/ml/:path*/`
      },
      {
        source: '/api/ml/:path*',
        destination: `${backendUrl}/api/ml/:path*`
      },
      // Chat
      {
        source: '/api/chat/:path*/',
        destination: `${backendUrl}/api/chat/:path*/`
      },
      {
        source: '/api/chat/:path*',
        destination: `${backendUrl}/api/chat/:path*`
      },
      // Sensor
      {
        source: '/api/sensor/:path*/',
        destination: `${backendUrl}/api/sensor/:path*/`
      },
      {
        source: '/api/sensor/:path*',
        destination: `${backendUrl}/api/sensor/:path*`
      },
      // Farmer Profile & Fields
      {
        source: '/api/farmer/:path*/',
        destination: `${backendUrl}/api/farmer/:path*/`
      },
      {
        source: '/api/farmer/:path*',
        destination: `${backendUrl}/api/farmer/:path*`
      },
      // Disease
      {
        source: '/api/disease/:path*/',
        destination: `${backendUrl}/api/disease/:path*/`
      },
      {
        source: '/api/disease/:path*',
        destination: `${backendUrl}/api/disease/:path*`
      },
      // Satellite Intelligence
      {
        source: '/api/satellite/:path*/',
        destination: `${backendUrl}/api/satellite/:path*/`
      },
      {
        source: '/api/satellite/:path*',
        destination: `${backendUrl}/api/satellite/:path*`
      },
      // Sarvam AI
      {
        source: '/api/sarvam/:path*/',
        destination: `${backendUrl}/api/sarvam/:path*/`
      },
      {
        source: '/api/sarvam/:path*',
        destination: `${backendUrl}/api/sarvam/:path*`
      },
      // IndicTrans2 & Unified Translation Engine
      {
        source: '/api/translate/:path*/',
        destination: `${backendUrl}/api/translate/:path*/`
      },
      {
        source: '/api/translate/:path*',
        destination: `${backendUrl}/api/translate/:path*`
      },
      {
        source: '/api/translate',
        destination: `${backendUrl}/api/translate`
      },
      // Voice Operating System
      {
        source: '/api/voice/:path*/',
        destination: `${backendUrl}/api/voice/:path*/`
      },
      {
        source: '/api/voice/:path*',
        destination: `${backendUrl}/api/voice/:path*`
      }
    ]
  }
}

export default nextConfig
