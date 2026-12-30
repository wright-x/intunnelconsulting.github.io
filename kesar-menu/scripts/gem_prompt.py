import json, sys

STYLE = (
    "Design one page of a printed luxury restaurant menu: a tall vertical portrait page, 3:4, full-bleed, "
    "flat and front-on like a scanned printed page, never a 3D mockup, no table or background behind the page.\n\n"
    "Background: a warm ivory-cream (hex F8F1E2) heavy cotton paper with a subtle tactile paper texture and fine film grain. "
    "One soft warm light from the upper left creates a gentle golden glow behind the dishes, fading to a slightly deeper "
    "parchment tone toward the edges and corners. Layered very faintly over the whole background, at very low opacity like a "
    "watermark, a fine thin gold Indian jali lattice pattern. One very large lotus flower drawn as an extremely faint thin gold "
    "outline bleeds off the bottom-left corner. A thin double gold border frame runs just inside all four page edges, with a "
    "tiny deep-navy diamond at each corner. These background elements stay subtle and never compete with the food or the text.\n\n"
    "Colour palette: deep navy (hex 13253F), antique gold (hex C29A4E) and cream only.\n\n"
    "Typography: display type is a refined high-contrast serif. Dish names in deep navy serif. A short thin gold hairline with a "
    "tiny gold diamond in its middle sits under each dish name. Descriptions in a warm dark-grey elegant italic serif. Above each "
    "dish name, a tiny label in widely letter-spaced gold capitals. Each price is set in gold serif numerals inside a small "
    "slim deep-navy pill. Restrained, fine-dining, plenty of empty cream space around every text block.\n\n"
)

PHOTO = (
    "Each reference photo shows the true appearance of that exact dish. Cut each dish out cleanly with its own background "
    "completely removed and discarded, and float it directly on the cream page with one soft realistic warm contact shadow "
    "beneath it toward the lower right. Never leave any white rectangle, box, card or frame around a dish. Preserve each "
    "reference photo's exact plating, vessel, garnish and side condiments precisely as shown, do not simplify or change any "
    "element. All dishes share the same elevated three-quarter camera angle and the same key light from the upper left matching "
    "the page glow. Match each dish exactly to its own text block, never swap or combine them.\n\n"
)

PROPS = (
    "Props: a small natural scattering of whole spices resting directly on the cream page near the bottom-left, around the "
    "lotus outline: one or two star anise, a few green cardamom pods, a short cinnamon stick, a few black peppercorns and a pinch "
    "of saffron threads, each with its own tiny soft shadow. No cutlery, no hands, no linen, no table surface, no extra food.\n\n"
)

def title_block(pg):
    return (
        f"Section title: the words '{pg['title'].upper()}' set very large in deep navy serif capitals with generous letter spacing, "
        "rotated 90 degrees to read bottom-to-top, running up the left edge of the page (split onto two parallel lines only if it is long). "
        f"Beside it, parallel and much smaller, one line in gold italic serif reading '{pg['sub']}'. "
        "A short gold vertical hairline with a tiny navy diamond caps the top of the title.\n\n"
    )

FOOTER = (
    "Footer: at the very bottom, a thin gold horizontal rule spans the page width with a clear empty gap of plain cream in its "
    "exact centre (leave that gap completely empty, no icon). Beneath the rule, left-aligned, small navy serif text reading "
    "exactly 'All prices in thousands of VND. VAT is extra.' Keep the bottom-right corner completely empty. "
    "Do not render any logo, brand name, page number or other text anywhere.\n\n"
)

def layout(n):
    if n == 3:
        return ("Three dishes, large and generous, arranged in a gentle S-curve down the page to the right of the title band: "
                "dish 1 high and to the right, bleeding slightly off the right edge; dish 2 in the middle, centred-left; "
                "dish 3 low and to the right, bleeding slightly off the right edge. Each dish's text block sits on the opposite "
                "side from its plate. Plates are the same scale, each tilted a few degrees, shadows overlapping slightly for depth.\n\n")
    return ("Two dishes: dish 1 is the HERO, very large (about 60% of the page width), sitting in the upper half and bleeding off "
            "the right edge, with its text block to its left; dish 2 is smaller (about 40% of the page width) in the lower half, "
            "bleeding slightly off the right edge, with its text block to its left. Each tilted a few degrees.\n\n")

def build(pg, styleref=False):
    items = pg['items']; n = len(items)
    refs = ", ".join(f"reference photo {i+1} is '{it['name']}'" for i, it in enumerate(items))
    sr = ("The FIRST attached image is an approved page from this same printed menu, given ONLY as a style reference: match its "
          "cream background, glow, texture, lattice, border, typography, sideways title, price pills, spices and footer exactly. "
          "Do NOT copy any of its dishes, words or prices. The dish reference photos are the attached images AFTER it, numbered from 1.\n\n") if styleref else ""
    txt = ("Render ONLY the following text, exactly as written, character for character, each exactly once, nowhere else on the "
           "page, no other words or numbers:\n"
           f"Section title: '{pg['title'].upper()}'\nSubtitle: '{pg['sub']}'\n")
    for i, it in enumerate(items):
        txt += (f"Dish {i+1}: label '{it['label'].upper()}', name '{it['name']}', description '{it['desc']}', price '{it['price']}'\n")
    txt += "Footer: 'All prices in thousands of VND. VAT is extra.'"
    return (STYLE + sr + PHOTO + f"The dishes: {refs}.\n\n" + layout(n) + PROPS + title_block(pg) + FOOTER + txt)

if __name__ == "__main__":
    pages = json.load(open('/home/claude/kesar/gem_pages.json'))
    i = int(sys.argv[1]); print(build(pages[i], styleref=len(sys.argv) > 2))

SR = ("The FIRST attached image is an approved page from this same printed menu, given ONLY as a style reference: match its "
      "cream background, glow, texture, lattice, border, typography, sideways title, price pills, spices and footer exactly. "
      "Do NOT copy any of its dishes, words or prices. The dish reference photos are the attached images AFTER it, numbered from 1.\n\n")
CONST = {"A": STYLE + SR + PHOTO, "L3": layout(3), "L2": layout(2), "P": PROPS, "F": FOOTER}

def setup_js():
    return "localStorage.ks=JSON.stringify(%s);Object.keys(JSON.parse(localStorage.ks)).length" % json.dumps(CONST)

def page_js(pg):
    items = pg['items']; n = len(items)
    refs = "The dishes: " + ", ".join(f"reference photo {i+1} is '{it['name']}'" for i, it in enumerate(items)) + ".\n\n"
    txt = ("Render ONLY the following text, exactly as written, character for character, each exactly once, nowhere else on the "
           "page, no other words or numbers:\n" f"Section title: '{pg['title'].upper()}'\nSubtitle: '{pg['sub']}'\n")
    for i, it in enumerate(items):
        txt += f"Dish {i+1}: label '{it['label'].upper()}', name '{it['name']}', description '{it['desc']}', price '{it['price']}'\n"
    txt += "Footer: 'All prices in thousands of VND. VAT is extra.'"
    parts = ["@A", refs, "@L%d" % n, "@P", title_block(pg), "@F", txt]
    return ("const K=JSON.parse(localStorage.ks);const T=%s.map(x=>x[0]=='@'?K[x.slice(1)]:x).join('');"
            "const ed=document.querySelector('rich-textarea .ql-editor');ed.focus();document.execCommand('selectAll');"
            "document.execCommand('insertText',false,T);[T.length,document.querySelectorAll('uploader-file-preview,img').length]") % json.dumps(parts)
