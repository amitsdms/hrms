import { ButtonHTMLAttributes } from "react";

type Variant = "primary" | "secondary" | "danger";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
	variant?: Variant;
	loading?: boolean;
}

const variantClasses: Record<Variant, string> = {
	primary: "bg-primary text-white hover:bg-primary-hover",
	secondary: "border border-divider text-on-surface hover:bg-surface",
	danger: "bg-error text-white hover:opacity-90",
};

export default function Button({ variant = "primary", loading, disabled, className = "", children, ...rest }: Props) {
	return (
		<button
			disabled={disabled || loading}
			className={`inline-flex h-11 min-w-[44px] items-center justify-center rounded-card px-4 text-sm font-medium transition-colors duration-150 focus:outline-none focus:ring-2 focus:ring-primary disabled:cursor-not-allowed disabled:opacity-50 ${variantClasses[variant]} ${className}`}
			{...rest}
		>
			{loading ? (
				<svg className="h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none">
					<circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
					<path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z" />
				</svg>
			) : (
				children
			)}
		</button>
	);
}
