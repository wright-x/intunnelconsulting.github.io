#!/usr/bin/env python3
"""Remove bread from Tzatziki photo on dips-1.png - the user confirmed
NO dip gets bread, including Tzatziki. Also fix the DM05->DM03 code
duplicate in the same pass."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu page. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "Hummus and Mutabal dishes and photos, same text, same prices, "
    "same layout, same props, same background — but make these two "
    "fixes to the Tzatziki entry (bottom right):\n"
    "1. Remove the pita bread triangles from the Tzatziki photo "
    "entirely. Tzatziki must be served with NO bread visible anywhere "
    "in its photo — just the bowl of tzatziki with its existing "
    "garnish (pomegranate, herbs, olive oil swirl). \n"
    "2. Fix the small item-code pill above 'Tzatziki', which currently "
    "misreads 'DM 05' — it must read exactly 'DM 03'.\n"
    "Also update Tzatziki's description text to read exactly: 'Cool "
    "Greek yogurt dip with cucumber, garlic, olive oil and herbs.' "
    "(remove any mention of bread from the description).\n"
    "Do not change Hummus or Mutabal's codes, photos, prices or text."
)


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=3, image_size="2K", aspect="3:4"):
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
    ref_path = os.path.join(PAGES, "dips-1.png")
    print("Removing bread from Tzatziki + fixing code...")
    img = call_gemini(PROMPT, [load_image_part(ref_path)])
    if img:
        with open(ref_path, "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
