# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Attendance doc_events + the monthly ½-CL late-mark debit job. Wired in
hooks.py under doc_events["Attendance"] and scheduler_events["daily"].
"""

from datetime import timedelta

import frappe
from frappe import _
from frappe.utils import add_months, get_first_day, get_last_day, getdate, today

from municipal_hr.municipal_hr.doctype.municipal_hr_settings.municipal_hr_settings import (
	get_settings,
)


def attendance_before_save(doc, method=None):
	if not (doc.shift and doc.in_time):
		return

	shift = frappe.get_cached_doc("Shift Type", doc.shift)
	settings = get_settings()

	shift_start = getdate(doc.attendance_date)
	shift_start = frappe.utils.get_datetime(f"{shift_start} {shift.start_time}")
	grace_cutoff = shift_start + timedelta(minutes=settings.attendance_grace_mins)

	in_time = frappe.utils.get_datetime(doc.in_time)
	late_mins = max(0, int((in_time - grace_cutoff).total_seconds() // 60)) if in_time > grace_cutoff else 0
	doc.custom_late_mins = late_mins


def attendance_validate(doc, method=None):
	settings = get_settings()
	att_date = getdate(doc.attendance_date)
	today_date = getdate(today())

	is_prior_month = (att_date.year, att_date.month) < (today_date.year, today_date.month)
	freeze_passed = today_date.day > settings.attendance_freeze_day

	month_locked = is_prior_month and freeze_passed
	payroll_draft_exists = frappe.db.exists(
		"Payroll Entry",
		{
			"start_date": ["<=", att_date],
			"end_date": [">=", att_date],
			"docstatus": 0,
		},
	)

	if month_locked or payroll_draft_exists:
		frappe.throw(_("Month locked for payroll / महिना पगारासाठी लॉक"))


def apply_late_mark_debits():
	"""Runs daily; only acts once actually needed since it processes the
	*previous* month's data and is idempotent per employee-month via the
	Leave Ledger Entry description marker below."""
	settings = get_settings()
	prev_month_end = get_last_day(add_months(today(), -1))
	prev_month_start = get_first_day(prev_month_end)
	period_marker = prev_month_start.strftime("%Y-%m")

	employees_with_lates = frappe.db.sql(
		"""
		select employee, count(*) as late_count
		from `tabAttendance`
		where attendance_date between %s and %s
			and custom_late_mins > 0
			and docstatus = 1
		group by employee
		""",
		(prev_month_start, prev_month_end),
		as_dict=True,
	)

	for row in employees_with_lates:
		half_cl_units = row.late_count // settings.late_marks_per_half_cl
		if half_cl_units <= 0:
			continue

		marker = f"Late-mark ½CL debit {period_marker}"
		if frappe.db.exists(
			"Leave Ledger Entry", {"employee": row.employee, "custom_marker": marker}
		):
			continue

		_debit_casual_leave(row.employee, half_cl_units * 0.5, marker, prev_month_end)


def _debit_casual_leave(employee, days, marker, posting_date):
	cl_type = frappe.db.get_value("Leave Type", {"name": ["like", "%Casual%"]}, "name") or "Casual Leave"
	entry = frappe.get_doc(
		{
			"doctype": "Leave Ledger Entry",
			"employee": employee,
			"leave_type": cl_type,
			"custom_marker": marker,
			"leaves": -abs(days),
			"from_date": posting_date,
			"to_date": posting_date,
			"is_carry_forward": 0,
			"is_expired": 0,
			"is_lwp": 0,
		}
	)
	entry.insert(ignore_permissions=True)
	if entry.meta.is_submittable:
		entry.submit()
