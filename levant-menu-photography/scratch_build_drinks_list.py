#!/usr/bin/env python3
"""Replace the 7 photo-heavy drinks-N pages with ONE clean text-list
page, matching the same list style as the new spirits-list page."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES_OUT = os.path.join(BASE, "pages_output")

PROMPT = (
    "Design a tall vertical portrait print restaurant menu page, "
    "full-bleed, flat and front-on like a scanned printed page, never "
    "a 3D mockup. Background: a deep, rich emerald-green color with a "
    "subtle plaster-like matte texture, one soft light source from the "
    "upper left creating a gentle warmer green glow that fades to "
    "near-black in the corners, with a fine film-grain texture for a "
    "tactile printed feel. Layer an extremely subtle, barely-visible "
    "thin gold geometric Arabic/Islamic lattice pattern tiling the "
    "ENTIRE background at very low opacity, plus a faint thin gold "
    "scalloped ornamental border frame running just inside the page "
    "edges on all four sides.\n\n"
    "THIS PAGE IS A PURE TEXT PRICE LIST, LIKE A CLASSIC CAFE MENU — "
    "absolutely NO photographs, NO illustrations, NO cups, NO glasses, "
    "NO drink images of any kind anywhere on the page. Only "
    "typography: section headings, a thin gold horizontal rule under "
    "each heading, and item/price lines.\n\n"
    "Layout: a vertical title 'DRINKS' in large bold gold serif "
    "capitals runs up the left edge of the page (stacked vertically, "
    "reading bottom to top), with a small 'PART TWELVE' label in "
    "small gold tracked capitals rotated vertically beside it at the "
    "top. The main content area is split into two columns on the "
    "right side of the page, each column holding its own stack of "
    "category sections.\n\n"
    "LEFT content column, top to bottom, each category as: a gold "
    "serif heading in tracked capitals, a thin gold horizontal rule "
    "beneath it, then each item on its own line formatted as 'English "
    "Name — price' in cream serif with the price in gold, and the "
    "item's Arabic name in smaller gold Arabic calligraphy to the "
    "right of the price on the same line:\n\n"
    "CHAI & COFFEE\n"
    "Arabic Chai — 59K  شاي عربي\n"
    "Masala Chai — 65K  شاي ماسالا\n"
    "Arabic Coffee — 79K  قهوة عربية\n"
    "Hot Chocolate — 90K  شوكولاتة ساخنة\n"
    "Cold Coffee — 85K  قهوة باردة\n\n"
    "LASSI\n"
    "Salted Lassi — 95K  لسي مالح\n"
    "Sweet Lassi — 105K  لسي حلو\n"
    "Mango Lassi — 110K  لسي المانجو\n\n"
    "RIGHT content column, same style:\n\n"
    "SMOOTHIES & MILKSHAKES\n"
    "Mango Yogurt Smoothie — 119K  سموذي المانجو باللبن\n"
    "Classic Yogurt Smoothie — 119K  سموذي اللبن الكلاسيكي\n"
    "Chocolate Milkshake — 119K  ميلك شيك الشوكولاتة\n"
    "Strawberry Milkshake — 119K  ميلك شيك الفراولة\n"
    "Vanilla Milkshake — 119K  ميلك شيك الفانيليا\n"
    "Mango Milkshake — 119K  ميلك شيك المانجو\n\n"
    "OTHER COLD DRINKS\n"
    "Virgin Mojito — 129K  موهيتو بدون كحول\n"
    "Fresh Juices — 89K  عصائر طازجة\n"
    "Fresh Lime Soda — 75K  ليمون صودا طازج\n"
    "Soft Drink — 50K  مشروب غازي\n"
    "Still / Sparkling Water — 25K  مياه عادية / غازية\n\n"
    "Generous vertical spacing between categories, clean aligned "
    "columns, nothing crowded. One small gold-outlined circular icon "
    "of a single leaf appears immediately before every single item "
    "name on this entire page (every drink here is vegetarian). One "
    "small gold line-art olive branch with a few olives sits in the "
    "empty space at the bottom of the left column.\n\n"
    "At the very bottom of the page, centered, a single small gold "
    "line-icon of an olive branch sitting directly above a short "
    "plain horizontal bar, in a gap within a thin gold horizontal "
    "rule spanning the page width. Below that rule, a slim footer "
    "row with three elements: at the far left, a small green-outlined "
    "circular leaf icon immediately followed by small gold text "
    "reading 'VEG = Vegetarian'; centered, small gold italic text "
    "reading 'VAT and service charge extra. 3% additional charge on "
    "credit card payments.'; at the far right, small gold text "
    "reading '34/30'.\n\n"
    "Render ONLY the text explicitly listed above, exactly as "
    "written, nowhere else on the page — no other words, numbers, "
    "letters, or watermark text. Double-check every single letter and "
    "price before finalizing — do not drop, merge, or duplicate any "
    "letter, digit, or word, in either script. Do not add any photo, "
    "illustration, icon of a drink, glass, cup, or bottle anywhere.\n\n"
)


def call_gemini(prompt, max_retries=5, image_size="2K", aspect="3:4"):
    img_cfg = {"imageSize": image_size}
    if aspect:
        img_cfg["aspectRatio"] = aspect
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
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
    print("Building drinks-list.png...")
    img = call_gemini(PROMPT)
    if img:
        with open(os.path.join(PAGES_OUT, "drinks-list.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
