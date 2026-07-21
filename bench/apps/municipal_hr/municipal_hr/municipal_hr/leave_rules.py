# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Leave Application doc_events + the CL/EL/HPL credit scheduler job. Wired in
hooks.py under doc_events["Leave Application"] and scheduler_events["daily"].
"""

import frappe
from frappe import _
from frappe.utils import date_diff, getdate, today

from municipal_hr.municipal_hr.doctype.municipal_hr_settings.municipal_hr_settings import (
	get_settings,
)
from municipal_hr.municipal_hr.service_book import add_entry

COMMUTED_LEAVE = "Commuted Leave"
HALF_PAY_LEAVE = "Half Pay Leave"
EARNED_LEAVE = "Earned Leave"
EXTRAORDINARY_LEAVE = "Extraordinary Leave"


def leave_validate(doc, method=None):
	if doc.leave_type != COMMUTED_LEAVE:
		return

	days = _leave_days(doc)
	required_hpl = days * 2
	available_hpl = _leave_balance(doc.employee, HALF_PAY_LEAVE, doc.from_date)

	if available_hpl < required_hpl:
		frappe.throw(
			_("Insufficient balance: {0} available / अपुरी शिल्लक: {0} उपलब्ध").format(available_hpl)
		)


def leave_on_submit(doc, method=None):
	days = _leave_days(doc)

	if doc.leave_type == COMMUTED_LEAVE:
		_adjust_ledger(
			doc.employee, HALF_PAY_LEAVE, -abs(days * 2), doc.from_date, doc.to_date,
			ref_doctype="Leave Application", ref_name=doc.name,
		)

	is_long_el = doc.leave_type == EARNED_LEAVE and days >= 30
	is_eol = doc.leave_type == EXTRAORDINARY_LEAVE

	if is_long_el or is_eol:
		add_entry(
			employee=doc.employee,
			entry_type="LEAVE_RECORD",
			entry_date=doc.from_date,
			desc_en=f"{doc.leave_type}: {doc.from_date} to {doc.to_date} ({days} days)",
			desc_mr=f"{doc.leave_type}: {doc.from_date} ते {doc.to_date} ({days} दिवस)",
			ref_doc=doc,
		)


def can_cancel_leave(doc):
	"""Pre-start guard shared by the Desk workflow's Cancel action and the
	portal's cancel_leave() API — a leave can only be cancelled before its
	start date."""
	return getdate(doc.from_date) > getdate(today())


def _leave_days(doc):
	return date_diff(doc.to_date, doc.from_date) + 1


def _leave_balance(employee, leave_type, as_on_date=None):
	"""Current running balance: sum of every submitted ledger entry. from_date/
	to_date on a Leave Ledger Entry describe the leave PERIOD the entry is
	about (which for a future-dated application is after today), not when the
	entry was posted — so balance must not be gated by those dates."""
	from frappe.utils import flt

	balance = frappe.db.sql(
		"""select sum(leaves) from `tabLeave Ledger Entry`
		where employee=%s and leave_type=%s and docstatus=1""",
		(employee, leave_type),
	)
	return flt(balance[0][0]) if balance and balance[0][0] else 0.0


def _adjust_ledger(employee, leave_type, leaves, from_date, to_date, ref_doctype=None, ref_name=None, marker=None):
	"""transaction_name is a Dynamic Link — only set it when ref_doctype/ref_name
	point to a real document (e.g. the Leave Application being submitted).
	System-generated entries with no backing document (credit jobs, late-mark
	debits) use custom_marker as a free-text idempotency key instead."""
	entry = frappe.get_doc(
		{
			"doctype": "Leave Ledger Entry",
			"employee": employee,
			"leave_type": leave_type,
			"transaction_type": ref_doctype,
			"transaction_name": ref_name,
			"custom_marker": marker,
			"leaves": leaves,
			"from_date": from_date,
			"to_date": to_date,
			"is_carry_forward": 0,
			"is_expired": 0,
			"is_lwp": 0,
		}
	)
	entry.insert(ignore_permissions=True)
	if entry.meta.is_submittable:
		entry.submit()


def run_leave_credit_job():
	"""Runs daily; self-guards to only act on 1 Jan / 1 Jul, and is idempotent
	per (employee, leave_type, year) via the ledger transaction_name marker
	so a re-run on the same day is a no-op."""
	today_date = getdate(today())
	if today_date.day != 1 or today_date.month not in (1, 7):
		return

	settings = get_settings()
	is_new_year = today_date.month == 1
	period_marker = f"{today_date.year}-{'H1' if is_new_year else 'H2'}"

	for employee in frappe.get_all("Employee", filters={"status": "Active"}, pluck="name"):
		if is_new_year:
			_credit_if_new(employee, "Casual Leave", settings.cl_annual_credit, period_marker, reset=True)
		_credit_if_new(employee, "Earned Leave", settings.el_credit_per_halfyear, period_marker, cap=settings.el_max_accumulation)
		_credit_if_new(employee, "Half Pay Leave", settings.hpl_credit_per_halfyear, period_marker)


def _credit_if_new(employee, leave_type, amount, period_marker, cap=None, reset=False):
	marker = f"Credit {leave_type} {period_marker}"
	if frappe.db.exists("Leave Ledger Entry", {"employee": employee, "custom_marker": marker}):
		return

	credit_amount = amount
	if cap:
		current = _leave_balance(employee, leave_type, today())
		credit_amount = max(0, min(amount, cap - current))
		if credit_amount <= 0:
			return

	if reset:
		current = _leave_balance(employee, leave_type, today())
		if current:
			_adjust_ledger(employee, leave_type, -current, today(), today(), marker=f"{marker} (reset)")

	_adjust_ledger(employee, leave_type, credit_amount, today(), today(), marker=marker)
