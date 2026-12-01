#!/usr/bin/env python3
import base64, os, sys, json, requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")
OUT = os.path.join(BASE, "output")


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=3, image_size="2K", aspect="3:4"):
    img_cfg = {"imageSize": image_size}
    if aspect:
        img_cfg["aspectRatio"] = aspect
    body = {
        "contents": [{"parts": list(ref_parts) + [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": img_cfg},
    }
    headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
    for attempt in range(max_retries):
        resp = requests.post(URL, headers=headers, json=body, timeout=180)
        if resp.status_code != 200:
            print("  HTTP", resp.status_code, resp.text[:300]); continue
        data = resp.json()
        for cand in data.get("candidates", []):
            for part in cand["content"]["parts"]:
                if "inlineData" in part:
                    return base64.b64decode(part["inlineData"]["data"])
        print("  no image part, retrying...", str(data)[:200])
    return None


def upscale_page(name, old_num, new_num, new_total, extra_fix=""):
    """Pixel-faithful 2K re-render with corrected footer page number, optional extra fix."""
    path = os.path.join(PAGES, f"{name}.png")
    footer_change = ""
    if old_num is not None:
        footer_change = (
            f" Also correct the page-number footer in the bottom-right corner from "
            f"'{old_num}' to read exactly '{new_num}/{new_total}'."
        )
    prompt = (
        "The attached reference image is an approved restaurant menu page. "
        "Recreate this EXACT page at higher resolution, pixel-faithful in "
        "every element — same dishes, same photos, same text, same prices, "
        "same layout, same title, same props, same colors, same everything."
        + footer_change
        + (" Additionally: " + extra_fix if extra_fix else "")
        + " Do not change anything else."
    )
    img = call_gemini(prompt, [load_image_part(path)])
    if img:
        with open(path, "wb") as f:
            f.write(img)
        print(f"  {name}: OK")
        return True
    print(f"  {name}: FAILED")
    return False


GENERIC = [
    ("cover", None, None),
    ("soups-1", "2/28", "2"),
    ("soups-2", "3/28", "3"),
    ("salads-1", "4/28", "4"),
    ("salads-2", "5/28", "5"),
    ("favourites-hero", "6/28", "6"),
    ("favourites-1", "7/28", "7"),
    ("favourites-2", "8/28", "8"),
    ("favourites-3", "9/28", "9"),
    ("dips-1", "10/28", "10"),
    ("grill-hero", "12/28", "12"),
    ("grill-1", "13/28", "13"),
    ("grill-2", "14/28", "14"),
    ("rice-1", "17/28", "17"),
    ("rice-2", "18/28", "18"),
    ("rice-3", "19/28", "19"),
    ("biryani-1", "20/28", "20"),
    ("biryani-2", "21/28", "21"),
]

MOVED = [
    ("sides-1", "22/28", "24"),
    ("drinks-1", "24/28", "26"),
    ("drinks-2", "25/28", "27"),
    ("drinks-3", "26/28", "28"),
    ("closing", "28/28", "29"),
]


def main():
    which = sys.argv[1:] or ["generic", "moved"]
    total = 29
    if "generic" in which:
        print("=== Generic 2K upscale pass ===")
        for name, old, new in GENERIC:
            upscale_page(name, old, new, total)
    if "moved" in which:
        print("=== Moved-page 2K upscale + renumber ===")
        for name, old, new in MOVED:
            upscale_page(name, old, new, total)


if __name__ == "__main__":
    main()
