#!/usr/bin/env python3
"""Repair broken local CSS asset references before ManifestStaticFilesStorage runs."""

from pathlib import Path, PurePosixPath
import os
import re
from urllib.parse import unquote, urlsplit

STATIC_ROOT = Path('gym/static').resolve()
SOURCE_MAP_COMMENT = re.compile(r'/\*[#@]\s*sourceMappingURL=.*?\*/|^[ \t]*//[#@]\s*sourceMappingURL=.*$', re.MULTILINE)
URL_PATTERN = re.compile(r'url\(\s*(?P<quote>[\'"]?)(?P<url>[^\'")]+)(?P=quote)\s*\)', re.IGNORECASE)
IMPORT_PATTERN = re.compile(r'(@import\s+)(?P<quote>[\'"])(?P<url>[^\'"]+)(?P=quote)', re.IGNORECASE)


def local_file_index():
    index = {}
    for path in STATIC_ROOT.rglob('*'):
        if path.is_file():
            index.setdefault(path.name.lower(), []).append(path)
    return index


def repair_reference(raw_url, stylesheet, index):
    """Keep valid refs, fix uniquely locatable files, neutralize absent ones."""
    parsed = urlsplit(raw_url)
    path = unquote(parsed.path)
    if not path or parsed.scheme or path.startswith(('/', '#')):
        return raw_url

    expected = (stylesheet.parent / PurePosixPath(path)).resolve()
    try:
        expected.relative_to(STATIC_ROOT)
    except ValueError:
        return raw_url

    if expected.is_file():
        return raw_url

    # Some bundled themes put their fonts in a different directory than their
    # CSS expects. If there is exactly one same-named asset, point to it.
    candidates = index.get(PurePosixPath(path).name.lower(), [])
    if len(candidates) == 1:
        relative = os.path.relpath(candidates[0], stylesheet.parent).replace(os.sep, '/')
        return relative + ('?' + parsed.query if parsed.query else '') + ('#' + parsed.fragment if parsed.fragment else '')

    # Missing optional vendor images/fonts/maps must not make collectstatic fail.
    # An empty data URI is harmless in CSS and is ignored by Django's URL rewriter.
    return 'data:,'


def main():
    index = local_file_index()
    for stylesheet in STATIC_ROOT.rglob('*.css'):
        if not stylesheet.is_file():
            continue
        original = stylesheet.read_text(encoding='utf-8')
        content = SOURCE_MAP_COMMENT.sub('', original)

        def rewrite_url(match):
            updated = repair_reference(match.group('url').strip(), stylesheet, index)
            if updated != match.group('url').strip():
                print(f"Repaired CSS asset reference in {stylesheet.relative_to(STATIC_ROOT)}: {match.group('url').strip()} -> {updated}")
            return f'url("{updated}")'

        content = URL_PATTERN.sub(rewrite_url, content)

        def rewrite_import(match):
            raw = match.group('url').strip()
            updated = repair_reference(raw, stylesheet, index)
            if updated != raw:
                print(f'Repaired CSS import in {stylesheet.relative_to(STATIC_ROOT)}: {raw} -> {updated}')
            return f'{match.group(1)}"{updated}"'

        content = IMPORT_PATTERN.sub(rewrite_import, content)
        if content != original:
            stylesheet.write_text(content, encoding='utf-8')

    # Strip source-map comments from JavaScript too; map files are optional and
    # Django's manifest storage otherwise treats absent maps as build failures.
    for script in STATIC_ROOT.rglob('*.js'):
        if not script.is_file():
            continue
        original = script.read_text(encoding='utf-8')
        content = SOURCE_MAP_COMMENT.sub('', original)
        if content != original:
            script.write_text(content, encoding='utf-8')
            print(f'Removed optional sourcemap reference: {script.relative_to(STATIC_ROOT)}')


if __name__ == '__main__':
    main()
