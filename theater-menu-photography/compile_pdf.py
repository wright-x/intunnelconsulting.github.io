import json
import os

import img2pdf
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE, "pages_output")

with open(os.path.join(BASE, "menu_pages.json")) as f:
    pages = json.load(f)

paths = []
for p in sorted(pages, key=lambda p: p["page_num"]):
    fname = f"{p['page_num']:02d}-{p['slug']}.png"
    full = os.path.join(SRC_DIR, fname)
    if not os.path.exists(full):
        raise SystemExit(f"Missing page: {full}")
    paths.append(full)

print(f"Compiling {len(paths)} pages...")

highres_paths = []
highres_tmp_dir = "/tmp/theater_highres_pages"
os.makedirs(highres_tmp_dir, exist_ok=True)
for src in paths:
    name = os.path.splitext(os.path.basename(src))[0]
    dst = os.path.join(highres_tmp_dir, f"{name}.jpg")
    img = Image.open(src).convert("RGB")
    img.save(dst, "JPEG", quality=95)
    highres_paths.append(dst)

with open(os.path.join(BASE, "THE_THEATER_menu.pdf"), "wb") as f:
    f.write(img2pdf.convert(highres_paths))
print("Wrote THE_THEATER_menu.pdf")

compressed_paths = []
tmp_dir = "/tmp/theater_compress_pages"
os.makedirs(tmp_dir, exist_ok=True)
for src in paths:
    name = os.path.splitext(os.path.basename(src))[0]
    dst = os.path.join(tmp_dir, f"{name}.jpg")
    img = Image.open(src).convert("RGB")
    img.save(dst, "JPEG", quality=80)
    compressed_paths.append(dst)

with open(os.path.join(BASE, "The_Theater_Menu_compressed.pdf"), "wb") as f:
    f.write(img2pdf.convert(compressed_paths))
print("Wrote The_Theater_Menu_compressed.pdf")

print("Full-res size:", os.path.getsize(os.path.join(BASE, "THE_THEATER_menu.pdf")) / 1e6, "MB")
print("Compressed size:", os.path.getsize(os.path.join(BASE, "The_Theater_Menu_compressed.pdf")) / 1e6, "MB")
