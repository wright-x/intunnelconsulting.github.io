#!/usr/bin/env python3
"""Redesigns the Levant restaurant's physical signage photo into a clean,
elegant, flat logo graphic (no wall, no perspective, no lighting), using
Nano Banana 2 (gemini-3.1-flash-image)."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(BASE, "references", "levant-signage-source.webp")
OUT = os.path.join(BASE, "references", "levant-logo-clean.png")

PROMPT = (
    "Design a clean, flat, perfectly symmetrical restaurant logo emblem, "
    "floating dead-on (no perspective, no tilt) on a plain pure white "
    "background, as if it were an official vector logo file — based on "
    "this exact reference description of an existing restaurant sign:\n\n"
    "Preserve exactly: the deep emerald-green rounded rectangular plaque "
    "with a scalloped/ornate top-and-bottom edge; the intricate thin gold "
    "geometric Arabic/Islamic lattice pattern filling the plaque's "
    "background; the gold decorative inner border frame; a golden olive "
    "branch with a few olives, centered above the wordmark; the word "
    "'LEVANT' in large bold gold serif display capitals; beneath it, "
    "smaller gold tracked-out capitals reading 'ARABIC & MEDITERRANEAN' "
    "on one line and 'KITCHEN' centered on the line below, with a small "
    "thin gold ornament or dot separators exactly as shown.\n\n"
    "Make the gold cleaner, more polished and evenly lit (not the uneven "
    "real-world gold-leaf reflections from the photo), the green a rich "
    "uniform emerald, and every line crisp and high-resolution — a "
    "premium, elegant, print-ready logo mark. No wall, no room, no "
    "furniture, no people, no photo artifacts, no watermark, no text "
    "other than what is listed above."
)


def main():
    body = {
        "contents": [{"parts": [{"text": PROMPT}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"imageSize": "2K"},
        },
    }
    headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
    resp = requests.post(URL, headers=headers, json=body, timeout=180)
    data = resp.json()
    try:
        for cand in data["candidates"]:
            for part in cand["content"]["parts"]:
                if "inlineData" in part:
                    img_bytes = base64.b64decode(part["inlineData"]["data"])
                    with open(OUT, "wb") as f:
                        f.write(img_bytes)
                    print("Saved", OUT)
                    return
        print("NO IMAGE:", data)
    except Exception as e:
        print("FAILED", e, data)


if __name__ == "__main__":
    main()
