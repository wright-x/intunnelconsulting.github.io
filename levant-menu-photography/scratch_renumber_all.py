#!/usr/bin/env python3
"""Renumber every page's footer to match the new 40-page total."""
import sys
sys.path.insert(0, ".")
import scratch_fix_pagenum as fp

ORDER = [
    "cover",
    "soups-1", "soups-2",
    "salads-1", "salads-2",
    "favourites-hero", "favourites-1", "favourites-2", "favourites-3",
    "dips-1", "dips-2",
    "grill-hero", "grill-1", "grill-2", "grill-3",
    "rice-hero", "rice-1", "rice-2", "rice-3",
    "biryani-1", "biryani-2",
    "sides-1",
    "vegetarian-1", "vegetarian-2",
    "bread", "dessert",
    "drinks-1", "drinks-2", "drinks-3", "drinks-4",
    "drinks-5", "drinks-6", "drinks-7",
    "spirits-1", "spirits-2", "spirits-3", "spirits-4", "spirits-5", "spirits-6",
    "closing",
]
TOTAL = len(ORDER)

SKIP = {"cover"}  # cover has no page number


def main():
    only = sys.argv[1:]
    for i, name in enumerate(ORDER, 1):
        if name in SKIP:
            continue
        if only and name not in only:
            continue
        target = f"{i}/{TOTAL}"
        ref_path = f"pages_output/{name}.png"
        print(f"Renumbering {name}.png -> {target}...")
        prompt = (
            "The attached reference image is an approved restaurant menu "
            "page. Recreate this EXACT page, pixel-faithful in every "
            "element — same dishes, same photos, same text, same prices, "
            "same layout, same props, same background, same resolution "
            "— but fix ONLY the page number in the bottom right footer "
            f"to read exactly '{target}'. Keep the footer's center text "
            "exactly as it already is, word for word: 'VAT and service "
            "charge extra. 3% additional charge on credit card payments.' "
            "— do not change the 3% figure or any word of that sentence. "
            "Do not change anything else on the page at all."
        )
        img = fp.call_gemini(prompt, [fp.load_image_part(ref_path)])
        if img:
            with open(ref_path, "wb") as f:
                f.write(img)
            print("  saved")
        else:
            print("  FAILED")


if __name__ == "__main__":
    main()
