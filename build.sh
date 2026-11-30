#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

# Vendor JS/CSS files can reference sourcemaps that are not shipped with the
# project. Remove only those optional developer-tool directives before Django
# rewrites static URLs into the production manifest.
python - <<'PY'
from pathlib import Path
import re

static_root = Path('gym/static')
for asset in static_root.rglob('*'):
    if not asset.is_file() or asset.suffix.lower() not in {'.js', '.css'}:
        continue

    content = asset.read_text(encoding='utf-8')
    cleaned = re.sub(r'/\*[#@]\s*sourceMappingURL=.*?\*/', '', content)
    cleaned = re.sub(
        r'(?m)^[ \t]*//[#@]\s*sourceMappingURL=.*(?:\r?\n|$)',
        '',
        cleaned,
    )
    if cleaned != content:
        asset.write_text(cleaned, encoding='utf-8')
        print(f'Removed optional sourcemap reference: {asset}')
PY

python manage.py collectstatic --noinput
python manage.py migrate --noinput
