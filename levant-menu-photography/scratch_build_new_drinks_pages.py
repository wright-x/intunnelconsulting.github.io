#!/usr/bin/env python3
"""Build the 9 new drinks/spirits pages fresh from their source dish
photos, using generate_pages.py's build_section_prompt at 2K."""
import base64
import os
import sys
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_pages as gp

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
PAGES_OUT = os.path.join(BASE, "pages_output")

OLD_PROPS = (
    "Props: a small scattering of whole spices near the bottom left "
    "of the page resting directly on the green — a few green "
    "cardamom pods, a cinnamon stick, whole cloves — each with its "
    "own tiny shadow toward the lower right. No cutlery, no hands, "
    "no linen, no table surface, no glassware anywhere on the "
    "page.\n\n"
)
PROP_CHOICES = [
    "Props: a small cluster of fresh olive branch sprigs near the "
    "bottom left of the page resting directly on the green, with its "
    "own soft shadow toward the lower right. No cutlery, no hands, no "
    "linen, no table surface, no glassware anywhere on the page.\n\n",
    "Props: a halved pomegranate near the bottom left of the page "
    "resting directly on the green, with its own soft shadow toward "
    "the lower right. No cutlery, no hands, no linen, no table "
    "surface, no glassware anywhere on the page.\n\n",
    "Props: a small spoonful of sumac spice with a sprig of fresh "
    "thyme near the bottom left of the page resting directly on the "
    "green, with its own soft shadow toward the lower right. No "
    "cutlery, no hands, no linen, no table surface, no glassware "
    "anywhere on the page.\n\n",
]


def call_gemini_2k(prompt, ref_parts, max_retries=4):
    body = {
        "contents": [{"parts": list(ref_parts) + [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"imageSize": "2K", "aspectRatio": "3:4"},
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


PAGE_PLAN = [
    ("drinks-5", "DRINKS", "PART TWELVE", "DR", 11,
     ["Hot Chocolate", "Vanilla Milkshake", "Mango Milkshake"], 0),
    ("drinks-6", "DRINKS", "PART TWELVE", "DR", 14,
     ["Salted Lassi", "Sweet Lassi", "Mango Lassi"], 1),
    ("drinks-7", "DRINKS", "PART TWELVE", "DR", 17,
     ["Cold Coffee", "Virgin Mojito", "Fresh Juices"], 2),
    ("spirits-1", "SPIRITS & BAR", "PART THIRTEEN", "BV", 1,
     ["Johnnie Walker Red Label", "Johnnie Walker Black Label", "Jameson"], 0),
    ("spirits-2", "SPIRITS & BAR", "PART THIRTEEN", "BV", 4,
     ["Jack Daniel's", "Glenfiddich", "Bombay Sapphire"], 1),
    ("spirits-3", "SPIRITS & BAR", "PART THIRTEEN", "BV", 7,
     ["Jose Cuervo Gold", "Bacardi", "Captain Morgan"], 2),
    ("spirits-4", "SPIRITS & BAR", "PART THIRTEEN", "BV", 10,
     ["Smirnoff", "Absolut", "Grey Goose"], 0),
    ("spirits-5", "SPIRITS & BAR", "PART THIRTEEN", "BV", 13,
     ["White Wine", "Red Wine", "Saigon Beer"], 1),
    ("spirits-6", "SPIRITS & BAR", "PART THIRTEEN", "BV", 16,
     ["Corona", "Heineken", "Tiger"], 2),
]


def main():
    only = sys.argv[1:]
    for slug_name, title, kicker, tag_prefix, start_tag, dish_names, prop_i in PAGE_PLAN:
        if only and slug_name not in only:
            continue
        print(f"Building {slug_name}.png ({', '.join(dish_names)})...")
        prompt = gp.build_section_prompt(
            title, kicker, tag_prefix, dish_names, start_tag, 0,
        )
        prompt = prompt.replace(OLD_PROPS, PROP_CHOICES[prop_i])
        refs = [gp.load_image_part(os.path.join(OUT, f"{gp.ITEMS_BY_NAME[n]['slug']}.png"))
                for n in dish_names]
        img = call_gemini_2k(prompt, refs)
        if img:
            with open(os.path.join(PAGES_OUT, f"{slug_name}.png"), "wb") as f:
                f.write(img)
            print("  saved")
        else:
            print("  FAILED")


if __name__ == "__main__":
    main()
