#!/usr/bin/env python3
"""Recolor the APPROVED cover-v7 composition (tonal desert landscape,
transparent-interior outline logo, single tagline, no border, no
cinnamon/clove/cardamom props) from the gold family to a deep emerald
family, gold kept only as an accent. Pixel-faithful in everything except
color."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = os.path.join(BASE, "preview_output")
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu cover "
    "design. Recreate this EXACT page, pixel-faithful in every element "
    "— same full-bleed portrait layout, same tonal desert landscape "
    "with sweeping dunes, distant mountains and a small camel caravan, "
    "same logo lockup position and size, same transparent-interior "
    "emerald-outline logo badge with gold olive branch, same small "
    "Arabic line 'ليفانت', same single italic tagline 'Authentic "
    "Flavors of the Levant.', same lack of any border or frame, same "
    "lack of any drop shadow — but change ONLY the color family of the "
    "landscape and background: instead of the gold/bronze tonal "
    "palette, render the ENTIRE background and landscape (dunes, "
    "mountains, camels, sky, atmospheric shading) in a deep, rich "
    "EMERALD-GREEN tonal family — various shades of dark and mid green, "
    "the same kind of soft atmospheric tonal painting style as before "
    "(no cartoon outlines, no heavy cross-hatching, no engraving "
    "linework), just recolored from gold to green. "
    "Keep the logo's own colors exactly as they already are (emerald "
    "outline, emerald lettering, gold olive branch) — do not change the "
    "logo. Keep a few restrained warm gold accent highlights scattered "
    "through the green landscape (a glint along a dune ridge, in the "
    "sky near the horizon) so gold still reads as an accent color "
    "against the green, the same way it did as the accent before. Do "
    "NOT add any cinnamon sticks, cloves, cardamom pods, or any other "
    "prop scatter anywhere on the page — there were none in the "
    "reference and there should be none now. Do NOT add any lattice or "
    "geometric pattern texture, any rectangular border, or any solid "
    "colored plaque/panel behind the logo — none of that was in the "
    "reference.\n\n"
    "Render ONLY this exact text, nowhere else, each line exactly "
    "once: the logo lockup exactly as in the reference image, "
    "'ليفانت', and 'Authentic Flavors of the Levant.'"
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
    ref_path = os.path.join(PREVIEW, "cover-v7.png")
    print("Recoloring approved cover-v7 to emerald-green family...")
    img = call_gemini(PROMPT, [load_image_part(ref_path)])
    if img:
        out_path = os.path.join(PAGES, "cover.png")
        with open(out_path, "wb") as f:
            f.write(img)
        print("  saved", out_path)
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
