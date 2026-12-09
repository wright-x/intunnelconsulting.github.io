#!/usr/bin/env python3
"""Cut each page into 100%-scale tiles for defect review (never judge the
smear/patch-box artifacts from a downscaled thumbnail: below ~70% scale,
normal resampling blur looks like the artifact).

  python3 inspect_pages.py rice-1 bread        # -> inspect_output/<slug>_<r><c>.png

Each page is split into a 2 x 3 grid of tiles at native resolution, plus a
dedicated tile of the top-left title corner, where the ghosting appeared.
"""
import os
import sys

from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "pages_output")
DST = os.path.join(BASE, "inspect_output")


def main():
    os.makedirs(DST, exist_ok=True)
    for slug in sys.argv[1:]:
        im = Image.open(os.path.join(SRC, f"{slug}.png")).convert("RGB")
        w, h = im.size
        print(slug, im.size)
        cols, rows = 2, 3
        tw, th = -(-w // cols), -(-h // rows)
        for r in range(rows):
            for c in range(cols):
                box = (c * tw, r * th, min(w, (c + 1) * tw), min(h, (r + 1) * th))
                im.crop(box).save(os.path.join(DST, f"{slug}_{r}{c}.png"))
        im.crop((0, 0, int(w * 0.45), int(h * 0.30))).save(os.path.join(DST, f"{slug}_title.png"))


if __name__ == "__main__":
    main()
