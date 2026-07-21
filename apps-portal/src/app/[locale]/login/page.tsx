"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import { useRouter, usePathname } from "next/navigation";
import Card from "@/components/Card";
import Button from "@/components/Button";
import ThemeToggle from "@/components/ThemeToggle";
import LocaleToggle from "@/components/LocaleToggle";
import { login } from "@/lib/api";

export default function LoginPage() {
	const t = useTranslations("login");
	const tc = useTranslations("common");
	const router = useRouter();
	const pathname = usePathname();
	const locale = pathname.split("/")[1] || "en";

	const [usr, setUsr] = useState("");
	const [pwd, setPwd] = useState("");
	const [loading, setLoading] = useState(false);
	const [error, setError] = useState("");

	async function handleSubmit(e: React.FormEvent) {
		e.preventDefault();
		setLoading(true);
		setError("");
		try {
			await login(usr, pwd);
			router.push(`/${locale}`);
		} catch {
			setError(t("error"));
		} finally {
			setLoading(false);
		}
	}

	return (
		<div className="flex min-h-dvh flex-col items-center justify-center gap-6 bg-bg px-4">
			<div className="absolute right-4 top-4 flex gap-2">
				<LocaleToggle />
				<ThemeToggle />
			</div>

			<Card className="w-full max-w-sm">
				<h1 className="mb-6 text-center text-xl font-semibold text-on-surface">
					{tc("appName")}
				</h1>
				<form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
					<div>
						<label htmlFor="usr" className="mb-1 block text-sm font-medium text-on-surface">
							{t("username")}
						</label>
						<input
							id="usr"
							type="text"
							autoComplete="username"
							required
							value={usr}
							onChange={(e) => setUsr(e.target.value)}
							className="h-11 w-full rounded-card border border-divider bg-bg px-3 text-base text-on-surface focus:outline-none focus:ring-2 focus:ring-primary"
						/>
					</div>
					<div>
						<label htmlFor="pwd" className="mb-1 block text-sm font-medium text-on-surface">
							{t("password")}
						</label>
						<input
							id="pwd"
							type="password"
							autoComplete="current-password"
							required
							value={pwd}
							onChange={(e) => setPwd(e.target.value)}
							className="h-11 w-full rounded-card border border-divider bg-bg px-3 text-base text-on-surface focus:outline-none focus:ring-2 focus:ring-primary"
						/>
					</div>
					{error && (
						<p role="alert" className="text-sm text-error">
							{error}
						</p>
					)}
					<Button type="submit" loading={loading} className="w-full">
						{t("submit")}
					</Button>
				</form>
			</Card>
		</div>
	);
}
