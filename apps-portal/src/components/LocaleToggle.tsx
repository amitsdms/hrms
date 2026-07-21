"use client";

import { usePathname, useRouter } from "next/navigation";
import { useLocale } from "next-intl";

export default function LocaleToggle() {
	const locale = useLocale();
	const pathname = usePathname();
	const router = useRouter();

	function switchLocale() {
		const next = locale === "en" ? "mr" : "en";
		const segments = pathname.split("/");
		segments[1] = next;
		router.push(segments.join("/"));
	}

	return (
		<button
			onClick={switchLocale}
			aria-label="Switch language / भाषा बदला"
			className="flex h-11 items-center gap-1.5 rounded-card border border-divider px-3 text-sm font-medium text-on-surface hover:bg-surface focus:outline-none focus:ring-2 focus:ring-primary"
		>
			<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
				<circle cx="12" cy="12" r="10" />
				<path d="M2 12h20M12 2a15.3 15.3 0 0 1 0 20 15.3 15.3 0 0 1 0-20Z" />
			</svg>
			{locale === "en" ? "मराठी" : "EN"}
		</button>
	);
}
