"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { applyTheme, initTheme, Theme } from "@/lib/theme";

export default function ThemeToggle() {
	const t = useTranslations("theme");
	const [theme, setTheme] = useState<Theme>("light");

	useEffect(() => {
		setTheme(initTheme());
	}, []);

	function toggle() {
		const next: Theme = theme === "light" ? "dark" : "light";
		setTheme(next);
		applyTheme(next);
	}

	return (
		<button
			onClick={toggle}
			aria-label={theme === "light" ? t("dark") : t("light")}
			className="flex h-11 w-11 items-center justify-center rounded-card border border-divider text-on-surface hover:bg-surface focus:outline-none focus:ring-2 focus:ring-primary"
		>
			{theme === "light" ? (
				<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
					<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79Z" />
				</svg>
			) : (
				<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
					<circle cx="12" cy="12" r="5" />
					<path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42" />
				</svg>
			)}
		</button>
	);
}
