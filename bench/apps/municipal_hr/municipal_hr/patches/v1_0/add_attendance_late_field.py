# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def execute():
	create_custom_fields(
		{
			"Attendance": [
				{
					"fieldname": "custom_late_mins",
					"label": "Late (mins)",
					"fieldtype": "Int",
					"insert_after": "in_time",
					"non_negative": 1,
					"read_only": 1,
				}
			]
		},
		update=True,
	)
