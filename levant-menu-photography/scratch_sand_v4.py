#!/usr/bin/env python3
"""Revision 03 corrections: simplified logo, flat full-bleed cover with
a full-page subtle desert/camel line-art background (no drop shadow/
heavy border), champagne-gold palette (not mustard), olive/pomegranate
motifs replacing cinnamon/clove/cardamom, reduced pattern/shadow
intensity, new footer copy. Two pages, 1K, one shot each."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
PAGES = os.path.join(BASE, "pages_output")
REFS = os.path.join(BASE, "references")
PREVIEW = os.path.join(BASE, "preview_output")
os.makedirs(PREVIEW, exist_ok=True)

SIMPLIFY_LOGO_PROMPT = (
    "The attached image is a restaurant logo emblem. Recreate it "
    "pixel-faithful in every detail of color, wordmark and olive "
    "branch, but SIMPLIFY the plaque's outer silhouette: replace the "
    "busy, heavily-scalloped wavy outline with a cleaner, simpler "
    "rounded-rectangle medallion shape with just a few gentle "
    "scalloped points at the top and bottom center (not dozens of "
    "small wavy bumps all around) — it should read clearly as a clean "
    "badge shape at a glance, not an amorphous blob. Keep: the deep "
    "emerald-green plaque color, the gold Islamic lattice texture "
    "inside it, the thin gold inner border, the golden olive branch, "
    "the word 'LEVANT' in large bold gold serif, and 'ARABIC & "
    "MEDITERRANEAN' / 'KITCHEN' beneath it in smaller gold tracked "
    "capitals. Floating on a plain pure white background, flat, "
    "front-on, no shadow, no perspective."
)

BACKGROUND = (
    "Design a tall vertical portrait print restaurant menu page, "
    "full-bleed, perfectly flat and front-on like a scanned printed "
    "page — absolutely NO drop shadow, NO 3D mockup tilt, NO visible "
    "card edge or border frame around the outside of the page; the "
    "artwork fills the entire canvas edge to edge with nothing "
    "floating on a separate backdrop. Background colour: a "
    "luxurious warm champagne-gold and sandstone tone (NOT mustard "
    "yellow) with soft bronze gradients deepening gently toward the "
    "corners, fine paper grain texture. A thin, delicate single-line "
    "gold ornamental frame runs just inside the page edges — thin and "
    "elegant, not a thick or busy border.\n\n"
)

COVER_PROMPT = (
    BACKGROUND +
    "The attached reference image is the restaurant's logo emblem — "
    "reproduce it pixel-faithful exactly as shown (deep emerald plaque, "
    "gold olive branch and lettering, unchanged), centered in the "
    "upper third of the page with generous breathing room, no frame "
    "around the logo itself.\n\n"
    "Across the FULL page, behind the logo and text, render one "
    "continuous, very subtle, low-opacity (8-12%) fine LINE-ART "
    "illustration — outlines only, no shading, no color fill, no "
    "photographic detail — depicting a desert dune landscape with a "
    "small caravan of camels and riders silhouetted along a distant "
    "ridge, plus a few scattered palm fronds and an olive branch motif "
    "woven in near the bottom corners. This line art must stay faint "
    "enough to read as a watermark texture and never compete with or "
    "sit directly behind the logo plaque, the tagline, or any text — "
    "keep a clear quiet margin around all text elements.\n\n"
    "Directly beneath the logo, one line of small italic serif text "
    "in deep bronze ink reading exactly 'Authentic Flavors of the "
    "Levant.' Near the bottom of the page, one line of small "
    "tracked-out bronze capital text reading exactly 'FROM THE "
    "LEVANT, WITH WARMTH.' Each line of text appears exactly once. No "
    "other text, no price, no page number.\n\n"
    "Render ONLY this exact text, nowhere else, each line exactly "
    "once: the reproduced logo lockup exactly as in the reference "
    "image, 'Authentic Flavors of the Levant.', and 'FROM THE LEVANT, "
    "WITH WARMTH.'"
)

SALADS_PROMPT = (
    "The attached reference image is one finished page from the "
    "restaurant's menu (Fresh Salads, with Arabic Salad and Fattoush "
    "Salad). Recreate this page again, keeping the SAME overall "
    "composition — the vertical 'FRESH SALADS' title running up the "
    "left edge, the 'PART THREE' kicker, the two dish photos in "
    "roughly the same alternating position (one bleeding off the "
    "top-right, one bleeding off the bottom-left), the same text "
    "blocks, tags, Arabic names, descriptions, prices and VEG icons — "
    "but make these specific improvements:\n\n"
    "1. Colour: replace the background with a luxurious warm "
    "champagne-gold and sandstone tone (NOT mustard yellow, NOT the "
    "deeper honey-amber of a prior draft), with soft bronze gradients "
    "and fine paper grain. Keep dish names and body copy in deep "
    "Levant-green ink for contrast; use champagne-gold for the "
    "vertical title, thin rules and ornament.\n"
    "2. Reduce the geometric lattice background pattern to a much "
    "fainter, smaller-scale texture — it should be barely perceptible, "
    "not a bold visible tiling.\n"
    "3. Soften or remove the heavy drop shadows beneath the plates and "
    "text blocks — use only the lightest, most subtle contact shadow.\n"
    "4. Give the food and the typography noticeably more open, "
    "breathing room — increase the empty space around the title, "
    "around each plate, and around each text block; do not cram "
    "elements together.\n"
    "5. Replace the cinnamon-stick/clove/cardamom prop scatter with a "
    "small cluster of fresh olive branch sprigs and one or two whole "
    "pomegranates (cut or whole) resting near the bottom-left of the "
    "page instead.\n"
    "6. Keep the thin ornamental frame but make it noticeably thinner "
    "and simpler than before, and reduce it to a single delicate line "
    "rather than a busy scalloped/dashed border.\n"
    "7. Replace the footer's center text with exactly: 'VAT and "
    "service charge extra. 3% additional charge on credit card "
    "payments.' Keep the VEG legend on the left and the page number "
    "'5/25' on the right as before.\n\n"
    "Do not change the dishes, their photos, their names, prices, or "
    "the overall left/right alternating layout. Double-check every "
    "word of text is reproduced exactly, including the new footer "
    "line, with no letters dropped or altered."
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
    print("Simplifying logo...")
    img = call_gemini(SIMPLIFY_LOGO_PROMPT, [load_image_part(os.path.join(REFS, "levant-logo-clean-trimmed.png"))], aspect=None)
    logo_path = os.path.join(REFS, "levant-logo-simplified.png")
    if img:
        with open(logo_path, "wb") as f:
            f.write(img)
        print("  saved", logo_path)
    else:
        print("  FAILED, falling back to original logo")
        logo_path = os.path.join(REFS, "levant-logo-clean-trimmed.png")

    print("Generating corrected cover (full-page desert/camel line art)...")
    img = call_gemini(COVER_PROMPT, [load_image_part(logo_path)])
    if img:
        with open(os.path.join(PREVIEW, "cover-v4.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")

    print("Generating corrected Fresh Salads page...")
    img = call_gemini(SALADS_PROMPT, [load_image_part(os.path.join(PAGES, "salads-1.png"))])
    if img:
        with open(os.path.join(PREVIEW, "salads-1-v4.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
