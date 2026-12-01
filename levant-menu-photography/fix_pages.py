#!/usr/bin/env python3
"""Targeted defect-fix pass over already-approved Levant menu pages.
Each entry does a minimal pixel-faithful-except-X image-to-image edit
against the CURRENT page file. Does not change composition/content/
palette approved separately."""
import base64
import os
import sys
import time

import requests
from PIL import Image

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")
BACKUP = os.path.join(BASE, "pages_output_backup")
os.makedirs(BACKUP, exist_ok=True)

PIXEL_FAITHFUL = (
    "The attached reference image is one approved, finished page from a "
    "restaurant menu. Recreate this EXACT page, pixel-faithful in every "
    "element — same background color/texture, same layout, same dish "
    "photos in the same positions, same fonts, same colors, same "
    "ornament, same footer, same page number — changing ONLY what is "
    "explicitly instructed below. Do not alter anything else on the "
    "page, do not introduce any new text anywhere, and double-check "
    "every letter of every word already on the page is reproduced "
    "exactly as shown, with no new typos, no dropped letters, no "
    "duplicated words.\n\nInstruction — change ONLY this: "
)

PROP_CHOICES = [
    "Replace the small corner prop cluster with a few fresh olive branch sprigs with leaves and a couple of olives, resting naturally in the same spot.",
    "Replace the small corner prop cluster with one whole pomegranate and one halved pomegranate showing its seeds, resting naturally in the same spot.",
    "Replace the small corner prop cluster with a small rustic spoon holding a scatter of deep-red sumac powder, resting naturally in the same spot.",
    "Replace the small corner prop cluster with a small cluster of za'atar spice blend and a few fresh thyme leaves, resting naturally in the same spot.",
    "Replace the small corner prop cluster with fresh olive branch sprigs and one halved pomegranate together, resting naturally in the same spot.",
]

# (filename, [instruction fragments], prop_choice_index or None)
FIXES = [
    ("soups-1.png", [], 0),
    ("soups-2.png", [], 1),
    ("salads-1.png", ["Fix the vertical section title text, which currently misreads \"FRESH SAADS\" — it must read exactly \"FRESH SALADS\"."], 2),
    ("salads-2.png", [], 3),
    ("favourites-hero.png", [], 4),
    ("favourites-1.png", ["Fix the vertical section title text, which currently misreads \"SHAWARMA & ALL-DAY ALL-DAY FAVOURITES\" (the words \"ALL-DAY\" are duplicated) — it must read exactly \"SHAWARMA & ALL-DAY FAVOURITES\", each word appearing once."], 0),
    ("favourites-2.png", [], 1),
    ("favourites-3.png", [], 2),
    ("grill-hero.png", ["Fix the vertical section title text, which currently misreads \"CHARCOALGR MEDITERRANEAN\" — it must read exactly \"CHARCOAL GRILL & MEDITERRANEAN\"."], 3),
    ("grill-1.png", ["Fix the vertical section title text, which currently misreads \"CHARCOAL MEDTERRANEAN\" (missing words and a misspelling) — it must read exactly \"CHARCOAL GRILL & MEDITERRANEAN\"."], 4),
    ("grill-3.png", ["Fix the dish name text \"Vegetarian Seekh\" which is truncated — it must read in full \"Vegetarian Seekh Kebabs\"."], 0),
    ("rice-hero.png", ["Fix the vertical section title text, which currently misreads \"SIGNATURE AR ABICICE\" — it must read exactly \"SIGNATURE ARABIC RICE\"."], 1),
    ("rice-1.png", [
        "Fix the vertical section title text, which currently misreads \"SIGNATURE ARABIC RURE\" — it must read exactly \"SIGNATURE ARABIC RICE\".",
        "Fix the dish code badge for \"Lamb Mandi Rice\" which currently reads \"RC03\" (a duplicate of another dish's code elsewhere in the menu) — it must read \"RC04\" instead. Do not change any other dish's code on this page.",
    ], 2),
    ("rice-2.png", [], 3),
    ("rice-3.png", [], 4),
    ("biryani-1.png", [], 0),
    ("biryani-2.png", [
        "Fix the vertical section title text, which currently misreads \"BIRYANI & BIRYANI OTHER RICE\" (the word \"BIRYANI\" is duplicated) — it must read exactly \"BIRYANI & OTHER RICE\".",
        "Fix the Vegetable Biryani tag, which currently shows only the small leaf icon with no text next to it — add the tracked gold capital word \"VEG\" immediately after the leaf icon, matching how the VEG tag looks elsewhere on this same page (e.g. next to Vegetable Fried Rice).",
    ], 1),
    ("dips-1.png", ["Fix the Mutabal (Baba Ghanoush) tag, which currently shows the small leaf VEG icon TWICE right next to each other — remove the duplicate so the leaf icon appears only once, matching every other dish's single VEG icon on the page."], 2),
    ("dips-2.png", [], 3),
    ("sides-1.png", [], 4),
    ("sides-2.png", ["Fix the vertical section title text, which currently renders with a letter spaced out and separated by dots as \"S·I·D·E·S·A·N·D·D·E·S·S·E·R·T\" — it must render cleanly as normal tracked capitals reading exactly \"SIDES & DESSERT\" (matching the exact wording and ampersand style used on sides-1.png of this same menu)."], 0),
    ("vegetarian-1.png", ["Fix the Vegetable Biryani tag, which currently shows only the small leaf icon with no text next to it — add the tracked gold capital word \"VEG\" immediately after the leaf icon, matching how the VEG tag looks elsewhere on this page (e.g. next to Falafel Plate)."], 1),
]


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
    delay = 2
    for attempt in range(max_retries):
        resp = requests.post(URL, headers=headers, json=body, timeout=180)
        if resp.status_code == 429 or resp.status_code >= 500:
            time.sleep(delay)
            delay *= 2
            continue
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


def fix_one(filename, instructions, prop_idx, attempt_tag=""):
    path = os.path.join(PAGES, filename)
    backup_path = os.path.join(BACKUP, filename)
    if not os.path.exists(backup_path):
        with open(path, "rb") as f:
            orig = f.read()
        with open(backup_path, "wb") as f:
            f.write(orig)

    all_instructions = list(instructions)
    if prop_idx is not None:
        all_instructions.append(PROP_CHOICES[prop_idx])

    prompt = PIXEL_FAITHFUL + " ".join(all_instructions)
    print(f"Fixing {filename}{attempt_tag}...", flush=True)
    img = call_gemini(prompt, [load_image_part(backup_path)])
    if img is None:
        print(f"  FAILED to generate {filename}")
        return False
    with open(path, "wb") as f:
        f.write(img)
    with Image.open(path) as im:
        print(f"  saved {filename} {im.size}")
    return True


def main():
    only = sys.argv[1:]
    failures = []
    for filename, instructions, prop_idx in FIXES:
        if only and filename not in only:
            continue
        ok = fix_one(filename, instructions, prop_idx)
        if not ok:
            failures.append(filename)
    print("\n=== DONE ===")
    if failures:
        print("FAILED:", failures)
    else:
        print("All requested fixes generated.")


if __name__ == "__main__":
    main()
