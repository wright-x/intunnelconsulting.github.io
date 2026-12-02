#!/usr/bin/env python3
"""Restore the APPROVED cover (gold-bordered logo, green tonal desert
landscape) that was wrongly replaced by a generic placeholder cover
during the bulk 2K pass, and upscale it cleanly to 2K in one direct
pass (no other edits)."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu cover "
    "page. Recreate this EXACT page, pixel-faithful in every element — "
    "same deep emerald-green tonal desert landscape with dunes, "
    "mountains and camels, same transparent-interior logo badge with "
    "gold ornamental outline and gold 'LEVANT' lettering, same gold "
    "olive branch, same small Arabic line, same single italic tagline "
    "'Authentic Flavors of the Levant.', same composition, same colors "
    "— at higher resolution and sharpness only. Do not add, remove or "
    "change any text, any menu items, any prices, any layout, or any "
    "other element. This is a resolution upscale only."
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
    print("Restoring + upscaling approved cover to 2K...")
    img = call_gemini(PROMPT, [load_image_part("/tmp/cover-good.png")])
    if img:
        with open(os.path.join(PAGES, "cover.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED - falling back to 1K approved version as-is")
        import shutil
        shutil.copy("/tmp/cover-good.png", os.path.join(PAGES, "cover.png"))


if __name__ == "__main__":
    main()
