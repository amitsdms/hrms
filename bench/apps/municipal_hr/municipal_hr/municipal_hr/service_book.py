# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Single entry point for writing to the append-only Service Book. Every
feature block that needs to record a career event (transfer, promotion,
suspension, leave record, pay fixation, ...) calls add_entry() instead of
creating Service Book Entry docs directly, so the idempotency guard lives
in exactly one place.
"""

import frappe


def add_entry(employee, entry_type, entry_date, desc_en, desc_mr, ref_doc=None):
	"""Create and submit a Service Book Entry. Idempotent per
	(ref_doctype, ref_name, entry_type) — calling twice for the same source
	document + entry type is a no-op and returns the existing entry."""

	ref_doctype = ref_doc.doctype if ref_doc else None
	ref_name = ref_doc.name if ref_doc else None

	if ref_doctype and ref_name:
		existing = frappe.db.exists(
			"Service Book Entry",
			{
				"ref_doctype": ref_doctype,
				"ref_name": ref_name,
				"entry_type": entry_type,
			},
		)
		if existing:
			return frappe.get_doc("Service Book Entry", existing)

	entry = frappe.get_doc(
		{
			"doctype": "Service Book Entry",
			"employee": employee,
			"entry_type": entry_type,
			"entry_date": entry_date,
			"description_en": desc_en,
			"description_mr": desc_mr,
			"ref_doctype": ref_doctype,
			"ref_name": ref_name,
		}
	)
	entry.insert(ignore_permissions=True)
	entry.submit()
	return entry
