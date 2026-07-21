# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Component"), "fieldname": "salary_component", "fieldtype": "Data", "width": 220},
		{"label": _("Type"), "fieldname": "type", "fieldtype": "Data", "width": 100},
		{"label": _("Total Amount"), "fieldname": "total", "fieldtype": "Currency", "width": 150},
	]

	if not filters.get("payroll_entry"):
		return columns, []

	rows = []
	for parentfield, label in (("earnings", "Earning"), ("deductions", "Deduction")):
		table = "Salary Detail"
		data = frappe.db.sql(
			f"""
			select sd.salary_component, sum(sd.amount) as total
			from `tab{table}` sd
			join `tabSalary Slip` ss on ss.name = sd.parent
			where ss.payroll_entry = %(payroll_entry)s and ss.docstatus = 1
				and sd.parentfield = %(parentfield)s
			group by sd.salary_component
			order by sd.salary_component asc
			""",
			{"payroll_entry": filters["payroll_entry"], "parentfield": parentfield},
			as_dict=True,
		)
		for d in data:
			rows.append({"salary_component": d.salary_component, "type": label, "total": d.total})

	return columns, rows
