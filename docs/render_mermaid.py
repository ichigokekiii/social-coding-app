#!/usr/bin/env python3
"""Usage: render_mermaid.py <in.mmd> <out.png>. Renders via Mermaid CDN in system Chrome."""
import sys, html
from playwright.sync_api import sync_playwright

CDN = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"

def main():
    if len(sys.argv) != 3:
        print("usage: render_mermaid.py <in.mmd> <out.png>", file=sys.stderr); return 2
    src = open(sys.argv[1], encoding="utf-8").read()
    page_html = (f'<html><body style="margin:0;background:#fff"><div id="w" style="display:inline-block;padding:12px">'
                 f'<pre class="mermaid">{html.escape(src)}</pre></div>'
                 f'<script src="{CDN}"></script></body></html>')
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome")
            pg = b.new_page(device_scale_factor=2, viewport={"width": 1600, "height": 900})
            pg.set_content(page_html, wait_until="load", timeout=30000)
            pg.wait_for_function("typeof mermaid !== 'undefined'", timeout=20000)
            pg.evaluate("mermaid.initialize({startOnLoad:false, theme:'default'}); mermaid.run()")
            pg.wait_for_selector(".mermaid svg", timeout=20000)
            pg.locator(".mermaid svg").screenshot(path=sys.argv[2])
            b.close()
    except Exception as e:
        print(f"Mermaid render failed: {e} (is {CDN} reachable?)", file=sys.stderr); return 1
    return 0

sys.exit(main())
