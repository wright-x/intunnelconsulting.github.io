#!/usr/bin/env python3
"""Generate a brand-new samosa plate photo from scratch (no reference
image, to avoid anchoring on the stubborn 3-piece composition),
matching the existing white-studio plate style, with exactly 2 pieces."""
import base64
import os
import sys
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

PROMPT = (
    "A premium food product photograph, top-down flat lay view, on a "
    "plain white ceramic plate with a light speckled rim. On the plate: "
    "EXACTLY TWO golden-fried triangular samosa pastries, crisp and "
    "flaky, leaning together, nothing else on the plate besides the "
    "two samosas. Beside the plate (still within frame): three small "
    "round metal dip bowls (one with ketchup/red chili sauce, one with "
    "a dry spice blend, one with a creamy tahini-colored sauce), a "
    "halved lemon, and a few parsley leaves scattered near the "
    "samosas. The background is a dark green textured surface. Soft "
    "even studio lighting, photorealistic, ultra-detailed, no hands, "
    "no text, no watermark. Count carefully: there must be EXACTLY TWO "
    "samosa triangles on the plate, not one, not three."
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, max_retries=4):
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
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
    dst = sys.argv[1]
    img = call_gemini(PROMPT)
    if img:
        with open(dst, "wb") as f:
            f.write(img)
        print("saved", dst)
    else:
        print("FAILED")


if __name__ == "__main__":
    main()
