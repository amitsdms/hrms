/** @type {import('tailwindcss').Config} */
module.exports = {
	darkMode: ["class", '[data-theme="dark"]'],
	content: ["./src/**/*.{js,ts,jsx,tsx}"],
	theme: {
		extend: {
			colors: {
				bg: "var(--bg)",
				surface: "var(--surface)",
				"surface-2": "var(--surface-2)",
				"on-surface": "var(--on-surface)",
				"on-surface-secondary": "var(--on-surface-secondary)",
				divider: "var(--divider)",
				primary: "var(--primary)",
				"primary-hover": "var(--primary-hover)",
				"on-primary": "var(--on-primary)",
				accent: "var(--accent)",
				error: "var(--error)",
				success: "var(--success)",
				warning: "var(--warning)",
				info: "var(--info)",
			},
			fontFamily: {
				sans: ["var(--font-body)", "Noto Sans Devanagari", "sans-serif"],
				display: ["var(--font-display)", "Noto Sans Devanagari", "sans-serif"],
			},
			borderRadius: {
				card: "14px",
			},
			boxShadow: {
				card: "0 1px 2px rgb(16 26 34 / 0.04), 0 10px 28px -14px rgb(16 26 34 / 0.12)",
			},
		},
	},
	plugins: [],
};
