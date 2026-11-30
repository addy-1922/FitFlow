#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

# Repair stale vendor CSS paths and remove optional sourcemap references before
# Django/WhiteNoise rewrites static URLs into the production manifest.
python scripts/repair_static_assets.py
python manage.py collectstatic --noinput
python manage.py migrate --noinput
