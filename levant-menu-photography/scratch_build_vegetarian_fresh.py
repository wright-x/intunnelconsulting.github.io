#!/usr/bin/env python3
"""Completely fresh rebuild of the Vegetarian Menu directory (2 pages)
as clean text lists, matching the new drinks-list/spirits-list style.
Replaces the old photo-composite vegetarian-1/2 pages, which had
degraded into blur after repeated chained edits."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES_OUT = os.path.join(BASE, "pages_output")

HEAD = (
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
    "THIS PAGE IS A PURE TEXT PRICE LIST — absolutely NO photographs, "
    "NO illustrations of food, NO plates, NO drink images of any kind "
    "anywhere on the page. Only typography: section headings, a thin "
    "gold horizontal rule under each heading, and item/price lines, "
    "each preceded by a small gold-outlined circular leaf icon (every "
    "item on this page is vegetarian).\n\n"
)

FOOT_TMPL = (
    "At the very bottom of the page, centered, a single small gold "
    "line-icon of an olive branch sitting directly above a short "
    "plain horizontal bar, in a gap within a thin gold horizontal "
    "rule spanning the page width. Below that rule, a slim footer "
    "row with three elements: at the far left, a small green-outlined "
    "circular leaf icon immediately followed by small gold text "
    "reading 'VEG = Vegetarian'; centered, small gold italic text "
    "reading 'VAT and service charge extra. 3% additional charge on "
    "credit card payments.'; at the far right, small gold text "
    "reading '{pagenum}/31'.\n\n"
    "Render ONLY the text explicitly listed above, exactly as "
    "written, nowhere else on the page — no other words, numbers, "
    "letters, or watermark text. Double-check every single letter and "
    "price before finalizing — do not drop, merge, or duplicate any "
    "letter, digit, or word, in either script.\n\n"
)

PAGE1 = (
    HEAD +
    "Layout: a vertical title 'VEGETARIAN MENU' in large bold gold "
    "serif capitals runs up the left edge of the page (stacked "
    "vertically, reading bottom to top), with a small 'PART NINE' "
    "label rotated vertically beside it, and beneath the title block "
    "a short line of small cream italic text reading 'A wide "
    "selection of vegetarian dishes, available across every section "
    "of our menu.' The main content area is split into two columns "
    "on the right side of the page.\n\n"
    "LEFT content column, top to bottom, each category as a gold "
    "serif heading in tracked capitals, a thin gold rule beneath it, "
    "then each item as 'English Name — price' in cream serif with "
    "the price in gold, and the Arabic name in smaller gold Arabic "
    "calligraphy to the right on the same line:\n\n"
    "SOUPS & STARTERS\n"
    "Vegetable Samosa — 119K  سمبوسة خضار\n"
    "Tomato Shorba — 119K  شوربة الطماطم\n"
    "Lentil Soup — 119K  شوربة العدس\n"
    "Harira Soup — 139K  شوربة الحريرة\n\n"
    "SALADS\n"
    "Arabic Salad — 119K  سلطة عربية\n"
    "Fattoush Salad — 129K  سلطة فتوش\n"
    "Tabbouleh Salad — 129K  سلطة تبولة\n"
    "Greek Salad — 149K  سلطة يونانية\n\n"
    "WRAPS\n"
    "Vegetable Shawarma — 169K  شاورما خضار\n\n"
    "RIGHT content column, same style:\n\n"
    "DIPS & MEZZE\n"
    "Hummus — 99K  حمص\n"
    "Mutabal (Baba Ghanoush) — 119K  متبل\n"
    "Tzatziki — 119K  تزاتزيكي\n"
    "Garlic Sauce (Toum) — 79K  صلصة الثوم\n"
    "Tahini Sauce — 79K  صلصة الطحينة\n"
    "Labneh — 119K  لبنة\n\n"
    "SHARING\n"
    "Mediterranean Mezze Platter — 349K  طبق المقبلات المتوسطية\n\n"
    "Generous vertical spacing between categories, clean aligned "
    "columns, nothing crowded. One small gold line-art olive branch "
    "with a few olives sits in the empty space at the bottom of the "
    "left column.\n\n" +
    FOOT_TMPL.format(pagenum=27)
)

PAGE2 = (
    HEAD +
    "Layout: a vertical title 'VEGETARIAN MENU' in large bold gold "
    "serif capitals runs up the left edge of the page (stacked "
    "vertically, reading bottom to top), with a small 'PART NINE' "
    "label rotated vertically beside it, and beneath the title block "
    "a short line of small cream italic text reading 'A wide "
    "selection of vegetarian dishes, available across every section "
    "of our menu.' The main content area is split into two columns "
    "on the right side of the page.\n\n"
    "LEFT content column, top to bottom, each category as a gold "
    "serif heading in tracked capitals, a thin gold rule beneath it, "
    "then each item as 'English Name — price' in cream serif with "
    "the price in gold, and the Arabic name in smaller gold Arabic "
    "calligraphy to the right on the same line:\n\n"
    "ALL-DAY FAVOURITES\n"
    "Arabic Bread with Cheese — 149K  خبز عربي بالجبن\n"
    "Falafel Plate — 189K  طبق فلافل\n"
    "Batata Harra (Spicy Potatoes) — 109K  بطاطا حارة\n\n"
    "CHARCOAL GRILL\n"
    "Vegetarian Seekh Kebabs — 169K  سيخ كباب نباتي\n\n"
    "RICE\n"
    "Vegetable Biryani — 179K  برياني خضار\n"
    "Vegetable Fried Rice — 149K  أرز خضار مقلي\n\n"
    "RIGHT content column, same style:\n\n"
    "SIDES & DESSERT\n"
    "French Fries — 119K  بطاطا مقلية\n"
    "Peri Peri Fries — 129K  بطاطا بيري بيري\n"
    "Cheese Fries — 149K  بطاطا بالجبن\n"
    "Arabic Bread (Pita) — 59K  خبز عربي\n"
    "Flat Bread — 69K  خبز مسطح\n"
    "Kheer — 89K  مهلبية\n"
    "Ice Cream — 69K  آيس كريم\n\n"
    "DRINKS & BAR\n"
    "Below this heading, one short paragraph of small cream italic "
    "text reading exactly: 'Our Arabic chai, coffee, smoothies, "
    "milkshakes and soft drinks are all vegetarian — see our "
    "Drinks list. White wine, red wine and all beers are also "
    "vegetarian — see our Spirits & Bar list.' No leaf icon beside "
    "this paragraph (it is a note, not a menu item).\n\n"
    "Generous vertical spacing between categories, clean aligned "
    "columns, nothing crowded. One small gold line-art olive branch "
    "with a few olives sits in the empty space at the bottom of the "
    "left column.\n\n" +
    FOOT_TMPL.format(pagenum=28)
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
    for name, prompt in [("vegetarian-1", PAGE1), ("vegetarian-2", PAGE2)]:
        print(f"Building {name}.png fresh...")
        img = call_gemini(prompt)
        if img:
            with open(os.path.join(PAGES_OUT, f"{name}.png"), "wb") as f:
                f.write(img)
            print("  saved")
        else:
            print("  FAILED")


if __name__ == "__main__":
    main()
