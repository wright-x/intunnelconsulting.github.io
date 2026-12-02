#!/usr/bin/env python3
"""Rebuild soups-2.png fresh from the source dish photos (which are
already correct: samosas at 2 pieces each) instead of continuing to
edit the already-contaminated page composite that kept reproducing
3 pieces no matter what."""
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

dish_names = ["Tomato Shorba", "Chicken Samosa", "Vegetable Samosa"]
prompt = gp.build_section_prompt(
    "SOUPS & STARTERS", "PART ONE", "SP", dish_names, 4, 3,
)
# Swap the stale cinnamon/clove/cardamom prop line for the approved
# olive/pomegranate/sumac/za'atar family used everywhere else now.
prompt = prompt.replace(
    "Props: a small scattering of whole spices near the bottom left "
    "of the page resting directly on the green — a few green "
    "cardamom pods, a cinnamon stick, whole cloves — each with its "
    "own tiny shadow toward the lower right. No cutlery, no hands, "
    "no linen, no table surface, no glassware anywhere on the "
    "page.\n\n",
    "Props: a small spoonful of sumac spice with a sprig of fresh "
    "thyme near the bottom left of the page resting directly on the "
    "green, with its own soft shadow toward the lower right. No "
    "cutlery, no hands, no linen, no table surface, no glassware "
    "anywhere on the page.\n\n",
)
# Reinforce exact samosa piece counts explicitly.
prompt += (
    "\n\nCRITICAL: the Chicken Samosa and Vegetable Samosa reference "
    "photos each show EXACTLY TWO samosa triangles per plate — "
    "preserve that exact count of two triangles per plate in the "
    "cutout, do not add a third."
)

refs = [
    gp.load_image_part(os.path.join(OUT, "tomato-shorba.png")),
    gp.load_image_part(os.path.join(OUT, "chicken-samosa.png")),
    gp.load_image_part(os.path.join(OUT, "vegetable-samosa.png")),
]

print("Rebuilding soups-2.png fresh from source dish photos...")
img = call_gemini_2k(prompt, refs)
if img:
    with open(os.path.join(PAGES_OUT, "soups-2.png"), "wb") as f:
        f.write(img)
    print("  saved")
else:
    print("  FAILED")
