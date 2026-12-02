#!/usr/bin/env python3
"""Renumber every page's footer to match the new 41-page total after
inserting favourites-4."""
import base64
import os
import sys
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

ORDER = [
    "cover",
    "soups-1", "soups-2",
    "salads-1", "salads-2",
    "favourites-hero", "favourites-1", "favourites-2", "favourites-3", "favourites-4",
    "dips-1", "dips-2",
    "grill-hero", "grill-1", "grill-2", "grill-3",
    "rice-hero", "rice-1", "rice-2", "rice-3",
    "biryani-1", "biryani-2",
    "sides-1",
    "vegetarian-1", "vegetarian-2",
    "bread", "dessert",
    "drinks-1", "drinks-2", "drinks-3", "drinks-4",
    "drinks-5", "drinks-6", "drinks-7",
    "spirits-1", "spirits-2", "spirits-3", "spirits-4", "spirits-5", "spirits-6",
    "closing",
]
TOTAL = len(ORDER)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=4, image_size="2K", aspect="3:4"):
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
            print("  HTTP", resp.status_code, resp.text[:300])
            continue
        data = resp.json()
        for cand in data.get("candidates", []):
            for part in cand["content"]["parts"]:
                if "inlineData" in part:
                    return base64.b64decode(part["inlineData"]["data"])
        print("  no image part, retrying...", str(data)[:300])
    return None


def fix_page(name, correct):
    ref_path = os.path.join(PAGES, f"{name}.png")
    prompt = (
        "The attached reference image is an approved restaurant menu "
        "page. Recreate this EXACT page, pixel-faithful in every "
        "element — same dishes, same photos, same text, same prices, "
        "same layout, same props, same background, same resolution — "
        f"but fix ONLY the page number in the bottom right footer to "
        f"read exactly '{correct}'. Do not change anything else on "
        "the page at all."
    )
    img = call_gemini(prompt, [load_image_part(ref_path)])
    if img:
        with open(ref_path, "wb") as f:
            f.write(img)
        return True
    return False


def main():
    only = sys.argv[1:]
    failed = []
    for i, name in enumerate(ORDER, 1):
        if only and name not in only:
            continue
        correct = f"{i}/{TOTAL}"
        print(f"[{i}/{TOTAL}] {name} -> {correct}")
        if fix_page(name, correct):
            print("  saved")
        else:
            print("  FAILED")
            failed.append(name)
    print("\nDone. Failed:", failed if failed else "none")


if __name__ == "__main__":
    main()
