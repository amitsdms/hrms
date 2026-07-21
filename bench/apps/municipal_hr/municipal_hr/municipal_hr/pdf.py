# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.
"""Chrome-headless PDF generator, registered via Frappe's `pdf_generator` hook.

Why this exists: the FSD specifies wkhtmltopdf, but upstream archived that
project in 2023 and Homebrew dropped it from core, so it cannot be installed on
the macOS dev machines. Frappe v15 ships a `pdf_generator` hook point precisely
so an app can supply an alternative engine — this module supplies "chrome".

Behaviour is deliberately conservative:
  * Only handles pdf_generator == "chrome"; anything else returns None so
    Frappe falls through to its normal wkhtmltopdf path.
  * If no Chrome/Chromium binary is found, returns None (again falling back to
    wkhtmltopdf) — so a Linux production box that *does* have wkhtmltopdf keeps
    working unchanged.
  * If Chrome is found but the render fails, raises rather than silently falling
    back, because the fallback would only produce a confusing
    "wkhtmltopdf not found" error.

Chrome renders Devanagari using the OS font stack (macOS ships Devanagari Sangam
MN / ITF Devanagari; on Linux install fonts-noto-devanagari), which is what the
bilingual service book and payslip formats need.
"""

import os
import shutil
import subprocess
import tempfile

import frappe
from frappe import _

# Checked in order; `chrome_path` in site/common site config always wins.
CHROME_CANDIDATES = (
	"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
	"/Applications/Chromium.app/Contents/MacOS/Chromium",
	"/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)
CHROME_COMMANDS = (
	"google-chrome-stable",
	"google-chrome",
	"chromium-browser",
	"chromium",
)

RENDER_TIMEOUT_SECONDS = 60

# Frappe hides the "Print / Get PDF" action banner via `.print-hide` in
# print.bundle.css, which is an *external* stylesheet. We render from a file://
# temp file, so that stylesheet never loads and the banner would be baked into
# every PDF. Re-assert the rule inline instead of trying to resolve site assets.
PRINT_HIDE_CSS = "<style>.print-hide,.action-banner{display:none !important}</style>"


def _prepare_html(html):
	html = html or ""
	if "</head>" in html:
		return html.replace("</head>", f"{PRINT_HIDE_CSS}</head>", 1)
	return PRINT_HIDE_CSS + html


def get_chrome_path():
	"""Resolve a Chrome/Chromium binary, or None if none is installed.

	Deployment config, not business config — so it lives in site_config.json
	(`"chrome_path": "..."`) alongside the db host, not in Municipal HR Settings.
	"""
	configured = frappe.conf.get("chrome_path")
	if configured:
		return configured if os.path.exists(configured) else None

	for candidate in CHROME_CANDIDATES:
		if os.path.exists(candidate):
			return candidate

	for command in CHROME_COMMANDS:
		found = shutil.which(command)
		if found:
			return found

	return None


def render_via_chrome(print_format=None, html=None, options=None, output=None, pdf_generator=None, **kwargs):
	"""Frappe `pdf_generator` hook. Returns PDF bytes, or None to fall through."""
	if pdf_generator != "chrome":
		return None

	chrome = get_chrome_path()
	if not chrome:
		# No Chrome here — let Frappe fall back to wkhtmltopdf.
		return None

	with tempfile.TemporaryDirectory(prefix="municipal_hr_pdf_") as tmpdir:
		source = os.path.join(tmpdir, "print.html")
		target = os.path.join(tmpdir, "print.pdf")

		with open(source, "w", encoding="utf-8") as f:
			f.write(_prepare_html(html))

		command = [
			chrome,
			"--headless=new",
			"--disable-gpu",
			"--no-sandbox",
			"--no-pdf-header-footer",
			# Do NOT pass --user-data-dir. With an explicit profile dir, Chrome 150
			# writes the PDF correctly and then never exits, so every render hits the
			# timeout below. Left implicit, new headless allocates its own ephemeral
			# profile, exits ~2s, and does not disturb a desktop Chrome that is
			# already running (verified with concurrent renders).
			"--no-first-run",
			"--no-default-browser-check",
			"--disable-background-networking",
			f"--print-to-pdf={target}",
			f"file://{source}",
		]

		try:
			subprocess.run(
				command,
				check=True,
				capture_output=True,
				timeout=RENDER_TIMEOUT_SECONDS,
			)
		except subprocess.TimeoutExpired:
			frappe.throw(_("PDF generation timed out / पीडीएफ निर्मितीस विलंब झाला"))
		except subprocess.CalledProcessError as e:
			frappe.log_error(
				f"Chrome exited {e.returncode}\n{(e.stderr or b'').decode(errors='replace')}",
				"Chrome PDF generation failed",
			)
			frappe.throw(_("PDF generation failed / पीडीएफ तयार करता आली नाही"))

		if not os.path.exists(target):
			frappe.throw(_("PDF generation failed / पीडीएफ तयार करता आली नाही"))

		with open(target, "rb") as f:
			return f.read()
