"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import TopBar from "@/components/TopBar";
import Card from "@/components/Card";
import Button from "@/components/Button";
import { getPayslips, getPayslipPdf, ApiError, Payslip } from "@/lib/api";

export default function PayslipsPage() {
	const t = useTranslations("payslips");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	const [items, setItems] = useState<Payslip[] | null>(null);
	const [downloading, setDownloading] = useState<string | null>(null);

	useEffect(() => {
		getPayslips()
			.then(setItems)
			.catch((e) => {
				if (e instanceof ApiError && e.message === "SESSION_EXPIRED") {
					router.push(`/${locale}/login`);
				}
			});
	}, [locale, router]);

	async function handleDownload(name: string) {
		setDownloading(name);
		try {
			const { filename, content_base64 } = await getPayslipPdf(name);
			const bytes = atob(content_base64);
			const arr = new Uint8Array(bytes.length);
			for (let i = 0; i < bytes.length; i++) arr[i] = bytes.charCodeAt(i);
			const blob = new Blob([arr], { type: "application/pdf" });
			const url = URL.createObjectURL(blob);
			const a = document.createElement("a");
			a.href = url;
			a.download = filename;
			a.click();
			URL.revokeObjectURL(url);
		} finally {
			setDownloading(null);
		}
	}

	return (
		<div className="min-h-dvh bg-bg">
			<TopBar />
			<main className="mx-auto max-w-2xl px-4 py-6">
				<h1 className="mb-4 text-2xl font-bold text-on-surface">{t("title")}</h1>

				{!items && (
					<div className="flex flex-col gap-3" aria-busy="true">
						{[0, 1, 2].map((i) => (
							<Card key={i} className="h-16 animate-pulse" />
						))}
					</div>
				)}

				{items && items.length === 0 && (
					<Card>
						<p className="text-on-surface-secondary">—</p>
					</Card>
				)}

				<div className="flex flex-col gap-3">
					{items?.map((p) => (
						<Card key={p.name} className="flex items-center justify-between">
							<div>
								<p className="font-medium text-on-surface">
									{p.start_date} — {p.end_date}
								</p>
								<p className="text-sm text-on-surface-secondary">
									{t("netPay")}: ₹{p.net_pay}
								</p>
							</div>
							<Button
								variant="secondary"
								loading={downloading === p.name}
								onClick={() => handleDownload(p.name)}
							>
								{t("download")}
							</Button>
						</Card>
					))}
				</div>
			</main>
		</div>
	);
}
