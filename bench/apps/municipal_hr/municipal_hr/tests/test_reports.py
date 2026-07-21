# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase

from municipal_hr.municipal_hr.report.vacancy_position.vacancy_position import (
	execute as vacancy_execute,
)
from municipal_hr.municipal_hr.report.employee_register.employee_register import (
	execute as register_execute,
)


class TestReports(FrappeTestCase):
	def setUp(self):
		self.company = frappe.get_all("Company", limit=1)[0].name

	def test_vacancy_position_equals_sanctioned_minus_filled(self):
		dept = self._get_or_create_department()
		desig = frappe.get_doc(
			{"doctype": "Designation", "designation_name": frappe.generate_hash(length=8)}
		)
		desig.insert(ignore_permissions=True)

		post = frappe.get_doc(
			{
				"doctype": "Sanctioned Post",
				"department": dept,
				"designation": desig.name,
				"sanctioned_count": 5,
			}
		)
		post.insert(ignore_permissions=True)

		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": frappe.generate_hash(length=8),
				"first_name": frappe.generate_hash(length=8),
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": frappe.utils.today(),
				"company": self.company,
				"custom_sanctioned_post": post.name,
			}
		)
		emp.insert(ignore_permissions=True)

		_, rows = vacancy_execute({"department": dept})
		row = next(r for r in rows if r["designation"] == desig.name)
		self.assertEqual(row["vacancy"], row["sanctioned_count"] - row["filled_count"])
		self.assertEqual(row["vacancy"], 4)

	def test_employee_register_lists_created_employee(self):
		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": "Report Test Employee",
				"first_name": "Report Test",
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": frappe.utils.today(),
				"company": self.company,
			}
		)
		emp.insert(ignore_permissions=True)

		_, rows = register_execute({})
		self.assertTrue(any(r["name"] == emp.name for r in rows))

	def _get_or_create_department(self):
		existing = frappe.db.get_value(
			"Department", {"department_name": "Report Test Dept", "company": self.company}, "name"
		)
		if existing:
			return existing
		dept = frappe.get_doc(
			{"doctype": "Department", "department_name": "Report Test Dept", "company": self.company}
		)
		dept.insert(ignore_permissions=True)
		return dept.name
