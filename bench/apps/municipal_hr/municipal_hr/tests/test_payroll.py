# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase

from municipal_hr.municipal_hr.payroll_rules import compute_fixation, pt_slab


class TestPayroll(FrappeTestCase):
	def test_pt_slab_february_flat_amount(self):
		settings = frappe.get_single("Municipal HR Settings")
		self.assertEqual(pt_slab(50000, month=2), 300)

	def test_pt_slab_default_bracket(self):
		# uses the default slabs shipped in Municipal HR Settings.pt_slab_json
		self.assertEqual(pt_slab(5000, month=5), 0)
		self.assertEqual(pt_slab(9000, month=5), 175)
		self.assertEqual(pt_slab(15000, month=5), 200)

	def test_golden_slip_gpf_employee(self):
		"""End-to-end slip generation — guards the formula sandbox contract:
		component formulas may only reference plain fields (assignment/slip/
		employee), never frappe.* or module functions."""
		self._seed_matrix()
		if not frappe.db.exists("Fiscal Year", {"year_start_date": "2026-04-01"}):
			frappe.get_doc(
				{"doctype": "Fiscal Year", "year": "2026-2027",
				 "year_start_date": "2026-04-01", "year_end_date": "2027-03-31"}
			).insert(ignore_permissions=True)

		employee = self._make_employee(matrix_level=6, cell_index=4)  # basic 38700
		frappe.db.set_value("Employee", employee.name, {
			"custom_gpf_or_nps": "GPF",
			"date_of_joining": "2020-01-01",  # must predate the slip's payroll period
		})

		from municipal_hr.municipal_hr.payroll_rules import assign_structure
		ssa = assign_structure(employee.name)
		frappe.db.set_value("Salary Structure Assignment", ssa.name, "from_date", "2026-06-01")

		slip = frappe.get_doc(
			{"doctype": "Salary Slip", "employee": employee.name,
			 "start_date": "2026-06-01", "end_date": "2026-06-30", "posting_date": "2026-06-30"}
		)
		slip.insert(ignore_permissions=True)

		settings = frappe.get_single("Municipal HR Settings")
		amounts = {e.salary_component: e.amount for e in slip.earnings}
		amounts.update({d.salary_component: d.amount for d in slip.deductions})
		self.assertEqual(amounts["Basic"], 38700)
		self.assertEqual(amounts["Dearness Allowance"], 38700 * settings.da_rate_pct / 100)
		self.assertEqual(amounts["House Rent Allowance"], 38700 * settings.hra_class_pct / 100)
		self.assertEqual(amounts["General Provident Fund"], 38700 * settings.gpf_min_pct / 100)
		self.assertEqual(amounts["NPS Employee Contribution"], 0)
		self.assertEqual(amounts["Professional Tax"], 200)

	def test_pay_fixation_next_cell_after_match(self):
		self._seed_matrix()
		employee = self._make_employee(matrix_level=6, cell_index=4)  # basic 38700

		result = compute_fixation(employee.name, to_level=7)
		# first L7 cell with basic > 38700 is C1 (44900) -> step one further -> C2 (46200)
		self.assertEqual(result["to_cell"], 2)
		self.assertEqual(result["new_basic"], 46200)

	def _seed_matrix(self):
		samples = [
			(6, 4, 38700), (7, 1, 44900), (7, 2, 46200), (7, 3, 47600),
		]
		for level, cell, basic in samples:
			name = f"L{level}-C{cell}"
			if not frappe.db.exists("Pay Matrix Cell", name):
				frappe.get_doc(
					{"doctype": "Pay Matrix Cell", "matrix_level": level, "cell_index": cell, "basic": basic}
				).insert(ignore_permissions=True)

	def _make_employee(self, matrix_level, cell_index):
		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": frappe.generate_hash(length=8),
				"first_name": frappe.generate_hash(length=8),
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": frappe.utils.today(),
				"company": frappe.get_all("Company", limit=1)[0].name,
				"custom_matrix_level": matrix_level,
				"custom_cell_index": cell_index,
				"custom_gpf_or_nps": "NPS",
			}
		)
		emp.insert(ignore_permissions=True)
		return emp
