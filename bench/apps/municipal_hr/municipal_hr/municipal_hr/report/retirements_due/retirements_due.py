# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Employees retiring within the next 24 months (FSD §4.9 R7)."""

import frappe
from frappe import _
from frappe.utils import add_months, today


def execute(filters=None):
	columns = [
		{"label": _("Employee"), "fieldname": "name", "fieldtype": "Link", "options": "Employee", "width": 120},
		{"label": _("Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 150},
		{"label": _("Designation"), "fieldname": "designation", "fieldtype": "Link", "options": "Designation", "width": 150},
		{"label": _("Retirement Date"), "fieldname": "custom_retirement_date", "fieldtype": "Date", "width": 130},
	]

	horizon = add_months(today(), 24)
	data = frappe.get_all(
		"Employee",
		filters={
			"status": "Active",
			"custom_retirement_date": ["between", [today(), horizon]],
		},
		fields=["name", "employee_name", "department", "designation", "custom_retirement_date"],
		order_by="custom_retirement_date asc",
	)
	return columns, data
