#!/usr/bin/env python3
"""Restore each page from its last known-good (pre-renumbering-cascade)
git commit, then fix ONLY the page number via a crop-and-paste patch
(never a full-page regeneration) so no further quality is lost."""
import base64
import os
import subprocess
import sys
import requests
from PIL import Image

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")
REPO_ROOT = "/home/user/intunnelconsulting.github.io"
REL_PREFIX = "levant-menu-photography/pages_output"

# (slug, source_commit, correct_page_number)
PLAN = [
    ("cover", "ff7b269", 1),
    ("soups-1", "4747a69", 2),
    ("soups-2", "a9585af", 3),
    ("salads-1", "4747a69", 4),
    ("salads-2", "4747a69", 5),
    ("favourites-hero", "af24639", 6),
    ("favourites-1", "4747a69", 7),
    ("favourites-2", "4747a69", 8),
    ("favourites-3", "4747a69", 9),
    ("dips-1", "a9585af", 11),
    ("dips-2", "4747a69", 12),
    ("grill-hero", "4747a69", 13),
    ("grill-1", "4747a69", 14),
    ("grill-2", "4747a69", 15),
    ("grill-3", "4747a69", 16),
    ("rice-hero", "4747a69", 17),
    ("rice-1", "4747a69", 18),
    ("rice-2", "4747a69", 19),
    ("rice-3", "4747a69", 20),
    ("biryani-1", "4747a69", 21),
    ("biryani-2", "faabd7c", 22),
    ("sides-1", "2450975", 23),
    ("bread", "4747a69", 26),
    ("dessert", "4747a69", 27),
]
TOTAL = 31


def restore(slug, commit):
    out_path = os.path.join(PAGES, f"{slug}.png")
    rel = f"{REL_PREFIX}/{slug}.png"
    result = subprocess.run(
        ["git", "show", f"{commit}:{rel}"],
        cwd=REPO_ROOT, capture_output=True,
    )
    if result.returncode != 0 or not result.stdout:
        print(f"  RESTORE FAILED for {slug} @ {commit}: {result.stderr[:200]}")
        return False
    with open(out_path, "wb") as f:
        f.write(result.stdout)
    return True


def call_gemini(prompt, ref_parts, max_retries=4, image_size="1K", aspect=None):
    img_cfg = {"imageSize": image_size}
    if aspect:
        img_cfg["aspectRatio"] = aspect
    body = {
        "contents": [{"parts": list(ref_parts) + [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": img_cfg,
        },
    }
    headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
    for attempt in range(max_retries):
        resp = requests.post(URL, headers=headers, json=body, timeout=180)
        if resp.status_code != 200:
            print("    HTTP", resp.status_code, resp.text[:200])
            continue
        data = resp.json()
        for cand in data.get("candidates", []):
            for part in cand["content"]["parts"]:
                if "inlineData" in part:
                    return base64.b64decode(part["inlineData"]["data"])
        print("    no image part, retrying...")
    return None


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


CROP_BOX = (1500, 2280, 1792, 2400)


def fix_page_number(slug, correct):
    path = os.path.join(PAGES, f"{slug}.png")
    im = Image.open(path).convert("RGB")
    crop = im.crop(CROP_BOX)
    crop_path = "/tmp/_pnum_crop.png"
    crop.save(crop_path)
    prompt = (
        "The attached image is a small crop from the bottom-right "
        "corner of a dark green restaurant menu page, showing a "
        "scalloped border line and small gold serif text with a page "
        "number. Recreate this EXACT crop, pixel-faithful in every "
        "element — same dark green background and texture, same "
        f"scalloped border, same gold text style, size and position — "
        f"but change the page number text to read exactly "
        f"'{correct}/{TOTAL}' instead. Do not change anything else."
    )
    img = call_gemini(prompt, [load_image_part(crop_path)])
    if img is None:
        print(f"    FAILED to generate patch for {slug}")
        return False
    with open("/tmp/_pnum_patch.png", "wb") as f:
        f.write(img)
    patch = Image.open("/tmp/_pnum_patch.png").convert("RGB")
    patch = patch.resize((CROP_BOX[2] - CROP_BOX[0], CROP_BOX[3] - CROP_BOX[1]), Image.LANCZOS)
    im.paste(patch, (CROP_BOX[0], CROP_BOX[1]))
    im.save(path)
    return True


def main():
    only = sys.argv[1:]
    for slug, commit, pagenum in PLAN:
        if only and slug not in only:
            continue
        print(f"{slug}: restoring from {commit}, target page {pagenum}/{TOTAL}")
        if not restore(slug, commit):
            continue
        if fix_page_number(slug, pagenum):
            print("  done")
        else:
            print("  page-number patch FAILED (content still restored)")


if __name__ == "__main__":
    main()
