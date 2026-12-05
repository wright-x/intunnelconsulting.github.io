#!/usr/bin/env python3
"""Generate the 3 new fusion dish photos (Mango Butter Chicken, Mango &
Maple Glazed Chicken, Pepper Prawns) via image-to-image enhancement
from the real reference photos Sam sent, keeping the dish's character
the same but cleaning it up into the white-studio menu style."""
import base64
import json
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")

with open(os.path.join(BASE, "items.json")) as f:
    ITEMS = {it["slug"]: it for it in json.load(f)}

ENHANCE_PREFIX = (
    "The attached photo is a real, authentic photo of this exact dish "
    "as actually served by the restaurant — preserve its real "
    "character faithfully: the same sauce color, the same garnish "
    "style, the same key visual identity. Do NOT invent a different "
    "dish or change what the food actually looks like. Your job is "
    "only to re-shoot/clean it up into a premium studio product photo: "
)

JOBS = [
    ("mango-butter-chicken", "/tmp/refcrop/mango-butter-chicken-full.png"),
    ("mango-maple-glazed-chicken", "/tmp/refcrop/chatgpt-thumb-left.png"),
    ("pepper-prawns", "/tmp/refcrop/chatgpt-thumb-right.png"),
]


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    ext = path.lower().rsplit(".", 1)[-1]
    if ext in ("jpg", "jpeg"):
        mime = "image/jpeg"
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=5):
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
    for slug, ref_path in JOBS:
        it = ITEMS[slug]
        prompt = ENHANCE_PREFIX + it["prompt"]
        print(f"Generating {slug} from reference {ref_path}...")
        img = call_gemini(prompt, [load_image_part(ref_path)])
        out_path = os.path.join(OUT, f"{slug}.png")
        if img:
            with open(out_path, "wb") as f:
                f.write(img)
            print("  saved", out_path)
        else:
            print("  FAILED")


if __name__ == "__main__":
    main()
