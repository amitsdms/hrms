# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import json

import frappe
from frappe import _
from frappe.model.document import Document


class MunicipalHRSettings(Document):
	def validate(self):
		if self.pt_slab_json:
			try:
				json.loads(self.pt_slab_json)
			except ValueError:
				frappe.throw(_("PT Slab must be valid JSON / पीटी स्लॅब वैध JSON असणे आवश्यक आहे"))


def get_settings():
	"""Cached accessor — every threshold/rate in the app must be read through here,
	never hardcoded. Cache is invalidated automatically by Frappe on Document save."""
	return frappe.get_cached_doc("Municipal HR Settings")
