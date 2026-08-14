import { ButtonHTMLAttributes } from "react";

type Variant = "primary" | "secondary" | "danger";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
	variant?: Variant;
	loading?: boolean;
}

const variantClasses: Record<Variant, string> = {
	primary: "bg-primary text-on-primary hover:bg-primary-hover",
	secondary:
		"border border-divider bg-surface text-on-surface hover:border-primary/50 hover:text-primary",
	danger: "bg-error text-white hover:opacity-90",
};

export default function Button({ variant = "primary", loading, disabled, className = "", children, ...rest }: Props) {
	return (
		<button
			disabled={disabled || loading}
			className={`inline-flex h-12 min-w-[44px] items-center justify-center rounded-xl px-5 text-[15px] font-semibold transition-colors duration-150 disabled:cursor-not-allowed disabled:opacity-50 ${variantClasses[variant]} ${className}`}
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
