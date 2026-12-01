#!/usr/bin/env python3
"""Fix only the narrow title-strip crop: reletter 'DIESSSERT' -> 'DESSERT'.
Pasted back into the full page via PIL afterward, so this script only
needs to fix the small crop, nothing else on the page."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

PROMPT = (
    "The attached image is a narrow vertical strip cropped from a dark "
    "green restaurant menu page. It shows a vertical gold serif title "
    "reading 'SIDES & DIESSSERT' (misspelled) running up the left side, "
    "with 'PART EIGHT' in small letters beside it. Recreate this EXACT "
    "strip, pixel-faithful in every element — same dark green background "
    "and texture, same thin ornamental border, same 'PART EIGHT' label, "
    "same partial dish photos and olive branch visible at the edges, "
    "same gold color and serif font style and position of the title — "
    "but fix the misspelled word only: it must read exactly 'SIDES & "
    "DESSERT', where DESSERT is spelled D-E-S-S-E-R-T (7 letters: one D, "
    "one E, two S, one S, one E... precisely: D,E,S,S,E,R,T). Do not "
    "change anything else in the image at all — same crop boundaries, "
    "same size, same everything else."
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=4):
    body = {
        "contents": [{"parts": list(ref_parts) + [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"imageSize": "2K"},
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
    img = call_gemini(PROMPT, [load_image_part("/tmp/sides1-title-crop.png")])
    if img:
        with open("/tmp/sides1-title-crop-fixed.png", "wb") as f:
            f.write(img)
        print("saved /tmp/sides1-title-crop-fixed.png")
    else:
        print("FAILED")


if __name__ == "__main__":
    main()
