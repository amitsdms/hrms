# Municipal HRMS — Build Roadmap

**Status:** Scaffolding phase  
**Objective:** Build 9 feature blocks (§4.1–§4.9) in strict sequence; achieve 100% DoD before release  
**Bilingual:** All strings in English + Marathi (देवनागरी)  

---

## Phase 1: Infrastructure & Setup (§4.1)

### INFRA-01: Bench Installation ✅ READY
- [ ] Run: `bash scripts/setup_bench.sh`
- [ ] Verify: `bench --site hrms.local list-apps` shows frappe, erpnext, hrms
- [ ] Check: Login screen at http://localhost:8000 works
- [ ] **DoD:** Site ready, can login as Administrator/admin

### INFRA-02: municipal_hr App ✅ READY
- [ ] Run: `cd bench && bench new-app municipal_hr --module "Municipal HR"`
- [ ] Run: `bench --site hrms.local install-app municipal_hr`
- [ ] Verify: `bench --site hrms.local list-apps` includes municipal_hr
- [ ] **DoD:** App installed, no errors on migrate

### INFRA-03: Municipal HR Settings (Single DocType) ⏳ TODO
- [ ] Create file: `municipal_hr/municipal_hr/doctype/municipal_hr_settings/municipal_hr_settings.json` (DocType meta)
- [ ] Create file: `municipal_hr/municipal_hr/doctype/municipal_hr_settings/municipal_hr_settings.py` (controller, defaults)
- [ ] Fields (FSD §2):
  - `attendance_grace_mins` = 15
  - `late_marks_per_half_cl` = 3
  - `biometric_sync_interval_mins` = 10
  - `biometric_protocol` = "HTTP_PULL"
  - `device_api_key` (Password field)
  - `cl_annual_credit` = 8
  - `el_credit_per_halfyear` = 15
  - `el_max_accumulation` = 300
  - `hpl_credit_per_halfyear` = 10
  - `da_rate_pct` = 55.0
  - `hra_class_pct` = 27.0
  - `nps_employee_pct` = 10.0, `nps_employer_pct` = 14.0
  - `gpf_min_pct` = 6.0
  - `pt_slab_json` (Text, Maharashtra slabs)
  - `retirement_age_years` = 58
  - `attendance_freeze_day` = 25
  - `portal_theme_default` = "light"
  - `corporation_name_en`, `corporation_name_mr`
- [ ] **DoD:** `bench --site hrms.local console` → `frappe.get_single("Municipal HR Settings").da_rate_pct == 55.0`

---

## Phase 2: Roles & Contract (Fixtures)

### CONTRACT-01: Roles & Docperm ⏳ TODO
- [ ] Create: `municipal_hr/fixtures/role.json` (4 custom roles + HR Manager/HR User/Employee reuse)
  - Establishment Clerk (can_create: Employee, Attendance; can_read: all HR)
  - Payroll Officer (can_submit: Payroll Entry; can_write: Salary Slip)
  - Dept Head (can_approve: Leave Application; read-only bulk)
  - HRMS Auditor (read-only on all HR + Municipal HR doctypes)
- [ ] Create: `municipal_hr/fixtures/custom_docperm.json`
- [ ] Update `hooks.py`: Register fixtures list
- [ ] **DoD:** Fresh migrate → `bench permission-table | grep "HRMS Auditor"` shows read-only perms

### CONTRACT-02: hooks.py & fixtures list ⏳ TODO
- [ ] Create: `municipal_hr/hooks.py` (boilerplate for all features)
  - `fixtures` = ["role", "custom_docperm", "custom_field", "leave_type", "leave_policy", "salary_component", "salary_structure", "workflow", "property_setter", "desk_workspace"]
  - `doc_events` = {} (filled per feature §4.2–§4.7)
  - `scheduler_events` = {} (filled per feature §4.4–§4.5)
  - `app_include_css` = ["public/css/desk_theme.css"]
  - `role_home_page` = {"Employee": "/portal"}
- [ ] **DoD:** `bench build && bench migrate` passes; no import errors

---

## Phase 3: Desk Branding & Workspace

### UI-01: Desk Theme & Workspace ⏳ TODO
- [ ] Create: `municipal_hr/public/css/desk_theme.css`
  - Brand colors (primary #2563EB, navbar background, button styles)
  - Corporation logo slot (img.municipal-logo)
  - Hide ERPNext/Frappe sidebar items for HR roles (Selling, Buying, Stock modules)
- [ ] Create: `municipal_hr/municipal_hr/workspace/municipal_hr/municipal_hr.json` (workspace fixture)
  - Title: "Municipal HR"
  - Shortcuts: Employees, Attendance, Leave Applications, Payroll Entry, Sanctioned Posts, Reports
  - Dashboard cards: Headcount, Today's Attendance %, Pending Leaves, Last Payroll Status
- [ ] **DoD:** Login → lands on Municipal HR workspace; no Selling/Buying/Stock visible to HR roles

### TEST-01: Setup Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_setup.py`
  - Verify roles exist (Establishment Clerk, Payroll Officer, Dept Head, HRMS Auditor)
  - Verify Municipal HR Settings single loads with defaults
  - Verify workspace Municipal HR present
- [ ] **DoD:** `bench --site hrms.local run-tests --app municipal_hr --module municipal_hr.tests.test_setup` green ✅

---

## Phase 4: Organization & Employee Master (§4.2)

### INFRA-04: Sanctioned Post DocType ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/doctype/sanctioned_post/`
  - Fields: `department` (Link), `designation` (Link), `sanctioned_count` (Int), `filled_count` (Int, read-only), `gr_reference` (Text)
  - Validate: `sanctioned_count >= filled_count` (throw if not)
  - Method: `recompute_filled()` (called on Employee create/update/delete)
- [ ] **DoD:** DocType installs; `bench --site hrms.local console` → create post, edit employee → vacancy updates

### CONTRACT-03: Custom Fields (Fixtures) ⏳ TODO
- [ ] Export: `municipal_hr/fixtures/custom_field.json`
  - Employee: `custom_sanctioned_post` (Link), `custom_sevarth_id` (unique), `custom_category` (OPEN/SC/ST/OBC/VJNT/SBC/EWS), `custom_de_pending` (Check), `custom_name_mr` (Marathi name), `custom_matrix_level` (Int), `custom_cell_index` (Int), `custom_gpf_or_nps` (GPF/NPS)
  - Leave Type: `custom_debit_multiplier` (default 1.0, CML=2.0)
  - Attendance: `custom_late_mins` (Int, late mark mins after grace)
- [ ] **DoD:** Fresh migrate → fields appear on Employee, Leave Type, Attendance forms

### SERVICE-01: Employee Hooks (employee_validate, employee_on_update, employee_after_insert) ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/emp_hooks.py`
  - `employee_validate()`: Check vacancy > 0 if assigning to post (throw if full)
  - `employee_on_update()`: Recompute filled_count both posts (from/to), create SUSPENSION SB entry if status changes to "Suspended"
  - `employee_after_insert()`: Create APPOINTMENT SB entry (auto-submit), compute retirement_date = dob + `retirement_age_years`
- [ ] Wire in `hooks.py`: `doc_events = {"Employee": {"validate": "emp_hooks.employee_validate", ...}}`
- [ ] **DoD:** Tests: (1) assign to full post → throws "No vacant"; (2) create employee → SB APPOINTMENT entry exists; (3) retirement date = DOB + 58 years

### TEST-02: Organization & Employee Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_org_employee.py`
  - State Transition Table (STT) tests from FSD §4.2
  - Vacancy guard, filled recompute, suspension SB, retirement date
- [ ] **DoD:** All tests green ✅

---

## Phase 5: Service Book (§4.3)

### INFRA-05: Service Book Entry DocType ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/doctype/service_book_entry/`
  - Fields: `employee` (Link), `entry_type` (Select: APPOINTMENT, CONFIRMATION, TRANSFER, ...), `entry_date` (Date), `description_en` (Text), `description_mr` (Text), `ref_doctype` (Link to DocType), `ref_name` (Dynamic Link)
  - Meta: `is_submittable = True`
  - Docperm: No delete/cancel/amend permissions (fixture)
  - on_cancel: `frappe.throw("Service book is append-only")`
- [ ] **DoD:** Submit entry, try to cancel → throws "append-only"; permission report shows no cancel/delete/amend

### SERVICE-02: Service Book Helper ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/service_book.py`
  - Function: `add_entry(employee, entry_type, date, desc_en, desc_mr, ref_doc=None)`
  - Logic: Idempotent per (ref_doctype, ref_name, entry_type); auto-submit
  - **DoD:** Call twice with same ref → creates one entry only

### UI-02: Service Book Print Format (Bilingual) ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/print_format/service_book/`
  - Layout: Corp crest slot, two-column EN/MR labels, Devanagari numerals for numbers in MR
  - Content: Chronological table of all entries
  - **DoD:** Print seeded employee → PDF shows "सेवा पुस्तक" correctly, no missing glyphs

### TEST-03: Service Book Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_service_book.py`
  - Append-only guard, idempotency, auto-entry on Employee create
  - **DoD:** All green ✅

---

## Phase 6: Attendance & Biometric Sync (§4.4)

### INFRA-06: Biometric Device DocType & Patch ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/doctype/biometric_device/`
  - Fields: `device_name`, `location`, `host`, `device_emp_field`, `enabled` (Check)
- [ ] Patch: `municipal_hr/patches/v1_0/add_attendance_late_field.py`
  - Add `custom_late_mins` (Int) custom field to Attendance
  - Register in `municipal_hr/patches.txt`
- [ ] Fixtures: Default Shift Type "General" (10:00–18:00, auto-attendance ON), Maharashtra 2026 Holiday List
- [ ] **DoD:** `bench migrate` runs patch once; Shift + Holiday load

### ADAPTER-01: Biometric Adapter ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/adapters/biometric.py`
  - Function: `pull_device(device)` (HTTP_PULL, essl-style JSON)
  - Retry helper: 3 retries with exp backoff
  - Function: `ingest(punches)` → Employee Checkin dedup, unmapped → Error Log
- [ ] **DoD:** Mock test: 3 ingested, 1 unmapped logged, duplicate skipped

### SERVICE-03: Attendance Rules ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/attendance_rules.py`
  - `attendance_before_save()`: Calculate `custom_late_mins` from Shift + grace
  - `attendance_validate()`: Freeze guard (throw if day > freeze_day for prior month OR Payroll Entry draft exists)
  - Job: `apply_late_mark_debits()` (monthly day 1) → 3 lates = −0.5 CL Leave Ledger Entry
  - **DoD:** Tests: grace boundary, 3 lates → one −0.5 entry (idempotent), freeze throw

### UI-03: Unmapped Punches Report ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/report/unmapped_punches/`
  - Lists quarantined codes with device + timestamp
  - **DoD:** Report queries and lists unmapped codes

### TEST-04: Attendance Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_attendance.py`
  - FSD §4.4 STT rows + error matrix (mocked)
  - **DoD:** Green ✅

---

## Phase 7: Leave (MCS Rules) & Workflow (§4.5)

### CONTRACT-04: Leave Types, Workflow, Leave Policy (Fixtures) ⏳ TODO
- [ ] Create: `municipal_hr/fixtures/leave_type.json` (9 types: EL, CL, HPL, CML, ML, PL, SCL, EOL, RH)
- [ ] Create: `municipal_hr/fixtures/workflow.json` (Municipal Leave Approval: Draft → Applied → Recommended → Approved/Rejected)
- [ ] Create: `municipal_hr/fixtures/leave_policy.json` (default policy for PERMANENT employees)
- [ ] **DoD:** Fresh migrate → all types visible; workflow on Leave Application

### SERVICE-04: Leave Rules ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/leave_rules.py`
  - `leave_validate()`: CML multiplier balance check (HPL >= 2×days)
  - `leave_on_submit()`: CML double-debit via Leave Ledger Entry; SB LEAVE_RECORD entry if >=30d EL or EOL
  - Jobs: Yearly (Jan 1) + half-yearly (Jul 1) credit jobs (CL reset to 8, EL +15 cap 300, HPL +10)
  - Idempotency per period
- [ ] **DoD:** Tests: CML 5d → HPL −10; jobs idempotent; SB entry on 30d EL

### TEST-05: Leave Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_leave.py`
  - FSD §4.5 STT rows
  - **DoD:** Green ✅

---

## Phase 8: Payroll — 7th CPC (§4.6)

### INFRA-07: Pay Matrix & Fixation DocTypes ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/doctype/pay_matrix_cell/` (level, cell, basic)
- [ ] Create: `municipal_hr/municipal_hr/doctype/pay_fixation/` (employee, from/to level/cell, old/new basic, fixation_date, promotion_order link)
- [ ] Script: `municipal_hr/municipal_hr/setup/import_pay_matrix.py` (CSV importer; sample S-1…S-20)
- [ ] **DoD:** `bench execute municipal_hr.setup.import_pay_matrix.run` loads sample; UK enforced

### CONTRACT-05: Salary Components & Structure (Fixtures) ⏳ TODO
- [ ] Export: `municipal_hr/fixtures/salary_component.json` (all components with formulas)
  - Earnings: BASIC, DA (via py formula reading Settings), HRA, TA (flat slab), WASH
  - Deductions: GPF, NPS_EMP, PT (slab fn), IT, RECOVERY
  - Employer: NPS_ER (statistical, not in net)
- [ ] Export: `municipal_hr/fixtures/salary_structure.json` ("Municipal Standard" structure)
- [ ] **DoD:** Fresh migrate → test slip preview shows DA = base × 55%

### SERVICE-05: Payroll Rules ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/payroll_rules.py`
  - `assign_structure(employee)`: Create Salary Structure Assignment, base from matrix cell
  - `pt_slab()`: Function returning PT slab (Feb 300 rule)
  - `payroll_entry_validate()`: Freeze guard
  - `get_bank_advice(payroll_entry)`: Whitelisted CSV export (emp_code, name, account, IFSC, net)
  - Pay fixation compute per FR-6.2 (next cell with basic > current, then +1 cell)
- [ ] **DoD:** Golden test: employee L6/C4, 2 LWP, GPF 10% → exact component amounts + net match fixture

### UI-04: Municipal Payslip Print Format (Bilingual) ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/print_format/municipal_payslip/`
  - Bilingual labels (मूळ वेतन / Basic Pay), Devanagari numerals in MR context
  - Corp header, signature block
- [ ] **DoD:** PDF renders without missing glyphs; totals match slip

### TEST-06: Payroll Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_payroll.py`
  - Golden slips ×3 profiles (GPF/NPS/EOL-heavy)
  - Freeze guard, bank CSV snapshot
- [ ] **DoD:** Green ✅

---

## Phase 9: Movement — Transfers, Promotions, Seniority (§4.7)

### INFRA-08: Transfer/Promotion/Seniority DocTypes ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/doctype/transfer_order/` (employee, from/to_post, order_no/date)
- [ ] Create: `municipal_hr/municipal_hr/doctype/promotion_order/` (employee, from/to_designation, order_no/date, pay_fixation link)
- [ ] Create: `municipal_hr/municipal_hr/doctype/seniority_snapshot/` (designation, snapshot_date, data JSON)
- [ ] Print formats: Bilingual order PDFs
- [ ] **DoD:** DocTypes install; order PDFs render

### SERVICE-06: Movement Cascade Logic (in controllers) ⏳ TODO
- [ ] Transfer Order on_submit: Vacancy guard, Employee dept/post update, SB TRANSFER, print
- [ ] Promotion Order validate: Check `custom_de_pending == 0` (throw if flag=1)
- [ ] Promotion Order on_submit: Employee designation update, SB PROMOTION, draft Pay Fixation
- [ ] Pay Fixation on_submit: New matrix cell per FR-6.2, Salary Structure Assignment update, SB PAY_FIXATION
- [ ] **DoD:** Tests: transfer fills/empties both posts; DE-flag → throw; fixation updates assignment

### UI-05: Seniority List Report ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/report/seniority_list/` (Query Report + snapshot button)
  - Order: (promotion_date DESC, appointment_date DESC, dob ASC)
- [ ] **DoD:** Ordering verified on 6-employee fixture set

### TEST-07: Movement Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_movement.py`
  - **DoD:** Green ✅

---

## Phase 10: Employee Portal (Next.js) (§4.8)

### CONTRACT-06: Portal Whitelisted Methods ⏳ TODO
- [ ] Create: `municipal_hr/municipal_hr/api/portal.py`
  - 8 whitelisted methods (all `@frappe.whitelist()`, employee-scoped):
    - `get_dashboard()` → dashboard data (greeting, balances, pending, last payroll)
    - `get_leave_balances()` → {type, available, carry, %, max}
    - `apply_leave(from_date, to_date, leave_type, reason)` → validates, creates Leave Application
    - `get_leave_history()` → paginated list of leave applications
    - `cancel_leave(name)` → cancels if pre-start
    - `get_payslips()` → list with month + net
    - `get_payslip_pdf(name)` → PDF base64
    - `get_profile()` → read-only employee data
  - Error messages: Bilingual
  - Security: Verify `frappe.session.user` owns employee record
- [ ] **DoD:** pytest: foreign-employee access attempt raises PermissionError; each method returns schema-stable JSON

### UI-06: Next.js Portal App ⏳ TODO
- [ ] Scaffold: `apps-portal/` (Next.js 15 + next-intl + Tailwind)
  - Directory: `app/[locale]/` (en, mr)
  - Pages: layout, page (dashboard), login/, leave/{apply,history}/, payslips/, profile/
  - Components: Card, Button, ThemeToggle, LocaleToggle, BreadcrumbNav
  - i18n: `src/i18n/{en,mr}.json`
  - Styles: CSS vars for theme tokens from design-system/MASTER.md
- [ ] Features:
  - Login via Frappe session auth (cookie)
  - Dashboard: greeting, leave balance chips, quick actions
  - Leave apply: date picker, overlap check, balance validation
  - Leave history: filterable, can cancel
  - Payslips: list + modal detail + PDF download
  - Profile: read-only + edit phone/email
  - Theme toggle: ☀️/🌙 → localStorage + system preference
  - Locale toggle: 🌐 EN/मराठी → localStorage + i18n
- [ ] Styling:
  - Light/dark theme via CSS vars
  - Mobile-first (375px → 768px → 1280px)
  - Accessibility: 4.5:1 contrast, keyboard nav, screen reader labels
  - Bilingual numerals: Devanagari in MR context via Intl.NumberFormat
- [ ] **DoD:** All portal STT (FSD §4.8) reproducible on dev bench; Lighthouse a11y ≥90; theme + locale persist

### TEST-08: Portal E2E Tests ⏳ TODO
- [ ] Create: `apps-portal/e2e/portal.spec.ts` (Playwright)
  - Scenarios: login → apply leave → see history → open payslip PDF → toggle theme/locale
- [ ] **DoD:** E2E green in CI vs seeded site

---

## Phase 11: Reports & Dashboard (§4.9)

### UI-07: Query Reports ⏳ TODO
- [ ] Create reports (bilingual column labels):
  - R1: Employee Register (list all employees with depts, designations, status)
  - R2: Vacancy Position (sanctioned, filled, vacant by dept)
  - R3: Attendance Summary (monthly summary by employee)
  - R4: Leave Balance Register (current balances + carry)
  - R5: Pay Bill (component totals per Payroll Entry)
  - R6: Bank Advice Reprint (from Payroll Entry)
  - R7: Retirements Due (24 months ahead)
  - Dashboard: headcount card, today present %, pending leaves, last payroll status
- [ ] **DoD:** Each report returns correct values on seed fixtures; R2 = sanctioned − filled; dashboard cards load <2s on 5k-employee seed

### TEST-09: Reports Tests ⏳ TODO
- [ ] Create: `municipal_hr/tests/test_reports.py`
  - **DoD:** Green ✅

---

## Summary Checklist

### Phase 1: Infrastructure ✅ READY
- [x] INFRA-01: Bench setup script
- [x] INFRA-02: App scaffolding script
- [ ] INFRA-03: Municipal HR Settings

### Phase 2: Roles & Contract
- [ ] CONTRACT-01: Roles & docperms
- [ ] CONTRACT-02: hooks.py

### Phase 3: Desk
- [ ] UI-01: Theme & workspace
- [ ] TEST-01: Setup tests

### Phase 4: Organization
- [ ] INFRA-04: Sanctioned Post
- [ ] CONTRACT-03: Custom fields
- [ ] SERVICE-01: Employee hooks
- [ ] TEST-02: Org tests

### Phase 5: Service Book
- [ ] INFRA-05: Service Book Entry
- [ ] SERVICE-02: Helper
- [ ] UI-02: Print format
- [ ] TEST-03: Tests

### Phase 6: Attendance
- [ ] INFRA-06: Biometric + Patch
- [ ] ADAPTER-01: Biometric adapter
- [ ] SERVICE-03: Attendance rules
- [ ] UI-03: Unmapped report
- [ ] TEST-04: Tests

### Phase 7: Leave
- [ ] CONTRACT-04: Fixtures
- [ ] SERVICE-04: Leave rules
- [ ] TEST-05: Tests

### Phase 8: Payroll
- [ ] INFRA-07: Pay Matrix
- [ ] CONTRACT-05: Components
- [ ] SERVICE-05: Payroll rules
- [ ] UI-04: Payslip print
- [ ] TEST-06: Tests

### Phase 9: Movement
- [ ] INFRA-08: DocTypes
- [ ] SERVICE-06: Cascade logic
- [ ] UI-05: Seniority report
- [ ] TEST-07: Tests

### Phase 10: Portal
- [ ] CONTRACT-06: API methods
- [ ] UI-06: Next.js app
- [ ] TEST-08: E2E tests

### Phase 11: Reports
- [ ] UI-07: Query reports
- [ ] TEST-09: Tests

---

**Total:** 49 tasks  
**Estimated Duration:** 6–8 weeks (1 feature block per week)  
**Current Status:** Phase 1 scaffolding complete; ready to execute INFRA-03 → Phase 2–11

