# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Department"), "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 180},
		{"label": _("Designation"), "fieldname": "designation", "fieldtype": "Link", "options": "Designation", "width": 180},
		{"label": _("Sanctioned"), "fieldname": "sanctioned_count", "fieldtype": "Int", "width": 100},
		{"label": _("Filled"), "fieldname": "filled_count", "fieldtype": "Int", "width": 100},
		{"label": _("Vacant"), "fieldname": "vacancy", "fieldtype": "Int", "width": 100},
	]

	post_filters = {}
	if filters.get("department"):
		post_filters["department"] = filters["department"]

	rows = frappe.get_all(
		"Sanctioned Post",
		filters=post_filters,
		fields=["department", "designation", "sanctioned_count", "filled_count"],
		order_by="department asc, designation asc",
	)
	data = [
		{**r, "vacancy": (r.sanctioned_count or 0) - (r.filled_count or 0)}
		for r in rows
	]
	return columns, data
