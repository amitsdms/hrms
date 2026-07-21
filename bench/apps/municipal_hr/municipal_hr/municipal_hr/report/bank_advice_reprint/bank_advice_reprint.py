# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Reprint view — displays the same rows municipal_hr.municipal_hr.payroll_rules.
get_bank_advice() exports as CSV, for on-screen review of a past Payroll Entry.
"""

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Employee Code"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 120},
		{"label": _("Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
		{"label": _("Account"), "fieldname": "bank_account_no", "fieldtype": "Data", "width": 150},
		{"label": _("IFSC"), "fieldname": "bank_name", "fieldtype": "Data", "width": 120},
		{"label": _("Net Pay"), "fieldname": "net_pay", "fieldtype": "Currency", "width": 120},
	]

	if not filters.get("payroll_entry"):
		return columns, []

	data = frappe.get_all(
		"Salary Slip",
		filters={"payroll_entry": filters["payroll_entry"], "docstatus": 1},
		fields=["employee", "employee_name", "bank_account_no", "bank_name", "net_pay"],
		order_by="employee_name asc",
	)
	return columns, data
