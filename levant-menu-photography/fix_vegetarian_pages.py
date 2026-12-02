#!/usr/bin/env python3
"""Targeted edits to the existing vegetarian directory pages (preserve
their good composition/quality, don't regenerate from scratch):
vegetarian-1: remove Arabic Omelette & Shakshuka (not vegetarian), fix
Vegetable Samosa price 89K->119K, fix kicker PART TEN->PART NINE, fix
footer page number.
vegetarian-2: add Fresh Lime Soda/Soft Drink/Still & Sparkling Water to
DRINKS, fix kicker PART ELEVEN->PART NINE, fix footer page number."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT_1 = (
    "The attached reference image is an approved restaurant menu "
    "directory page (Vegetarian Menu, page 1). Recreate this EXACT "
    "page, pixel-faithful in every element — same layout, same two dish "
    "photos (falafel plate, mezze platter), same SOUPS/STARTERS/SALADS/"
    "WRAPS/ALL-DAY/DIPS & MEZZE/SHARING column structure, same fonts, "
    "same colors, same pomegranate-branch footer ornament — but make "
    "these specific changes only:\n"
    "1. In the small label under 'PART TEN' at the top, change it to "
    "read 'PART NINE' instead.\n"
    "2. Under STARTERS, change 'Vegetable Samosa 89K' to 'Vegetable "
    "Samosa 119K'.\n"
    "3. Under ALL-DAY, DELETE the two lines 'Arabic Omelette 139K' and "
    "'Shakshuka 149K' entirely (they are not vegetarian dishes and must "
    "not appear on this page) — the ALL-DAY list should end with "
    "'Arabic Bread with Cheese 149K'. Close up the vertical space "
    "neatly where those two lines were removed, keeping the column's "
    "remaining items evenly spaced.\n"
    "4. Change the footer page number at the bottom right from '22/29' "
    "to '23/31'.\n"
    "Do not change anything else — same dish photos, same other prices, "
    "same other items, same title, same footer text."
)

PROMPT_2 = (
    "The attached reference image is an approved restaurant menu "
    "directory page (Vegetarian Menu, page 2, continued). Recreate this "
    "EXACT page, pixel-faithful in every element — same layout, same "
    "two dish photos (seekh kebabs, vegetable biryani, rice pudding), "
    "same GRILLS/RICE/SIDES/DESSERTS/DRINKS column structure, same "
    "fonts, same colors, same olive-branch footer ornament — but fix "
    "the DRINKS list, which is currently missing an item: it must list "
    "exactly these six lines, in this exact order, each with a leaf "
    "icon and right-aligned price: 'Arabic Chai 59K', 'Arabic Coffee "
    "79K', 'Masala Chai 65K', 'Fresh Lime Soda 69K', 'Soft Drink 49K', "
    "'Still / Sparkling Water 39K'. Keep the whole DRINKS list readable "
    "and neatly spaced; shrink the vertical gaps slightly if needed to "
    "fit all six lines without overlapping the footer or other "
    "columns.\n"
    "Do not change anything else — same dish photos, same other prices, "
    "same other items, same title 'PART NINE', same footer text "
    "including the page number '24/31', same 'continued' label."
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
    print("Fixing vegetarian-2...")
    img = call_gemini(PROMPT_2, [load_image_part(os.path.join(PAGES, "vegetarian-2.png"))])
    if img:
        with open(os.path.join(PAGES, "vegetarian-2.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
