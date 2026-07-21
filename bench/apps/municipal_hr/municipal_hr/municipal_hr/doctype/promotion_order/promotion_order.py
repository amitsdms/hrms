# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _
from frappe.model.document import Document

from municipal_hr.municipal_hr.payroll_rules import compute_fixation
from municipal_hr.municipal_hr.service_book import add_entry


class PromotionOrder(Document):
	def validate(self):
		if frappe.db.get_value("Employee", self.employee, "custom_de_pending"):
			frappe.throw(_("Blocked: departmental enquiry pending / विभागीय चौकशी प्रलंबित"))

	def on_submit(self):
		employee = frappe.get_doc("Employee", self.employee)
		employee.db_set("designation", self.to_designation)

		add_entry(
			employee=self.employee,
			entry_type="PROMOTION",
			entry_date=self.order_date,
			desc_en=f"Promoted from {self.from_designation or ''} to {self.to_designation} (Order {self.order_no or self.name})",
			desc_mr=f"{self.from_designation or ''} वरून {self.to_designation} पदावर पदोन्नती (आदेश {self.order_no or self.name})",
			ref_doc=self,
		)

		if employee.custom_matrix_level is not None:
			# ponytail: FSD doesn't define a Designation -> pay matrix level map, so a
			# promotion is assumed to move exactly one matrix level. Add a level field
			# on Designation (or on this DocType) if promotions ever skip/repeat levels.
			fixation_data = compute_fixation(self.employee, to_level=employee.custom_matrix_level + 1)
			fixation = frappe.get_doc(
				{
					"doctype": "Pay Fixation",
					"employee": self.employee,
					"fixation_date": self.order_date,
					"promotion_order": self.name,
					**fixation_data,
				}
			)
			fixation.insert(ignore_permissions=True)
			self.db_set("pay_fixation", fixation.name)
