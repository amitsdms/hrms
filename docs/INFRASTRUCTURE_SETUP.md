# Infrastructure Setup Tasks

## Phase 1: Bench Setup

### INFRA-01: Frappe Bench Installation
- [ ] Script: `scripts/setup_bench.sh`
- [ ] Output: Bench directory with frappe/erpnext/hrms installed
- [ ] Site: `hrms.local` created with MariaDB
- [ ] DoD: `bench --site hrms.local list-apps` shows frappe, erpnext, hrms; login screen loads

### INFRA-02: municipal_hr App
- [ ] Create: `bench new-app municipal_hr --module "Municipal HR"`
- [ ] Install: `bench --site hrms.local install-app municipal_hr`
- [ ] DoD: `bench --site hrms.local list-apps` includes municipal_hr

### INFRA-03: Municipal HR Settings Single DocType
- [ ] Create: `municipal_hr/municipal_hr/doctype/municipal_hr_settings/`
- [ ] Fields: All from FSD §2 with sensible defaults
- [ ] DoD: `bench --site hrms.local console` → `frappe.get_single("Municipal HR Settings").da_rate_pct == 55.0`

## Phase 2: Roles & Permissions (Fixtures)

### CONTRACT-01: Roles & Docperm Fixtures
- [ ] Export: 4 custom roles (Establishment Clerk, Payroll Officer, Dept Head, HRMS Auditor)
- [ ] Fixture: `municipal_hr/fixtures/role.json` + `custom_docperm.json`
- [ ] DoD: `bench migrate` on fresh site recreates roles; permission report matches matrix

### CONTRACT-02: hooks.py
- [ ] Register fixtures, doc_events (placeholders), scheduler_events, CSS, role_home_page
- [ ] DoD: `bench build && bench migrate` clean; no import errors

## Phase 3: UI Setup

### UI-01: Desk Branding & Workspace
- [ ] CSS: `municipal_hr/public/css/desk_theme.css` (brand color, logo slot)
- [ ] Workspace: `municipal_hr/municipal_hr/workspace/municipal_hr/` fixture
- [ ] Hide: ERPNext modules (Selling, Buying, Stock) for HR roles
- [ ] DoD: Fresh login → Municipal HR workspace; no unnecessary modules visible

## Phase 4: Testing

### TEST-01: Setup Tests
- [ ] Test: `municipal_hr/tests/test_setup.py`
- [ ] Checks: Roles exist, settings single loads, workspace present
- [ ] DoD: `bench --site hrms.local run-tests --app municipal_hr --module municipal_hr.tests.test_setup` green

---

## Build Progression

Each phase must pass DoD before proceeding:

1. **INFRA-01** → Bench + site ready
2. **INFRA-02** → App installed
3. **INFRA-03** → Settings Single exists + defaults verified
4. **CONTRACT-01** → Roles created (can login as different roles)
5. **CONTRACT-02** → Fixtures registry complete
6. **UI-01** → Desk themed, workspace visible
7. **TEST-01** → All setup tests green ✅

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Bench install fails | Ensure Python 3.9+, pip upgraded, MariaDB running |
| Site already exists | `bench drop-site hrms.local --force` then retry |
| Fonts missing | Re-run font install, check `fc-list | grep Noto` |
| App install fails | `bench uninstall-app municipal_hr` then `bench new-app municipal_hr` |
| Migrate hangs | Check MariaDB connectivity, run `bench --site hrms.local console` to verify |

---

## Commands Cheat Sheet

```bash
# Bench
cd bench
bench --site hrms.local console              # Python REPL
bench --site hrms.local eval "print(1+1)"   # One-liner eval

# Database
bench --site hrms.local db-console           # MariaDB CLI

# Fixtures
bench export-fixtures --app municipal_hr     # Export all fixtures to municipal_hr/fixtures/

# Tests
bench --site hrms.local run-tests --app municipal_hr --verbose

# Build & Deploy
bench build
bench migrate
bench clear-website-cache
```
