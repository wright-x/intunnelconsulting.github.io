#!/usr/bin/env python3
"""Generates every page for LEVANT — Arabic & Mediterranean Kitchen: cover,
hero spotlight pages, and 1-3-dish S-curve pages for every other item —
an emerald/gold Arabic-pattern editorial template, bilingual English +
Arabic, via Nano Banana 2 (gemini-3.1-flash-image)."""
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
REFS = os.path.join(BASE, "references")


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

TOTAL_PAGES = 0  # computed below once PAGES is built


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


def build_hero_prompt(name, tag_prefix, tag_num, title, kicker, page_num):
    it = ITEMS_BY_NAME[name]
    spelled, n_letters = title_spelling(title)
    veg_txt = "yes" if it["veg"] else "no"
    new_txt = "yes" if it.get("new") else "no"
    return (
        BACKGROUND +
        "One single dish, cut out cleanly from its reference photo with no "
        f"background, floating large and confident on the emerald green: "
        f"reference photo 1 is '{name}'. Preserve the reference photo's "
        "exact plating and composition precisely as shown — do not "
        "simplify, remove, or alter any element of the plate; the cutout "
        "must look identical to its reference, just extracted from its "
        "white background. The dish sits right of center, bleeding off "
        "the right edge of the page, shot at the same elevated "
        "three-quarter camera angle looking down as the page lighting, "
        "casting one soft diffuse elliptical shadow toward the lower "
        "right, tilted only a few degrees, never perfectly square. "
        "Generous empty green space to its left for the text block.\n\n"
        "Props: a small scattering of whole spices and a sprig of fresh "
        "mint near the bottom left of the page resting directly on the "
        "green — a few green cardamom pods, a cinnamon stick, whole "
        "cloves. No cutlery, no hands, no linen, no table surface, no "
        "glassware.\n\n" +
        f"Layout: the words '{title}', spelled exactly {spelled} "
        f"({n_letters} letters, double-check every letter including any "
        "doubled letters), set very large in gold, stacked vertically "
        "down the left edge of the page. Beside that stacked title, at "
        f"the very top, a single short line of small gold text rotated "
        f"vertically reading exactly '{kicker}' and nothing else, "
        "appearing exactly once on the page. Below the title, a bold "
        "gold filled scalloped pill badge reading 'CHEF'S SELECTION' in "
        "tracked-out dark serif capitals. The dish's text block sits on "
        "the left side of the page, containing top to bottom: a small "
        "gold-outlined pill tag, the dish name in large gold display "
        f"serif reading exactly '{name}', directly beneath it its "
        f"Arabic translation reading exactly '{it['name_ar']}' in "
        "elegant gold Arabic calligraphy, a short thin gold hairline "
        "rule, the description in cream serif, then the price in large "
        "gold serif.\n\n" +
        ICON_SYSTEM + footer(page_num) + RENDER_DISCIPLINE +
        f"Section title: '{title}'\nKicker: '{kicker}'\nBadge: \"CHEF'S SELECTION\"\n"
        f"Dish — tag '{tag_prefix} {tag_num:02d}', English name '{name}', "
        f"Arabic name '{it['name_ar']}', "
        f"description '{it['description']}', price '{it['price_k']}K', "
        f"vegetarian: {veg_txt}, new: {new_txt}\n" +
        footer_render_lines(page_num)
    )


def build_section_prompt(title, kicker, tag_prefix, dish_names, start_tag, page_num, note=None):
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
        "Props: a small scattering of whole spices near the bottom left "
        "of the page resting directly on the green — a few green "
        "cardamom pods, a cinnamon stick, whole cloves — each with its "
        "own tiny shadow toward the lower right. No cutlery, no hands, "
        "no linen, no table surface, no glassware anywhere on the "
        "page.\n\n" +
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


COVER_PROMPT = (
    "Design a tall vertical portrait print restaurant menu COVER page, "
    "full-bleed, flat and front-on like a scanned printed page, never a 3D "
    "mockup. Background: a deep, rich emerald-green color with a subtle "
    "plaster-like matte texture, soft light glowing gently from the "
    "center, fading to near-black at the corners, fine film grain for a "
    "tactile printed feel, with an extremely subtle thin gold geometric "
    "Arabic/Islamic lattice pattern tiling the entire background at very "
    "low opacity. The attached reference image is the restaurant's exact "
    "logo emblem — reproduce it pixel-faithful, exactly as shown: the "
    "scalloped-edge emerald plaque with gold ornate border and Arabic "
    "lattice fill, the golden olive branch, the wordmark 'LEVANT' in bold "
    "gold serif, and 'ARABIC & MEDITERRANEAN' then 'KITCHEN' beneath it — "
    "centered in the upper half of the page, sized generously. Do not add "
    "any other text, line, or tagline beneath the logo. Near the very "
    "bottom of the page, a faint thin gold scalloped ornamental border "
    "detail spanning the page width, with a small scattering of whole "
    "spices — cardamom pods, a cinnamon stick, whole cloves — resting "
    "just above it, and directly above that, one line of small cream "
    "serif text reading 'Authentic Flavors of the Levant.' This tagline "
    "sentence must appear exactly ONCE on the entire page — never "
    "repeated a second time anywhere else, never printed twice, never "
    "duplicated above, below, or overlapping itself. No photograph of "
    "food anywhere on this page, no other text, no other graphic "
    "elements, no watermark, no page number.\n\n"
    "Render ONLY this exact text, nowhere else, and each line exactly "
    "once: the reproduced logo lockup exactly as in the reference image, "
    "and, appearing a single time only, 'Authentic Flavors of the "
    "Levant.'"
)


def closing_prompt(page_num):
    return (
        BACKGROUND +
        "This is a text-only closing information page, no food "
        "photography anywhere on it. Layout: the words 'SHUKRAN', "
        "stacked vertically down the left edge of the page in large gold "
        "display serif, with its Arabic translation 'شكراً' in smaller "
        "elegant gold Arabic calligraphy directly beside it. To the "
        "right, a vertically centered column with generous spacing "
        "containing three text blocks in order, each with a short gold "
        "serif heading followed by cream serif body text beneath it:\n"
        "Block 1 heading 'SPICE YOUR WAY', body 'Most grilled dishes can "
        "be prepared mild or spiced to your preference. Please tell our "
        "team when ordering.'\n"
        "Block 2 heading 'VEGETARIAN DINING', body 'A wide selection of "
        "vegetarian dishes is available across every section of this "
        "menu, marked with a leaf icon.'\n"
        "Block 3: a thin gold hairline rule, then centered beneath it in "
        "small gold tracked-out capitals: 'FROM THE LEVANT, WITH "
        "WARMTH.'\n\n" +
        footer(page_num) + RENDER_DISCIPLINE +
        "Heading 1: 'SPICE YOUR WAY'\nBody 1: 'Most grilled dishes can "
        "be prepared mild or spiced to your preference. Please tell our "
        "team when ordering.'\nHeading 2: 'VEGETARIAN DINING'\nBody 2: "
        "'A wide selection of vegetarian dishes is available across "
        "every section of this menu, marked with a leaf icon.'\nClosing "
        "line: 'FROM THE LEVANT, WITH WARMTH.'\nStacked title: 'SHUKRAN' "
        "with Arabic 'شكراً' beside it\n" +
        footer_render_lines(page_num)
    )


CATEGORIES = [
    (["SOUPS"], "SOUPS & STARTERS", "PART ONE", "SP", "soups", None),
    (["SALADS"], "FRESH SALADS", "PART TWO", "SL", "salads", None),
    (["WRAPS", "FAVOURITES"], "SHAWARMA & ALL-DAY FAVOURITES", "PART THREE", "FV", "favourites", None),
    (["DIPS"], "DIPS & MEZZE", "PART FOUR", "DM", "dips", None),
    (["GRILL"], "CHARCOAL GRILL & MEDITERRANEAN", "PART FIVE", "GR", "grill", None),
    (["RICE"], "SIGNATURE ARABIC RICE", "PART SIX", "RC", "rice", None),
    (["BIRYANI"], "BIRYANI & OTHER RICE", "PART SEVEN", "BR", "biryani", None),
    (["SIDES"], "SIDES & DESSERT", "PART EIGHT", "SD", "sides", None),
    (["DRINKS"], "DRINKS", "PART NINE", "DR", "drinks", None),
]

VEGETARIAN_SHOWCASE = ["Falafel Plate", "Vegetable Biryani", "Vegetarian Seekh Kebabs"]


def balanced_chunks(lst, max_size):
    n = len(lst)
    if n == 0:
        return []
    num_pages = -(-n // max_size)
    base, rem = divmod(n, num_pages)
    chunks, idx = [], 0
    for i in range(num_pages):
        size = base + (1 if i < rem else 0)
        chunks.append(lst[idx:idx + size])
        idx += size
    return chunks


PAGES = []

for cat_keys, title, kicker, tag_prefix, slug_prefix, note in CATEGORIES:
    cat_items = [it for it in ITEMS if it["category"] in cat_keys]
    heroes = [it for it in cat_items if it["hero"]]
    normal = [it["name"] for it in cat_items if not it["hero"]]
    name_to_idx = {it["name"]: i + 1 for i, it in enumerate(cat_items)}

    for h in heroes:
        PAGES.append({
            "slug": f"{slug_prefix}-hero", "kind": "hero", "name": h["name"],
            "tag_prefix": tag_prefix, "tag_num": name_to_idx[h["name"]],
            "title": title, "kicker": kicker,
        })

    chunks = [(c, note if i == len(balanced_chunks(normal, 3)) else None)
              for i, c in enumerate(balanced_chunks(normal, 3), 1)]

    for page_num, (chunk, page_note) in enumerate(chunks, 1):
        if not chunk:
            continue
        PAGES.append({
            "slug": f"{slug_prefix}-{page_num}", "kind": "section", "names": chunk,
            "tag_prefix": tag_prefix, "start_tag": name_to_idx[chunk[0]],
            "title": title, "kicker": kicker,
            "note": page_note,
        })


PAGES.append({
    "slug": "vegetarian-1", "kind": "section", "names": VEGETARIAN_SHOWCASE,
    "tag_prefix": "VG", "start_tag": 1,
    "title": "VEGETARIAN MENU", "kicker": "PART TEN",
    "note": "A wide selection of additional vegetarian dishes is available across every section of this menu, marked with a leaf icon.",
})

TOTAL_PAGES = len(PAGES) + 2
PAGE_NUMBER = {"cover": 1}
for _i, _p in enumerate(PAGES, start=2):
    PAGE_NUMBER[_p["slug"]] = _i
PAGE_NUMBER["closing"] = len(PAGES) + 2


def gen(slug, prompt, ref_paths):
    filepath = os.path.join(PAGES_OUT, f"{slug}.png")
    print(f"Generating {slug}...", flush=True)
    ref_parts = [load_image_part(p) for p in ref_paths]
    img_bytes, err = call_gemini(prompt, ref_parts)
    if img_bytes is None:
        print(f"  FAILED: {err}", flush=True)
        return False
    with open(filepath, "wb") as f:
        f.write(img_bytes)
    with Image.open(filepath) as im:
        print(f"  Saved {slug}.png {im.size}", flush=True)
    return True


def main():
    os.makedirs(PAGES_OUT, exist_ok=True)
    only = sys.argv[1:]

    if not only or "cover" in only:
        gen("cover", COVER_PROMPT, [os.path.join(REFS, "levant-logo-clean-trimmed.png")])

    if not only or "closing" in only:
        gen("closing", closing_prompt(PAGE_NUMBER["closing"]), [])

    for p in PAGES:
        if only and p["slug"] not in only:
            continue
        if p["kind"] == "hero":
            prompt = build_hero_prompt(p["name"], p["tag_prefix"], p["tag_num"], p["title"], p["kicker"], PAGE_NUMBER[p["slug"]])
            refs = [os.path.join(OUT, f"{ITEMS_BY_NAME[p['name']]['slug']}.png")]
        else:
            prompt = build_section_prompt(p["title"], p["kicker"], p["tag_prefix"], p["names"], p["start_tag"], PAGE_NUMBER[p["slug"]], p.get("note"))
            refs = [os.path.join(OUT, f"{ITEMS_BY_NAME[n]['slug']}.png") for n in p["names"]]
        gen(p["slug"], prompt, refs)


if __name__ == "__main__":
    main()
