#!/usr/bin/env python3
"""Cover revision 07: same champagne-gold/sandstone background family as
the interior pages, with a full-page TONAL (not line-engraving, not
full-color) desert/mountain/camel scene in darker gold and bronze
shades, logo integrated directly into it (no card/panel), single
tagline, smaller Arabic line."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(BASE, "references")
PREVIEW = os.path.join(BASE, "preview_output")
os.makedirs(PREVIEW, exist_ok=True)

COVER_PROMPT = (
    "Design a tall vertical portrait print restaurant menu COVER "
    "page, full-bleed, perfectly flat and front-on like a scanned "
    "printed page — absolutely NO drop shadow, NO 3D mockup tilt, NO "
    "rectangular border or frame anywhere, NO cream or white panel "
    "or card of any kind behind any element; everything sits directly "
    "on one continuous background.\n\n"
    "Background: the exact same luxurious warm champagne-gold and "
    "sandstone tone used throughout the rest of this menu — a rich, "
    "warm gold gradient with soft bronze deepening toward the edges, "
    "fine paper-grain texture, the same warmth and texture family, "
    "NOT a different cream or beige.\n\n"
    "Across the full page, render one continuous desert landscape — "
    "sweeping dunes, distant sandstone mountains, and a small camel "
    "caravan crossing the dunes — but as a SOPHISTICATED TONAL "
    "painting entirely within this same gold/bronze family: use only "
    "slightly darker shades of gold and bronze for the mountains, "
    "dunes and camels (never a different hue, never full naturalistic "
    "color, never black outlines), built from soft atmospheric "
    "shading and smooth tonal gradients — like a subtly painted or "
    "embossed scene, not a line drawing. Absolutely NO cartoon "
    "outlines, NO heavy black cross-hatching, NO engraving-style "
    "linework. Add a few selective, restrained metallic gold-foil "
    "highlights (a glint of light along a dune ridge, a camel's "
    "outline) for quiet luxury, without overpowering the scene — the "
    "overall effect should feel like the most refined, premium page "
    "of this menu, not a different product. The landscape fills the "
    "entire page behind and around the logo, continuing seamlessly "
    "underneath it rather than stopping at a separate panel.\n\n"
    "The attached reference image is the restaurant's logo emblem: a "
    "thin emerald double-line ornamental outline badge (completely "
    "transparent interior, no fill, no card, no panel — the tonal "
    "desert scene is directly visible through and around it), emerald "
    "lettering reading 'LEVANT' then 'ARABIC & MEDITERRANEAN KITCHEN' "
    "beneath it, and a gold olive branch above the wordmark. Place it "
    "large, prominent and well integrated in the upper third of the "
    "page, positioned over a calmer, less busy part of the landscape "
    "(e.g. open sky/dune area) so the emerald lettering stays clearly "
    "legible. Beneath the logo, one small, modest line of Arabic "
    "calligraphy reading 'ليفانت' — notably smaller and more "
    "restrained than the English wordmark, not oversized. Beneath "
    "that, exactly ONE line of small italic serif text in deep bronze "
    "ink reading 'Authentic Flavors of the Levant.' — this is the "
    "ONLY tagline on the page; do not add any second tagline anywhere "
    "else, especially not at the bottom of the page. The lower "
    "portion of the page shows only the continuing tonal landscape — "
    "no additional text, no page number, no price.\n\n"
    "Render ONLY this exact text, nowhere else, each line exactly "
    "once: the reproduced logo lockup exactly as in the reference "
    "image, 'ليفانت', and 'Authentic Flavors of the Levant.'"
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
    logo_path = os.path.join(REFS, "levant-logo-outline.png")
    print("Generating tonal gold desert cover (v7)...")
    img = call_gemini(COVER_PROMPT, [load_image_part(logo_path)])
    if img:
        with open(os.path.join(PREVIEW, "cover-v7.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
