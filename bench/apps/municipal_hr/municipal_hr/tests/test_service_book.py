# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase

from municipal_hr.municipal_hr.service_book import add_entry


class TestServiceBook(FrappeTestCase):
	def test_append_only_cannot_cancel(self):
		entry = add_entry(
			employee=self._get_test_employee(),
			entry_type="OTHER",
			entry_date=frappe.utils.today(),
			desc_en="Test entry",
			desc_mr="चाचणी नोंद",
		)
		self.assertEqual(entry.docstatus, 1)
		with self.assertRaises(frappe.ValidationError):
			entry.cancel()

	def test_idempotent_per_ref(self):
		employee = self._get_test_employee()
		ref = frappe.get_doc("Employee", employee)

		first = add_entry(
			employee=employee,
			entry_type="APPOINTMENT",
			entry_date=frappe.utils.today(),
			desc_en="Appointed",
			desc_mr="नियुक्ती",
			ref_doc=ref,
		)
		second = add_entry(
			employee=employee,
			entry_type="APPOINTMENT",
			entry_date=frappe.utils.today(),
			desc_en="Appointed",
			desc_mr="नियुक्ती",
			ref_doc=ref,
		)
		self.assertEqual(first.name, second.name)

	def test_auto_entry_on_employee_create(self):
		employee_name = self._get_test_employee()
		count = frappe.db.count(
			"Service Book Entry", {"employee": employee_name, "entry_type": "APPOINTMENT"}
		)
		self.assertEqual(count, 1)

	def _get_test_employee(self):
		existing = frappe.db.get_value("Employee", {"employee_name": "Test SB Employee"}, "name")
		if existing:
			return existing
		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": "Test SB Employee",
				"first_name": "Test SB",
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": frappe.utils.today(),
				"company": frappe.get_all("Company", limit=1)[0].name,
			}
		)
		emp.insert(ignore_permissions=True)
		return emp.name
