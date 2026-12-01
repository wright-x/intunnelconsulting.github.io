#!/usr/bin/env python3
import base64, os, requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-3.1-flash-image"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, "pages_output")
OUT = os.path.join(BASE, "output")


def load_image_part(path, mime="image/png"):
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"inlineData": {"mimeType": mime, "data": data}}


def call_gemini(prompt, ref_parts, max_retries=3, image_size="2K", aspect=None):
    img_cfg = {"imageSize": image_size}
    if aspect:
        img_cfg["aspectRatio"] = aspect
    body = {
        "contents": [{"parts": list(ref_parts) + [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": img_cfg},
    }
    headers = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}
    for attempt in range(max_retries):
        resp = requests.post(URL, headers=headers, json=body, timeout=180)
        if resp.status_code != 200:
            print("  HTTP", resp.status_code, resp.text[:300]); continue
        data = resp.json()
        for cand in data.get("candidates", []):
            for part in cand["content"]["parts"]:
                if "inlineData" in part:
                    return base64.b64decode(part["inlineData"]["data"])
        print("  no image part, retrying...", str(data)[:200])
    return None


def fix_dips2():
    path = os.path.join(PAGES, "dips-2.png")
    prompt = (
        "The attached reference image is an approved restaurant menu page at "
        "higher resolution. Recreate this EXACT page, pixel-faithful in "
        "every element — same two dips, same text, same prices, same "
        "layout, same title, same props, same colors — but fix ONE thing: "
        "the Tahini Sauce bowl (bottom-left) currently has pita bread "
        "triangles fanned beside it inside the bowl. Remove the bread "
        "triangles completely — the bowl should contain ONLY the tahini "
        "sauce itself with its existing garnish (pomegranate, chickpeas, "
        "herbs, olive oil), no bread anywhere in or beside the bowl. Do not "
        "change the Garlic Sauce (Toum) bowl, which already has no bread. "
        "Do not change anything else on the page."
    )
    img = call_gemini(prompt, [load_image_part(path)], aspect="3:4")
    if img:
        with open(path, "wb") as f: f.write(img)
        print("dips-2: OK")
    else:
        print("dips-2: FAILED")


def fix_sides1_bread():
    # Arabic Bread (Pita) is on sides-2.png per current build order
    path = os.path.join(PAGES, "sides-2.png")
    prompt = (
        "The attached reference image is an approved restaurant menu page at "
        "higher resolution. Recreate this EXACT page, pixel-faithful in "
        "every element — same dishes, same text, same prices, same layout, "
        "same title, same props, same colors — but find the Arabic Bread "
        "(Pita) photo, which currently shows a basket of pita bread next to "
        "a small white ramekin/bowl of dip. Remove that ramekin/bowl of dip "
        "entirely — the photo should show ONLY the warm pita bread in its "
        "basket with herb garnish, no dip, no sauce, no bowl of anything "
        "beside it. Do not change any other dish on the page."
    )
    img = call_gemini(prompt, [load_image_part(path)], aspect="3:4")
    if img:
        with open(path, "wb") as f: f.write(img)
        print("sides-1 (bread fix): OK")
    else:
        print("sides-1 (bread fix): FAILED")


CHICKEN_PHOTO_PROMPT = (
    "THIS IS A STUDIO PRODUCT PHOTOGRAPH FOR AN E-COMMERCE / CUTOUT CATALOG, "
    "NOT A LIFESTYLE PHOTO. The background is a PURE, FLAT, SEAMLESS WHITE "
    "(#FFFFFF) studio backdrop filling the frame edge to edge. Subject: {subj}. "
    "The chicken MUST be shown as a properly portioned, realistically-sized "
    "serving — a carved leg-and-thigh piece or a halved chicken quarter, NOT "
    "a whole intact roasted bird sitting on top of the dish looking "
    "oversized. The chicken portion should look proportionate to a single "
    "restaurant serving, generously plated but realistic, golden-roasted "
    "skin, served over {base}. Soft directional studio lighting, natural "
    "shadow beneath only, elevated three-quarter angle. Photorealistic, "
    "ultra-detailed, 2K quality. No text, no logos, no hands, no watermark."
)


def regen_chicken_mandi_photo():
    prompt = CHICKEN_PHOTO_PROMPT.format(
        subj="Chicken Mandi Rice: a copper/brass handi pot of aromatic spiced basmati rice topped with toasted nuts, raisins and fresh herbs",
        base="the rice, garnished with toasted almonds, pine nuts, raisins and parsley, with a lemon wedge and a small side of yogurt sauce",
    )
    img = call_gemini(prompt, [], image_size="2K", aspect="3:4")
    if img:
        with open(os.path.join(OUT, "chicken-mandi-rice.png"), "wb") as f: f.write(img)
        print("chicken-mandi-rice photo: OK")
        return True
    print("chicken-mandi-rice photo: FAILED")
    return False


def regen_grilled_chicken_photo():
    prompt = CHICKEN_PHOTO_PROMPT.format(
        subj="Grilled Chicken: charcoal-grilled chicken served with fresh herbs and lemon",
        base="a bed of grilled vegetables and herbs, with a lemon wedge and fresh garnish",
    )
    img = call_gemini(prompt, [], image_size="2K", aspect="3:4")
    if img:
        with open(os.path.join(OUT, "grilled-chicken.png"), "wb") as f: f.write(img)
        print("grilled-chicken photo: OK")
        return True
    print("grilled-chicken photo: FAILED")
    return False


def fix_rice_hero_page():
    path = os.path.join(PAGES, "rice-hero.png")
    photo = os.path.join(OUT, "chicken-mandi-rice.png")
    prompt = (
        "The first attached image is an approved restaurant menu page at "
        "higher resolution (Chicken Mandi Rice hero page). The second "
        "attached image is a new, corrected product photo of the same dish "
        "showing a properly portioned CUT chicken piece instead of a whole "
        "bird. Recreate the page EXACTLY as the first reference — same "
        "title, same layout, same text, same price, same code, same props, "
        "same colors, same page number — but REPLACE the dish photo with "
        "the corrected one from the second image (composited naturally into "
        "the same copper handi pot framing/angle/lighting as the original "
        "page). Do not change anything else."
    )
    img = call_gemini(prompt, [load_image_part(path), load_image_part(photo)], aspect="3:4")
    if img:
        with open(path, "wb") as f: f.write(img)
        print("rice-hero (chicken fix): OK")
    else:
        print("rice-hero (chicken fix): FAILED")


def fix_grill3_page():
    path = os.path.join(PAGES, "grill-3.png")
    photo = os.path.join(OUT, "grilled-chicken.png")
    prompt = (
        "The first attached image is an approved restaurant menu page at "
        "higher resolution (Charcoal Grill, featuring Vegetarian Seekh and "
        "Grilled Chicken). The second attached image is a new, corrected "
        "product photo of Grilled Chicken showing a properly portioned CUT "
        "chicken piece instead of a whole bird. Recreate the page EXACTLY "
        "as the first reference — same title, same layout, same text, same "
        "prices, same codes, same props, same colors, same page number, "
        "same Vegetarian Seekh Kebabs photo unchanged — but REPLACE ONLY "
        "the Grilled Chicken dish photo with the corrected one from the "
        "second image (composited naturally into the same plate "
        "framing/angle/lighting as the original page). Do not change "
        "anything else."
    )
    img = call_gemini(prompt, [load_image_part(path), load_image_part(photo)], aspect="3:4")
    if img:
        with open(path, "wb") as f: f.write(img)
        print("grill-3 (chicken fix): OK")
    else:
        print("grill-3 (chicken fix): FAILED")


if __name__ == "__main__":
    import sys
    steps = sys.argv[1:] or ["dips2", "bread", "chicken_photos", "chicken_pages"]
    if "dips2" in steps: fix_dips2()
    if "bread" in steps: fix_sides1_bread()
    if "chicken_photos" in steps:
        regen_chicken_mandi_photo()
        regen_grilled_chicken_photo()
    if "chicken_pages" in steps:
        fix_rice_hero_page()
        fix_grill3_page()
