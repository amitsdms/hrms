# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase


class TestMovement(FrappeTestCase):
	def setUp(self):
		self.company = frappe.get_all("Company", limit=1)[0].name
		self.dept_a = self._get_or_create_department("Dept A")
		self.dept_b = self._get_or_create_department("Dept B")
		self.designation = self._get_or_create_designation()

	def test_transfer_flips_filled_counts(self):
		post_a = self._make_post(self.dept_a, sanctioned_count=1)
		post_b = self._make_post(self.dept_b, sanctioned_count=1)
		emp = self._make_employee(post_a.name)

		order = frappe.get_doc(
			{
				"doctype": "Transfer Order",
				"employee": emp.name,
				"order_date": frappe.utils.today(),
				"from_post": post_a.name,
				"to_post": post_b.name,
			}
		)
		order.insert(ignore_permissions=True)
		order.submit()

		post_a.reload()
		post_b.reload()
		self.assertEqual(post_a.filled_count, 0)
		self.assertEqual(post_b.filled_count, 1)

	def test_promotion_blocked_when_de_pending(self):
		emp = self._make_employee(None)
		frappe.db.set_value("Employee", emp.name, "custom_de_pending", 1)

		order = frappe.get_doc(
			{
				"doctype": "Promotion Order",
				"employee": emp.name,
				"order_date": frappe.utils.today(),
				"to_designation": self.designation,
			}
		)
		with self.assertRaises(frappe.ValidationError):
			order.insert(ignore_permissions=True)

	def _get_or_create_department(self, name):
		full_name = f"{name} - {self.company[:2] if hasattr(self, 'company') else 'TC'}"
		if frappe.db.exists("Department", {"department_name": name, "company": self.company}):
			return frappe.db.get_value("Department", {"department_name": name, "company": self.company}, "name")
		dept = frappe.get_doc({"doctype": "Department", "department_name": name, "company": self.company})
		dept.insert(ignore_permissions=True)
		return dept.name

	def _get_or_create_designation(self):
		if frappe.db.exists("Designation", "Test Movement Designation"):
			return "Test Movement Designation"
		desig = frappe.get_doc({"doctype": "Designation", "designation_name": "Test Movement Designation"})
		desig.insert(ignore_permissions=True)
		return desig.name

	def _make_post(self, department, sanctioned_count):
		post = frappe.get_doc(
			{
				"doctype": "Sanctioned Post",
				"department": department,
				"designation": self.designation,
				"sanctioned_count": sanctioned_count,
			}
		)
		post.insert(ignore_permissions=True)
		return post

	def _make_employee(self, post_name):
		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": frappe.generate_hash(length=8),
				"first_name": frappe.generate_hash(length=8),
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": frappe.utils.today(),
				"company": self.company,
				"custom_sanctioned_post": post_name,
			}
		)
		emp.insert(ignore_permissions=True)
		return emp
