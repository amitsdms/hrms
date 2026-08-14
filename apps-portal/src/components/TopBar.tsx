"use client";

import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import ThemeToggle from "./ThemeToggle";
import LocaleToggle from "./LocaleToggle";
import { DesktopNav, BottomNav } from "./Nav";
import { SealIcon, LogOutIcon } from "./icons";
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
		<>
			<header className="sticky top-0 z-10 border-b border-divider bg-surface/95 backdrop-blur">
				<div className="mx-auto flex max-w-4xl items-center justify-between gap-3 px-4 py-2.5">
					<a href={`/${locale}`} className="flex min-w-0 items-center gap-2.5">
						<span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-primary text-on-primary">
							<SealIcon className="h-6 w-6" strokeWidth={1.8} />
						</span>
						<span className="truncate font-display text-[17px] font-semibold leading-tight text-on-surface">
							{t("appName")}
						</span>
					</a>
					<DesktopNav />
					<div className="flex shrink-0 items-center gap-1.5">
						<LocaleToggle />
						<ThemeToggle />
						<button
							onClick={handleLogout}
							aria-label={t("logout")}
							title={t("logout")}
							className="flex h-11 w-11 items-center justify-center rounded-xl text-on-surface-secondary hover:bg-surface-2 hover:text-error"
						>
							<LogOutIcon className="h-5 w-5" />
						</button>
					</div>
				</div>
			</header>
			<BottomNav />
		</>
	);
}
