# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Employee doc_events — vacancy guard, filled-post recompute, service book entries.

Wired in hooks.py under doc_events["Employee"]. Keeps Employee-related municipal
rules in one place instead of scattering Client Scripts (FSD hard rule: business
logic never lives in Client Scripts).
"""

import frappe
from frappe import _
from frappe.utils import getdate

from municipal_hr.municipal_hr.doctype.municipal_hr_settings.municipal_hr_settings import (
	get_settings,
)
from municipal_hr.municipal_hr.doctype.sanctioned_post.sanctioned_post import recompute_post
from municipal_hr.municipal_hr.service_book import add_entry


def employee_validate(doc, method=None):
	if not doc.custom_sanctioned_post:
		return

	post = frappe.get_doc("Sanctioned Post", doc.custom_sanctioned_post)
	filled = frappe.db.count(
		"Employee",
		{
			"custom_sanctioned_post": post.name,
			"status": "Active",
			"name": ["!=", doc.name or ""],
		},
	)
	if filled >= (post.sanctioned_count or 0):
		frappe.throw(_("No vacant sanctioned post / रिक्त पद उपलब्ध नाही"))


def employee_on_update(doc, method=None):
	before = doc.get_doc_before_save()

	posts_to_recompute = set()
	if doc.custom_sanctioned_post:
		posts_to_recompute.add(doc.custom_sanctioned_post)
	if before and before.custom_sanctioned_post:
		posts_to_recompute.add(before.custom_sanctioned_post)
	for post in posts_to_recompute:
		recompute_post(post)

	if before and before.status != "Suspended" and doc.status == "Suspended":
		add_entry(
			employee=doc.name,
			entry_type="SUSPENSION",
			entry_date=frappe.utils.today(),
			desc_en="Suspended",
			desc_mr="निलंबित",
			ref_doc=doc,
		)


def employee_after_insert(doc, method=None):
	# Designation is optional on Employee, and a blank one would otherwise be
	# written into the service book as the literal string "None" — permanently,
	# since service book entries can never be amended.
	if doc.designation:
		desc_en = f"Appointed as {doc.designation}"
		desc_mr = f"{doc.designation} पदावर नियुक्ती"
	else:
		desc_en = "Appointed"
		desc_mr = "नियुक्ती"

	add_entry(
		employee=doc.name,
		entry_type="APPOINTMENT",
		entry_date=doc.date_of_joining or frappe.utils.today(),
		desc_en=desc_en,
		desc_mr=desc_mr,
		ref_doc=doc,
	)

	if doc.date_of_birth:
		settings = get_settings()
		dob = getdate(doc.date_of_birth)
		try:
			retirement = dob.replace(year=dob.year + settings.retirement_age_years)
		except ValueError:
			# 29 Feb DOB on a non-leap retirement year
			retirement = dob.replace(year=dob.year + settings.retirement_age_years, day=28)
		frappe.db.set_value("Employee", doc.name, "custom_retirement_date", retirement)
