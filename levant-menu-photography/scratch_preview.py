#!/usr/bin/env python3
"""One-off preview generation: Tomato Shorba dish photo + redesigned cover
+ one sample interior page (Soups & Starters), all at 1K, per the client's
revision brief. Not wired into the main pipeline yet - just a preview."""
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

WHITE_STUDIO_MANDATE = (
    "THIS IS A STUDIO PRODUCT PHOTOGRAPH FOR AN E-COMMERCE / CUTOUT "
    "CATALOG, NOT A LIFESTYLE OR RESTAURANT-TABLE PHOTO. The background "
    "is a PURE, FLAT, SEAMLESS WHITE (#FFFFFF) PAPER STUDIO BACKDROP "
    "filling the entire frame edge to edge. ABSOLUTELY FORBIDDEN "
    "anywhere in frame: any wooden table, any linen napkin, any window, "
    "any potted plants, any ceramic jug, any cutlery resting on a "
    "surface, any second plate in the background, any blurred room. "
    "The ONLY things in frame are the bowl, its garnish, and the plain "
    "white backdrop beneath a soft studio light."
)

TOMATO_SHORBA_PROMPT = (
    f"{WHITE_STUDIO_MANDATE}\n\n"
    "Subject: a premium food product photograph of Tomato Shorba, a "
    "warming tomato soup with aromatic Middle Eastern spices, served in "
    "a plain white ceramic soup bowl, wide and shallow with a simple "
    "rim. A thin, light, watery broth consistency — pourable like a "
    "clear soup, NOT thick, NOT a puree. Finished with a scatter of "
    "fresh herbs and a lemon wedge tucked beside the bowl, dramatic "
    "wisps of hot steam rising. Soft directional studio lighting from "
    "one side, soft natural shadow directly beneath the bowl only, "
    "elevated three-quarter angle looking down. Photorealistic, "
    "ultra-detailed, natural food texture, 1K quality. No text, no "
    "logos, no hands, no watermark."
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts=(), max_retries=3, image_size="1K", aspect=None):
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
    # 1. Tomato Shorba dish photo
    print("Generating Tomato Shorba...")
    img = call_gemini(TOMATO_SHORBA_PROMPT, image_size="1K")
    if img:
        with open(os.path.join(OUT, "tomato-shorba.png"), "wb") as f:
            f.write(img)
        print("  saved output/tomato-shorba.png")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
