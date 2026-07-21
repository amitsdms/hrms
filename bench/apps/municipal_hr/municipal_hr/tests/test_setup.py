# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase


class TestSetup(FrappeTestCase):
	def test_custom_roles_exist(self):
		for role in ("Establishment Clerk", "Payroll Officer", "Dept Head", "HRMS Auditor"):
			self.assertTrue(frappe.db.exists("Role", role), f"Role {role} missing")

	def test_settings_single_loads_with_defaults(self):
		settings = frappe.get_single("Municipal HR Settings")
		self.assertEqual(settings.da_rate_pct, 55.0)
		self.assertEqual(settings.cl_annual_credit, 8)
		self.assertEqual(settings.retirement_age_years, 58)

	def test_workspace_present(self):
		self.assertTrue(frappe.db.exists("Workspace", "Municipal HR"))
