#!/usr/bin/env python3
"""Cover revision 05: outline-only logo (no green fill), full-bleed
detailed vintage-engraving landscape with selective color, no border,
bronze/terracotta/emerald palette, bigger LEVANT wordmark, small Arabic
wordmark, no bottom tagline."""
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

OUTLINE_LOGO_PROMPT = (
    "The attached image is a restaurant logo emblem with a solid "
    "emerald-green filled plaque. Recreate it with the EXACT same "
    "badge silhouette, wordmark letterforms, and olive branch design, "
    "but remove the solid green fill entirely: the plaque's interior "
    "is now transparent/empty, with only a clean emerald-green "
    "outline tracing the badge's border (double hairline, as "
    "before). The word 'LEVANT' is now emerald-green outlined/solid "
    "lettering (not gold), 'ARABIC & MEDITERRANEAN KITCHEN' also in "
    "emerald-green lettering, and the olive branch stays gold. "
    "Floating on a plain white background, flat, front-on, no "
    "shadow."
)

LANDSCAPE_PROMPT = (
    "Design a tall vertical portrait print restaurant menu COVER "
    "page, full-bleed, perfectly flat and front-on like a scanned "
    "printed page — absolutely NO drop shadow, NO 3D mockup tilt, NO "
    "rectangular border or frame of any kind anywhere on the page; "
    "the artwork runs completely to all four edges.\n\n"
    "The ENTIRE page, edge to edge, is one detailed vintage engraving "
    "illustration in the style of a 19th-century travel lithograph: "
    "dramatic sandstone mountains and cliffs, sweeping desert dunes in "
    "the foreground, a small camel caravan with riders crossing the "
    "dunes, and subtle Levantine architecture in the middle distance "
    "(a domed building and a slender minaret silhouette, an arched "
    "gateway). Render it with fine engraved cross-hatching and "
    "linework for texture and shading, creating real depth through "
    "layered scenery (foreground dunes, midground caravan and ruins, "
    "background mountains and sky) — but use SELECTIVE COLOR rather "
    "than plain black ink or flat outlines: a warm burnt-gold and "
    "amber sky at the horizon, rich terracotta and burnt-sienna tones "
    "in the mountains and cliffs, deep bronze in the dune shadows, and "
    "small subtle emerald-green accents in a few scattered palm trees "
    "and desert shrubs. The overall feel is rich and painterly, like "
    "an aged hand-colored engraving, not a flat metallic gradient and "
    "not a faint simple line-art watermark — it should read as a real, "
    "fairly detailed scene, not something barely visible.\n\n"
    "The attached reference image is the restaurant's logo emblem "
    "(emerald-outlined badge, transparent interior, olive branch, "
    "emerald lettering) — place it large and prominent in the upper "
    "third of the page. CRITICAL: the badge's interior is NOT a solid "
    "white or opaque card sitting on top of the scene — it is "
    "completely transparent, so the same engraved sky and distant "
    "mountains that fill the rest of the page continue seamlessly "
    "straight through the inside of the badge outline, exactly as if "
    "only a thin emerald double-line border and the gold olive branch "
    "and emerald lettering were drawn directly on top of the "
    "illustration, with no card, no white patch, and no flat color "
    "fill anywhere behind the letters. Render the word 'LEVANT' "
    "noticeably larger and more dominant than the subtitle beneath "
    "it, and make sure its letters stay clearly legible against the "
    "sky behind them (place the badge so it sits mostly over open sky, "
    "not over busy mountain detail). Directly below the "
    "logo, add one small, elegant line of Arabic calligraphy reading "
    "'ليفانت' (the Arabic rendering of 'Levant'), in a thin bronze "
    "serif-style Arabic script. Beneath that, one line of small "
    "italic serif text in deep bronze ink reading exactly 'Authentic "
    "Flavors of the Levant.' Do NOT add any other tagline or text "
    "anywhere else on the page, especially not at the bottom of the "
    "page — the lower portion of the page shows only the "
    "illustration, no text, no page number, no price.\n\n"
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
    if not os.path.exists(logo_path):
        print("Generating outline-only logo...")
        img = call_gemini(OUTLINE_LOGO_PROMPT, [load_image_part(os.path.join(REFS, "levant-logo-simplified.png"))], aspect=None)
        if img:
            with open(logo_path, "wb") as f:
                f.write(img)
            print("  saved", logo_path)
        else:
            print("  FAILED, aborting")
            return

    print("Generating full-bleed engraving cover (v6: transparent badge)...")
    img = call_gemini(LANDSCAPE_PROMPT, [load_image_part(logo_path)])
    if img:
        with open(os.path.join(PREVIEW, "cover-v6.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
