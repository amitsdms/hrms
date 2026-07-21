# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Employee"), "fieldname": "name", "fieldtype": "Link", "options": "Employee", "width": 120},
		{"label": _("Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
		{"label": _("Sevarth ID"), "fieldname": "custom_sevarth_id", "fieldtype": "Data", "width": 120},
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 150},
		{"label": _("Designation"), "fieldname": "designation", "fieldtype": "Link", "options": "Designation", "width": 150},
		{"label": _("Category"), "fieldname": "custom_category", "fieldtype": "Data", "width": 90},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 90},
	]

	dept_filters = {}
	if filters.get("department"):
		dept_filters["department"] = filters["department"]
	if filters.get("status"):
		dept_filters["status"] = filters["status"]

	data = frappe.get_all(
		"Employee",
		filters=dept_filters,
		fields=[
			"name", "employee_name", "custom_sevarth_id", "department",
			"designation", "custom_category", "status",
		],
		order_by="employee_name asc",
	)
	return columns, data
