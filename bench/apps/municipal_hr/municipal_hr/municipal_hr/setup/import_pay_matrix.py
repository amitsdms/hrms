# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Loads the sample 7th CPC pay matrix (municipal_hr/setup/pay_matrix_sample.csv)
into Pay Matrix Cell records. This is placeholder data per FSD Clarification #3
— replace with the corporation's actual GR-approved matrix before payroll UAT.

Usage: bench execute municipal_hr.setup.import_pay_matrix.run
"""

import csv
import os

import frappe


def run():
	csv_path = os.path.join(os.path.dirname(__file__), "pay_matrix_sample.csv")
	with open(csv_path) as f:
		reader = csv.DictReader(f)
		count = 0
		for row in reader:
			level = int(row["matrix_level"])
			cell = int(row["cell_index"])
			name = f"L{level}-C{cell}"
			if frappe.db.exists("Pay Matrix Cell", name):
				continue
			frappe.get_doc(
				{
					"doctype": "Pay Matrix Cell",
					"matrix_level": level,
					"cell_index": cell,
					"basic": float(row["basic"]),
				}
			).insert(ignore_permissions=True)
			count += 1

	frappe.db.commit()
	print(f"Imported {count} Pay Matrix Cell records")
	return count
