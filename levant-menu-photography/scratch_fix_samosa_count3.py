#!/usr/bin/env python3
"""Fix samosa count using a second reference image showing the correct
count (2), to give the model a concrete visual anchor instead of
relying on text alone (which kept failing)."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The FIRST attached image is an approved restaurant menu page. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "Tomato Shorba, same text, same prices, same codes, same layout, "
    "same props, same background, same resolution — but fix the piece "
    "count on the two samosa plates (Chicken Samosa, middle left, and "
    "Vegetable Samosa, bottom right): each currently shows THREE "
    "triangular pastries and must show exactly TWO instead. The SECOND "
    "attached image is a reference showing the correct count and "
    "arrangement: exactly two samosa triangles leaning together on a "
    "plate. Match that piece count (TWO, not three) on both samosa "
    "plates in the page, keeping each plate's own existing dip bowls, "
    "lemon, and garnish style from the page — do not change anything "
    "else on the page."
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
    ref_path = os.path.join(PAGES, "soups-2.png")
    print("Fixing samosa count to 2 per plate (attempt 3, with visual anchor)...")
    img = call_gemini(PROMPT, [
        load_image_part(ref_path),
        load_image_part("/tmp/fresh-samosa-1.png"),
    ])
    if img:
        with open(ref_path, "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
