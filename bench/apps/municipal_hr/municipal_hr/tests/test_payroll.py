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
