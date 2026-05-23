#!/usr/bin/env python3
"""Add no-cache meta tags to all HTML files in admin-portal-html and ngo-portal."""
import glob

html_files = glob.glob('admin-portal-html/*.html') + glob.glob('ngo-portal/*.html')

cache_meta = '    <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">\n    <meta http-equiv="Pragma" content="no-cache">\n    <meta http-equiv="Expires" content="0">'

updated = 0
skipped = 0

for f in html_files:
    with open(f, 'r', encoding='utf-8') as fh:
        content = fh.read()

    if 'Cache-Control' in content:
        skipped += 1
        continue

    if '<meta name="viewport"' in content:
        content = content.replace(
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n' + cache_meta
        )
        with open(f, 'w', encoding='utf-8') as fh:
            fh.write(content)
        updated += 1
        print(f'  Updated: {f}')
    else:
        skipped += 1

print(f'\nDone: Updated {updated} files, skipped {skipped}')
