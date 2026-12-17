#!/usr/bin/env python3
"""Render build/html/pNN.html to build/png/pNN.png at 300 dpi (2480x3508) with Chrome."""
import glob
import os
import sys
from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
PX_PER_MM = 96 / 25.4
SCALE = 300 / 96

def main(only=None):
    files = sorted(glob.glob(os.path.join(BASE, "build/html/p*.html")))
    if only:
        files = [f for f in files if os.path.basename(f)[1:3] in only]
    os.makedirs(os.path.join(BASE, "build/png"), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": round(210 * PX_PER_MM), "height": round(297 * PX_PER_MM)}, device_scale_factor=SCALE)
        for f in files:
            pg.goto("file://" + f)
            pg.evaluate("document.fonts.ready")
            pg.wait_for_function("Array.from(document.images).every(i=>i.complete)")
            pg.wait_for_timeout(150)
            out = os.path.join(BASE, "build/png", os.path.basename(f).replace(".html", ".png"))
            pg.screenshot(path=out, full_page=False)
        b.close()
    print("rendered", len(files))

if __name__ == "__main__":
    main(sys.argv[1:] or None)
