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


def call_gemini(prompt, ref_parts, max_retries=3, image_size="2K", aspect="3:4"):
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


BASE_STYLE = (
    "Design a tall vertical portrait restaurant menu page, full-bleed, "
    "flat and front-on, matching EXACTLY the visual system of the "
    "attached reference pages: deep emerald-green background with "
    "subtle geometric Islamic lattice texture, warm gold serif "
    "typography, a large vertical gold title running up the left edge "
    "with a 'PART X' kicker above it, thin gold ornamental frame near "
    "the page edges, small gold leaf icons marking vegetarian items, "
    "an olive-branch motif near the bottom, and this exact footer: a "
    "leaf icon + 'VEG = Vegetarian' bottom-left, 'VAT and service "
    "charge extra. 3% additional charge on credit card payments.' "
    "centered, and the page number bottom-right.\n\n"
)


def build_vegetarian_1():
    refs = [
        load_image_part(os.path.join(OUT, "falafel-plate.png")),
        load_image_part(os.path.join(OUT, "mediterranean-mezze-platter.png")),
        load_image_part(os.path.join(OUT, "arabic-salad.png")),
    ]
    prompt = BASE_STYLE + (
        "Vertical title: 'VEGETARIAN MENU' with kicker 'PART TEN'. "
        "Subtitle line beneath the title area: 'A wide selection of "
        "vegetarian dishes, available across every section of our menu.'\n\n"
        "Use the three attached photos as featured imagery, placed "
        "large and prominent in the alternating style of the rest of "
        "the menu (Falafel Plate top-right, Mediterranean Mezze "
        "Platter mid-left, Arabic Salad lower-right).\n\n"
        "Lay out the following items as a clean, organized multi-column "
        "directory list (small gold category headers, white dish names, "
        "gold prices, each with the small leaf icon before it), NOT as "
        "individual full recipe cards — just name + price per line, "
        "grouped under these category headers in this exact order:\n\n"
        "SOUPS: Lentil Soup 119K · Harira Soup 139K · Tomato Shorba 119K\n"
        "STARTERS: Vegetable Samosa 89K\n"
        "SALADS: Arabic Salad 119K · Fattoush Salad 129K · Tabbouleh Salad 129K · Greek Salad 149K\n"
        "WRAPS: Vegetable Shawarma 169K\n"
        "ALL-DAY: Falafel Plate 189K · Batata Harra 109K · Arabic Bread with Cheese 149K · Arabic Omelette 139K · Shakshuka 149K\n"
        "DIPS & MEZZE: Hummus 99K · Mutabal 119K · Tzatziki 119K · Garlic Sauce (Toum) 79K · Tahini Sauce 79K\n"
        "SHARING: Mediterranean Mezze Platter 349K\n\n"
        "Render every item name and price exactly as listed above, each "
        "exactly once, with a small leaf icon beside each. Page number "
        "bottom-right reads exactly '22/29'."
    )
    img = call_gemini(prompt, refs)
    if img:
        with open(os.path.join(PAGES, "vegetarian-1.png"), "wb") as f:
            f.write(img)
        print("vegetarian-1: OK")
    else:
        print("vegetarian-1: FAILED")


def build_vegetarian_2():
    refs = [
        load_image_part(os.path.join(OUT, "vegetarian-seekh-kebabs.png")),
        load_image_part(os.path.join(OUT, "vegetable-biryani.png")),
        load_image_part(os.path.join(OUT, "kheer.png")),
    ]
    prompt = BASE_STYLE + (
        "Vertical title: 'VEGETARIAN MENU' with kicker 'PART ELEVEN'. "
        "This is the second of two vegetarian directory pages — small "
        "continuation label 'continued' beneath the title.\n\n"
        "Use the three attached photos as featured imagery, placed "
        "large and prominent in the alternating style of the rest of "
        "the menu (Vegetarian Seekh Kebabs top-right, Vegetable Biryani "
        "mid-left, Kheer lower-right).\n\n"
        "Lay out the following items as a clean, organized multi-column "
        "directory list (small gold category headers, white dish names, "
        "gold prices, each with the small leaf icon before it), grouped "
        "under these category headers in this exact order:\n\n"
        "GRILLS: Vegetarian Seekh Kebabs 169K\n"
        "RICE: Vegetable Biryani 179K · Vegetable Fried Rice 149K\n"
        "SIDES: Arabic Bread (Pita) 59K · French Fries 119K · Peri Peri Fries 129K · Cheese Fries 149K\n"
        "DESSERTS: Rice Pudding (Kheer) 89K · Ice Cream 69K\n"
        "DRINKS: Arabic Chai 59K · Arabic Coffee 79K · Masala Chai 65K\n\n"
        "Render every item name and price exactly as listed above, each "
        "exactly once, with a small leaf icon beside each. Page number "
        "bottom-right reads exactly '23/29'."
    )
    img = call_gemini(prompt, refs)
    if img:
        with open(os.path.join(PAGES, "vegetarian-2.png"), "wb") as f:
            f.write(img)
        print("vegetarian-2: OK")
    else:
        print("vegetarian-2: FAILED")


if __name__ == "__main__":
    build_vegetarian_1()
    build_vegetarian_2()
