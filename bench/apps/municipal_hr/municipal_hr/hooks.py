app_name = "municipal_hr"
app_title = "Municipal HR"
app_publisher = "Stark Digital Media Services Pvt. Ltd."
app_description = "Municipal Corporation HR Management — built on Frappe HR"
app_email = "amit@starkdigital.net"
app_license = "Proprietary"

# Fixtures — the contract layer. Every Custom Field / Role / Workflow / Leave Type /
# Salary Component / Property Setter / Workspace is exported here, never DB-only.
fixtures = [
	{"dt": "Role", "filters": [["name", "in", [
		"Establishment Clerk", "Payroll Officer", "Dept Head", "HRMS Auditor",
	]]]},
	{"dt": "Custom DocPerm", "filters": [["parent", "in", [
		"Employee", "Attendance", "Attendance Request", "Leave Application",
		"Payroll Entry", "Salary Slip", "Sanctioned Post", "Service Book Entry",
		"Pay Fixation", "Transfer Order", "Promotion Order",
	]]]},
	{"dt": "Custom Field", "filters": [["dt", "in", [
		"Employee", "Leave Type", "Attendance", "Leave Ledger Entry",
		"Salary Structure Assignment",
	]]]},
	{"dt": "Property Setter"},
	{"dt": "Shift Type", "filters": [["name", "=", "General"]]},
	{"dt": "Holiday List", "filters": [["name", "=", "Maharashtra 2026"]]},
	{"dt": "Leave Type", "filters": [["name", "in", [
		"Earned Leave", "Casual Leave", "Half Pay Leave", "Commuted Leave",
		"Maternity Leave", "Paternity Leave", "Special Casual Leave",
		"Extraordinary Leave", "Restricted Holiday",
	]]]},
	{"dt": "Leave Policy", "filters": [["name", "=", "Municipal Standard Leave Policy"]]},
	{"dt": "Salary Component"},
	{"dt": "Salary Structure", "filters": [["name", "=", "Municipal Standard"]]},
	{"dt": "Workflow", "filters": [["name", "=", "Municipal Leave Approval"]]},
	{"dt": "Number Card", "filters": [["name", "in", ["Total Headcount", "Pending Leave Applications"]]]},
	{"dt": "Workspace", "filters": [["name", "=", "Municipal HR"]]},
]

# Desk theming
app_include_css = "/assets/municipal_hr/css/desk_theme.css"

# Employee-only users land on the portal, not Desk
role_home_page = {"Employee": "/portal"}

# Alternative PDF engine for the bilingual print formats. wkhtmltopdf (the FSD's
# choice) is archived upstream and gone from Homebrew core, so it cannot be
# installed on macOS; this renders via headless Chrome instead and falls back to
# wkhtmltopdf automatically wherever Chrome is absent. See municipal_hr/pdf.py.
pdf_generator = ["municipal_hr.municipal_hr.pdf.render_via_chrome"]

# translations
# municipal_hr/translations/mr.csv is picked up automatically by Frappe's i18n loader

doc_events = {
	"Employee": {
		"validate": "municipal_hr.municipal_hr.emp_hooks.employee_validate",
		"on_update": "municipal_hr.municipal_hr.emp_hooks.employee_on_update",
		"after_insert": "municipal_hr.municipal_hr.emp_hooks.employee_after_insert",
	},
	"Attendance": {
		"before_save": "municipal_hr.municipal_hr.attendance_rules.attendance_before_save",
		"validate": "municipal_hr.municipal_hr.attendance_rules.attendance_validate",
	},
	"Leave Application": {
		"validate": "municipal_hr.municipal_hr.leave_rules.leave_validate",
		"on_submit": "municipal_hr.municipal_hr.leave_rules.leave_on_submit",
	},
	"Payroll Entry": {
		"validate": "municipal_hr.municipal_hr.payroll_rules.payroll_entry_validate",
	},
	# Sanctioned Post's vacancy guard lives in its own controller's validate() —
	# no doc_events entry needed here.
}

scheduler_events = {
	"cron": {
		# every N minutes, N read from Municipal HR Settings at call time
		"*/10 * * * *": [
			"municipal_hr.municipal_hr.adapters.biometric.sync_all_devices",
		],
	},
	"daily": [
		# both jobs run daily and self-guard internally (month-1 / Jan-1 / Jul-1 date checks)
		# so re-runs within the same period are no-ops — see idempotency keys in each module.
		"municipal_hr.municipal_hr.attendance_rules.apply_late_mark_debits",
		"municipal_hr.municipal_hr.leave_rules.run_leave_credit_job",
	],
}

# is_submittable doctypes use standard Frappe permission fixtures (custom_docperm) to
# block cancel/delete — see Service Book Entry docperm fixture + on_cancel guard in controller.

website_route_rules = [
	{"from_route": "/portal/<path:app_path>", "to_route": "portal"},
]
