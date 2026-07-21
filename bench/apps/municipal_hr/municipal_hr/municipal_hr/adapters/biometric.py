# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""HTTP_PULL biometric adapter (essl-style JSON). ADMS_PUSH is handled by a
separate whitelisted endpoint (municipal_hr.api.device.adms_push, §5) and
reuses ingest() below.

Unmapped device codes are logged to Error Log (title "Unmapped Punch") rather
than a dedicated DocType — the Unmapped Punches report (§UI-03) reads from
there, keeping this adapter free of new schema for a quarantine queue.
"""

import time

import frappe
import requests

from municipal_hr.municipal_hr.doctype.municipal_hr_settings.municipal_hr_settings import (
	get_settings,
)


def with_retry(op, retries=3, backoff=(1, 2, 4), severity="Warning"):
	for attempt in range(retries + 1):
		try:
			return op()
		except Exception:
			if attempt == retries:
				frappe.log_error(frappe.get_traceback(), f"Adapter failure [{severity}]")
				raise
			time.sleep(backoff[attempt])


def sync_all_devices():
	settings = get_settings()
	for device in frappe.get_all("Biometric Device", filters={"enabled": 1}, pluck="name"):
		try:
			pull_device(frappe.get_doc("Biometric Device", device), settings)
		except Exception:
			# with_retry already logged the traceback; keep syncing the remaining devices
			continue


def pull_device(device, settings=None):
	settings = settings or get_settings()

	def _fetch():
		headers = {}
		if settings.device_api_key:
			headers["Authorization"] = f"Bearer {settings.get_password('device_api_key')}"
		resp = requests.get(f"{device.host}/punches", headers=headers, timeout=15)
		resp.raise_for_status()
		return resp.json().get("punches", [])

	try:
		punches = with_retry(_fetch)
	except Exception:
		frappe.log_error(
			f"Device offline: {device.device_name} / डिव्हाइस ऑफलाइन: {device.device_name}",
			"DeviceUnreachable",
		)
		return {"ingested": 0, "unmapped": 0, "duplicate": 0}

	return ingest(punches, device)


def ingest(punches, device):
	ingested = unmapped = duplicate = 0

	for punch in punches:
		emp_code = punch.get("emp_code") or punch.get("employee_id")
		timestamp = punch.get("timestamp")
		if not emp_code or not timestamp:
			continue

		field = device.device_emp_field or "attendance_device_id"
		employee = frappe.db.get_value("Employee", {field: emp_code}, "name")

		if not employee:
			frappe.log_error(
				f"Unmapped code {emp_code} at {device.device_name} on {timestamp}",
				"Unmapped Punch",
			)
			unmapped += 1
			continue

		if frappe.db.exists(
			"Employee Checkin",
			{"employee": employee, "time": timestamp, "device_id": device.name},
		):
			duplicate += 1
			continue

		frappe.get_doc(
			{
				"doctype": "Employee Checkin",
				"employee": employee,
				"time": timestamp,
				"device_id": device.name,
				"log_type": punch.get("log_type"),
			}
		).insert(ignore_permissions=True)
		ingested += 1

	return {"ingested": ingested, "unmapped": unmapped, "duplicate": duplicate}
