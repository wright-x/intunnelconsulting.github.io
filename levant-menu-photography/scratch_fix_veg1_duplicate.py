#!/usr/bin/env python3
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu "
    "list page. Recreate this EXACT page, pixel-faithful in every "
    "element — same layout, same categories, same other items, same "
    "page number, same background — but fix the DIPS & MEZZE list: it "
    "currently shows 'Garlic Sauce (Toum) — 79K' with NO Arabic text "
    "on its line, then a wrong duplicate line 'Tahini Sauce — 79K "
    "صلصة الثوم' (with Garlic Sauce's Arabic name attached to the "
    "wrong item), then a second correct 'Tahini Sauce — 79K صلصة "
    "الطحينة' line. Fix this so there are exactly two lines, in this "
    "order, each appearing exactly once: 'Garlic Sauce (Toum) — 79K' "
    "with its correct Arabic name 'صلصة الثوم' on the same line, then "
    "'Tahini Sauce — 79K' with its correct Arabic name 'صلصة الطحينة' "
    "on the same line. Remove the erroneous duplicate line entirely. "
    "Do not change anything else on the page at all."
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
    ref_path = os.path.join(PAGES, "vegetarian-1.png")
    print("Fixing duplicate Tahini Sauce line...")
    img = call_gemini(PROMPT, [load_image_part(ref_path)])
    if img:
        with open(ref_path, "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
