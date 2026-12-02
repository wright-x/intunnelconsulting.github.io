#!/usr/bin/env python3
"""Final corrected dips fix:
dips-2: restored to its true original 2-item form (Garlic Sauce +
Tahini Sauce only, no Tzatziki duplicate) — just needs its footer
denominator fixed 29->31.
dips-1: add pita bread to the Tzatziki photo (DM03) and update its
description to mention bread, since Tzatziki is the one dip allowed to
show bread. Also keep the already-fixed Hummus description and footer
(10/31)."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT_DIPS2_FOOTER = (
    "The attached reference image is an approved restaurant menu page "
    "(Dips & Mezze, continued: Garlic Sauce and Tahini Sauce). Recreate "
    "this EXACT page, pixel-faithful in every element — same two dish "
    "photos, same layout, same title 'DIPS & MEZZE', same spice-cluster "
    "prop, same text, same prices, same codes — but fix ONLY the footer "
    "page number at the bottom right, from '11/29' to '11/31'. Do not "
    "change anything else on the page at all."
)

PROMPT_DIPS1_TZATZIKI = (
    "The attached reference image is an approved restaurant menu page "
    "(Dips & Mezze: Hummus, Mutabal, Tzatziki). Recreate this EXACT "
    "page, pixel-faithful in every element — same Hummus and Mutabal "
    "photos and text exactly as shown, same layout, same title, same "
    "olive-branch prop, same colors, same footer (already correct at "
    "10/31) — but make these two changes only, both specific to "
    "Tzatziki (the bottom-right dish):\n"
    "1. Add a few folded warm pita bread triangles arranged beside the "
    "Tzatziki bowl in its photo (the bowl of cool yogurt-cucumber dip "
    "itself stays the same, just add bread next to it, similar to how "
    "Hummus or Mutabal might be served with bread).\n"
    "2. Update Tzatziki's description text to read exactly: 'Cool Greek "
    "yogurt dip with cucumber, garlic, olive oil and herbs. Served with "
    "warm Arabic bread.' (two sentences, correctly spelled — note the "
    "current version has a typo 'gatlic' that must be fixed to "
    "'garlic').\n"
    "Do not change Hummus or Mutabal at all, not their photos, text, "
    "prices or codes."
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
    print("Fixing dips-2 footer only (11/29 -> 11/31)...")
    img = call_gemini(PROMPT_DIPS2_FOOTER, [load_image_part(os.path.join(PAGES, "dips-2.png"))])
    if img:
        with open(os.path.join(PAGES, "dips-2.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")

    print("Adding bread to Tzatziki on dips-1...")
    img = call_gemini(PROMPT_DIPS1_TZATZIKI, [load_image_part(os.path.join(PAGES, "dips-1.png"))])
    if img:
        with open(os.path.join(PAGES, "dips-1.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
