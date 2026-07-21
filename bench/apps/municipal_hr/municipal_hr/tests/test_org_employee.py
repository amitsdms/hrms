# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase


class TestOrgEmployee(FrappeTestCase):
	def setUp(self):
		self.company = frappe.get_all("Company", limit=1)[0].name
		self.department = self._get_or_create_department()
		self.designation = self._get_or_create_designation()

	def test_vacancy_guard_blocks_full_post(self):
		post = self._make_post(sanctioned_count=1)
		self._make_employee(post.name)  # fills the only vacancy

		with self.assertRaises(frappe.ValidationError):
			self._make_employee(post.name)

	def test_filled_count_recomputes_on_assign(self):
		post = self._make_post(sanctioned_count=2)
		self._make_employee(post.name)
		post.reload()
		self.assertEqual(post.filled_count, 1)

	def test_sanction_below_filled_throws(self):
		post = self._make_post(sanctioned_count=2)
		self._make_employee(post.name)
		post.reload()
		post.sanctioned_count = 0
		with self.assertRaises(frappe.ValidationError):
			post.save()

	def test_retirement_date_computed(self):
		settings = frappe.get_single("Municipal HR Settings")
		emp = self._make_employee(None, dob="1990-06-15")
		expected_year = 1990 + settings.retirement_age_years
		self.assertEqual(frappe.utils.getdate(emp.custom_retirement_date).year, expected_year)

	def test_service_book_appointment_entry_created(self):
		emp = self._make_employee(None)
		count = frappe.db.count(
			"Service Book Entry", {"employee": emp.name, "entry_type": "APPOINTMENT"}
		)
		self.assertEqual(count, 1)

	def _get_or_create_department(self):
		existing = frappe.db.get_value(
			"Department", {"department_name": "Test Dept", "company": self.company}, "name"
		)
		if existing:
			return existing
		dept = frappe.get_doc(
			{"doctype": "Department", "department_name": "Test Dept", "company": self.company}
		)
		dept.insert(ignore_permissions=True)
		return dept.name

	def _get_or_create_designation(self):
		if frappe.db.exists("Designation", "Test Designation"):
			return "Test Designation"
		desig = frappe.get_doc({"doctype": "Designation", "designation_name": "Test Designation"})
		desig.insert(ignore_permissions=True)
		return desig.name

	def _make_post(self, sanctioned_count):
		# Fresh Designation per call — Sanctioned Post autonames as
		# "{department}-{designation}", and tests reuse the same Department.
		desig = frappe.get_doc(
			{"doctype": "Designation", "designation_name": frappe.generate_hash(length=8)}
		)
		desig.insert(ignore_permissions=True)
		self.designation = desig.name

		post = frappe.get_doc(
			{
				"doctype": "Sanctioned Post",
				"department": self.department,
				"designation": self.designation,
				"sanctioned_count": sanctioned_count,
			}
		)
		post.insert(ignore_permissions=True)
		return post

	def _make_employee(self, post_name, dob="1990-01-01"):
		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": frappe.generate_hash(length=8),
				"first_name": frappe.generate_hash(length=8),
				"gender": "Male",
				"date_of_birth": dob,
				"date_of_joining": frappe.utils.today(),
				"company": self.company,
				"department": self.department,
				"designation": self.designation,
				"custom_sanctioned_post": post_name,
			}
		)
		emp.insert(ignore_permissions=True)
		return emp
