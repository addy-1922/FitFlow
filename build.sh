#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

# The vendor Bootstrap bundle references its source map; keep a minimal map
# in the static tree so Django/WhiteNoise can resolve that reference.
python manage.py collectstatic --noinput
python manage.py migrate --noinput
