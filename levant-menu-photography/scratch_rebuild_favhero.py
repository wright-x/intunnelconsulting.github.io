#!/usr/bin/env python3
"""Rebuild favourites-hero.png (Mediterranean Mezze Platter) fresh from
the updated, richer dish photo, with the platter fully in frame (not
bled off the page edge) per the owner's explicit requirement."""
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


prompt = gp.build_hero_prompt(
    "Mediterranean Mezze Platter", "FV", 7,
    "SHAWARMA & ALL-DAY FAVOURITES", "PART THREE", 6,
)
# Override: this dish must be FULLY in frame, not bled off the edge.
prompt = prompt.replace(
    "The dish sits right of center, bleeding off "
    "the right edge of the page, shot at the same elevated "
    "three-quarter camera angle looking down as the page lighting, "
    "casting one soft diffuse elliptical shadow toward the lower "
    "right, tilted only a few degrees, never perfectly square. "
    "Generous empty green space to its left for the text block.\n\n",
    "The dish sits right of center, fully and completely visible "
    "within the page with generous margin on all sides — the plate's "
    "edge must NOT be cropped, cut off, or bleed off the right edge "
    "or any edge of the page; the entire round platter, rim and all, "
    "is clearly visible (the owner's explicit requirement: 'what you "
    "see is what you sell'). Shot at the same elevated three-quarter "
    "camera angle looking down as the page lighting, casting one soft "
    "diffuse elliptical shadow toward the lower right, tilted only a "
    "few degrees, never perfectly square. Generous empty green space "
    "to its left for the text block.\n\n",
)
# Swap stale cinnamon/clove/cardamom props for the approved family.
prompt = prompt.replace(
    "Props: a small scattering of whole spices and a sprig of fresh "
    "mint near the bottom left of the page resting directly on the "
    "green — a few green cardamom pods, a cinnamon stick, whole "
    "cloves. No cutlery, no hands, no linen, no table surface, no "
    "glassware.\n\n",
    "Props: a small cluster of fresh olive branch sprigs and a halved "
    "pomegranate near the bottom left of the page resting directly on "
    "the green. No cutlery, no hands, no linen, no table surface, no "
    "glassware.\n\n",
)

refs = [gp.load_image_part(os.path.join(OUT, "mediterranean-mezze-platter.png"))]

print("Rebuilding favourites-hero.png with full-frame platter...")
img = call_gemini_2k(prompt, refs)
if img:
    with open(os.path.join(PAGES_OUT, "favourites-hero.png"), "wb") as f:
        f.write(img)
    print("  saved")
else:
    print("  FAILED")
