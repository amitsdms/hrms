"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import TopBar from "@/components/TopBar";
import Card from "@/components/Card";
import { getProfile, ApiError, Profile } from "@/lib/api";

export default function ProfilePage() {
	const t = useTranslations("profile");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	const [profile, setProfile] = useState<Profile | null>(null);

	useEffect(() => {
		getProfile()
			.then(setProfile)
			.catch((e) => {
				if (e instanceof ApiError && e.message === "SESSION_EXPIRED") {
					router.push(`/${locale}/login`);
				}
			});
	}, [locale, router]);

	const rows: [string, string | null | undefined][] = profile
		? [
				[t("employeeId"), profile.sevarth_id || profile.employee],
				[t("department"), profile.department],
				[t("designation"), profile.designation],
				[t("dateOfBirth"), profile.date_of_birth],
				[t("phone"), profile.cell_number],
				[t("email"), profile.personal_email],
				[t("address"), profile.current_address],
		  ]
		: [];

	return (
		<div className="min-h-dvh bg-bg">
			<TopBar />
			<main className="mx-auto max-w-lg px-4 py-6">
				<h1 className="mb-4 text-2xl font-bold text-on-surface">
					{profile?.employee_name_mr || profile?.employee_name || t("title")}
				</h1>

				{!profile && <Card className="h-64 animate-pulse" aria-busy="true" />}

				{profile && (
					<Card>
						<dl className="flex flex-col divide-y divide-divider">
							{rows.map(([label, value]) => (
								<div key={label} className="flex justify-between py-2.5">
									<dt className="text-sm text-on-surface-secondary">{label}</dt>
									<dd className="text-sm font-medium text-on-surface">{value || "—"}</dd>
								</div>
							))}
						</dl>
					</Card>
				)}
			</main>
		</div>
	);
}
