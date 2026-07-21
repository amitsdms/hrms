# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils.print_utils import get_print

from municipal_hr.municipal_hr.pdf import PRINT_HIDE_CSS, _prepare_html, get_chrome_path, render_via_chrome


class TestPdf(FrappeTestCase):
	def test_ignores_other_generators(self):
		"""wkhtmltopdf renders must fall through untouched."""
		self.assertIsNone(render_via_chrome(html="<p>x</p>", pdf_generator="wkhtmltopdf"))

	def test_action_banner_is_hidden(self):
		"""Frappe's Print/Get PDF banner lives in an external stylesheet that a
		file:// render never loads, so the rule must be re-injected inline."""
		prepared = _prepare_html("<html><head><title>t</title></head><body></body></html>")
		self.assertIn(PRINT_HIDE_CSS, prepared)
		self.assertLess(prepared.index(PRINT_HIDE_CSS), prepared.index("</head>"))

		headless = _prepare_html("<p>no head tag</p>")
		self.assertIn(PRINT_HIDE_CSS, headless)

	def test_service_book_pdf_renders(self):
		if not get_chrome_path():
			self.skipTest("Chrome/Chromium not installed")

		employee = self._make_employee()
		pdf = get_print("Employee", employee, print_format="Service Book", as_pdf=True)

		self.assertIsInstance(pdf, bytes)
		self.assertTrue(pdf.startswith(b"%PDF-"))
		self.assertIn(b"%%EOF", pdf[-1024:])
		# Devanagari must be embedded as a real subset, not dropped to tofu.
		self.assertIn(b"Devanagari", pdf)

	def test_payslip_format_renders(self):
		"""Guards the print format's Jinja — `frappe.get_single` is not exposed in
		Frappe's sandboxed Jinja and silently breaks the whole format."""
		slip = frappe.new_doc("Salary Slip")
		slip.update(
			{
				"employee_name": "Payslip Template Check",
				"designation": "Junior Clerk",
				"payment_days": 30,
				"gross_pay": 50000,
				"total_deduction": 5000,
				"net_pay": 45000,
			}
		)
		slip.append("earnings", {"salary_component": "Basic", "amount": 35400})
		slip.append("deductions", {"salary_component": "Professional Tax", "amount": 200})

		html = get_print(doc=slip, print_format="Municipal Payslip", as_pdf=False)
		self.assertIn("वेतन चिठ्ठी", html)
		self.assertIn("निव्वळ वेतन", html)

	def _make_employee(self):
		existing = frappe.db.get_value("Employee", {"employee_name": "PDF Test Employee"}, "name")
		if existing:
			return existing

		if not frappe.db.exists("Designation", "PDF Test Designation"):
			frappe.get_doc(
				{"doctype": "Designation", "designation_name": "PDF Test Designation"}
			).insert(ignore_permissions=True)

		emp = frappe.get_doc(
			{
				"doctype": "Employee",
				"employee_name": "PDF Test Employee",
				"first_name": "PDF Test Employee",
				"gender": "Male",
				"date_of_birth": "1985-03-12",
				"date_of_joining": "2010-06-01",
				"company": frappe.get_all("Company", limit=1)[0].name,
				"designation": "PDF Test Designation",
				"custom_name_mr": "पीडीएफ चाचणी कर्मचारी",
			}
		)
		emp.insert(ignore_permissions=True)
		return emp.name
