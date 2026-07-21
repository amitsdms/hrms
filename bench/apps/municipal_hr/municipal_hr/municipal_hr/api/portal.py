# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""The ONLY surface the Next.js portal is allowed to call (FSD §4.8 / §5) —
every method here is employee-scoped to frappe.session.user and returns
bilingual-ready JSON. The portal must never hit /api/resource directly.
"""

import base64

import frappe
from frappe import _
from frappe.utils import getdate

from municipal_hr.municipal_hr.leave_rules import _leave_balance, can_cancel_leave


def _current_employee():
	employee = frappe.db.get_value("Employee", {"user_id": frappe.session.user}, "name")
	if not employee:
		frappe.throw(_("No employee record linked to this account"), frappe.PermissionError)
	return employee


def _assert_owns(employee_on_doc):
	if employee_on_doc != _current_employee():
		frappe.throw(_("Not permitted / परवानगी नाही"), frappe.PermissionError)


@frappe.whitelist()
def get_dashboard():
	employee = _current_employee()
	emp_doc = frappe.get_doc("Employee", employee)

	pending_count = frappe.db.count(
		"Leave Application", {"employee": employee, "status": ["in", ["Applied", "Recommended"]]}
	)
	last_slip = frappe.db.get_value(
		"Salary Slip",
		{"employee": employee, "docstatus": 1},
		["posting_date", "net_pay"],
		order_by="posting_date desc",
		as_dict=True,
	)

	return {
		"employee_name": emp_doc.employee_name,
		"employee_name_mr": emp_doc.custom_name_mr,
		"leave_balances": get_leave_balances(),
		"pending_approvals": pending_count,
		"last_payslip": last_slip,
	}


@frappe.whitelist()
def get_leave_balances():
	employee = _current_employee()
	leave_types = frappe.get_all(
		"Leave Type", fields=["name", "max_leaves_allowed", "custom_debit_multiplier"]
	)

	balances = []
	for lt in leave_types:
		available = _leave_balance(employee, lt.name)
		max_allowed = lt.max_leaves_allowed or 0
		balances.append(
			{
				"leave_type": lt.name,
				"available": available,
				"max_allowed": max_allowed,
				"percent": round((available / max_allowed) * 100, 1) if max_allowed else None,
			}
		)
	return balances


@frappe.whitelist()
def apply_leave(from_date, to_date, leave_type, reason=None):
	employee = _current_employee()

	leave = frappe.get_doc(
		{
			"doctype": "Leave Application",
			"employee": employee,
			"leave_type": leave_type,
			"from_date": from_date,
			"to_date": to_date,
			"description": reason,
		}
	)
	try:
		leave.insert()
	except frappe.ValidationError as e:
		frappe.throw(str(e))

	return {"name": leave.name, "status": leave.status}


@frappe.whitelist()
def get_leave_history(limit_start=0, limit_page_length=10):
	employee = _current_employee()
	return frappe.get_all(
		"Leave Application",
		filters={"employee": employee},
		fields=["name", "leave_type", "from_date", "to_date", "status", "description"],
		order_by="from_date desc",
		limit_start=limit_start,
		limit_page_length=limit_page_length,
	)


@frappe.whitelist()
def cancel_leave(name):
	employee = frappe.db.get_value("Leave Application", name, "employee")
	if not employee:
		frappe.throw(_("Leave application not found"))
	_assert_owns(employee)

	leave = frappe.get_doc("Leave Application", name)
	if not can_cancel_leave(leave):
		frappe.throw(_("Cannot cancel a leave that has already started / सुरू झालेली रजा रद्द करता येत नाही"))

	leave.status = "Cancelled"
	if leave.docstatus == 1:
		leave.cancel()
	else:
		leave.save()
	return {"name": leave.name, "status": leave.status}


@frappe.whitelist()
def get_payslips():
	employee = _current_employee()
	return frappe.get_all(
		"Salary Slip",
		filters={"employee": employee, "docstatus": 1},
		fields=["name", "posting_date", "start_date", "end_date", "net_pay"],
		order_by="posting_date desc",
	)


@frappe.whitelist()
def get_payslip_pdf(name):
	employee = frappe.db.get_value("Salary Slip", name, "employee")
	if not employee:
		frappe.throw(_("Payslip not found"))
	_assert_owns(employee)

	from frappe.utils.pdf import get_pdf
	from frappe.www.printview import get_html

	html = get_html("Salary Slip", name, print_format="Municipal Payslip")
	pdf_content = get_pdf(html)
	return {"filename": f"{name}.pdf", "content_base64": base64.b64encode(pdf_content).decode()}


@frappe.whitelist()
def get_profile():
	employee = _current_employee()
	emp = frappe.get_doc("Employee", employee)
	return {
		"employee": emp.name,
		"employee_name": emp.employee_name,
		"employee_name_mr": emp.custom_name_mr,
		"sevarth_id": emp.custom_sevarth_id,
		"date_of_birth": emp.date_of_birth,
		"department": emp.department,
		"designation": emp.designation,
		"cell_number": emp.cell_number,
		"personal_email": emp.personal_email,
		"current_address": emp.current_address,
		"retirement_date": emp.custom_retirement_date,
	}
