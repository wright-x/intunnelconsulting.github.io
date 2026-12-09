#!/usr/bin/env python3
"""Round 2: regenerate every page still left over from the old 1K pipeline,
plus the new intro page (after the cover) and the new back page.

Uses the same machinery and house style as regen_defective.py (style
reference first, sideways title, no kicker, no page number, items.json
prices). Writes prompts + reference lists to gem_prompts_round2.json so
they can be run through the Gemini web app or the API.

  python3 regen_round2.py --dump          # write gem_prompts_round2.json
"""
import json
import os
import sys

import generate_pages as gp
import regen_defective as rd

BASE = os.path.dirname(os.path.abspath(__file__))
FAV, RICE = rd.FAV, rd.RICE
GRILL = "CHARCOAL GRILL & MEDITERRANEAN"
SOUPS = "SOUPS & STARTERS"

ADDRESS = "74B Thach Son Street, Sa Pa, Lao Cai"
PHONE = "0353 225 557"

# slug -> (kind, title, [(dish, tag)], prop, layout)
FOOD = {
    "soups-1": ("section", SOUPS, [("Tomato Shorba", "SP 04"), ("Chicken Samosa", "SP 05"), ("Vegetable Samosa", "SP 06")], "sumac", None),
    "starters-2": ("single", SOUPS, [("Cheese Samosa", "SP 07")], "olive", None),
    "sides-1": ("section", "SIDES", [("French Fries", "SD 01"), ("Peri Peri Fries", "SD 02"), ("Cheese Fries", "SD 03")], "pomegranate", None),
    "salads-1": ("section", "FRESH SALADS", [("Arabic Salad", "SL 01"), ("Fattoush Salad", "SL 02")], "sumac", None),
    "salads-2": ("section", "FRESH SALADS", [("Tabbouleh Salad", "SL 03"), ("Greek Salad", "SL 04")], "zaatar", None),
    "dips-2": ("section", "DIPS & MEZZE", [("Garlic Sauce (Toum)", "DM 04"), ("Tahini Sauce", "DM 05"), ("Labneh", "DM 06")], "zaatar", None),
    "favourites-1": ("section", FAV, [("Chicken Shawarma", "FV 01"), ("Vegetable Shawarma", "FV 02"), ("Shakshuka", "FV 03")], "olive", "right"),
    "grill-1": ("section", GRILL, [("Shish Tawook", "GR 01"), ("Chicken Kebab", "GR 02"), ("Lamb Kebab", "GR 03")], "pomegranate", "right"),
    "grill-hero": ("hero", GRILL, [("Arabic Mixed Grill", "GR 07")], "zaatar", None),
    "grill-2": ("section", GRILL, [("Grilled Chicken Wings", "GR 04"), ("Chicken Souvlaki", "GR 05"), ("Mediterranean Grilled Fish", "GR 06")], "zaatar_sumac", "right"),
    "grill-3": ("section", GRILL, [("Vegetarian Seekh Kebabs", "GR 08"), ("Grilled Chicken", "GR 09")], "olive", None),
    "rice-1": ("section", RICE, [("Chicken Kabsa Rice", "RC 01"), ("Lamb Kabsa Rice", "RC 02"), ("Lamb Mandi Rice", "RC 04")], "sumac", "right"),
    "rice-3": ("section", RICE, [("Chicken Kharouf Rice", "RC 07"), ("Lamb Kharouf Rice", "RC 08")], "pomegranate", None),
    "bread-2": ("section", "ARABIC BREAD", [("Butter Naan", "SD 06"), ("Garlic Naan", "SD 07"), ("Cheese Naan", "SD 08")], "zaatar", "right"),
    "dessert": ("section", "SWEET FINISH", [("Kheer", "SD 02"), ("Ice Cream", "SD 03")], "pomegranate", None),
}

# The source photos for these three dips all look like hummus, so describe
# each dish instead of using a reference photo.
NO_PHOTO = {
    "Lamb Kebab": "four thick, plump, hand-shaped minced lamb kofta on flat metal skewers laid directly on the platter, a rich deep mahogany red-brown colour with dark char marks, visibly juicy, flecks of parsley and onion in the meat, with grilled whole tomatoes, two blistered green chillies, sliced red onion with sumac and parsley, charred lemon halves and a small bowl of tahini, on a blue-and-terracotta patterned oval platter. NO bread, NO flatbread, NO pita anywhere under or beside the kebabs. It must read instantly as red meat, darker and chunkier than the paler chicken kebabs",
    "Garlic Sauce (Toum)": "a small round ceramic bowl of pure snow-white, fluffy whipped Lebanese garlic sauce (toum) with a smooth glossy surface swirled into soft peaks, a few drops of olive oil and one small parsley leaf on top. No chickpeas, no paprika, no yellow pool of oil, it must look clearly different from hummus",
    "Tahini Sauce": "a small round ceramic bowl of smooth, pourable, pale tan-beige sesame tahini sauce with a silky, slightly runny surface and a spoon drip mark, finished with a thin drizzle of green olive oil, a pinch of chopped parsley and a lemon wedge beside the bowl. No chickpeas, no paprika, it must look clearly different from hummus",
    "Labneh": "a shallow wide plate of thick, bright-white strained yogurt (labneh) spread with a deep swirl made by the back of a spoon, a generous pool of golden olive oil in the swirl, a heavy sprinkle of green za'atar, a few black olives and fresh mint leaves around it. No chickpeas, it must look clearly different from hummus",
}

STYLE_NOTE_TEXT = (
    "The FIRST attached image is an approved page from this same printed "
    "menu (a text-only list page), given ONLY as a style reference: match "
    "its emerald background, faint gold lattice texture, thin gold "
    "scalloped border frame, typography, the sideways title running up "
    "the left edge and the footer. Do NOT copy any of its words or "
    "prices.\n\n"
)

TEXT_HEAD = (
    "Design a tall vertical portrait print restaurant menu page image, "
    "full-bleed, flat and front-on like a scanned printed page, never a 3D "
    "mockup. Background: a deep, rich emerald-green color with a subtle "
    "plaster-like matte texture, one soft light source from the upper left "
    "creating a gentle warmer green glow that fades to near-black in the "
    "corners, with a fine film-grain texture. Layer an extremely subtle "
    "thin gold geometric Arabic/Islamic lattice pattern tiling the ENTIRE "
    "background at very low opacity, plus a faint thin gold scalloped "
    "ornamental border frame just inside the page edges on all four "
    "sides.\n\n"
)

CRISP = (
    "Every letter must be crisp and solid, with NO ghosted, smeared, "
    "doubled or faded letterforms. NO dark boxes, panels or patches behind "
    "any text. NO page number anywhere on the page.\n\n"
)

FOOTER_TEXT = (
    "At the very bottom of the page, centered, a single small gold "
    "line-icon of an olive branch above a short plain bar, in a gap within "
    "a thin gold horizontal rule spanning the page width. Below that rule, "
    "a slim footer row: at the far left, a small green-outlined circular "
    "leaf icon followed by small gold text reading 'VEG = Vegetarian'; then "
    "small gold italic text reading 'VAT and service charge extra. 3% "
    "additional charge on credit card payments.'\n\n"
)

RENDER_ONLY = (
    "Render ONLY the text listed above, exactly as written. Double-check "
    "every letter and every price before finalizing — do not drop, merge "
    "or duplicate any letter, digit or word, in either script.\n"
)


def item(name):
    return gp.ITEMS_BY_NAME[name]


def line(name, label=None, icon=True):
    it = item(name)
    return f"{label or name} — {it['price_k']}K  {it['name_ar']}\n"


def list_page(title, intro, left, right, leaf=True, extra_right=""):
    icon_txt = (
        "each preceded by a small gold-outlined circular leaf icon, "
        if leaf else "with no icons, "
    )
    return (
        STYLE_NOTE_TEXT + TEXT_HEAD +
        "THIS PAGE IS A PURE TEXT PRICE LIST — NO photographs or "
        "illustrations of food or drink anywhere. Only typography: section "
        "headings in gold serif tracked capitals with a thin gold rule "
        f"beneath each, then item lines, {icon_txt}written as 'English Name — "
        "price' in cream serif with the price in gold, and the Arabic name "
        "in smaller gold Arabic calligraphy at the right end of the same "
        "line.\n\n"
        f"Layout: a title '{title}' in large gold serif capitals running "
        "sideways up the left edge (rotated 90 degrees, reading bottom to "
        "top, like a book spine)" +
        (f", with one line of small cream italic text beside it reading "
         f"exactly '{intro}'" if intro else "") +
        ". Nothing else beside the title. The content area to the right is "
        "split into two columns.\n\n"
        "LEFT column, top to bottom:\n" + left +
        "\nRIGHT column, top to bottom:\n" + right + extra_right +
        "\nOne small gold line-art olive branch sits in empty space at the "
        "bottom of a column. Generous vertical spacing, clean aligned "
        "columns.\n\n" + CRISP + FOOTER_TEXT + RENDER_ONLY
    )


def veg1_prompt():
    left = (
        "SOUPS & STARTERS\n" + "".join(line(n) for n in [
            "Vegetable Samosa", "Cheese Samosa", "Tomato Shorba", "Lentil Soup", "Harira Soup"]) +
        "\nSALADS\n" + "".join(line(n) for n in [
            "Arabic Salad", "Fattoush Salad", "Tabbouleh Salad", "Greek Salad"]) +
        "\nWRAPS\n" + line("Vegetable Shawarma")
    )
    right = (
        "DIPS & MEZZE\n" + line("Hummus") + line("Mutabal", "Mutabal (Baba Ghanoush)") +
        "".join(line(n) for n in ["Tzatziki", "Garlic Sauce (Toum)", "Tahini Sauce", "Labneh"]) +
        "\nSHARING\n" + line("Mediterranean Mezze Platter")
    )
    return list_page("VEGETARIAN MENU",
                     "A wide selection of vegetarian dishes, available across every section of our menu.",
                     left, right)


def drinks_prompt():
    left = (
        "CHAI & COFFEE\n" + "".join(line(n) for n in [
            "Arabic Chai", "Masala Chai", "Arabic Coffee", "Hot Chocolate", "Cold Coffee"]) +
        "\nSMOOTHIES & MILKSHAKES\n" + "".join(line(n) for n in [
            "Mango Yogurt Smoothie", "Classic Yogurt Smoothie", "Chocolate Milkshake", "Strawberry Milkshake"])
    )
    right = (
        "OTHER COLD DRINKS\n" + "".join(line(n) for n in [
            "Virgin Mojito", "Fresh Juices", "Fresh Lime Soda", "Soft Drink", "Still / Sparkling Water"])
    )
    return list_page("DRINKS", None, left, right)


def spirits_prompt():
    left = (
        "WHISKY\n" + "".join(line(n) for n in [
            "Johnnie Walker Red Label", "Johnnie Walker Black Label", "Jameson", "Jack Daniel's", "Glenfiddich"]) +
        "\nGIN & TEQUILA\n" + line("Bombay Sapphire") + line("Jose Cuervo Gold") +
        "\nRUM\n" + line("Bacardi") + line("Captain Morgan")
    )
    right = (
        "VODKA\n" + line("Smirnoff") + line("Absolut") + line("Grey Goose") +
        "\nWINES\n" + line("White Wine", "White Wine (Glass)") + line("Red Wine", "Red Wine (Glass)") +
        "\nBEERS\n" + "".join(line(n) for n in ["Corona", "Heineken", "Green Saigon Beer"])
    )
    return list_page("SPIRITS & BAR", None, left, right, leaf=False)


def closing_prompt():
    return (
        STYLE_NOTE_TEXT + TEXT_HEAD +
        "This is a text-only closing information page, no food photography "
        "anywhere on it. Layout: the word 'SHUKRAN' in large gold serif "
        "capitals running sideways up the left edge (rotated 90 degrees, "
        "reading bottom to top), with its Arabic translation 'شكراً' in "
        "smaller elegant gold Arabic calligraphy directly beside it. To the "
        "right, a vertically centered column with generous spacing "
        "containing, in order, each with a short gold serif heading and "
        "cream serif body text beneath it:\n"
        "Heading 'SPICE YOUR WAY', body 'Most grilled dishes can be prepared "
        "mild or spiced to your preference. Please tell our team when "
        "ordering.'\n"
        "Heading 'HALAL & VEGETARIAN', body 'Halal and vegetarian options are "
        "available across every section of this menu. Vegetarian dishes are "
        "marked with a leaf icon.'\n"
        f"Heading 'VISIT US', body two lines: 'Phone: {PHONE}' and '{ADDRESS}'\n"
        "Then a thin gold hairline rule and, beneath it in small gold "
        "tracked-out capitals: 'FROM THE LEVANT, WITH WARMTH.'\n\n" +
        CRISP + FOOTER_TEXT + RENDER_ONLY
    )


INTRO_TEXT = (
    "Levant brings the warmth of Arabic and Mediterranean home cooking to "
    "Sa Pa: charcoal grills, fragrant rice, fresh mezze and warm breads, "
    "made with traditional spices and meant for sharing."
)


def intro_prompt():
    return (
        STYLE_NOTE_TEXT + TEXT_HEAD +
        "This is the welcome page that follows the cover. No food "
        "photography. Layout: the words 'AHLAN WA SAHLAN' in large gold serif "
        "capitals running sideways up the left edge (rotated 90 degrees, "
        "reading bottom to top), with its Arabic 'أهلاً وسهلاً' in smaller "
        "elegant gold Arabic calligraphy directly beside it. To the right, a "
        "centered column, top to bottom:\n"
        "1. A small gold tracked-capitals heading 'WELCOME TO LEVANT', a short "
        "thin gold rule, then one short paragraph in cream serif reading "
        f"exactly: '{INTRO_TEXT}'\n"
        "2. Two elegant matching gold-outlined circular emblem badges side "
        "by side: the left badge has a small gold eight-point star "
        "mark and reads 'HALAL' with 'FOOD' beneath; the "
        "right badge has a small gold leaf icon and reads 'VEGETARIAN' with "
        "'OPTIONS' beneath. Under the badges one line of small cream italic "
        "text: 'Halal and vegetarian options across the whole menu.'\n"
        "3. A plain, perfectly flat, EMPTY solid cream-colored square with "
        "slightly rounded corners and a thin gold frame, about one third of "
        "the page width, centered. Leave the square completely blank — no "
        "pattern, no code, no text, no texture inside it. Directly beneath "
        "it, small gold tracked capitals: 'SCAN TO FIND US ON GOOGLE'.\n"
        f"4. A small gold heading 'FIND US', then cream serif lines 'Phone: "
        f"{PHONE}' and '{ADDRESS}'.\n\n" +
        CRISP +
        "At the very bottom of the page, centered, a single small gold "
        "line-icon of an olive branch above a short plain bar, in a gap "
        "within a thin gold horizontal rule spanning the page width. No "
        "other footer text.\n\n" + RENDER_ONLY
    )


def back_prompt():
    return (
        "The attached image is the restaurant's exact logo emblem — "
        "reproduce it pixel-faithful, exactly as shown: the scalloped-edge "
        "emerald plaque with gold ornate border and Arabic lattice fill, the "
        "golden olive branch, the wordmark 'LEVANT' in bold gold serif, and "
        "'ARABIC & MEDITERRANEAN' then 'KITCHEN' beneath it.\n\n" +
        TEXT_HEAD +
        "This is the back cover. Place the reproduced logo emblem large and "
        "perfectly centered on the page, both horizontally and vertically, "
        "with generous empty green space all around it. No food, no other "
        "graphics in the middle of the page.\n\n"
        "At the bottom of the page, a thin gold horizontal rule spanning the "
        "page width with a small gold olive-branch line icon centered in a "
        "gap in the rule. Below it, two centered lines of small text: first "
        f"line in gold tracked capitals 'HALAL & VEGETARIAN OPTIONS  ·  "
        f"{PHONE}  ·  {ADDRESS.upper()}'; second line in small gold italic "
        "'VAT and service charge extra. 3% additional charge on credit card "
        "payments.'\n\n" + CRISP +
        "Render ONLY the reproduced logo and the two footer lines, exactly "
        "as written, each exactly once.\n"
    )


def single_prompt(title, dish, prop):
    name, tag = dish
    p = rd.hero_prompt(title, dish, prop)
    # same as a hero page, without the CHEF'S SELECTION badge
    p = p.replace(
        "Between the title and the dish, a bold gold filled scalloped round "
        "badge reading 'CHEF'S SELECTION' in dark serif capitals. ", "")
    p = p.replace("Badge: \"CHEF'S SELECTION\"\n", "")
    return p


def food_prompt(slug):
    kind, title, dishes, prop, layout = FOOD[slug]
    if kind == "hero":
        prompt = rd.hero_prompt(title, dishes[0], prop)
    elif kind == "single":
        prompt = single_prompt(title, dishes[0], prop)
    else:
        prompt = rd.section_prompt(title, dishes, prop, layout)
    refs = [os.path.basename(rd.STYLE_REF)]
    photo_dishes = [d for d, _ in dishes if d not in NO_PHOTO]
    if len(photo_dishes) != len(dishes):
        # re-number the photo references and describe the no-photo dishes
        for i, (d, _) in enumerate(dishes, 1):
            prompt = prompt.replace(f"reference photo {i} is '{d}'", f"__REF_{d}__")
        k = 0
        for d, _ in dishes:
            if d in NO_PHOTO:
                prompt = prompt.replace(f"__REF_{d}__", f"'{d}' (no photo: render it as {NO_PHOTO[d]})")
            else:
                k += 1
                prompt = prompt.replace(f"__REF_{d}__", f"reference photo {k} is '{d}'")
        prompt = prompt.replace(
            "each cut out cleanly from its reference photo with no background",
            "each a photorealistic cutout with no background")
    refs += [os.path.basename(rd.ref_path(d)) for d in photo_dishes]
    return prompt, refs


def all_prompts():
    out = {}
    for slug in FOOD:
        p, refs = food_prompt(slug)
        out[slug] = {"prompt": p, "refs": [r.replace(".png", ".jpg").replace("soups-1.jpg", "STYLE-soups-1.jpg") for r in refs]}
    text_style = "STYLE-vegetarian-2.jpg"
    out["vegetarian-1"] = {"prompt": veg1_prompt(), "refs": [text_style]}
    out["drinks-list"] = {"prompt": drinks_prompt(), "refs": [text_style]}
    out["spirits-list"] = {"prompt": spirits_prompt(), "refs": [text_style]}
    out["closing"] = {"prompt": closing_prompt(), "refs": [text_style]}
    out["intro"] = {"prompt": intro_prompt(), "refs": [text_style]}
    out["back"] = {"prompt": back_prompt(), "refs": ["levant-logo.jpg"]}
    return out


if __name__ == "__main__":
    data = all_prompts()
    if "--dump" in sys.argv:
        path = os.path.join(BASE, "gem_prompts_round2.json")
        json.dump(data, open(path, "w"), ensure_ascii=False, indent=1)
        print("wrote", path, len(data), "pages")
    for k, v in data.items():
        print(f"{k:14s} {len(v['prompt']):5d} chars  refs={v['refs']}")
