#!/usr/bin/env python3
"""Replace the 6 photo-heavy spirits-N pages with ONE clean text-list
page, matching the Theater/Indian Kitchen 'Spirits, Wines & Beers'
list-style layout, in Levant's green/gold palette."""
import base64
import os
import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES_OUT = os.path.join(BASE, "pages_output")

BACKGROUND = (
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
    "THIS PAGE IS A PURE TEXT PRICE LIST, LIKE A CLASSIC BAR MENU — "
    "absolutely NO photographs, NO illustrations, NO glasses, NO "
    "bottles, NO drink images of any kind anywhere on the page. Only "
    "typography: section headings, a thin gold horizontal rule under "
    "each heading, and item/price lines. This matches the plain "
    "list-style layout used for 'Spirits, Wines & Beers' in this "
    "restaurant's sister menus.\n\n"
    "Layout: a vertical title 'SPIRITS & BAR' in large bold gold "
    "serif capitals runs up the left edge of the page (stacked "
    "vertically, reading bottom to top), with a small 'PART "
    "THIRTEEN' label in small gold tracked capitals rotated "
    "vertically beside it at the top. The main content area is split "
    "into two columns on the right side of the page, each column "
    "holding its own stack of category sections.\n\n"
    "LEFT content column, top to bottom, each category as: a gold "
    "serif heading in tracked capitals, a thin gold horizontal rule "
    "beneath it, then each item on its own line formatted as 'English "
    "Name — price' in cream serif with the price in gold, and the "
    "item's Arabic name in smaller gold Arabic calligraphy directly "
    "to the right of the price on the same line, right-to-left:\n\n"
    "WHISKY\n"
    "Johnnie Walker Red Label — 149K  جوني ووكر ليبل أحمر\n"
    "Johnnie Walker Black Label — 169K  جوني ووكر ليبل أسود\n"
    "Jameson — 149K  جيمسون\n"
    "Jack Daniel's — 169K  جاك دانيلز\n"
    "Glenfiddich — 199K  جلينفيديك\n\n"
    "GIN & TEQUILA\n"
    "Bombay Sapphire — 149K  بومباي سافير\n"
    "Jose Cuervo Gold — 149K  خوسيه كويرفو جولد\n\n"
    "RUM\n"
    "Bacardi — 139K  باكاردي\n"
    "Captain Morgan — 139K  كابتن مورغان\n\n"
    "VODKA\n"
    "Smirnoff — 129K  سميرنوف\n"
    "Absolut — 139K  أبسولوت\n"
    "Grey Goose — 199K  غراي غوس\n\n"
    "RIGHT content column, same style:\n\n"
    "WINES\n"
    "White Wine (Glass) — 149K  نبيذ أبيض\n"
    "Red Wine (Glass) — 149K  نبيذ أحمر\n\n"
    "BEERS\n"
    "Red Saigon Beer — 85K  بيرة سايغون الحمراء\n"
    "Green Saigon Beer — 95K  بيرة سايغون الخضراء\n"
    "Heineken — 100K  هاينكن\n"
    "Budweiser — 100K  بودفايزر\n\n"
    "Generous vertical spacing between categories, clean aligned "
    "columns, nothing crowded. One small gold line-art olive branch "
    "with a few olives sits in the empty space at the bottom of the "
    "left column, below the VODKA section.\n\n"
)

ICON_SYSTEM = ""  # no VEG icons on this pure price-list page, matches reference style

FOOTER = (
    "At the very bottom of the page, centered, a single small gold "
    "line-icon of an olive branch sitting directly above a short "
    "plain horizontal bar, in a gap within a thin gold horizontal "
    "rule spanning the page width. Below that rule, a slim footer "
    "row with text centered reading 'VAT and service charge extra. "
    "3% additional charge on credit card payments.'; at the far "
    "right, small gold text reading '35/30'. Do not render any VEG "
    "legend on this page.\n\n"
)

RENDER_DISCIPLINE = (
    "Render ONLY the text explicitly listed above, exactly as "
    "written, nowhere else on the page — no other words, numbers, "
    "letters, or watermark text. Double-check every single letter and "
    "price before finalizing — do not drop, merge, or duplicate any "
    "letter, digit, or word, in either script. Do not add any photo, "
    "illustration, icon of a drink, glass, or bottle anywhere.\n\n"
)

PROMPT = BACKGROUND + FOOTER + RENDER_DISCIPLINE


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=5, image_size="2K", aspect="3:4"):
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
    print("Building spirits-list.png...")
    img = call_gemini(PROMPT, [])
    if img:
        with open(os.path.join(PAGES_OUT, "spirits-list.png"), "wb") as f:
            f.write(img)
        print("  saved")
    else:
        print("  FAILED")


if __name__ == "__main__":
    main()
