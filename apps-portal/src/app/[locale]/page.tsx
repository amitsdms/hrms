"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import TopBar from "@/components/TopBar";
import Card from "@/components/Card";
import Button from "@/components/Button";
import { getDashboard, ApiError, Dashboard } from "@/lib/api";

export default function DashboardPage() {
	const t = useTranslations("dashboard");
	const tc = useTranslations("common");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	const [data, setData] = useState<Dashboard | null>(null);
	const [error, setError] = useState(false);

	useEffect(() => {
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

	return (
		<div className="min-h-dvh bg-bg">
			<TopBar />
			<main className="mx-auto max-w-4xl px-4 py-6">
				{error && (
					<Card className="mb-4">
						<p className="text-error">{tc("retry")}</p>
						<Button variant="secondary" onClick={() => window.location.reload()} className="mt-2">
							{tc("retry")}
						</Button>
					</Card>
				)}

				{!data && !error && (
					<div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4" aria-busy="true">
						{[0, 1, 2, 3].map((i) => (
							<Card key={i} className="h-24 animate-pulse" />
						))}
					</div>
				)}

				{data && (
					<>
						<h1 className="mb-6 text-2xl font-bold text-on-surface">
							{t("greeting", { name: data.employee_name_mr || data.employee_name })}
						</h1>

						<div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
							<Card>
								<p className="text-sm text-on-surface-secondary">{t("pendingApprovals")}</p>
								<p className="mt-1 text-2xl font-semibold text-on-surface">{data.pending_approvals}</p>
							</Card>
							<Card>
								<p className="text-sm text-on-surface-secondary">{t("lastPayslip")}</p>
								<p className="mt-1 text-2xl font-semibold text-on-surface">
									{data.last_payslip ? `₹${data.last_payslip.net_pay}` : "—"}
								</p>
							</Card>
							{data.leave_balances.slice(0, 2).map((lb) => (
								<Card key={lb.leave_type}>
									<p className="text-sm text-on-surface-secondary">{lb.leave_type}</p>
									<p className="mt-1 text-2xl font-semibold text-on-surface">{lb.available}</p>
								</Card>
							))}
						</div>

						<Card className="mt-6">
							<h2 className="mb-3 text-lg font-semibold text-on-surface">{t("leaveBalance")}</h2>
							<div className="flex flex-wrap gap-2">
								{data.leave_balances.map((lb) => (
									<span
										key={lb.leave_type}
										className="rounded-full bg-primary/10 px-3 py-1.5 text-sm font-medium text-primary"
									>
										{lb.leave_type}: {lb.available}
										{lb.max_allowed ? ` / ${lb.max_allowed}` : ""}
									</span>
								))}
							</div>
						</Card>

						<div className="mt-6 flex flex-wrap gap-3">
							<Button onClick={() => router.push(`/${locale}/leave/apply`)}>{t("applyLeave")}</Button>
							<Button variant="secondary" onClick={() => router.push(`/${locale}/payslips`)}>
								{t("viewPayslips")}
							</Button>
							<Button variant="secondary" onClick={() => router.push(`/${locale}/profile`)}>
								{t("editProfile")}
							</Button>
						</div>
					</>
				)}
			</main>
		</div>
	);
}
