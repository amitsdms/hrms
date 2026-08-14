import { NextIntlClientProvider } from "next-intl";
import { getMessages } from "next-intl/server";
import { Anek_Devanagari, Mukta } from "next/font/google";
import { locales } from "@/i18n/request";

const display = Anek_Devanagari({
	subsets: ["latin", "devanagari"],
	weight: ["500", "600", "700"],
	variable: "--font-display",
});

const body = Mukta({
	subsets: ["latin", "devanagari"],
	weight: ["400", "500", "600", "700"],
	variable: "--font-body",
});

export function generateStaticParams() {
	return locales.map((locale) => ({ locale }));
}

export default async function LocaleLayout({
	children,
	params,
}: {
	children: React.ReactNode;
	params: Promise<{ locale: string }>;
}) {
	const { locale } = await params;
	const messages = await getMessages();

	return (
		<html lang={locale} dir="ltr" suppressHydrationWarning className={`${display.variable} ${body.variable}`}>
			<body>
				<NextIntlClientProvider locale={locale} messages={messages}>
					<script
						// Set theme before paint to avoid a flash of the wrong theme.
						dangerouslySetInnerHTML={{
							__html: `
								try {
									var t = localStorage.getItem('municipal-hrms-theme');
									if (!t) t = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
									document.documentElement.setAttribute('data-theme', t);
								} catch (e) {}
							`,
						}}
					/>
					{children}
				</NextIntlClientProvider>
			</body>
		</html>
	);
}
