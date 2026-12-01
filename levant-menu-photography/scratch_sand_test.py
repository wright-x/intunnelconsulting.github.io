#!/usr/bin/env python3
"""Revision 02 correction: a golden-sand recolor TEST of the ORIGINAL
approved emerald template (vertical titles, scalloped frame, alternating
dish rhythm) - NOT a new layout. Cover + Fresh Salads page, 1K, one shot
each via Nano Banana 2."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
PAGES = os.path.join(BASE, "pages_output")
PREVIEW = os.path.join(BASE, "preview_output")
os.makedirs(PREVIEW, exist_ok=True)

PALETTE = (
    "Golden-sand palette: background a warm sunlit sandstone tone, "
    "brightening toward #F0D69B in illuminated areas and deepening "
    "toward #C89447 at the edges, with a midtone around #E2B465 - "
    "subtle grain/plaster texture, never flat cream, never yellow "
    "mustard, never a harsh metallic gradient. Keep the original "
    "gold-and-green relationship: dish names and body copy in deep "
    "Levant green ink (#123F32) for readable contrast on the sand; "
    "antique bronze/gold (#B28138) for the vertical title, thin rules "
    "and ornament frame."
)

COVER_PROMPT = (
    "The attached reference image is the restaurant's existing cover "
    "page design (emerald background, centered logo emblem, tiny "
    "spice scatter, thin gold border, tagline). Recreate this exact "
    "page again, pixel-faithful in composition and in every element "
    "(same logo emblem reproduced exactly, same ornamental gold border "
    "running just inside the page edges, same tagline position), but "
    "with these two changes: (1) ONLY recolor the outer PAGE "
    "BACKGROUND (the area surrounding the logo) from emerald to the "
    "golden-sand palette below — the logo emblem's own plaque MUST "
    "stay exactly deep emerald green with gold linework and gold text, "
    "pixel-identical to the reference, completely unrecolored; do not "
    f"change the logo's colors at all. {PALETTE} (2) Fill the empty lower "
    "half of the page with one atmospheric, softly painterly original "
    "illustration of a Levantine coastal archway at golden-hour sunset "
    "(sea arch rock formation glimpsed through a stone Islamic arch "
    "doorway, warm amber sky) — framed within the page's ornamental "
    "border like a window, not a harsh rectangular photo insert, "
    "blended softly into the sand background at the edges. Add one "
    "more small line of tracked-out bronze capital text directly below "
    "the illustration reading exactly 'FROM THE LEVANT, WITH WARMTH.' "
    "— appearing once only.\n\n"
    "Render ONLY this exact text, nowhere else, each line exactly "
    "once: the reproduced logo lockup exactly as in the reference "
    "image, 'Authentic Flavors of the Levant.', and 'FROM THE LEVANT, "
    "WITH WARMTH.'"
)

SALADS_PROMPT = (
    "The attached reference image is one finished, approved page from "
    "the restaurant's menu (Fresh Salads, with Arabic Salad and "
    "Fattoush Salad). Recreate this exact page again, pixel-faithful "
    "in EVERY element — the same vertical 'FRESH SALADS' title running "
    "up the left edge, the same 'PART THREE' kicker, the same "
    "scalloped ornamental border frame, the same geometric background "
    "pattern, the same two dish photos in the exact same position and "
    "scale (Arabic Salad bleeding off the top-right, Fattoush Salad "
    "bleeding off the bottom-left), the same text blocks, tags, Arabic "
    "names, descriptions, prices, VEG icons, the same cinnamon/"
    "cardamom/clove prop scatter, the same olive-branch footer mark "
    "and the same footer text and page number — change ONLY the "
    f"background color and ink colors: {PALETTE}\n\n"
    "Do not change, add, remove, resize, or reposition any other "
    "element. Double-check that every word of text from the reference "
    "is reproduced exactly and nothing is dropped or altered."
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=3, image_size="1K", aspect="3:4"):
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
    print("Generating golden-sand cover (v3: logo stays green)...")
    img = call_gemini(COVER_PROMPT, [load_image_part(os.path.join(PAGES, "cover.png"))])
    if img:
        with open(os.path.join(PREVIEW, "cover-sand-v3.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
