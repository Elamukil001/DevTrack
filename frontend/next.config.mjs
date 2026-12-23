const api = (process.env.API_URL || process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");
const config = {
  allowedDevOrigins: ["127.0.0.1"],
  devIndicators: false,
  experimental: { cpus: 2 },
  async rewrites() {
    return [{ source: "/api/:path*", destination: api + "/:path*" }];
  },
};
export default config;
