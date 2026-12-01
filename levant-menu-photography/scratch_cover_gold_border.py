#!/usr/bin/env python3
"""Change ONLY the logo's ornamental outline border + lettering from
emerald to gold on the current green cover, pixel-faithful otherwise."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu cover. "
    "Recreate this EXACT page, pixel-faithful in every element — same "
    "green tonal desert landscape, same camels, same mountains, same "
    "dunes, same Arabic line, same tagline, same layout, same "
    "everything — but change ONLY the logo badge's colors: the thin "
    "double-line ornamental outline border of the logo badge and the "
    "'LEVANT' / 'ARABIC & MEDITERRANEAN KITCHEN' lettering must now be "
    "a rich warm GOLD color instead of emerald green (the gold olive "
    "branch above the wordmark stays exactly as it is). The logo "
    "badge's interior stays fully transparent — the green landscape "
    "still shows directly through it, there is still no card or panel "
    "behind it. Do not change anything else on the page: same "
    "landscape colors, same composition, same text content and "
    "placement.\n\n"
    "Render ONLY this exact text, nowhere else, each line exactly "
    "once: the logo lockup (now in gold) exactly as positioned in the "
    "reference image, 'ليفانت', and 'Authentic Flavors of the Levant.'"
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
    ref_path = os.path.join(PAGES, "cover.png")
    print("Changing logo border/lettering to gold...")
    img = call_gemini(PROMPT, [load_image_part(ref_path)])
    if img:
        with open(ref_path, "wb") as f:
            f.write(img)
        print("  saved", ref_path)
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
