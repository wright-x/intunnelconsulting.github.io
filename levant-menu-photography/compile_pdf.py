import img2pdf
from PIL import Image
import os

ORDER = [
    "cover",
    "intro",  # welcome page: halal/veg, Google QR, phone, address
    "soups-2", "soups-1", "starters-2",
    "sides-1",
    "salads-1", "salads-2",
    "dips-1", "dips-2",
    "favourites-hero", "favourites-1", "favourites-2", "favourites-3", "favourites-4", "favourites-5",
    "grill-hero", "grill-1", "grill-2", "grill-3",
    "rice-hero", "rice-1", "rice-2", "rice-3",
    "biryani-1", "biryani-2",
    "bread", "bread-2", "dessert",
    "vegetarian-1", "vegetarian-2",
    "drinks-list",
    "spirits-list",
    "closing",
    "back",  # back cover: logo centred + footer details
]

SRC_DIR = "pages_output"
paths = [os.path.join(SRC_DIR, f"{name}.png") for name in ORDER]

missing = [p for p in paths if not os.path.exists(p)]
if missing:
    raise SystemExit(f"Missing pages: {missing}")

print(f"Compiling {len(paths)} pages...")

highres_paths = []
highres_tmp_dir = "/tmp/levant_highres_pages"
os.makedirs(highres_tmp_dir, exist_ok=True)
for name in ORDER:
    src = os.path.join(SRC_DIR, f"{name}.png")
    dst = os.path.join(highres_tmp_dir, f"{name}.jpg")
    img = Image.open(src).convert("RGB")
    img.save(dst, "JPEG", quality=95)
    highres_paths.append(dst)

with open("Levant_Menu.pdf", "wb") as f:
    f.write(img2pdf.convert(highres_paths))
print("Wrote Levant_Menu.pdf")

compressed_paths = []
tmp_dir = "/tmp/levant_compress_pages"
os.makedirs(tmp_dir, exist_ok=True)
for name in ORDER:
    src = os.path.join(SRC_DIR, f"{name}.png")
    dst = os.path.join(tmp_dir, f"{name}.jpg")
    img = Image.open(src).convert("RGB")
    img.save(dst, "JPEG", quality=80)
    compressed_paths.append(dst)

with open("Levant_Menu_compressed.pdf", "wb") as f:
    f.write(img2pdf.convert(compressed_paths))
print("Wrote Levant_Menu_compressed.pdf")

print("Full-res size:", os.path.getsize("Levant_Menu.pdf") / 1e6, "MB")
print("Compressed size:", os.path.getsize("Levant_Menu_compressed.pdf") / 1e6, "MB")
