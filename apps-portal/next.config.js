const createNextIntlPlugin = require("next-intl/plugin");

const withNextIntl = createNextIntlPlugin("./src/i18n/request.ts");

/** @type {import('next').NextConfig} */
const nextConfig = {
	async rewrites() {
		return [
			{
				source: "/frappe-api/:path*",
				destination: `${process.env.FRAPPE_URL || "http://localhost:8000"}/api/:path*`,
			},
		];
	},
};

module.exports = withNextIntl(nextConfig);
