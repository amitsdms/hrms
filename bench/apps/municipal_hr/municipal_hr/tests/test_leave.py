# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase

from municipal_hr.municipal_hr.leave_rules import _adjust_ledger, _leave_balance, run_leave_credit_job


class TestLeave(FrappeTestCase):
	def setUp(self):
		self.employee = self._get_test_employee()

	def test_cml_debits_hpl_double(self):
		_adjust_ledger(self.employee, "Half Pay Leave", 10, frappe.utils.today(), frappe.utils.today(), marker="seed")
		self._allocate("Commuted Leave")

		leave = frappe.get_doc(
			{
				"doctype": "Leave Application",
				"employee": self.employee,
				"leave_type": "Commuted Leave",
				"from_date": frappe.utils.add_days(frappe.utils.today(), 10),
				"to_date": frappe.utils.add_days(frappe.utils.today(), 14),
			}
		)
		leave.insert(ignore_permissions=True)
		leave.submit()

		balance = _leave_balance(self.employee, "Half Pay Leave", frappe.utils.today())
		self.assertEqual(balance, 10 - 10)  # 5 days * 2 = 10 debited

	def test_credit_job_idempotent(self):
		run_leave_credit_job()
		count_after_first = frappe.db.count("Leave Ledger Entry", {"employee": self.employee})
		run_leave_credit_job()
		count_after_second = frappe.db.count("Leave Ledger Entry", {"employee": self.employee})
		self.assertEqual(count_after_first, count_after_second)

	def _allocate(self, leave_type, days=30):
		allocation = frappe.get_doc(
			{
				"doctype": "Leave Allocation",
				"employee": self.employee,
				"leave_type": leave_type,
				"from_date": frappe.utils.add_days(frappe.utils.today(), -30),
				"to_date": frappe.utils.add_days(frappe.utils.today(), 60),
				"new_leaves_allocated": days,
			}
		)
		allocation.insert(ignore_permissions=True)
		allocation.submit()
		return allocation

	def _get_test_employee(self):
		existing = frappe.db.get_value("Employee", {"employee_name": "Test Leave Employee"}, "name")
		if existing:
			return existing
		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": "Test Leave Employee",
				"first_name": "Test Leave",
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": frappe.utils.today(),
				"company": frappe.get_all("Company", limit=1)[0].name,
			}
		)
		emp.insert(ignore_permissions=True)
		return emp.name
