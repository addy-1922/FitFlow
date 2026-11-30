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

# This legacy Font Awesome stylesheet lives in assets1/css, but its font files
# are bundled under assets1/icon/font-awesome/fonts. Correct the relative path
# before collectstatic resolves the CSS url() references.
font_awesome_css = static_root / 'assets1/css/font-awesome.min.css'
if font_awesome_css.exists():
    content = font_awesome_css.read_text(encoding='utf-8')
    corrected = content.replace(
        "../fonts/fontawesome-webfont.",
        "../icon/font-awesome/fonts/fontawesome-webfont.",
    )
    if corrected != content:
        font_awesome_css.write_text(corrected, encoding='utf-8')
        print(f'Corrected legacy Font Awesome font paths: {font_awesome_css}')
PY

python manage.py collectstatic --noinput
python manage.py migrate --noinput
