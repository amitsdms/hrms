# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _
from frappe.model.document import Document

from municipal_hr.municipal_hr.doctype.sanctioned_post.sanctioned_post import recompute_post
from municipal_hr.municipal_hr.service_book import add_entry


class TransferOrder(Document):
	def validate(self):
		to_post = frappe.get_doc("Sanctioned Post", self.to_post)
		filled = frappe.db.count(
			"Employee",
			{"custom_sanctioned_post": to_post.name, "status": "Active", "name": ["!=", self.employee]},
		)
		if filled >= (to_post.sanctioned_count or 0):
			frappe.throw(_("Target post filled / लक्ष्य पद भरलेले"))

	def on_submit(self):
		employee = frappe.get_doc("Employee", self.employee)
		to_post = frappe.get_doc("Sanctioned Post", self.to_post)

		employee.db_set("department", to_post.department)
		employee.db_set("designation", to_post.designation)
		employee.db_set("custom_sanctioned_post", to_post.name)

		if self.from_post:
			recompute_post(self.from_post)
		recompute_post(self.to_post)

		add_entry(
			employee=self.employee,
			entry_type="TRANSFER",
			entry_date=self.order_date,
			desc_en=f"Transferred to {to_post.department} / {to_post.designation} (Order {self.order_no or self.name})",
			desc_mr=f"{to_post.department} / {to_post.designation} येथे बदली (आदेश {self.order_no or self.name})",
			ref_doc=self,
		)
