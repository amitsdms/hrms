# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _

from municipal_hr.municipal_hr.doctype.seniority_snapshot.seniority_snapshot import generate


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Rank"), "fieldname": "rank", "fieldtype": "Int", "width": 60},
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 150},
		{"label": _("Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 200},
		{"label": _("Promotion Date"), "fieldname": "promotion_date", "fieldtype": "Date", "width": 130},
		{"label": _("Appointment Date"), "fieldname": "appointment_date", "fieldtype": "Date", "width": 130},
		{"label": _("Date of Birth"), "fieldname": "date_of_birth", "fieldtype": "Date", "width": 130},
	]

	if not filters.get("designation"):
		return columns, []

	snapshot = generate(filters["designation"])
	import json

	data = json.loads(snapshot.data)
	return columns, data
