#!/usr/bin/env python3
"""Fix biryani-2.png: remove the visible rectangular tone-seam artifact
over the Vegetable Fried Rice pot, and fix the footer '3 percent' back
to '3%'. Pixel-faithful otherwise."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu page. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "two dishes (Vegetable Biryani and Vegetable Fried Rice), same "
    "photos, same text, same prices, same layout, same title, same "
    "pomegranate prop, same background color — but fix this ONE "
    "specific defect: directly behind and to the left of the bottom "
    "Vegetable Fried Rice copper pot photo, overlapping the lower part "
    "of the vertical title text, there is a clearly visible lighter "
    "green RECTANGULAR PATCH with hard, straight edges — a noticeably "
    "lighter box shape sitting on top of the dark green page "
    "background, like a leftover crop/paste rectangle. Completely "
    "remove this rectangular patch and repaint that area with the "
    "exact same smooth deep-green background (and the same vertical "
    "title lettering passing through it) as the rest of the page, so "
    "there is no visible seam, box, or lighter rectangle anywhere on "
    "the page — the background must be perfectly uniform dark green "
    "behind and around the pot photo, exactly like the top half of the "
    "page.\n\n"
    "Keep the footer exactly as already written: 'VAT and service "
    "charge extra. 3% additional charge on credit card payments.' Do "
    "not change anything else — same dish photos, same prices, same "
    "codes, same VEG tags, same title text and position, same prop, "
    "same page number."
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
    ref_path = os.path.join(PAGES, "biryani-2.png")
    print("Fixing biryani-2 seam artifact + footer symbol...")
    img = call_gemini(PROMPT, [load_image_part(ref_path)])
    if img:
        with open(ref_path, "wb") as f:
            f.write(img)
        print("  saved", ref_path)
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
