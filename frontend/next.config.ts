import type { NextConfig } from "next";

// Keep the object untyped to avoid mismatches with installed Next.js types
const nextConfig = {
  reactStrictMode: true,
  eslint: {
    ignoreDuringBuilds: false,
  },
};

export default nextConfig;