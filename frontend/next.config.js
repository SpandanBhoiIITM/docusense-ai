/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  eslint: {
    // Linting is run separately in CI (see .github/workflows) — not blocking
    // local `next build` keeps the docker build fast and focused on type/
    // compile errors, which are the failures that actually break the app.
    ignoreDuringBuilds: true,
  },
};

module.exports = nextConfig;
