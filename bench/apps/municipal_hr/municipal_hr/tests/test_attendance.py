# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

from unittest.mock import MagicMock

import frappe
from frappe.tests.utils import FrappeTestCase

from municipal_hr.municipal_hr.adapters.biometric import ingest


class TestAttendance(FrappeTestCase):
	def test_ingest_mapped_unmapped_duplicate(self):
		employee = self._get_test_employee()
		frappe.db.set_value("Employee", employee, "attendance_device_id", "DEV001")

		device = MagicMock(name="TestDevice", device_emp_field="attendance_device_id")
		device.device_name = "TestDevice"
		device.name = "TestDevice"

		punches = [
			{"emp_code": "DEV001", "timestamp": "2026-07-01 10:00:00", "log_type": "IN"},
			{"emp_code": "DEV999", "timestamp": "2026-07-01 10:05:00", "log_type": "IN"},  # unmapped
		]
		result = ingest(punches, device)
		self.assertEqual(result["ingested"], 1)
		self.assertEqual(result["unmapped"], 1)

		# re-ingest the same mapped punch -> duplicate
		result2 = ingest([punches[0]], device)
		self.assertEqual(result2["duplicate"], 1)
		self.assertEqual(result2["ingested"], 0)

	def _get_test_employee(self):
		existing = frappe.db.get_value("Employee", {"employee_name": "Test Attendance Employee"}, "name")
		if existing:
			return existing
		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": "Test Attendance Employee",
				"first_name": "Test Attendance",
				"gender": "Male",
				"date_of_birth": "1990-01-01",
				"date_of_joining": frappe.utils.today(),
				"company": frappe.get_all("Company", limit=1)[0].name,
			}
		)
		emp.insert(ignore_permissions=True)
		return emp.name
