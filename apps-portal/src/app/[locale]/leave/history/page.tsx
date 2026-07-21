"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import TopBar from "@/components/TopBar";
import Card from "@/components/Card";
import Button from "@/components/Button";
import Badge from "@/components/Badge";
import { getLeaveHistory, cancelLeave, ApiError, LeaveHistoryItem } from "@/lib/api";

export default function LeaveHistoryPage() {
	const t = useTranslations("leave");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	const [items, setItems] = useState<LeaveHistoryItem[] | null>(null);
	const [error, setError] = useState("");

	function load() {
		getLeaveHistory()
			.then(setItems)
			.catch((e) => {
				if (e instanceof ApiError && e.message === "SESSION_EXPIRED") {
					router.push(`/${locale}/login`);
				}
			});
	}

	useEffect(load, [locale, router]);

	async function handleCancel(name: string) {
		if (!confirm(t("cancelConfirm"))) return;
		setError("");
		try {
			await cancelLeave(name);
			load();
		} catch (err) {
			setError(err instanceof Error ? err.message : "Failed");
		}
	}

	const canCancel = (item: LeaveHistoryItem) =>
		["Applied", "Recommended"].includes(item.status) && new Date(item.from_date) > new Date();

	return (
		<div className="min-h-dvh bg-bg">
			<TopBar />
			<main className="mx-auto max-w-2xl px-4 py-6">
				<div className="mb-4 flex items-center justify-between">
					<h1 className="text-2xl font-bold text-on-surface">{t("history")}</h1>
					<Button onClick={() => router.push(`/${locale}/leave/apply`)}>{t("apply")}</Button>
				</div>

				{error && <p className="mb-3 text-sm text-error">{error}</p>}

				{!items && (
					<div className="flex flex-col gap-3" aria-busy="true">
						{[0, 1, 2].map((i) => (
							<Card key={i} className="h-20 animate-pulse" />
						))}
					</div>
				)}

				{items && items.length === 0 && (
					<Card>
						<p className="text-on-surface-secondary">—</p>
					</Card>
				)}

				<div className="flex flex-col gap-3">
					{items?.map((item) => (
						<Card key={item.name} className="flex items-center justify-between gap-3">
							<div>
								<p className="font-medium text-on-surface">{item.leave_type}</p>
								<p className="text-sm text-on-surface-secondary">
									{item.from_date} — {item.to_date}
								</p>
								{item.description && (
									<p className="mt-1 text-sm text-on-surface-secondary">{item.description}</p>
								)}
							</div>
							<div className="flex flex-col items-end gap-2">
								<Badge status={item.status} label={t(item.status.toLowerCase() as any) || item.status} />
								{canCancel(item) && (
									<button
										onClick={() => handleCancel(item.name)}
										className="text-xs font-medium text-error hover:underline focus:outline-none"
									>
										{t("cancelLeave")}
									</button>
								)}
							</div>
						</Card>
					))}
				</div>
			</main>
		</div>
	);
}
