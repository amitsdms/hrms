// Inline Lucide-style icons — no icon dependency needed for 8 glyphs.
import { SVGProps } from "react";

function Svg({ children, ...props }: SVGProps<SVGSVGElement>) {
	return (
		<svg
			viewBox="0 0 24 24"
			fill="none"
			stroke="currentColor"
			strokeWidth="2"
			strokeLinecap="round"
			strokeLinejoin="round"
			aria-hidden="true"
			{...props}
		>
			{children}
		</svg>
	);
}

export const HomeIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<path d="m3 10 9-7 9 7" />
		<path d="M5 10v10h14V10" />
		<path d="M10 20v-6h4v6" />
	</Svg>
);

export const CalendarPlusIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<rect x="3" y="5" width="18" height="16" rx="2" />
		<path d="M16 3v4M8 3v4M3 11h18" />
		<path d="M12 14.5v5M9.5 17h5" />
	</Svg>
);

export const BanknoteIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<rect x="2" y="7" width="20" height="10" rx="2" />
		<circle cx="12" cy="12" r="2.5" />
		<path d="M6 12h.01M18 12h.01" />
	</Svg>
);

export const UserIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<circle cx="12" cy="8" r="4" />
		<path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5" />
	</Svg>
);

export const HistoryIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<path d="M3 12a9 9 0 1 0 2.6-6.4L3 8" />
		<path d="M3 3v5h5" />
		<path d="M12 7v5l3 3" />
	</Svg>
);

export const LogOutIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
		<path d="m16 17 5-5-5-5" />
		<path d="M21 12H9" />
	</Svg>
);

export const ChevronRightIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<path d="m9 6 6 6-6 6" />
	</Svg>
);

/* Municipal seal mark — pillared civic building */
export const SealIcon = (p: SVGProps<SVGSVGElement>) => (
	<Svg {...p}>
		<path d="M3 21h18" />
		<path d="M4 21V10M20 21V10" />
		<path d="m2 10 10-6 10 6" />
		<path d="M8 21v-7M12 21v-7M16 21v-7" />
	</Svg>
);
