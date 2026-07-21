# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _
from frappe.model.document import Document


class SanctionedPost(Document):
	@property
	def vacancy(self):
		return (self.sanctioned_count or 0) - (self.filled_count or 0)

	def validate(self):
		validate_sanction(self)

	def recompute_filled(self):
		count = frappe.db.count("Employee", {"custom_sanctioned_post": self.name, "status": "Active"})
		if count != self.filled_count:
			self.db_set("filled_count", count, update_modified=False)


def validate_sanction(doc):
	if (doc.sanctioned_count or 0) < (doc.filled_count or 0):
		frappe.throw(
			_("Filled exceeds sanction / भरलेली पदे मंजुरीपेक्षा जास्त")
		)


def recompute_post(post_name):
	if not post_name:
		return
	post = frappe.get_doc("Sanctioned Post", post_name)
	post.recompute_filled()
