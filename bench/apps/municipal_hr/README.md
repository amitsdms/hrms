# Municipal HR

Municipal Corporation HR Management System — the custom Frappe app layered on
Frappe HR v15 for a municipal corporation: sanctioned posts, append-only
service book, biometric attendance, MCS leave rules, 7th CPC payroll,
transfer/promotion orders, and a bilingual Next.js employee portal.

See `docs/FSD_MunicipalHRMS_Frappe_20260720.md` at the project root for the
full functional specification. This app never modifies `frappe`, `erpnext`,
or `hrms` — all behavior is added via hooks, fixtures, custom fields, and new
DocTypes in this app only.

## Install

```bash
bench get-app municipal_hr /path/to/this/app
bench --site hrms.local install-app municipal_hr
```

## License

Proprietary — Stark Digital Media Services Pvt. Ltd.
