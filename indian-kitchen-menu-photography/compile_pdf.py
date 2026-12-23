"""Build the print-ready and compressed menu PDFs from pages_output/."""
import os, img2pdf
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__))
ORDER = """cover breakfast-1 breakfast-2 breakfast-3 south-indian-1 south-indian-2 south-indian-3 warmers-1
small-plates-hero small-plates-1 small-plates-2 chinese-1 chinese-2 chinese-3 chinese-4 tandoor-veg-hero tandoor-veg-1
tandoor-nonveg-hero tandoor-nonveg-1 dals-hero dals-1 veg-curries-1 veg-curries-2 meat-curries-hero meat-curries-1
meat-curries-2 breads-1 breads-2 breads-3 rice-hero rice-1 rice-2 biryani-hero biryani-1 sweets-hero sweets-1 chai-1
chai-2 cold-drinks-1 cold-drinks-2 cold-drinks-3 zero-proof-1 spirits-1 closing""".split()
assert len(ORDER) == 44
for name, q, sub, size in [("PrintReady", 95, 0, (430.08, 576)), ("compressed", 82, 2, (1344, 1800))]:
    t = "/tmp/ik_" + name; os.makedirs(t, exist_ok=True); fs = []
    for i, k in enumerate(ORDER):
        f = f"{t}/{i:02d}.jpg"; Image.open(f"{B}/pages_output/{k}.png").convert("RGB").save(f, quality=q, subsampling=sub); fs.append(f)
    open(f"{B}/Indian_Kitchen_Menu_{name}.pdf", "wb").write(img2pdf.convert(fs, layout_fun=img2pdf.get_layout_fun(size)))
