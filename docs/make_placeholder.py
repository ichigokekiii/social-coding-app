#!/usr/bin/env python3
"""Usage: make_placeholder.py <out.png> "<label>". Never overwrites an existing file."""
import sys, os, html
from playwright.sync_api import sync_playwright

if len(sys.argv) != 3:
    print('usage: make_placeholder.py <out.png> "<label>"', file=sys.stderr); sys.exit(2)
out, label = sys.argv[1], sys.argv[2]
if os.path.exists(out):
    sys.exit(0)
page = (f'<body style="margin:0"><div style="width:1200px;height:675px;background:#cfcfcf;display:flex;'
        f'align-items:center;justify-content:center;font:36px Helvetica,Arial,sans-serif;color:#333;'
        f'text-align:center">Screenshot pending: {html.escape(label)}</div></body>')
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1200, "height": 675})
    pg.set_content(page)
    pg.screenshot(path=out)
    b.close()
