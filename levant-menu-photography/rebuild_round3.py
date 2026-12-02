#!/usr/bin/env python3
"""Round 3 fixes: rebuild soups-2, dips-2, vegetarian-1/2, bread (new),
dessert (new), drinks-1..4, using fresh direct generation (not chained
edits) from source dish photos, matching the existing approved visual
system. Varies decorative corner props (olive branch / pomegranate /
sumac / za'atar) instead of cinnamon/clove/cardamom."""
import base64
import json
import os
import sys
import time

import requests
from PIL import Image

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "output")
PAGES_OUT = os.path.join(BASE, "pages_output")

TOTAL_PAGES = 31  # final count, used in every footer

PAGE_NUMBERS = {
    "soups-2": 3, "dips-1": 10, "dips-2": 11,
    "sides-1": 22,
    "vegetarian-1": 23, "vegetarian-2": 24,
    "bread": 25, "dessert": 26,
    "drinks-1": 27, "drinks-2": 28, "drinks-3": 29, "drinks-4": 30,
    "closing": 31,
}


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=5):
    parts = list(ref_parts) + [{"text": prompt}]
    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"imageSize": "2K", "aspectRatio": "3:4"},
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
            return None, f"HTTP {resp.status_code}: {resp.text[:500]}"
        data = resp.json()
        try:
            for cand in data["candidates"]:
                for part in cand["content"]["parts"]:
                    if "inlineData" in part:
                        return base64.b64decode(part["inlineData"]["data"]), None
            return None, f"No image part: {json.dumps(data)[:500]}"
        except (KeyError, IndexError) as e:
            return None, f"Unexpected response ({e}): {json.dumps(data)[:500]}"
    return None, "Exhausted retries"


with open(os.path.join(BASE, "items.json")) as f:
    ITEMS = json.load(f)
ITEMS_BY_NAME = {it["name"]: it for it in ITEMS}

BACKGROUND = (
    "Design a tall vertical portrait print restaurant menu page, "
    "full-bleed, flat and front-on like a scanned printed page, never a "
    "3D mockup. Background: a deep, rich emerald-green color with a "
    "subtle plaster-like matte texture, one soft light source from the "
    "upper left creating a gentle warmer green glow that fades to "
    "near-black in the corners, with a fine film-grain texture across "
    "the whole page for a tactile printed feel. Layer an extremely "
    "subtle, barely-visible thin gold geometric Arabic/Islamic lattice "
    "pattern tiling the ENTIRE background at very low opacity (like a "
    "watermark texture, never competing with the food or text), plus a "
    "faint thin gold scalloped ornamental border frame running just "
    "inside the page edges on all four sides, and one small gold "
    "line-art olive branch with a few olives centered at the very "
    "bottom of the page. Do not add any other script, lettering, "
    "characters, or symbols to the background.\n\n"
    "Typography: the display type is a bold, confident high-contrast "
    "serif with generous letter spacing in a warm antique gold, with a "
    "faint engraved quality as if pressed into the page. Every dish "
    "name is set in this gold serif, with its Arabic-script translation "
    "directly beneath it in a smaller elegant gold Arabic calligraphic "
    "font, right-to-left, exactly as given. Body copy is a cream serif. "
    "Prices use the same gold serif as the display type. Keep the tone "
    "rich and inviting, with plenty of empty green space around every "
    "text block.\n\n"
)

ICON_SYSTEM = (
    "Icon system, used consistently for every item: if an item is "
    "vegetarian, place one small gold-outlined circular icon of a "
    "single leaf directly beside its tag, immediately followed by the "
    "small gold tracked capital word 'VEG' — non-vegetarian items get "
    "no leaf icon and no VEG word at all. If an item is marked new, "
    "place a small gold-outlined circular pill reading 'NEW' directly "
    "after the tag — items without this note get nothing extra.\n\n"
)


def footer(page_num):
    return (
        "At the very bottom of the page, centered, a single small gold "
        "line-icon of an olive branch sitting directly above a short "
        "plain horizontal bar (the brand mark), sitting in a gap within "
        "a thin gold horizontal rule spanning the page width. Below "
        "that rule, a slim footer row with three small elements on one "
        "line: at the far left, a small green-outlined circular icon of "
        "a single leaf immediately followed by small gold text reading "
        "'VEG = Vegetarian'; centered, small gold italic text reading "
        "'VAT and service charge extra. 3% additional charge on credit "
        "card payments.'; at the far right, "
        f"small gold text reading '{page_num}/{TOTAL_PAGES}'. Do not "
        "render any full logo lockup, brand name, or tagline elsewhere "
        "on this page.\n\n"
    )


def footer_render_lines(page_num):
    return (
        f"Footer left: 'VEG = Vegetarian' (with small leaf icon)\n"
        f"Footer center: 'VAT and service charge extra. 3% additional "
        f"charge on credit card payments.'\n"
        f"Footer right page number: '{page_num}/{TOTAL_PAGES}'\n"
    )


RENDER_DISCIPLINE = (
    "Render ONLY the text explicitly listed below, exactly as written, "
    "nowhere else on the page — no other words, numbers, letters, "
    "measurements, percentages, or watermark text of any kind. "
    "Double-check every letter of the section title, every English "
    "dish name and every Arabic word before finalizing — do not drop, "
    "merge, mistranslate, mirror incorrectly, or duplicate any letter "
    "or word, in either script.\n\n"
)


def title_spelling(title):
    letters = title.replace(" ", "").replace("&", "AND").replace("—", "")
    return "-".join(letters), len(letters)


def prop_line(prop_desc):
    return (
        f"Props: {prop_desc}, resting directly on the green near the "
        "bottom of the page, each with its own soft shadow toward the "
        "lower right. No cutlery, no hands, no linen, no table surface, "
        "no glassware anywhere on the page except where a dish's own "
        "reference photo already includes it.\n\n"
    )


def build_section_prompt(title, kicker, tag_prefix, dish_names, start_tag,
                          page_num, prop_desc, note=None, part_override=None,
                          veg_header=False):
    n = len(dish_names)
    spelled, n_letters = title_spelling(title)
    lines = []
    for i, name in enumerate(dish_names, 1):
        it = ITEMS_BY_NAME[name]
        tag_num = start_tag + i - 1
        veg_txt = "yes" if it["veg"] else "no"
        new_txt = "yes" if it.get("new") else "no"
        lines.append(
            f"Dish {i} — tag '{tag_prefix} {tag_num:02d}', English name "
            f"'{name}', Arabic name '{it['name_ar']}', description "
            f"'{it['description']}', price '{it['price_k']}K', "
            f"vegetarian: {veg_txt}, new: {new_txt}"
        )
    dish_text_block = "\n".join(lines)
    refs_line = "; ".join(f"reference photo {i} is '{name}'" for i, name in enumerate(dish_names, 1))

    arrange = (
        "Arrange them in a gentle S-curve down the page rather than a "
        "straight column: dish 1 sits high and to the right, bleeding off "
        "the right edge of the page; dish 2 sits centered-left, bleeding "
        "off the left edge; dish 3 sits low and to the right, bleeding off "
        "the right edge. Each plate is tilted only a few degrees, never "
        "perfectly square, and the plates overlap each other's shadow "
        "pools slightly for depth.\n\n"
        if n == 3 else
        "Arrange them one above the other with generous green space "
        "between: dish 1 sits high and to the right, bleeding off the "
        "right edge of the page; dish 2 sits lower and to the left, "
        "bleeding off the left edge. Each plate is tilted only a few "
        "degrees, never perfectly square.\n\n"
        if n == 2 else
        "The single dish is large and confident, positioned right of "
        "center and bleeding off the right edge of the page, tilted only "
        "a few degrees, never perfectly square, with generous empty "
        "green space to its left for the text block.\n\n"
    )

    return (
        BACKGROUND +
        f"{'One dish' if n == 1 else ('Two dishes' if n == 2 else 'Three dishes')}, "
        "each cut out cleanly from its reference photo with no background, "
        f"floating directly on the emerald green: {refs_line} — match each "
        "exactly to its own text block below, never swap or combine them. "
        "Preserve each reference photo's exact plating, garnish, side "
        "condiments and composition precisely as shown — do not simplify, "
        "remove, or alter any element of the plate; the cutout must look "
        "identical to its reference, just extracted from its white "
        "background. "
        f"{'The plates are the same scale as each other, all with the ' if n > 1 else 'Shot at the '}"
        "same elevated three-quarter camera angle looking down, same key "
        "light from the upper left matching the page lighting, each "
        "casting one soft diffuse elliptical shadow toward the lower "
        "right. " + arrange +
        prop_line(prop_desc) +
        f"Layout: the words '{title}', spelled exactly {spelled} "
        f"({n_letters} letters, double-check every single letter "
        "including any doubled letters before finalizing — do not drop "
        "or merge any letter), set very large in gold, stacked "
        "vertically down the left edge of the page, one line of the "
        "title directly above the next if it wraps. Beside that stacked "
        f"title, at the very top, a single short line of small gold text "
        f"rotated vertically reading exactly '{kicker}' and nothing "
        "else — render precisely these words, no more, no fewer, no "
        "substituted or added words. This text must appear exactly once "
        "on the entire page, never repeated a second time anywhere "
        f"else. {'The dish has' if n == 1 else f'Each of the {n} dishes has'} "
        "its own text block placed on the side of the page opposite its "
        "plate, containing, top to bottom: a small gold-outlined "
        "pill-shaped tag, the dish name in the gold display serif, "
        "directly beneath it its Arabic translation in elegant gold "
        "Arabic calligraphy, a short thin gold hairline rule, the "
        "description in cream serif, then the price in gold serif. Text "
        "blocks align to the nearest page edge, with their ragged edge "
        "facing the food.\n\n" +
        (f"Below the dish text blocks, a single small line of cream "
         f"serif text reading exactly '{note}', appearing once "
         "only.\n\n" if note else "") +
        ICON_SYSTEM + footer(page_num) + RENDER_DISCIPLINE +
        f"Section title: '{title}'\nKicker: '{kicker}'\n{dish_text_block}" +
        (f"\nFooter note: '{note}'" if note else "") +
        "\n" + footer_render_lines(page_num)
    )


def gen(slug, prompt, ref_paths, max_attempts=3):
    filepath = os.path.join(PAGES_OUT, f"{slug}.png")
    for attempt in range(1, max_attempts + 1):
        print(f"Generating {slug} (attempt {attempt})...", flush=True)
        ref_parts = [load_image_part(p) for p in ref_paths]
        img_bytes, err = call_gemini(prompt, ref_parts)
        if img_bytes is None:
            print(f"  FAILED: {err}", flush=True)
            continue
        with open(filepath, "wb") as f:
            f.write(img_bytes)
        with Image.open(filepath) as im:
            print(f"  Saved {slug}.png {im.size}", flush=True)
        return True
    return False


def refs_for(names):
    return [os.path.join(OUT, f"{ITEMS_BY_NAME[n]['slug']}.png") for n in names]


# ---------------- Page definitions ----------------
# page_num assigned later via PAGE_NUMBERS dict, computed from final ORDER

PAGE_DEFS = {
    "soups-2": dict(
        title="SOUPS & STARTERS", kicker="PART ONE", tag_prefix="SP",
        names=["Tomato Shorba", "Chicken Samosa", "Vegetable Samosa"],
        start_tag=4, prop="a small cluster of sumac powder in a spoon with a sprig of za'atar",
    ),
    "dips-1": dict(
        title="DIPS & MEZZE", kicker="PART FOUR", tag_prefix="DM",
        names=["Hummus", "Mutabal (Baba Ghanoush)", "Tzatziki"],
        start_tag=1, prop="a small cluster of fresh olive branch sprigs with a few whole olives",
    ),
    "bread": dict(
        title="ARABIC BREAD", kicker="PART TEN", tag_prefix="SD",
        names=["Arabic Bread (Pita)"],
        start_tag=1, prop="a small cluster of za'atar spice with a sprig of fresh thyme",
    ),
    "dessert": dict(
        title="SWEET FINISH", kicker="PART ELEVEN", tag_prefix="SD",
        names=["Kheer", "Ice Cream"],
        start_tag=2, prop="a halved pomegranate with a few scattered arils",
    ),
    "drinks-1": dict(
        title="DRINKS", kicker="PART TWELVE", tag_prefix="DR",
        names=["Arabic Chai", "Masala Chai", "Arabic Coffee"],
        start_tag=1, prop="a small cluster of sumac powder in a spoon with a sprig of za'atar",
    ),
    "drinks-2": dict(
        title="DRINKS", kicker="PART TWELVE", tag_prefix="DR",
        names=["Mango Yogurt Smoothie", "Classic Yogurt Smoothie", "Chocolate Milkshake"],
        start_tag=4, prop="a small cluster of fresh olive branch sprigs with a few whole olives",
    ),
    "drinks-3": dict(
        title="DRINKS", kicker="PART TWELVE", tag_prefix="DR",
        names=["Strawberry Milkshake", "Fresh Lime Soda", "Soft Drink"],
        start_tag=7, prop="a halved pomegranate with a few scattered arils",
    ),
    "drinks-4": dict(
        title="DRINKS", kicker="PART TWELVE", tag_prefix="DR",
        names=["Still / Sparkling Water"],
        start_tag=10, prop="a small cluster of za'atar spice with a sprig of fresh thyme",
    ),
}


def main():
    only = sys.argv[1:]
    for slug, d in PAGE_DEFS.items():
        if only and slug not in only:
            continue
        names = d["names"]
        if not names:
            print(f"Skipping {slug}: no names resolved")
            continue
        page_num = PAGE_NUMBERS[slug]
        prompt = build_section_prompt(
            d["title"], d["kicker"], d["tag_prefix"], names, d["start_tag"],
            page_num, d["prop"], note=d.get("note"),
        )
        ok = gen(slug, prompt, refs_for(names))
        if not ok:
            print(f"*** {slug} FAILED after retries ***")


if __name__ == "__main__":
    main()
