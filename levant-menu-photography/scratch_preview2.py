#!/usr/bin/env python3
"""Preview: redesigned cover + one sample interior page (Soups &
Starters), per the client's revision brief. Sand/gold palette, horizontal
titles, restrained decoration, real logo, no unlicensed stock photos."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
REFS = os.path.join(BASE, "references")
PREVIEW = os.path.join(BASE, "preview_output")
os.makedirs(PREVIEW, exist_ok=True)

BACKGROUND = (
    "Design a tall vertical portrait print restaurant menu page, "
    "full-bleed, flat and front-on like a scanned printed page, never a "
    "3D mockup, no drop shadow around the page. Background: a warm, "
    "matte limestone/sand color (#F5EEE3), like natural uncoated paper "
    "or subtle plaster texture, with a very fine film-grain texture for "
    "a tactile printed feel. Layer exactly ONE extremely faint regional "
    "line-art watermark element — a single thin stylised Levantine "
    "archway outline — at very low opacity (5-10%), positioned in open "
    "space, never behind any text or price. A single thin antique-gold "
    "hairline rule for structure. Keep the page calm and uncluttered: "
    "no repeating spice illustrations, no heavy scalloped border frame, "
    "no busy pattern tiling.\n\n"
    "Typography: headings in an elegant, refined transitional serif "
    "(in the style of Cormorant Garamond) in a deep olive-ink green "
    "(#153D35). Body copy in a clean, simple humanist sans-serif (in "
    "the style of Lato), also in olive ink. Prices in the same olive "
    "serif as headings, slightly bolder. Small antique-gold (#A67C43) "
    "accents only for hairline rules and a modest chef-selection mark.\n\n"
)

COVER_PROMPT = (
    BACKGROUND +
    "The attached reference image is the restaurant's exact logo "
    "emblem — reproduce it pixel-faithful exactly as shown, recolored "
    "if needed to sit naturally on this warm sand background (keep its "
    "deep emerald plaque and gold linework as-is), centered in the "
    "upper-middle of the page, large, with generous breathing room "
    "around it — no other frame or border around the logo itself. "
    "Directly beneath the logo, one line of small italic serif text in "
    "olive ink reading exactly 'Authentic Flavors of the Levant.' This "
    "line appears exactly once, never duplicated. No photograph of "
    "food or any photographic imagery anywhere on this page — the only "
    "graphic besides the logo is the single faint archway watermark "
    "low on the page. No other text, no price, no page number, no "
    "additional tagline.\n\n"
    "Render ONLY this exact text, nowhere else, each line exactly "
    "once: the reproduced logo lockup exactly as in the reference "
    "image, and 'Authentic Flavors of the Levant.'"
)

SOUPS_PAGE_PROMPT = (
    BACKGROUND +
    "Three dishes, each cut out cleanly from its reference photo with "
    "no background, placed as complete, uncropped plates/bowls on the "
    "sand background, arranged in a simple, stable vertical stack down "
    "the right two-thirds of the page with generous even spacing "
    "between them (not an S-curve, not overlapping, not bleeding off "
    "any edge) — reference photo 1 is 'Lentil Soup', reference photo 2 "
    "is 'Harira Soup', reference photo 3 is 'Tomato Shorba'. Preserve "
    "each reference photo's exact plating and composition precisely as "
    "shown. Each bowl is the same scale, same elevated three-quarter "
    "camera angle looking down, one soft, subtle natural shadow "
    "directly beneath each bowl only.\n\n"
    "Layout: at the top of the page, left-aligned, a horizontal "
    "heading reading exactly 'SOUPS & STARTERS' in the large olive "
    "display serif (one single horizontal line, NOT stacked "
    "vertically), with a single small line of gold tracked-out capital "
    "text directly beneath it reading exactly 'PART TWO'. Below that, "
    "a thin gold hairline rule spanning the page width, with generous "
    "clear margins of at least 12mm on every side.\n\n"
    "Beside each dish, on the left two-thirds of its row, a text block "
    "containing top to bottom: a small gold-outlined pill tag, the "
    "dish name in the olive display serif, directly beneath it its "
    "Arabic translation in elegant dark serif Arabic calligraphy, a "
    "short thin gold hairline rule, the description in the clean sans "
    "body font, then the price in bold olive serif. A small "
    "green-outlined leaf icon with the word 'VEG' appears beside each "
    "tag, since all three dishes are vegetarian.\n\n"
    "At the very bottom of the page, centered, one line of small olive "
    "italic sans-serif text reading exactly 'Prices are in thousands "
    "of VND. VAT and service charge are additional.'\n\n"
    "Render ONLY the text explicitly listed below, exactly as written, "
    "nowhere else on the page. Double-check every letter of the "
    "heading, every dish name and every Arabic word before "
    "finalizing.\n\n"
    "Heading: 'SOUPS & STARTERS'\nKicker: 'PART TWO'\n"
    "Dish 1 — tag 'SP 01', VEG, name 'Lentil Soup', Arabic name "
    "'شوربة العدس', description 'Warm red lentil soup with garlic, "
    "cumin and a touch of lemon.', price '119K'\n"
    "Dish 2 — tag 'SP 02', VEG, name 'Harira Soup', Arabic name "
    "'شوربة الحريرة', description 'Moroccan-style tomato soup with "
    "chickpeas, lentils, herbs and warming spices.', price '139K'\n"
    "Dish 3 — tag 'SP 03', VEG, name 'Tomato Shorba', Arabic name "
    "'شوربة الطماطم', description 'A warming tomato soup with "
    "aromatic spices.', price '119K'\n"
    "Footer: 'Prices are in thousands of VND. VAT and service charge "
    "are additional.'\n"
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts=(), max_retries=3, image_size="1K", aspect="3:4"):
    body = {
        "contents": [{"parts": list(ref_parts) + [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"imageSize": image_size, "aspectRatio": aspect},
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
    print("Generating cover (sand/gold)...")
    img = call_gemini(COVER_PROMPT, [load_image_part(os.path.join(REFS, "levant-logo-clean-trimmed.png"))])
    if img:
        with open(os.path.join(PREVIEW, "cover-sand-gold.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")

    print("Generating Soups & Starters sample page...")
    refs = [
        load_image_part(os.path.join(OUT, "turkish-lentil-soup.png")),
        load_image_part(os.path.join(OUT, "harira-soup.png")),
        load_image_part(os.path.join(OUT, "tomato-shorba.png")),
    ]
    img = call_gemini(SOUPS_PAGE_PROMPT, refs)
    if img:
        with open(os.path.join(PREVIEW, "soups-starters-sample.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
