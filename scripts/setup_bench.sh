#!/bin/bash
set -e

PROJECT_ROOT=$(cd "$(dirname "$0")/.." && pwd)
SITE_NAME="hrms.local"
BENCH_DIR="$PROJECT_ROOT/bench"

echo "===== Municipal HRMS Setup ====="
echo "Project root: $PROJECT_ROOT"
echo "Bench directory: $BENCH_DIR"

# Check Python
python3 --version || { echo "Python 3 required"; exit 1; }

# Install bench globally if missing
if ! command -v bench &> /dev/null; then
    echo "Installing Frappe Bench..."
    pip install frappe-bench
fi

# Create bench directory
if [ ! -d "$BENCH_DIR" ]; then
    echo "Creating Frappe Bench..."
    cd "$PROJECT_ROOT"
    bench init "$BENCH_DIR" --frappe-branch version-15 --verbose
fi

cd "$BENCH_DIR"

# Create site
if ! bench list-sites | grep -q "^$SITE_NAME$"; then
    echo "Creating site: $SITE_NAME"
    bench new-site "$SITE_NAME" --mariadb-root-password "" --admin-password admin --force
fi

# Install ERPNext and Frappe HR
echo "Installing ERPNext and Frappe HR..."
bench get-app erpnext --branch version-15 2>/dev/null || true
bench get-app hrms --branch version-15 2>/dev/null || true
bench --site "$SITE_NAME" install-app erpnext
bench --site "$SITE_NAME" install-app hrms

# Create municipal_hr app
if [ ! -d "apps/municipal_hr" ]; then
    echo "Creating municipal_hr app..."
    bench new-app municipal_hr --module Municipal\ HR
fi

bench --site "$SITE_NAME" install-app municipal_hr

# Install fonts
echo "Installing Devanagari fonts..."
if ! fc-list | grep -q "Noto Sans"; then
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install font-noto-sans-devanagari 2>/dev/null || echo "Fonts may need manual install"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get install -y fonts-noto-core fonts-noto-sans-devanagari 2>/dev/null || true
    fi
fi

# Migrate
echo "Running migrations..."
bench --site "$SITE_NAME" migrate

echo ""
echo "===== Setup Complete ====="
echo "Bench directory: $BENCH_DIR"
echo "Site: $SITE_NAME (http://localhost:8000)"
echo "Admin password: admin"
echo ""
echo "Next steps:"
echo "1. cd $BENCH_DIR"
echo "2. bench start (runs dev server)"
echo "3. Visit http://localhost:8000, login as Administrator/admin"
