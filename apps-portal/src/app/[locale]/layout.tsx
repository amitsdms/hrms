import { NextIntlClientProvider } from "next-intl";
import { getMessages } from "next-intl/server";
import { locales } from "@/i18n/request";

export function generateStaticParams() {
	return locales.map((locale) => ({ locale }));
}

export default async function LocaleLayout({
	children,
	params: { locale },
}: {
	children: React.ReactNode;
	params: { locale: string };
}) {
	const messages = await getMessages();

	return (
		<html lang={locale} dir="ltr">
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
