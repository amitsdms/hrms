"use client";

import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import ThemeToggle from "./ThemeToggle";
import LocaleToggle from "./LocaleToggle";
import { logout } from "@/lib/api";

export default function TopBar() {
	const t = useTranslations("common");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	async function handleLogout() {
		await logout();
		router.push(`/${locale}/login`);
	}

	return (
		<header className="sticky top-0 z-10 flex items-center justify-between border-b border-divider bg-bg px-4 py-3">
			<a href={`/${locale}`} className="text-base font-semibold text-on-surface">
				{t("appName")}
			</a>
			<div className="flex items-center gap-2">
				<LocaleToggle />
				<ThemeToggle />
				<button
					onClick={handleLogout}
					aria-label={t("logout")}
					className="flex h-11 items-center rounded-card border border-divider px-3 text-sm font-medium text-on-surface hover:bg-surface focus:outline-none focus:ring-2 focus:ring-primary"
				>
					{t("logout")}
				</button>
			</div>
		</header>
	);
}
