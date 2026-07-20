# Municipal HRMS on Frappe — Agent Rules

**Source of truth:** FSD_MunicipalHRMS_Frappe_20260720.md

## Build Order
Strict sequence: §4.1 → §4.2 → ... → §4.9. One feature block fully before next.

## Hard Rules

- **NEVER** edit frappe, erpnext, or hrms app code. All changes → `municipal_hr` app (hooks, fixtures, custom fields, DocTypes).
- Every Custom Field / Property Setter / Workflow / Role is a **FIXTURE** in `municipal_hr/fixtures/` — never DB-only config.
- All thresholds/rates read from **Municipal HR Settings** Single — never hardcode.
- Service Book Entry is **append-only**: no cancel/amend/delete paths.
- All user strings: `_()` + mr.csv (Marathi). Portal: i18n JSON.
- Portal talks **ONLY** to 8 whitelisted methods in `municipal_hr/api/portal.py` — never raw `/api/resource`.
- Database: **MariaDB only**. No Postgres/Neon.
- **DoD:** Each task is done when `bench` command or test passes — run it, don't assume.

## Tech Stack (Fixed)

| Layer | Tech |
|-------|------|
| Base | Frappe v15 + ERPNext v15 + Frappe HR v15 (installed, unmodified) |
| Custom | `municipal_hr` Frappe app (module "Municipal HR") |
| Database | MariaDB 10.6+ (Frappe-managed) |
| Portal | Next.js 15 (`apps-portal/`) consuming Frappe REST API |
| PDFs | wkhtmltopdf + Noto Sans Devanagari |
| DevOps | bench, supervisor+nginx (prod) |

## Commands

```
bench --site hrms.local migrate
bench --site hrms.local run-tests --app municipal_hr
bench export-fixtures --app municipal_hr
bench build
(portal) npm run dev / npm run test:e2e
```

## Design System

**Frappe Admin (Desk):** Professional, governance-focused, municipal branding, decluttered.
**Portal (Next.js):** Bilingual (EN/MR), light/dark theme, clean, minimal, employee-first.
