#!/usr/bin/env python3
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

PROMPT = (
    "The attached image is a narrow vertical strip cropped from a dark "
    "green restaurant menu page. It shows gold serif vertical text "
    "reading '& SHAWARMA & ALL-DAY FAVVOURITES' (the last word is "
    "misspelled with a doubled V) running up the right side, with "
    "'PART THREE' in small letters. Recreate this EXACT strip, "
    "pixel-faithful in every element — same dark green background and "
    "texture, same thin ornamental border and wave pattern, same "
    "'PART THREE' label, same '& SHAWARMA & ALL-DAY' lines, same gold "
    "color and serif font style and position — but fix the misspelled "
    "last word only: it must read exactly 'FAVOURITES' (ten letters: "
    "F, A, V, O, U, R, I, T, E, S — only ONE V). Do not change "
    "anything else in the image at all."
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
    img = call_gemini(PROMPT, [load_image_part("/tmp/fav4-title-crop.png")])
    if img:
        with open("/tmp/fav4-title-crop-fixed.png", "wb") as f:
            f.write(img)
        print("saved /tmp/fav4-title-crop-fixed.png")
    else:
        print("FAILED")


if __name__ == "__main__":
    main()
