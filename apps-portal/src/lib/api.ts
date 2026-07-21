const BASE = "/frappe-api";

class ApiError extends Error {
	constructor(message: string) {
		super(message);
		this.name = "ApiError";
	}
}

async function call<T>(method: string, args?: Record<string, unknown>): Promise<T> {
	const res = await fetch(`${BASE}/method/${method}`, {
		method: "POST",
		headers: { "Content-Type": "application/json" },
		credentials: "include",
		body: JSON.stringify(args || {}),
	});

	if (res.status === 403 || res.status === 401) {
		throw new ApiError("SESSION_EXPIRED");
	}

	const json = await res.json();
	if (!res.ok) {
		throw new ApiError(json.exception || json.message || "Request failed");
	}
	return json.message as T;
}

export async function login(usr: string, pwd: string) {
	const res = await fetch(`${BASE}/method/login`, {
		method: "POST",
		headers: { "Content-Type": "application/x-www-form-urlencoded" },
		credentials: "include",
		body: new URLSearchParams({ usr, pwd }),
	});
	if (!res.ok) throw new ApiError("LOGIN_FAILED");
	return res.json();
}

export async function logout() {
	await fetch(`${BASE}/method/logout`, { method: "POST", credentials: "include" });
}

export interface Dashboard {
	employee_name: string;
	employee_name_mr: string | null;
	leave_balances: LeaveBalance[];
	pending_approvals: number;
	last_payslip: { posting_date: string; net_pay: number } | null;
}

export interface LeaveBalance {
	leave_type: string;
	available: number;
	max_allowed: number;
	percent: number | null;
}

export interface LeaveHistoryItem {
	name: string;
	leave_type: string;
	from_date: string;
	to_date: string;
	status: string;
	description: string | null;
}

export interface Payslip {
	name: string;
	posting_date: string;
	start_date: string;
	end_date: string;
	net_pay: number;
}

export interface Profile {
	employee: string;
	employee_name: string;
	employee_name_mr: string | null;
	sevarth_id: string | null;
	date_of_birth: string;
	department: string;
	designation: string;
	cell_number: string | null;
	personal_email: string | null;
	current_address: string | null;
	retirement_date: string | null;
}

const API_PREFIX = "municipal_hr.municipal_hr.api.portal";

export const getDashboard = () => call<Dashboard>(`${API_PREFIX}.get_dashboard`);
export const getLeaveBalances = () => call<LeaveBalance[]>(`${API_PREFIX}.get_leave_balances`);
export const applyLeave = (args: {
	from_date: string;
	to_date: string;
	leave_type: string;
	reason?: string;
}) => call<{ name: string; status: string }>(`${API_PREFIX}.apply_leave`, args);
export const getLeaveHistory = () => call<LeaveHistoryItem[]>(`${API_PREFIX}.get_leave_history`);
export const cancelLeave = (name: string) =>
	call<{ name: string; status: string }>(`${API_PREFIX}.cancel_leave`, { name });
export const getPayslips = () => call<Payslip[]>(`${API_PREFIX}.get_payslips`);
export const getPayslipPdf = (name: string) =>
	call<{ filename: string; content_base64: string }>(`${API_PREFIX}.get_payslip_pdf`, { name });
export const getProfile = () => call<Profile>(`${API_PREFIX}.get_profile`);

export { ApiError };
