#!/usr/bin/env python3
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")

PROMPT = (
    "The attached reference image is an approved restaurant menu "
    "page. Recreate this EXACT page, pixel-faithful in every element "
    "— same two dishes and photos, same prices, same codes, same "
    "props, same background, same resolution, same page number — but "
    "fix ONE defect: the last word of the vertical title currently "
    "reads 'FAVORITES' (American spelling, missing a U). It must be "
    "spelled the British way: 'FAVOURITES' — F, A, V, O, U, R, I, T, "
    "E, S — ten letters, with a U between the O and the R. The full "
    "title stays '& SHAWARMA & ALL-DAY FAVOURITES'. Do not change "
    "anything else on the page at all."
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
    ref_path = os.path.join(PAGES, "favourites-5.png")
    print("Fixing favourites-5 title (missing DAY)...")
    img = call_gemini(PROMPT, [load_image_part(ref_path)])
    if img:
        with open(ref_path, "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
