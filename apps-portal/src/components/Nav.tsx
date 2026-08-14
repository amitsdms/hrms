"use client";

import { useTranslations } from "next-intl";
import { usePathname } from "next/navigation";
import { HomeIcon, HistoryIcon, BanknoteIcon, UserIcon } from "./icons";

const links = [
	{ path: "", key: "home", Icon: HomeIcon },
	{ path: "/leave/history", key: "leave", Icon: HistoryIcon, section: "/leave" },
	{ path: "/payslips", key: "payslips", Icon: BanknoteIcon, section: "/payslips" },
	{ path: "/profile", key: "profile", Icon: UserIcon, section: "/profile" },
];

function useNav() {
	const t = useTranslations("nav");
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";
	const rest = pathname.slice(locale.length + 1) || "/";
	const isActive = (l: (typeof links)[number]) =>
		l.section ? rest.startsWith(l.section) : rest === "/";
	return { t, locale, isActive };
}

/* Desktop: inline links in the top bar */
export function DesktopNav() {
	const { t, locale, isActive } = useNav();
	return (
		<nav className="hidden items-center gap-1 md:flex" aria-label="Main">
			{links.map((l) => (
				<a
					key={l.key}
					href={`/${locale}${l.path}`}
					aria-current={isActive(l) ? "page" : undefined}
					className={`rounded-full px-4 py-2 text-[15px] font-semibold transition-colors ${
						isActive(l)
							? "bg-primary/10 text-primary"
							: "text-on-surface-secondary hover:bg-surface-2 hover:text-on-surface"
					}`}
				>
					{t(l.key)}
				</a>
			))}
		</nav>
	);
}

/* Phones: fixed bottom tab bar — always-visible wayfinding for first-time users */
export function BottomNav() {
	const { t, locale, isActive } = useNav();
	return (
		<nav
			className="fixed inset-x-0 bottom-0 z-20 border-t border-divider bg-surface pb-[env(safe-area-inset-bottom)] md:hidden"
			aria-label="Main"
		>
			<div className="mx-auto flex max-w-md">
				{links.map((l) => {
					const active = isActive(l);
					return (
						<a
							key={l.key}
							href={`/${locale}${l.path}`}
							aria-current={active ? "page" : undefined}
							className={`flex min-h-[56px] flex-1 flex-col items-center justify-center gap-0.5 text-xs font-semibold ${
								active ? "text-primary" : "text-on-surface-secondary"
							}`}
						>
							<l.Icon className="h-6 w-6" strokeWidth={active ? 2.4 : 2} />
							{t(l.key)}
							<span
								className={`h-1 w-1 rounded-full ${active ? "bg-accent" : "bg-transparent"}`}
							/>
						</a>
					);
				})}
			</div>
		</nav>
	);
}
