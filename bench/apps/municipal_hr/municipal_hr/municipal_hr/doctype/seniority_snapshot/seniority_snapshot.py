# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import json

import frappe
from frappe.model.document import Document


class SenioritySnapshot(Document):
	pass


@frappe.whitelist()
def generate(designation):
	"""Order: promotion date desc, appointment date desc, DOB asc (FSD §4.7)."""
	rows = frappe.db.sql(
		"""
		select
			e.name as employee, e.employee_name, e.date_of_birth,
			(select max(sb.entry_date) from `tabService Book Entry` sb
				where sb.employee = e.name and sb.entry_type = 'PROMOTION' and sb.docstatus = 1) as promotion_date,
			(select min(sb.entry_date) from `tabService Book Entry` sb
				where sb.employee = e.name and sb.entry_type = 'APPOINTMENT' and sb.docstatus = 1) as appointment_date
		from `tabEmployee` e
		where e.designation = %s and e.status = 'Active'
		""",
		(designation,),
		as_dict=True,
	)

	# Order: promotion date desc -> appointment date desc -> DOB asc.
	# Python's sort is stable, so apply keys tertiary-first, primary-last.
	rows.sort(key=lambda r: r.date_of_birth or frappe.utils.getdate("2100-01-01"))
	rows.sort(key=lambda r: r.appointment_date or frappe.utils.getdate("1900-01-01"), reverse=True)
	rows.sort(key=lambda r: r.promotion_date or frappe.utils.getdate("1900-01-01"), reverse=True)

	data = [
		{
			"rank": i + 1,
			"employee": r.employee,
			"employee_name": r.employee_name,
			"promotion_date": str(r.promotion_date) if r.promotion_date else None,
			"appointment_date": str(r.appointment_date) if r.appointment_date else None,
			"date_of_birth": str(r.date_of_birth) if r.date_of_birth else None,
		}
		for i, r in enumerate(rows)
	]

	snapshot = frappe.get_doc(
		{
			"doctype": "Seniority Snapshot",
			"designation": designation,
			"snapshot_date": frappe.utils.today(),
			"data": json.dumps(data, indent=2),
		}
	)
	snapshot.insert(ignore_permissions=True)
	return snapshot
