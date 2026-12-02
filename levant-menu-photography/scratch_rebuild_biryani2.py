#!/usr/bin/env python3
"""Rebuild biryani-2.png fresh from source dish photos - the existing
composite had the Vegetable Fried Rice pot sliced straight through the
vertical title text, a broken collage/layout bug."""
import base64
import os
import sys
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_pages as gp

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
PAGES_OUT = os.path.join(BASE, "pages_output")


def call_gemini_2k(prompt, ref_parts, max_retries=4):
    body = {
        "contents": [{"parts": list(ref_parts) + [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"imageSize": "2K", "aspectRatio": "3:4"},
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


dish_names = ["Vegetable Biryani", "Vegetable Fried Rice"]
prompt = gp.build_section_prompt(
    "BIRYANI & OTHER RICE", "PART SEVEN", "BR", dish_names, 3, 21,
)
prompt = prompt.replace(
    "Props: a small scattering of whole spices near the bottom left "
    "of the page resting directly on the green — a few green "
    "cardamom pods, a cinnamon stick, whole cloves — each with its "
    "own tiny shadow toward the lower right. No cutlery, no hands, "
    "no linen, no table surface, no glassware anywhere on the "
    "page.\n\n",
    "Props: a halved pomegranate near the bottom left of the page "
    "resting directly on the green, with its own soft shadow toward "
    "the lower right. No cutlery, no hands, no linen, no table "
    "surface, no glassware anywhere on the page.\n\n",
)
prompt += (
    "\n\nCRITICAL: neither dish photo may overlap, cross, or cut "
    "through the vertical title text at any point — keep a clear "
    "buffer of green background between every plate/pot and the "
    "title lettering. No plate or pot may be cropped by a hard "
    "straight edge anywhere on the page; each cutout's silhouette "
    "must be its own natural rounded rim, not a sliced rectangle."
)

refs = [
    gp.load_image_part(os.path.join(OUT, "vegetable-biryani.png")),
    gp.load_image_part(os.path.join(OUT, "vegetable-fried-rice.png")),
]

print("Rebuilding biryani-2.png fresh from source dish photos...")
img = call_gemini_2k(prompt, refs)
if img:
    with open(os.path.join(PAGES_OUT, "biryani-2.png"), "wb") as f:
        f.write(img)
    print("  saved")
else:
    print("  FAILED")
