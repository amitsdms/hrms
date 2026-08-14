# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Payroll doc_events + formula helper functions referenced by the
Municipal Standard Salary Structure's PT formula, plus the promotion→pay
fixation calculator (FR-6.2) and the bank advice export.
"""

import csv
import io
import json

import frappe
from frappe import _
from frappe.utils import getdate, today

from municipal_hr.municipal_hr.doctype.municipal_hr_settings.municipal_hr_settings import (
	get_settings,
)


def assign_structure(employee_name):
	"""Create a Salary Structure Assignment for `employee_name` on the
	Municipal Standard structure, with base pulled from that employee's
	current pay matrix cell."""
	employee = frappe.get_doc("Employee", employee_name)
	if not (employee.custom_matrix_level and employee.custom_cell_index is not None):
		frappe.throw(_("Employee has no pay matrix level/cell set"))

	cell_name = f"L{employee.custom_matrix_level}-C{employee.custom_cell_index}"
	basic = frappe.db.get_value("Pay Matrix Cell", cell_name, "basic")
	if basic is None:
		frappe.throw(_("No Pay Matrix Cell found for {0}").format(cell_name))

	# Snapshot rates onto the assignment: the salary slip formula sandbox can only
	# read plain fields (assignment + slip + employee), never Settings or frappe.*.
	settings = get_settings()
	projected_gross = basic * (1 + (settings.da_rate_pct or 0) / 100)
	assignment = frappe.get_doc(
		{
			"doctype": "Salary Structure Assignment",
			"employee": employee_name,
			"salary_structure": "Municipal Standard",
			"from_date": today(),
			"base": basic,
			"company": employee.company,
			"custom_da_rate_pct": settings.da_rate_pct,
			"custom_hra_pct": settings.hra_class_pct,
			"custom_gpf_pct": settings.gpf_min_pct,
			"custom_nps_emp_pct": settings.nps_employee_pct,
			"custom_nps_er_pct": settings.nps_employer_pct,
			"custom_pt_amount": pt_slab(projected_gross),
			"custom_pt_feb_amount": pt_slab(projected_gross, month=2),
		}
	)
	assignment.insert(ignore_permissions=True)
	assignment.submit()
	return assignment


def pt_slab(gross, month=None):
	"""Professional Tax per Maharashtra slabs stored in Municipal HR
	Settings.pt_slab_json. `month` is the salary slip's numeric month
	(1-12); February gets the flat special amount."""
	settings = get_settings()
	slabs = json.loads(settings.pt_slab_json or "{}")

	if month == 2 and "feb_default" in slabs:
		return slabs["feb_default"]

	for lower, upper, amount in slabs.get("default", []):
		if gross >= lower and (upper is None or gross <= upper):
			return amount
	return 0


def payroll_entry_validate(doc, method=None):
	settings = get_settings()
	start = getdate(doc.start_date)
	today_date = getdate(today())

	is_prior_or_current_month_unfrozen = (
		start.year == today_date.year and start.month == today_date.month
	) and today_date.day <= settings.attendance_freeze_day

	if is_prior_or_current_month_unfrozen:
		frappe.throw(_("Freeze attendance first / प्रथम हजेरी गोठवा"))


@frappe.whitelist()
def get_bank_advice(payroll_entry):
	"""Whitelisted CSV export: emp_code, name, account, IFSC, net."""
	frappe.only_for(("Payroll Officer", "HR Manager", "System Manager"))

	slips = frappe.get_all(
		"Salary Slip",
		filters={"payroll_entry": payroll_entry, "docstatus": 1},
		fields=["employee", "employee_name", "bank_account_no", "bank_name", "net_pay"],
	)

	buf = io.StringIO()
	writer = csv.writer(buf)
	writer.writerow(["Employee Code", "Name", "Account", "IFSC", "Net Pay"])
	for s in slips:
		writer.writerow([s.employee, s.employee_name, s.bank_account_no or "", s.bank_name or "", s.net_pay])

	frappe.response["type"] = "download"
	frappe.response["filecontent"] = buf.getvalue()
	frappe.response["filename"] = f"bank_advice_{payroll_entry}.csv"


def compute_fixation(employee_name, to_level):
	"""FR-6.2: new basic = first cell in target level with basic > current
	basic, then step one further cell."""
	employee = frappe.get_doc("Employee", employee_name)
	old_basic = frappe.db.get_value(
		"Pay Matrix Cell", f"L{employee.custom_matrix_level}-C{employee.custom_cell_index}", "basic"
	) or 0

	candidate_cells = frappe.get_all(
		"Pay Matrix Cell",
		filters={"matrix_level": to_level, "basic": [">", old_basic]},
		fields=["cell_index", "basic"],
		order_by="cell_index asc",
	)
	if not candidate_cells:
		frappe.throw(_("No pay matrix cell in level {0} exceeds current basic").format(to_level))

	base_cell_index = candidate_cells[0].cell_index
	stepped_cell_index = base_cell_index + 1

	new_basic = frappe.db.get_value("Pay Matrix Cell", f"L{to_level}-C{stepped_cell_index}", "basic")
	if new_basic is None:
		# no cell one step further exists in this level, use the matched cell itself
		stepped_cell_index = base_cell_index
		new_basic = candidate_cells[0].basic

	return {
		"from_level": employee.custom_matrix_level,
		"from_cell": employee.custom_cell_index,
		"old_basic": old_basic,
		"to_level": to_level,
		"to_cell": stepped_cell_index,
		"new_basic": new_basic,
	}
