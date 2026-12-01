#!/usr/bin/env python3
"""Fix the footer on pages where it still reads '3 percent' instead of
'3%'. Pixel-faithful otherwise."""
import base64
import os
import sys
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu page. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "dishes, same photos, same text, same prices, same layout, same "
    "title, same props, same background color — but fix ONLY the "
    "bottom-left legend text, which currently misreads 'VRG = "
    "Vegetarian'. It must read exactly 'VEG = Vegetarian' (with the "
    "small leaf icon before it unchanged). Keep the footer center text "
    "exactly as it already is: 'VAT and service charge extra. 3% "
    "additional charge on credit card payments.' Do not change "
    "anything else on the page at all."
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=3, image_size="1K", aspect="3:4"):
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
    pages = sys.argv[1:] or ["soups-2", "sides-2", "dips-1"]
    for name in pages:
        path = os.path.join(PAGES, f"{name}.png")
        print(f"Fixing footer on {name}.png...")
        img = call_gemini(PROMPT, [load_image_part(path)])
        if img:
            with open(path, "wb") as f:
                f.write(img)
            print("  saved")
        else:
            print("  FAILED")


if __name__ == "__main__":
    main()
