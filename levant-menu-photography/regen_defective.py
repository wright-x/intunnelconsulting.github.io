#!/usr/bin/env python3
"""Full from-scratch regeneration of the LEVANT pages that carry baked-in
ghosting / patch-box artifacts.

Why this exists instead of `python3 generate_pages.py <slugs>`:
generate_pages.py's PAGES list no longer matches the menu compile_pdf.py
builds. It has no `bread` or `favourites-5` slug, its `soups-2` is a
different set of dishes, its `favourites-4` holds different dishes, and
its prompts ask for a "PART ONE" style kicker, cardamom/cinnamon props
and an "N/34" page number, none of which the approved pages have any
more. (The smear at the top of each title is very likely the remains of
that removed kicker.) Running generate_pages.py directly would rebuild
the wrong dishes in an outdated style.

This script reuses generate_pages.py's machinery (BACKGROUND,
ICON_SYSTEM, RENDER_DISCIPLINE, call_gemini at 2K, live items.json data)
but describes each page as it actually appears in the current menu:
same dishes, same tags, same section title, same prop family, no
kicker, no page number.

Usage:
  python3 regen_defective.py --dry-run          # print prompts, check refs, no API calls
  python3 regen_defective.py                    # regenerate every page below
  python3 regen_defective.py rice-1 bread       # regenerate only those
Requires GEMINI_API_KEY in the environment.

The previous version of each page is kept as pages_output/_prev/<slug>.png
so it can be compared or restored.
"""
import os
import shutil
import sys

import generate_pages as gp

BASE = os.path.dirname(os.path.abspath(__file__))
PREV = os.path.join(gp.PAGES_OUT, "_prev")

FAV = "SHAWARMA & ALL-DAY FAVOURITES"
RICE = "SIGNATURE ARABIC RICE"
BIRY = "BIRYANI & OTHER RICE"

PROPS = {
    "olive": "one small sprig of a fresh olive branch with a few green and black olives",
    "pomegranate": "one whole pomegranate beside one half pomegranate showing its ruby seeds, with a few loose seeds",
    "sumac": "a small wooden spoon of deep-red sumac spice with a light scattering of sumac around it",
    "zaatar": "a small spoonful of green za'atar spice blend with a sprig of fresh thyme",
    "zaatar_sumac": "two small heaps of spice side by side, green za'atar and deep-red sumac, with a sprig of fresh thyme",
}

# slug -> (kind, title, [(dish name, tag)], prop)
PAGES = {
    "soups-2": ("section", "SOUPS & STARTERS",
                [("Lentil Soup", "SP 01"), ("Harira Soup", "SP 02"), ("Chicken Soup", "SP 03")], "olive"),
    "dips-1": ("section", "DIPS & MEZZE",
               [("Hummus", "DM 01"), ("Mutabal", "DM 02"), ("Tzatziki", "DM 03")], "olive"),
    "favourites-hero": ("hero", FAV, [("Mediterranean Mezze Platter", "FV 07")], "olive"),
    "favourites-2": ("section", FAV,
                     [("Chicken Sausage", "FV 04"), ("Arabic Omelette", "FV 05"),
                      ("Arabic Bread with Cheese", "FV 06")], "zaatar"),
    "favourites-3": ("section", FAV,
                     [("Falafel Plate", "FV 08"), ("Batata Harra (Spicy Potatoes)", "FV 09")], "sumac"),
    "favourites-4": ("section", FAV,
                     [("Chicken Salona", "FV 10"), ("Mutton Bamia", "FV 11")], "olive"),
    "favourites-5": ("section", FAV,
                     [("Mango Butter Chicken", "FV 12"), ("Arabic Butter Chicken", "FV 13")], "olive"),
    "grill-1": ("section", "CHARCOAL GRILL & MEDITERRANEAN",
                [("Shish Tawook", "GR 01"), ("Chicken Kebab", "GR 02"), ("Lamb Kebab", "GR 03")], "pomegranate"),
    "rice-hero": ("hero", RICE, [("Chicken Mandi Rice", "RC 03")], "pomegranate"),
    "rice-1": ("section", RICE,
               [("Chicken Kabsa Rice", "RC 01"), ("Lamb Kabsa Rice", "RC 02"), ("Lamb Mandi Rice", "RC 04")], "sumac"),
    "rice-2": ("section", RICE,
               [("Chicken Madhbi Rice", "RC 05"), ("Lamb Madhbi Rice", "RC 06")], "zaatar_sumac"),
    "biryani-1": ("section", BIRY,
                  [("Chicken Biryani", "BR 01"), ("Chicken Fried Rice", "BR 02")], "olive"),
    "biryani-2": ("section", BIRY,
                  [("Vegetable Biryani", "BR 03"), ("Vegetable Fried Rice", "BR 04")], "pomegranate"),
    "bread": ("section", "ARABIC BREAD",
              [("Arabic Bread (Pita)", "SD 04"), ("Flat Bread", "SD 05")], "zaatar"),
    "vegetarian-2": ("veglist", None, None, None),
}

FOOTER = (
    "At the very bottom of the page, centered, a single small gold "
    "line-icon of an olive branch sitting directly above a short plain "
    "horizontal bar (the brand mark), sitting in a gap within a thin "
    "gold horizontal rule spanning the page width. Below that rule, a "
    "slim footer row with exactly two small elements on one line: at the "
    "far left, a small green-outlined circular icon of a single leaf "
    "immediately followed by small gold text reading 'VEG = Vegetarian'; "
    "then small gold italic text reading 'VAT and service charge extra. "
    "3% additional charge on credit card payments.' There is NO page "
    "number anywhere on the page. Do not render any full logo lockup, "
    "brand name, or tagline elsewhere on this page.\n\n"
)
FOOTER_LINES = (
    "Footer left: 'VEG = Vegetarian' (with small leaf icon)\n"
    "Footer: 'VAT and service charge extra. 3% additional charge on credit card payments.'\n"
    "No page number.\n"
)

CLEAN_TEXT = (
    "Text rendering quality: every letter of the stacked title must be "
    "crisp and solid from its first letter to its last, with NO ghosted, "
    "smeared, doubled, faded or blurred letterforms and no extra faint "
    "text near the top of the title. Nothing else is printed beside or "
    "above the stacked title. Every price sits directly on the same "
    "green textured background as the rest of the page: NO dark boxes, "
    "panels, patches, rectangles or shading behind any price or any "
    "other text.\n\n"
)

# An approved, artifact-free page from the same menu, attached FIRST as a
# style reference so regenerated pages stay consistent with the rest.
STYLE_REF = os.path.join(gp.PAGES_OUT, "soups-1.png")
STYLE_NOTE = (
    "The FIRST attached image is an approved page from this same printed "
    "menu, given ONLY as a style reference: match its emerald background, "
    "faint gold lattice texture, thin gold scalloped border frame, "
    "typography, the way the section title runs sideways up the left "
    "edge, the tag pills and the footer. Do NOT copy any of its dishes, "
    "photos, words or prices. The dish reference photos are the attached "
    "images AFTER it, numbered from 1 in the order attached.\n\n"
)

TITLE_BAND = (
    "The stacked title occupies its own clear vertical band along the "
    "left edge of the page. No plate, food, prop or text block may "
    "overlap or touch any letter of the title — a plate on the left side "
    "of the page stops short of the title band instead of bleeding "
    "underneath it. Leave a clear strip of empty green at least 6% of "
    "the page width between the right edge of the title letters and the "
    "nearest edge of any plate, rim or garnish.\n\n"
)


def ref_path(name):
    it = gp.ITEMS_BY_NAME[name]
    p = os.path.join(gp.OUT, f"{it['slug']}.png")
    if os.path.exists(p):
        return p
    # a few photo files carry a longer slug (e.g. mutabal-baba-ghanoush.png)
    for f in sorted(os.listdir(gp.OUT)):
        if f.startswith(it["slug"] + "-") and f.endswith(".png"):
            return os.path.join(gp.OUT, f)
    raise FileNotFoundError(f"No reference photo for {name} ({it['slug']})")


def dish_line(i, name, tag):
    it = gp.ITEMS_BY_NAME[name]
    return (
        f"Dish {i} — tag '{tag}', English name '{name}', Arabic name "
        f"'{it['name_ar']}', description '{it['description']}', price "
        f"'{it['price_k']}K', vegetarian: {'yes' if it['veg'] else 'no'}, "
        f"new: {'yes' if it.get('new') else 'no'}"
    )


def title_block(title):
    spelled, n = gp.title_spelling(title)
    if "&" in title:
        # keep the ampersand as a symbol, matching the approved pages
        spelled = "-".join(title.replace(" ", "")).replace("-&-", " & ")
        spelled += " (with the ampersand symbol '&', never the word AND)"
        n = len(title.replace(" ", "").replace("&", ""))
    return (
        f"Layout: the words '{title}', spelled exactly {spelled} ({n} "
        "letters, double-check every single letter including any doubled "
        "letters before finalizing — do not drop, add, repeat or merge "
        "any letter), set very large in gold, running sideways up the left "
        "edge of the page — rotated 90 degrees counter-clockwise so it "
        "reads bottom to top like a book spine — in one line, or two "
        "parallel lines if it is long. Never stack the letters one above "
        "another. "
    )


def props_block(prop):
    return (
        f"Props: {PROPS[prop]} near the bottom left of the page, resting "
        "directly on the green with its own soft shadow toward the lower "
        "right. No cutlery, no hands, no linen, no table surface, no "
        "glassware anywhere on the page.\n\n"
    )


RIGHT_STACK = (
    "Arrange them stacked one above another down the RIGHT half of the "
    "page, every plate bleeding off the right edge, none of them crossing "
    "into the left half of the page. "
)
TEXT_LEFT = (
    "Each of the {n} dishes has its own text block placed to the LEFT of "
    "its plate, in the open green column between the title band and the "
    "plate, containing, top to bottom: "
)
LAYOUT_RIGHT = {"rice-1", "grill-1"}  # long titles: S-curve keeps colliding with them


def section_prompt(title, dishes, prop, layout=None):
    n = len(dishes)
    refs = "; ".join(f"reference photo {i} is '{d}'" for i, (d, _) in enumerate(dishes, 1))
    if n == 3:
        arrange = (
            "Arrange them in a gentle S-curve down the page: dish 1 sits "
            "high and to the right, bleeding off the right edge; dish 2 "
            "sits centered-left, to the right of the title band; dish 3 "
            "sits low and to the right, bleeding off the right edge. "
        )
    else:
        arrange = (
            "Arrange them one above the other with generous green space "
            "between: dish 1 sits high and to the right, bleeding off the "
            "right edge; dish 2 sits lower and further left, to the right "
            "of the title band. "
        )
    if layout == "right":
        arrange = RIGHT_STACK
    arrange += "Each plate is tilted only a few degrees, never perfectly square.\n\n"
    return (
        gp.BACKGROUND + STYLE_NOTE +
        f"{'Two' if n == 2 else 'Three'} dishes, each cut out cleanly from "
        f"its reference photo with no background, floating directly on the "
        f"emerald green: {refs} — match each exactly to its own text block "
        "below, never swap or combine them. Preserve each reference photo's "
        "exact plating, garnish, side condiments and composition precisely "
        "as shown — do not simplify, remove, or alter any element of the "
        "plate. The plates are the same scale as each other, all at the "
        "same elevated three-quarter camera angle looking down, same key "
        "light from the upper left, each casting one soft diffuse "
        "elliptical shadow toward the lower right. " + arrange +
        props_block(prop) +
        title_block(title) +
        (TEXT_LEFT.format(n=n) if layout == "right" else
         f"Each of the {n} dishes has its own text block placed on the side "
         "of the page opposite its plate, containing, top to bottom: ") + "a small "
        "gold-outlined pill-shaped tag, the dish name in the gold display "
        "serif, directly beneath it its Arabic translation in elegant gold "
        "Arabic calligraphy, a short thin gold hairline rule, the "
        "description in cream serif, then the price in gold serif.\n\n" +
        TITLE_BAND + CLEAN_TEXT + gp.ICON_SYSTEM + FOOTER + gp.RENDER_DISCIPLINE +
        f"Section title: '{title}'\n" +
        "\n".join(dish_line(i, d, t) for i, (d, t) in enumerate(dishes, 1)) +
        "\n" + FOOTER_LINES
    )


def hero_prompt(title, dish, prop):
    name, tag = dish
    return (
        gp.BACKGROUND + STYLE_NOTE +
        "One single dish, cut out cleanly from its reference photo with no "
        f"background, floating large and confident on the emerald green: "
        f"reference photo 1 is '{name}'. Preserve the reference photo's "
        "exact plating and composition precisely as shown. The dish sits "
        "right of center, bleeding off the right edge of the page, at an "
        "elevated three-quarter camera angle, casting one soft diffuse "
        "elliptical shadow toward the lower right, tilted only a few "
        "degrees. Generous empty green space to its left for the text "
        "block.\n\n" +
        props_block(prop) +
        title_block(title) +
        "Between the title and the dish, a bold gold filled scalloped "
        "round badge reading 'CHEF'S SELECTION' in dark serif capitals. "
        "The dish's text block sits below the dish, right of the title "
        "band, containing top to bottom: a small gold-outlined pill tag, "
        f"the dish name in large gold display serif reading exactly "
        f"'{name}', directly beneath it its Arabic translation in elegant "
        "gold Arabic calligraphy, a short thin gold hairline rule, the "
        "description in cream serif, then the price in large gold "
        "serif.\n\n" +
        TITLE_BAND + CLEAN_TEXT + gp.ICON_SYSTEM + FOOTER + gp.RENDER_DISCIPLINE +
        f"Section title: '{title}'\nBadge: \"CHEF'S SELECTION\"\n" +
        dish_line(1, name, tag) + "\n" + FOOTER_LINES
    )


def veg_line(name, label=None):
    it = gp.ITEMS_BY_NAME[name]
    return f"{label or name} — {it['price_k']}K  {it['name_ar']}\n"


def veglist_prompt():
    left = (
        "ALL-DAY FAVOURITES\n" + veg_line("Arabic Bread with Cheese") +
        veg_line("Falafel Plate") + veg_line("Batata Harra (Spicy Potatoes)") +
        "\nCHARCOAL GRILL\n" + veg_line("Vegetarian Seekh Kebabs") +
        "\nRICE\n" + veg_line("Vegetable Biryani") + veg_line("Vegetable Fried Rice")
    )
    right = (
        "SIDES & BREAD\n" + "".join(veg_line(n) for n in [
            "French Fries", "Peri Peri Fries", "Cheese Fries", "Arabic Bread (Pita)",
            "Flat Bread", "Butter Naan", "Garlic Naan", "Cheese Naan"]) +
        "\nDESSERT\n" + veg_line("Kheer") + veg_line("Ice Cream")
    )
    return (
        "Design a tall vertical portrait print restaurant menu page, "
        "full-bleed, flat and front-on like a scanned printed page, never "
        "a 3D mockup. Background: a deep, rich emerald-green color with a "
        "subtle plaster-like matte texture, one soft light source from the "
        "upper left creating a gentle warmer green glow that fades to "
        "near-black in the corners, with a fine film-grain texture. Layer "
        "an extremely subtle, barely-visible thin gold geometric "
        "Arabic/Islamic lattice pattern tiling the ENTIRE background at "
        "very low opacity, plus a faint thin gold scalloped ornamental "
        "border frame just inside the page edges on all four sides.\n\n"
        "THIS PAGE IS A PURE TEXT PRICE LIST — NO photographs or "
        "illustrations of food or drink anywhere. Only typography: section "
        "headings in gold serif tracked capitals with a thin gold rule "
        "beneath each, then item lines, each preceded by a small "
        "gold-outlined circular leaf icon, written as 'English Name — "
        "price' in cream serif with the price in gold, and the Arabic name "
        "in smaller gold Arabic calligraphy at the right end of the same "
        "line.\n\n"
        "Layout: a vertical title 'VEGETARIAN MENU' in large gold serif "
        "capitals runs up the left edge (reading bottom to top), with one "
        "line of small cream italic text beside it reading exactly 'A wide "
        "selection of vegetarian dishes, available across every section of "
        "our menu.' Nothing else beside the title. The content area to the "
        "right is split into two columns.\n\n"
        "LEFT column, top to bottom:\n" + left +
        "\nOne small gold line-art olive branch sits in the empty space at "
        "the bottom of the left column.\n\n"
        "RIGHT column, top to bottom:\n" + right +
        "\nDRINKS & BAR\nBelow this heading, one short paragraph of small "
        "cream italic text reading exactly: 'Our Arabic chai, coffee, "
        "smoothies and soft drinks are all vegetarian — see our Drinks "
        "list. White wine, red wine and all beers are also vegetarian — "
        "see our Spirits & Bar list.' No leaf icon beside this paragraph.\n\n"
        "Generous vertical spacing, clean aligned columns. " + CLEAN_TEXT +
        FOOTER +
        "Render ONLY the text listed above, exactly as written. Double-check "
        "every letter and every price before finalizing — do not drop, "
        "merge or duplicate any letter, digit or word, in either script.\n"
    )


def build(slug):
    kind, title, dishes, prop = PAGES[slug]
    if kind == "veglist":
        return veglist_prompt(), []
    refs = [STYLE_REF] + [ref_path(d) for d, _ in dishes]
    if kind == "hero":
        return hero_prompt(title, dishes[0], prop), refs
    return section_prompt(title, dishes, prop, "right" if slug in LAYOUT_RIGHT else None), refs


def main():
    args = sys.argv[1:]
    dry = "--dry-run" in args
    only = [a for a in args if not a.startswith("--")]
    unknown = [s for s in only if s not in PAGES]
    if unknown:
        raise SystemExit(f"Unknown slugs: {unknown}. Known: {list(PAGES)}")
    slugs = only or list(PAGES)
    if not dry and not gp.API_KEY:
        raise SystemExit("GEMINI_API_KEY is not set.")
    os.makedirs(PREV, exist_ok=True)
    failed = []
    for slug in slugs:
        prompt, refs = build(slug)
        if dry:
            print(f"===== {slug}  refs={[os.path.basename(r) for r in refs]}\n{prompt}\n")
            continue
        cur = os.path.join(gp.PAGES_OUT, f"{slug}.png")
        if os.path.exists(cur):
            shutil.copy2(cur, os.path.join(PREV, f"{slug}.png"))
        if not gp.gen(slug, prompt, refs):
            failed.append(slug)
    if not dry:
        print("\nFailed:", failed or "none")


if __name__ == "__main__":
    main()
