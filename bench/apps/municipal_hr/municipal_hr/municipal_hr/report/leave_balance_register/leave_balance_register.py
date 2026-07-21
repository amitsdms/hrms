# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _
from frappe.utils import today


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 120},
		{"label": _("Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
		{"label": _("Leave Type"), "fieldname": "leave_type", "fieldtype": "Link", "options": "Leave Type", "width": 150},
		{"label": _("Balance"), "fieldname": "balance", "fieldtype": "Float", "width": 100},
	]

	employee_clause = "and l.employee = %(employee)s" if filters.get("employee") else ""
	rows = frappe.db.sql(
		f"""
		select
			l.employee, e.employee_name, l.leave_type, sum(l.leaves) as balance
		from `tabLeave Ledger Entry` l
		join `tabEmployee` e on e.name = l.employee
		where l.docstatus = 1 and l.to_date <= %(as_on)s
		{employee_clause}
		group by l.employee, l.leave_type
		having balance != 0
		order by e.employee_name asc, l.leave_type asc
		""",
		{"as_on": today(), "employee": filters.get("employee")},
		as_dict=True,
	)
	return columns, rows
