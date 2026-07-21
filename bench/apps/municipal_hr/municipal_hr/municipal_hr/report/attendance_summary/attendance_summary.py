# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _
from frappe.utils import get_first_day, get_last_day, getdate


def execute(filters=None):
	filters = filters or {}
	month_date = getdate(filters.get("month") or frappe.utils.today())
	start = get_first_day(month_date)
	end = get_last_day(month_date)

	columns = [
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 120},
		{"label": _("Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
		{"label": _("Present"), "fieldname": "present", "fieldtype": "Int", "width": 90},
		{"label": _("Absent"), "fieldname": "absent", "fieldtype": "Int", "width": 90},
		{"label": _("On Leave"), "fieldname": "on_leave", "fieldtype": "Int", "width": 90},
		{"label": _("Late Marks"), "fieldname": "late_marks", "fieldtype": "Int", "width": 90},
	]

	rows = frappe.db.sql(
		"""
		select
			a.employee,
			e.employee_name,
			sum(a.status = 'Present') as present,
			sum(a.status = 'Absent') as absent,
			sum(a.status = 'On Leave') as on_leave,
			sum(a.custom_late_mins > 0) as late_marks
		from `tabAttendance` a
		join `tabEmployee` e on e.name = a.employee
		where a.attendance_date between %s and %s and a.docstatus = 1
		group by a.employee
		order by e.employee_name asc
		""",
		(start, end),
		as_dict=True,
	)
	return columns, rows
