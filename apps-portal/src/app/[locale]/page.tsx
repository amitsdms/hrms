"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import TopBar from "@/components/TopBar";
import Card from "@/components/Card";
import Button from "@/components/Button";
import { CalendarPlusIcon, BanknoteIcon, HistoryIcon, UserIcon, ChevronRightIcon } from "@/components/icons";
import { getDashboard, ApiError, Dashboard } from "@/lib/api";

// Marathi UI shows Devanagari numerals (०–९) per the design system.
const tag = (locale: string) => (locale === "mr" ? "mr-IN-u-nu-deva" : "en-IN");
const rupees = (locale: string, n: number) =>
	new Intl.NumberFormat(tag(locale), { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(n);
const num = (locale: string, n: number) => new Intl.NumberFormat(tag(locale)).format(n);
const monthOf = (locale: string, iso: string) =>
	new Intl.DateTimeFormat(tag(locale), { month: "long", year: "numeric" }).format(new Date(iso));

export default function DashboardPage() {
	const t = useTranslations("dashboard");
	const tc = useTranslations("common");
	const tl = useTranslations("leave");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	const [data, setData] = useState<Dashboard | null>(null);
	const [error, setError] = useState(false);
	const [today, setToday] = useState("");

	useEffect(() => {
		setToday(
			new Intl.DateTimeFormat(tag(locale), {
				weekday: "long",
				day: "numeric",
				month: "long",
				year: "numeric",
			}).format(new Date())
		);
		getDashboard()
			.then(setData)
			.catch((e) => {
				if (e instanceof ApiError && e.message === "SESSION_EXPIRED") {
					router.push(`/${locale}/login`);
				} else {
					setError(true);
				}
			});
	}, [locale, router]);

	const actions = [
		{ key: "applyLeave", path: "/leave/apply", Icon: CalendarPlusIcon, hero: true },
		{ key: "viewPayslips", path: "/payslips", Icon: BanknoteIcon },
		{ key: "leaveHistory", path: "/leave/history", Icon: HistoryIcon },
		{ key: "editProfile", path: "/profile", Icon: UserIcon },
	] as const;

	return (
		<div className="min-h-dvh bg-bg">
			<TopBar />
			<main className="mx-auto max-w-4xl px-4 py-6">
				{error && (
					<Card className="mb-4 border-error/40">
						<p className="font-medium text-error">{tc("retry")}</p>
						<Button variant="secondary" onClick={() => window.location.reload()} className="mt-3">
							{tc("retry")}
						</Button>
					</Card>
				)}

				{!data && !error && (
					<div className="flex flex-col gap-4" aria-busy="true">
						<div className="h-16 w-2/3 animate-pulse rounded-card bg-surface-2" />
						<div className="h-36 animate-pulse rounded-card bg-surface-2" />
						<div className="grid grid-cols-2 gap-4 md:grid-cols-4">
							{[0, 1, 2, 3].map((i) => (
								<div key={i} className="h-28 animate-pulse rounded-card bg-surface-2" />
							))}
						</div>
					</div>
				)}

				{data && (
					<>
						{/* Greeting */}
						<p className="text-sm font-medium text-on-surface-secondary">{today}</p>
						<h1 className="mt-0.5 font-display text-[1.75rem] font-bold leading-tight text-on-surface sm:text-3xl">
							{t("greeting", { name: data.employee_name_mr && locale === "mr" ? data.employee_name_mr : data.employee_name })}
						</h1>
						<div className="mt-2 h-1 w-14 rounded-full bg-accent" />

						{/* Pay + pending strip */}
						<div className="mt-6 grid gap-4 sm:grid-cols-3">
							<Card className="sm:col-span-2">
								<div className="flex items-center justify-between">
									<div>
										<p className="text-sm font-medium text-on-surface-secondary">
											{t("lastPayslip")}
											{data.last_payslip && (
												<span className="ml-2 text-on-surface-secondary/70">
													· {monthOf(locale, data.last_payslip.posting_date)}
												</span>
											)}
										</p>
										<p className="mt-1 font-display text-3xl font-bold text-primary">
											{data.last_payslip ? rupees(locale, data.last_payslip.net_pay) : "—"}
										</p>
									</div>
									<a
										href={`/${locale}/payslips`}
										aria-label={t("viewPayslips")}
										className="flex h-11 w-11 items-center justify-center rounded-full bg-primary/10 text-primary hover:bg-primary/20"
									>
										<ChevronRightIcon className="h-5 w-5" />
									</a>
								</div>
							</Card>
							<Card>
								<p className="text-sm font-medium text-on-surface-secondary">{t("pendingApprovals")}</p>
								<p
									className={`mt-1 font-display text-3xl font-bold ${
										data.pending_approvals > 0 ? "text-warning" : "text-on-surface"
									}`}
								>
									{num(locale, data.pending_approvals)}
								</p>
							</Card>
						</div>

						{/* Leave balances */}
						<h2 className="mt-8 font-display text-lg font-semibold text-on-surface">{t("leaveBalance")}</h2>
						<div className="mt-3 grid grid-cols-2 gap-4 md:grid-cols-4">
							{[...data.leave_balances]
								.sort((a, b) => b.available - a.available)
								.map((lb) => {
								const pct = lb.percent ?? (lb.max_allowed ? (lb.available / lb.max_allowed) * 100 : null);
								return (
									<Card key={lb.leave_type} className="p-4">
										<p className="truncate text-sm font-medium text-on-surface-secondary" title={lb.leave_type}>
											{lb.leave_type}
										</p>
										<p className="mt-1 font-display text-2xl font-bold text-on-surface">
											{num(locale, lb.available)}
											{lb.max_allowed ? (
												<span className="text-sm font-semibold text-on-surface-secondary">
													{" "}/ {num(locale, lb.max_allowed)}
												</span>
											) : null}
										</p>
										{pct !== null && (
											<div className="mt-2.5 h-1.5 overflow-hidden rounded-full bg-surface-2">
												<div
													className="h-full rounded-full bg-primary"
													style={{ width: `${Math.max(0, Math.min(100, pct))}%` }}
												/>
											</div>
										)}
									</Card>
								);
							})}
						</div>

						{/* Big task tiles — the clerk's daily verbs */}
						<h2 className="mt-8 font-display text-lg font-semibold text-on-surface">{t("quickActions")}</h2>
						<div className="mt-3 grid grid-cols-2 gap-4">
							{actions.map(({ key, path, Icon, ...a }) => (
								<button
									key={key}
									onClick={() => router.push(`/${locale}${path}`)}
									className={`group flex min-h-[92px] items-center gap-4 rounded-card border p-4 text-left shadow-card transition-colors ${
										"hero" in a
											? "border-primary bg-primary text-on-primary hover:bg-primary-hover"
											: "border-divider bg-surface text-on-surface hover:border-primary/50"
									}`}
								>
									<span
										className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-xl ${
											"hero" in a ? "bg-on-primary/15" : "bg-primary/10 text-primary"
										}`}
									>
										<Icon className="h-6 w-6" />
									</span>
									<span className="text-[15px] font-semibold leading-snug">
										{key === "leaveHistory" ? tl("history") : t(key)}
									</span>
								</button>
							))}
						</div>
					</>
				)}
			</main>
		</div>
	);
}
