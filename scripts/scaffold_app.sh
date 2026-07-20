#!/bin/bash
set -e

PROJECT_ROOT=$(cd "$(dirname "$0")/.." && pwd)
BENCH_DIR="$PROJECT_ROOT/bench"
APP_DIR="$BENCH_DIR/apps/municipal_hr"

echo "===== Scaffolding municipal_hr App ====="

# Verify app exists
if [ ! -d "$APP_DIR" ]; then
    echo "Error: municipal_hr app not found at $APP_DIR"
    echo "Run: bash scripts/setup_bench.sh first"
    exit 1
fi

# Create directory structure for all DocTypes (FSD §3.2)
mkdir -p "$APP_DIR/municipal_hr/doctype/"
mkdir -p "$APP_DIR/municipal_hr/doctype/municipal_hr_settings"
mkdir -p "$APP_DIR/municipal_hr/doctype/sanctioned_post"
mkdir -p "$APP_DIR/municipal_hr/doctype/service_book_entry"
mkdir -p "$APP_DIR/municipal_hr/doctype/pay_matrix_cell"
mkdir -p "$APP_DIR/municipal_hr/doctype/pay_fixation"
mkdir -p "$APP_DIR/municipal_hr/doctype/transfer_order"
mkdir -p "$APP_DIR/municipal_hr/doctype/promotion_order"
mkdir -p "$APP_DIR/municipal_hr/doctype/seniority_snapshot"
mkdir -p "$APP_DIR/municipal_hr/doctype/biometric_device"

# Create fixtures directory
mkdir -p "$APP_DIR/municipal_hr/fixtures"

# Create modules
mkdir -p "$APP_DIR/municipal_hr/attendance_rules"
mkdir -p "$APP_DIR/municipal_hr/leave_rules"
mkdir -p "$APP_DIR/municipal_hr/payroll_rules"
mkdir -p "$APP_DIR/municipal_hr/api"
mkdir -p "$APP_DIR/municipal_hr/adapters"
mkdir -p "$APP_DIR/municipal_hr/setup"

# Create print formats
mkdir -p "$APP_DIR/municipal_hr/print_format/service_book"
mkdir -p "$APP_DIR/municipal_hr/print_format/municipal_payslip"

# Create reports
mkdir -p "$APP_DIR/municipal_hr/report"
for report in employee_register vacancy_position attendance_summary leave_balance_register pay_bill_register bank_advice_report retirements_due unmapped_punches seniority_list; do
    mkdir -p "$APP_DIR/municipal_hr/report/$report"
done

# Create tests
mkdir -p "$APP_DIR/municipal_hr/tests"

# Create i18n
mkdir -p "$APP_DIR/municipal_hr/translations"

# Create public assets
mkdir -p "$APP_DIR/municipal_hr/public/css"
mkdir -p "$APP_DIR/municipal_hr/public/js"

# Create workspace
mkdir -p "$APP_DIR/municipal_hr/workspace/municipal_hr"

# Create patches
mkdir -p "$APP_DIR/municipal_hr/patches/v1_0"

echo ""
echo "===== Directory Structure Created ====="
echo ""
echo "municipal_hr/:"
echo "  ├── doctype/ (10 DocTypes)"
echo "  ├── fixtures/ (roles, custom fields, workflows, etc.)"
echo "  ├── api/ (whitelisted methods for portal)"
echo "  ├── adapters/ (biometric sync, external integrations)"
echo "  ├── attendance_rules/ (§4.4 business logic)"
echo "  ├── leave_rules/ (§4.5 business logic)"
echo "  ├── payroll_rules/ (§4.6 business logic)"
echo "  ├── print_format/ (service book, payslip bilingual PDFs)"
echo "  ├── report/ (R1-R8 query reports)"
echo "  ├── workspace/ (Municipal HR workspace)"
echo "  ├── patches/ (DB migrations)"
echo "  ├── tests/ (test suite)"
echo "  ├── translations/ (mr.csv Marathi)"
echo "  └── public/ (CSS theme, JS)"
echo ""
echo "Next: Fill in each component per FSD tasks §4.1-§4.9"
