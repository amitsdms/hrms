# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe import _
from frappe.model.document import Document


class ServiceBookEntry(Document):
	def on_cancel(self):
		frappe.throw(_("Service book is append-only / सेवा पुस्तक अपरिवर्तनीय आहे"))
