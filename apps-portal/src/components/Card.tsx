import { ReactNode } from "react";

export default function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
	return (
		<div
			className={`rounded-card border border-divider bg-surface p-4 shadow-sm ${className}`}
		>
			{children}
		</div>
	);
}
