#!/usr/bin/env python3
"""dips-1: remove 'Served with warm Arabic bread.' from Hummus
description, fix footer denominator 29->31.
dips-2: remove the pita bread that wrongly appeared in the Garlic Sauce
(Toum) photo (only Tzatziki should show bread), fix footer denominator
(already 31, just verify)."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT_DIPS1 = (
    "The attached reference image is an approved restaurant menu page "
    "(Dips & Mezze, Hummus/Mutabal/Tzatziki). Recreate this EXACT page, "
    "pixel-faithful in every element — same three dish photos, same "
    "layout, same title, same olive-branch prop, same colors — but make "
    "two small changes only:\n"
    "1. Hummus's description currently reads 'Creamy chickpea dip "
    "blended with tahini, lemon and olive oil. Served with warm Arabic "
    "bread.' — remove the second sentence entirely, so it reads only: "
    "'Creamy chickpea dip blended with tahini, lemon and olive oil.'\n"
    "2. Change the footer page number at the bottom right from '10/29' "
    "to '10/31'.\n"
    "Do not change anything else — same photos (Hummus's photo has no "
    "bread in it already, keep it that way), same other descriptions, "
    "same prices, same codes."
)

PROMPT_DIPS2_FOOTER = (
    "The attached reference image is an approved restaurant menu page. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "three dish photos, same layout, same title, same text, same "
    "prices, same codes — but fix ONLY the footer center text, which "
    "currently misreads '...5% additional charge on credit card "
    "payments.' It must read exactly: 'VAT and service charge extra. "
    "3% additional charge on credit card payments.' Do not change "
    "anything else on the page at all."
)

PROMPT_DIPS2 = (
    "The attached reference image is an approved restaurant menu page "
    "(Dips & Mezze, continued: Garlic Sauce/Tahini Sauce/Tzatziki). "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "layout, same title, same olive-branch prop, same colors, same "
    "text, same prices, same codes — but fix ONE thing: the Garlic "
    "Sauce (Toum) photo (top dish) currently and WRONGLY shows pita "
    "bread triangles in the corner — Garlic Sauce must NOT have any "
    "bread in its photo. Remove the bread from that photo entirely, "
    "showing only the bowl of garlic sauce with its garnish on the "
    "plain white backdrop, exactly as a standalone dip (no bread, no "
    "other prop). Keep the Tahini Sauce photo (middle dish, also no "
    "bread, correct as-is) and the Tzatziki photo (bottom dish, WITH "
    "pita bread, correct as-is) completely unchanged. Do not change any "
    "text, price, code, or the title."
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


PROMPT_DIPS2_TYPO = (
    "The attached reference image is an approved restaurant menu page. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "three dish photos, same layout, same title, same prices, same "
    "codes, same footer — but fix ONLY one typo: the Garlic Sauce "
    "(Toum) description currently misspells the last word as 'hread' — "
    "it must read exactly: 'A smooth and creamy garlic dip, perfect "
    "with grills and bread.' (the word is B-R-E-A-D, bread, not "
    "hread). Do not change anything else on the page at all, including "
    "the footer which is already correct."
)


PROMPT_DIPS2_FOOTER_FINAL = (
    "The attached reference image is an approved restaurant menu page. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "three dish photos (Garlic Sauce has NO bread in its photo, correct "
    "as-is; Tahini Sauce has no bread, correct as-is; Tzatziki has "
    "bread, correct as-is), same layout, same title, same descriptions "
    "exactly as currently written (the Garlic Sauce description already "
    "correctly ends in the word 'bread', keep that exact spelling), "
    "same prices, same codes — but fix ONLY the footer at the very "
    "bottom of the page, which currently has TWO errors: it reads "
    "'...5% additional charge...' and the page number reads '11/51'. "
    "Fix BOTH in this single pass: the footer center text must read "
    "exactly 'VAT and service charge extra. 3% additional charge on "
    "credit card payments.' and the page number at bottom right must "
    "read exactly '11/31'. Do not change anything else anywhere on the "
    "page — not the dish photos, not any description text, not any "
    "price, not any code, not the title."
)


def main():
    print("Fixing dips-2 footer (3% and 11/31, both in one pass)...")
    img = call_gemini(PROMPT_DIPS2_FOOTER_FINAL, [load_image_part(os.path.join(PAGES, "dips-2.png"))])
    if img:
        with open(os.path.join(PAGES, "dips-2.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
