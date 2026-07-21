/** @type {import('tailwindcss').Config} */
module.exports = {
	darkMode: ["class", '[data-theme="dark"]'],
	content: ["./src/**/*.{js,ts,jsx,tsx}"],
	theme: {
		extend: {
			colors: {
				bg: "var(--bg)",
				surface: "var(--surface)",
				"on-surface": "var(--on-surface)",
				"on-surface-secondary": "var(--on-surface-secondary)",
				divider: "var(--divider)",
				primary: "var(--primary)",
				"primary-hover": "var(--primary-hover)",
				error: "var(--error)",
				success: "var(--success)",
				warning: "var(--warning)",
				info: "var(--info)",
			},
			borderRadius: {
				card: "8px",
			},
		},
	},
	plugins: [],
};
