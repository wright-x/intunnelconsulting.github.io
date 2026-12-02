#!/usr/bin/env python3
"""Patch ONLY the footer page-number text on otherwise-untouched,
already-approved pages, since the total page count changed from 29 to
31 pages. Each prompt changes nothing but that one small number."""
import base64
import os
import sys
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

# slug -> (old_text, new_text)
FIXES = {
    "soups-1": ("2/29", "2/31"),
    "salads-1": ("4/29", "4/31"),
    "salads-2": ("5/29", "5/31"),
    "favourites-hero": ("6/29", "6/31"),
    "favourites-1": ("7/29", "7/31"),
    "favourites-2": ("8/29", "8/31"),
    "favourites-3": ("9/29", "9/31"),
    "grill-hero": ("12/29", "12/31"),
    "grill-1": ("13/29", "13/31"),
    "grill-2": ("14/29", "14/31"),
    "grill-3": ("15/29", "15/31"),
    "rice-hero": ("16/29", "16/31"),
    "rice-1": ("17/29", "17/31"),
    "rice-2": ("18/29", "18/31"),
    "rice-3": ("19/29", "19/31"),
    "biryani-1": ("20/29", "20/31"),
    "biryani-2": ("21/29", "21/31"),
    "sides-1": ("24/29", "22/31"),
    "closing": ("29/29", "31/31"),
}


def prompt_for(old_text, new_text):
    return (
        "The attached reference image is an approved restaurant menu "
        "page. Recreate this EXACT page, pixel-faithful in absolutely "
        "every element — same dish photos, same text, same prices, "
        "same codes, same title, same props, same colors, same layout "
        "— but change ONLY the small page-number text at the bottom "
        f"right corner of the footer, from '{old_text}' to "
        f"'{new_text}'. Do not change a single other character, word, "
        "image, or pixel anywhere else on the page."
    )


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


def main():
    only = sys.argv[1:]
    for slug, (old_text, new_text) in FIXES.items():
        if only and slug not in only:
            continue
        path = os.path.join(PAGES, f"{slug}.png")
        print(f"Patching {slug} footer: {old_text} -> {new_text}")
        img = call_gemini(prompt_for(old_text, new_text), [load_image_part(path)])
        if img:
            with open(path, "wb") as f:
                f.write(img)
            print("  saved")
        else:
            print("  FAILED")


if __name__ == "__main__":
    main()
