#!/usr/bin/env python3
"""Rebuild bread.png fresh with Arabic Bread (now 1 piece) and the new
Flat Bread item added alongside it."""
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


gp.TOTAL_PAGES = 31
dish_names = ["Arabic Bread (Pita)", "Flat Bread"]
prompt = gp.build_section_prompt(
    "ARABIC BREAD", "PART TEN", "SD", dish_names, 4, 25,
)
prompt = prompt.replace(
    "Props: a small scattering of whole spices near the bottom left "
    "of the page resting directly on the green — a few green "
    "cardamom pods, a cinnamon stick, whole cloves — each with its "
    "own tiny shadow toward the lower right. No cutlery, no hands, "
    "no linen, no table surface, no glassware anywhere on the "
    "page.\n\n",
    "Props: a small spoonful of za'atar spice with a sprig of fresh "
    "thyme near the bottom left of the page resting directly on the "
    "green, with its own soft shadow toward the lower right. No "
    "cutlery, no hands, no linen, no table surface, no glassware "
    "anywhere on the page.\n\n",
)
prompt += (
    "\n\nCRITICAL: Arabic Bread (Pita) must show EXACTLY ONE single "
    "round of bread (not two, not three) in its basket, per the "
    "reference photo. Flat Bread must also show only one piece, per "
    "its reference photo. Neither bread item may have any dip, sauce, "
    "ramekin or bowl of any kind in its photo."
)

refs = [
    gp.load_image_part(os.path.join(OUT, "arabic-bread-pita.png")),
    gp.load_image_part(os.path.join(OUT, "flat-bread.png")),
]

print("Rebuilding bread.png with Arabic Bread (1pc) + Flat Bread...")
img = call_gemini_2k(prompt, refs)
if img:
    with open(os.path.join(PAGES_OUT, "bread.png"), "wb") as f:
        f.write(img)
    print("  saved")
else:
    print("  FAILED")
