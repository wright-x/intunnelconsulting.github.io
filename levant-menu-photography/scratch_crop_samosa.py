#!/usr/bin/env python3
import base64
import os
import sys
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

PROMPT = (
    "The attached image is a close-up crop of a plate with THREE "
    "triangular fried samosa pastries, dip bowls, a lemon half and "
    "parsley garnish, on a dark green background. Recreate this EXACT "
    "crop, pixel-faithful in every element — same plate, same dip "
    "bowls, same lemon, same garnish, same background — but remove "
    "exactly ONE samosa triangle so only TWO remain, leaning together "
    "naturally as a pair in the same style and position as before. Do "
    "not change anything else."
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
    src, dst = sys.argv[1], sys.argv[2]
    img = call_gemini(PROMPT, [load_image_part(src)])
    if img:
        with open(dst, "wb") as f:
            f.write(img)
        print("saved", dst)
    else:
        print("FAILED")


if __name__ == "__main__":
    main()
