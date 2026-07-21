# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _


def execute(filters=None):
	columns = [
		{"label": _("Logged At"), "fieldname": "creation", "fieldtype": "Datetime", "width": 180},
		{"label": _("Detail"), "fieldname": "method", "fieldtype": "Data", "width": 500},
	]

	rows = frappe.get_all(
		"Error Log",
		filters={"method": "Unmapped Punch"},
		fields=["creation", "error"],
		order_by="creation desc",
	)

	data = [{"creation": r.creation, "method": r.error} for r in rows]
	return columns, data
