export type Theme = "light" | "dark";

const STORAGE_KEY = "municipal-hrms-theme";

export function getStoredTheme(): Theme | null {
	if (typeof window === "undefined") return null;
	return (localStorage.getItem(STORAGE_KEY) as Theme) || null;
}

export function applyTheme(theme: Theme) {
	document.documentElement.setAttribute("data-theme", theme);
	localStorage.setItem(STORAGE_KEY, theme);
}

export function initTheme() {
	const stored = getStoredTheme();
	if (stored) {
		applyTheme(stored);
		return stored;
	}
	const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
	const theme: Theme = prefersDark ? "dark" : "light";
	applyTheme(theme);
	return theme;
}
