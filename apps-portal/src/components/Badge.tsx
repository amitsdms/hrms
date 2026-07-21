const styles: Record<string, string> = {
	Applied: "bg-info/15 text-info",
	Recommended: "bg-primary/15 text-primary",
	Approved: "bg-success/15 text-success",
	Rejected: "bg-error/15 text-error",
	Cancelled: "bg-on-surface-secondary/15 text-on-surface-secondary",
	Withdrawn: "bg-on-surface-secondary/15 text-on-surface-secondary",
};

export default function Badge({ status, label }: { status: string; label: string }) {
	return (
		<span
			className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium ${
				styles[status] || "bg-on-surface-secondary/15 text-on-surface-secondary"
			}`}
		>
			{label}
		</span>
	);
}
