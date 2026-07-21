"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import TopBar from "@/components/TopBar";
import Card from "@/components/Card";
import Button from "@/components/Button";
import { applyLeave, getLeaveBalances, ApiError, LeaveBalance } from "@/lib/api";

export default function ApplyLeavePage() {
	const t = useTranslations("leave");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	const [balances, setBalances] = useState<LeaveBalance[]>([]);
	const [leaveType, setLeaveType] = useState("");
	const [fromDate, setFromDate] = useState("");
	const [toDate, setToDate] = useState("");
	const [reason, setReason] = useState("");
	const [loading, setLoading] = useState(false);
	const [error, setError] = useState("");

	useEffect(() => {
		getLeaveBalances()
			.then(setBalances)
			.catch((e) => {
				if (e instanceof ApiError && e.message === "SESSION_EXPIRED") {
					router.push(`/${locale}/login`);
				}
			});
	}, [locale, router]);

	async function handleSubmit(e: React.FormEvent) {
		e.preventDefault();
		setLoading(true);
		setError("");
		try {
			await applyLeave({ from_date: fromDate, to_date: toDate, leave_type: leaveType, reason });
			router.push(`/${locale}/leave/history`);
		} catch (err) {
			setError(err instanceof Error ? err.message : "Failed");
		} finally {
			setLoading(false);
		}
	}

	return (
		<div className="min-h-dvh bg-bg">
			<TopBar />
			<main className="mx-auto max-w-lg px-4 py-6">
				<h1 className="mb-4 text-2xl font-bold text-on-surface">{t("apply")}</h1>

				<div className="mb-4 flex flex-wrap gap-2">
					{balances.map((b) => (
						<span
							key={b.leave_type}
							className="rounded-full bg-primary/10 px-3 py-1.5 text-xs font-medium text-primary"
						>
							{b.leave_type}: {b.available}
						</span>
					))}
				</div>

				<Card>
					<form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
						<div>
							<label htmlFor="leaveType" className="mb-1 block text-sm font-medium text-on-surface">
								{t("leaveType")}
							</label>
							<select
								id="leaveType"
								required
								value={leaveType}
								onChange={(e) => setLeaveType(e.target.value)}
								className="h-11 w-full rounded-card border border-divider bg-bg px-3 text-base text-on-surface focus:outline-none focus:ring-2 focus:ring-primary"
							>
								<option value="" disabled>
									—
								</option>
								{balances.map((b) => (
									<option key={b.leave_type} value={b.leave_type}>
										{b.leave_type}
									</option>
								))}
							</select>
						</div>

						<div className="grid grid-cols-2 gap-3">
							<div>
								<label htmlFor="fromDate" className="mb-1 block text-sm font-medium text-on-surface">
									{t("fromDate")}
								</label>
								<input
									id="fromDate"
									type="date"
									required
									value={fromDate}
									onChange={(e) => setFromDate(e.target.value)}
									className="h-11 w-full rounded-card border border-divider bg-bg px-3 text-base text-on-surface focus:outline-none focus:ring-2 focus:ring-primary"
								/>
							</div>
							<div>
								<label htmlFor="toDate" className="mb-1 block text-sm font-medium text-on-surface">
									{t("toDate")}
								</label>
								<input
									id="toDate"
									type="date"
									required
									value={toDate}
									onChange={(e) => setToDate(e.target.value)}
									className="h-11 w-full rounded-card border border-divider bg-bg px-3 text-base text-on-surface focus:outline-none focus:ring-2 focus:ring-primary"
								/>
							</div>
						</div>

						<div>
							<label htmlFor="reason" className="mb-1 block text-sm font-medium text-on-surface">
								{t("reason")}
							</label>
							<textarea
								id="reason"
								rows={3}
								value={reason}
								onChange={(e) => setReason(e.target.value)}
								className="w-full rounded-card border border-divider bg-bg px-3 py-2 text-base text-on-surface focus:outline-none focus:ring-2 focus:ring-primary"
							/>
						</div>

						{error && (
							<p role="alert" className="text-sm text-error">
								{error}
							</p>
						)}

						<Button type="submit" loading={loading}>
							{t("apply")}
						</Button>
					</form>
				</Card>
			</main>
		</div>
	);
}
