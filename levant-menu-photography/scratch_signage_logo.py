#!/usr/bin/env python3
"""High-res standalone signage logo: the same emerald outline lockup as
the menu cover, on the same warm champagne-gold/sandstone background,
at 2K for print/signage use (not the full cover composition — just the
logo mark, generously framed)."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(BASE, "references")
OUT = os.path.join(BASE, "references", "levant-signage-final.png")

PROMPT = (
    "Design a high-resolution restaurant signage graphic, landscape "
    "orientation, for printing on a physical sign board. Background: "
    "the exact same luxurious warm champagne-gold and sandstone tone "
    "used throughout this restaurant's menu — a rich, warm gold "
    "gradient with soft bronze deepening toward the edges, fine "
    "paper-grain texture. No border, no frame, no drop shadow, no 3D "
    "mockup tilt — perfectly flat and front-on.\n\n"
    "The attached reference image is the restaurant's logo emblem: a "
    "thin emerald double-line ornamental outline badge with a scalloped "
    "top and bottom, completely transparent/open interior (the gold "
    "background shows directly through it, no card, no panel, no fill "
    "behind it), emerald-green lettering reading 'LEVANT' in large bold "
    "serif capitals, then 'ARABIC & MEDITERRANEAN KITCHEN' in smaller "
    "emerald tracked capitals beneath it, and a gold olive branch above "
    "the wordmark. Reproduce this logo lockup pixel-faithful, large and "
    "centered, filling most of the frame with generous even margins "
    "around it on all sides. Keep every color exactly as described: "
    "emerald-green outline and lettering, gold olive branch, warm gold "
    "background. Crisp, clean, high-resolution vector-like line quality "
    "suitable for large-format printing. No other text, no tagline, no "
    "Arabic script, no camels, no landscape illustration — just the "
    "logo mark on the gold background."
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=3, image_size="2K", aspect="4:3"):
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
    print("Generating high-res signage logo...")
    img = call_gemini(PROMPT, [load_image_part(logo_path)])
    if img:
        with open(OUT, "wb") as f:
            f.write(img)
        print("  saved", OUT)
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
