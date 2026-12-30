#!/usr/bin/env python3
"""Kesar menu: build every page as HTML (A4) for rendering in Chrome.

Text comes verbatim from kesar_menu.json (parsed from Kesar_Final_Menu_Rev27.pdf),
paginated at max 4 dishes per page (pages_plan.json). Photos are square crops in
sq/<slug>.jpg shown as circular gold/navy medallions.
"""
import html
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "build")
FONTS = os.path.join(BASE, "fonts")
LOTUS = open(os.path.join(OUT, "lotus.svg")).read()

slug = lambda n: re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
E = html.escape


def font_faces():
    css = []
    def ff(fam, path, w, st):
        css.append(f"@font-face{{font-family:'{fam}';src:url('file://{path}') format('woff2');font-weight:{w};font-style:{st};}}")
    eb = [d for d in os.listdir(FONTS) if d.startswith("fontsource-cormorant-garamond") and not d.endswith("tgz")][0]
    la = [d for d in os.listdir(FONTS) if d.startswith("fontsource-lato") and not d.endswith("tgz")][0]
    for w in (400, 500, 600):
        for st in ("normal", "italic"):
            ff("Cormorant", f"{FONTS}/{eb}/files/cormorant-garamond-latin-{w}-{st}.woff2", w, st)
    # 700 for dish names
    ff("Cormorant", f"{FONTS}/{eb}/files/cormorant-garamond-latin-700-normal.woff2", 700, "normal")
    for w in (300, 400, 700):
        for st in ("normal", "italic"):
            ff("Lato", f"{FONTS}/{la}/files/lato-latin-{w}-{st}.woff2", w, st)
    return "\n".join(css)


CSS = """
:root{--navy:#13253F;--navy2:#1B3253;--gold:#C29A4E;--goldl:#E2C27F;--cream:#F8F1E2;--cream2:#F1E6CE;--ink:#3a3a3a;}
@page{size:210mm 297mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:210mm;height:297mm}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact;font-variant-numeric:lining-nums}
.page{position:relative;width:210mm;height:297mm;overflow:hidden;background:var(--cream)}
.page.cream{background:radial-gradient(ellipse 120% 80% at 50% 45%, #FBF6EA 0%, var(--cream) 55%, #F1E5CB 100%)}
.jali{position:absolute;inset:0;opacity:.05}
/* frame */
.frame{position:absolute;inset:6.5mm;border:.7mm solid var(--gold)}
.frame2{position:absolute;inset:8.4mm;border:.22mm solid var(--gold)}
.corner{position:absolute;width:5.2mm;height:5.2mm;background:var(--navy);border:.45mm solid var(--gold);transform:rotate(45deg)}
.corner::after{content:'';position:absolute;inset:1.3mm;background:var(--goldl);border-radius:50%}
/* header */
.head{position:absolute;left:8.4mm;right:8.4mm;top:8.4mm;height:52mm;background:var(--navy);
  background-image:radial-gradient(ellipse 70% 120% at 50% 0%, #20395E 0%, var(--navy) 70%);
  text-align:center;color:var(--cream)}
.head .lotus{width:21mm;margin:5.2mm auto 0;color:var(--goldl);display:block}
.head .mark{font:700 6.6pt 'Lato';letter-spacing:.62em;color:var(--goldl);margin-top:1.4mm;padding-left:.62em}
.head h1{font:600 31pt/1 'Cormorant';color:#FBF5E8;margin-top:2.2mm;letter-spacing:.01em}
.head .sub{font:italic 500 12.6pt 'Cormorant';color:var(--goldl);margin-top:1.8mm}
.headrule{position:absolute;left:8.4mm;right:8.4mm;top:60.4mm;height:1.1mm;background:var(--gold)}
.headgem{position:absolute;left:50%;top:58.6mm;width:5mm;height:5mm;margin-left:-2.5mm;background:var(--navy);
  border:.5mm solid var(--goldl);transform:rotate(45deg)}
/* footer */
.foot{position:absolute;left:8.4mm;right:8.4mm;bottom:8.4mm;height:13.5mm;background:var(--navy);
  display:flex;align-items:center;justify-content:center;color:var(--goldl)}
.foot .txt{font:400 7.8pt 'Lato';letter-spacing:.06em;color:#E9DDC0}
.foot .txt b{font-weight:700;color:var(--goldl)}
.foot .pno{position:absolute;right:7mm;font:600 13pt 'Cormorant';color:var(--goldl);letter-spacing:.05em}
.foot .fl{position:absolute;left:7mm;width:11mm;color:var(--goldl)}
.footrule{position:absolute;left:8.4mm;right:8.4mm;bottom:21.9mm;height:.6mm;background:var(--gold)}
/* body area */
.body{position:absolute;left:16mm;right:16mm;top:70mm;bottom:28mm;display:flex;flex-direction:column;justify-content:space-around}
/* medallion */
.med{position:relative;border-radius:50%;flex:none;
  box-shadow:0 0 0 1.1mm var(--cream),0 0 0 1.65mm var(--gold),0 0 0 2.6mm var(--cream),0 0 0 3.0mm var(--navy),0 2.2mm 5mm 3.2mm rgba(19,37,63,.22)}
.med img{width:100%;height:100%;border-radius:50%;object-fit:cover;display:block}
.med .dot{position:absolute;width:2.2mm;height:2.2mm;background:var(--goldl);border:.35mm solid var(--navy);transform:rotate(45deg)}
/* text */
.tag{font:700 7.2pt 'Lato';letter-spacing:.24em;color:var(--gold);display:flex;align-items:center;gap:2.2mm;margin-bottom:2.3mm}
.tag::before{content:'';width:2mm;height:2mm;background:var(--navy);transform:rotate(45deg);flex:none}
.name{font:700 19.5pt/1.05 'Cormorant';color:var(--navy);letter-spacing:.005em}
.rule{display:flex;align-items:center;gap:1.4mm;margin:2.4mm 0 2.4mm}
.rule i{display:block;height:.35mm;width:14mm;background:var(--gold)}
.rule b{display:block;width:1.6mm;height:1.6mm;background:var(--gold);transform:rotate(45deg)}
.desc{font:400 9.3pt/1.45 'Lato';color:var(--ink)}
.price{display:inline-block;margin-top:3.2mm;background:var(--navy);color:var(--goldl);font:700 10.5pt 'Lato';letter-spacing:.06em;
  padding:1.3mm 4.2mm 1.25mm;border-radius:8mm;box-shadow:0 0 0 .35mm var(--navy),0 0 0 .7mm var(--gold)}
/* rows (2-3 dishes) */
.row{display:flex;align-items:center;gap:11mm}
.row.rev{flex-direction:row-reverse;text-align:right}
.row.rev .tag{justify-content:flex-end}
.row.rev .rule{justify-content:flex-end}
.row .txt{flex:1}
.row .name{font-size:22pt}
.row .desc{font-size:9.8pt}
.sep{display:flex;align-items:center;justify-content:center;gap:2mm;opacity:.9}
.sep i{display:block;height:.25mm;width:52mm;background:linear-gradient(90deg,rgba(194,154,78,0),#C29A4E)}
.sep i+b+i{background:linear-gradient(90deg,#C29A4E,rgba(194,154,78,0))}
.sep b{width:2.2mm;height:2.2mm;background:var(--navy);border:.35mm solid var(--gold);transform:rotate(45deg)}
.wm{position:absolute;left:50%;top:150mm;width:150mm;margin-left:-75mm;color:#C29A4E;opacity:.06}
/* grid (4 dishes) */
.grid{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;column-gap:10mm;row-gap:4mm;height:100%}
.card{display:flex;flex-direction:column;align-items:center;text-align:center;justify-content:flex-start;padding-top:2mm}
.card .tag{justify-content:center;margin:4.6mm 0 1.6mm}
.card .tag.blank{visibility:hidden}
.card .name{font-size:17.5pt;margin-top:4.6mm}
.card .tag + .name{margin-top:0}
.card .rule{justify-content:center;margin:2mm 0}
.card .desc{font-size:8.6pt;max-width:78mm}
.card .price{margin-top:2.6mm;font-size:10pt}
/* cover / back */
.navy{background:var(--navy);background-image:radial-gradient(ellipse 90% 70% at 50% 42%, #1F3A61 0%, var(--navy) 62%, #0D1A2E 100%)}
.cframe{position:absolute;inset:9mm;border:.45mm solid var(--gold)}
.cframe2{position:absolute;inset:11.5mm;border:.2mm solid rgba(226,194,127,.65)}
.cdot{position:absolute;width:3.4mm;height:3.4mm;border:.4mm solid var(--gold);border-radius:50%;background:var(--navy)}
.arch{position:absolute;left:50%;transform:translateX(-50%);top:46mm;width:128mm;height:170mm;color:var(--gold)}
.center{position:absolute;left:0;right:0;text-align:center}
.trk{font:700 9pt 'Lato';letter-spacing:.55em;padding-left:.55em;color:var(--goldl)}
.trkc{font:400 10.4pt 'Lato';letter-spacing:.42em;padding-left:.42em;color:#F3EAD6}
.kesar{font:500 82pt/1 'Cormorant';letter-spacing:.075em;padding-left:.075em;color:var(--goldl)}
.tagline{font:italic 500 18pt 'Cormorant';color:#F3EAD6}
.small{font:400 8.4pt 'Lato';color:var(--goldl);letter-spacing:.04em}
"""


def jali(color="#C29A4E"):
    # faint repeating lattice of small diamonds and circles
    return f"""<svg class="jali" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"><defs>
<pattern id="j" width="14mm" height="14mm" patternUnits="userSpaceOnUse">
<path d="M26.5 0 L53 26.5 L26.5 53 L0 26.5Z" transform="scale(1)" fill="none" stroke="{color}" stroke-width="1.1"/>
<circle cx="26.5" cy="26.5" r="6" fill="none" stroke="{color}" stroke-width="1.1"/>
</pattern></defs><rect width="100%" height="100%" fill="url(#j)"/></svg>"""


def lotus(cls="lotus", extra=""):
    return f'<div class="{cls}" style="{extra}">{LOTUS.replace("<svg ", "<svg width=\"100%\" ")}</div>'


def frame():
    c = '<div class="frame"></div><div class="frame2"></div>'
    for x, y in (("6.5mm", "6.5mm"), ("calc(100% - 6.5mm)", "6.5mm"), ("6.5mm", "calc(100% - 6.5mm)"), ("calc(100% - 6.5mm)", "calc(100% - 6.5mm)")):
        c += f'<div class="corner" style="left:{x};top:{y};margin:-2.6mm 0 0 -2.6mm"></div>'
    return c


def medallion(name, d):
    p = os.path.join(BASE, "sq", slug(name) + ".jpg")
    src = f"file://{p}" if os.path.exists(p) else ""
    img = f'<img src="{src}">' if src else '<div style="width:100%;height:100%;border-radius:50%;background:#e6dcc4"></div>'
    dots = ""
    r = d / 2 + 3.0
    for ang in (0, 90, 180, 270):
        import math
        x = d / 2 + r * math.cos(math.radians(ang)) - 1.1
        y = d / 2 + r * math.sin(math.radians(ang)) - 1.1
        dots += f'<div class="dot" style="left:{x:.2f}mm;top:{y:.2f}mm"></div>'
    return f'<div class="med" style="width:{d}mm;height:{d}mm">{img}{dots}</div>'


def text_block(it, show_tag=True, blank_tag=False):
    tag = ""
    if it.get("label"):
        tag = f'<div class="tag">{E(it["label"])}</div>'
    elif blank_tag:
        tag = '<div class="tag blank">.</div>'
    return (f'{tag}<div class="name">{E(it["name"])}</div>'
            f'<div class="rule"><i></i><b></b><i></i></div>'
            f'<div class="desc">{E(it["desc"])}</div>'
            f'<div><span class="price">{E(it["price"])}</span></div>')


def content_page(p, pno):
    items = p["items"]
    n = len(items)
    if n == 4:
        any_tag = any(it.get("label") for it in items)
        cards = ""
        for i, it in enumerate(items):
            row_has_tag = any(items[j].get("label") for j in ((0, 1) if i < 2 else (2, 3)))
            cards += f'<div class="card">{medallion(it["name"], 58)}{text_block(it, blank_tag=row_has_tag)}</div>'
        body = f'<div class="body"><div class="grid">{cards}</div></div>'
    else:
        d = {3: 60, 2: 84, 1: 100}[n]
        rows = ""
        for i, it in enumerate(items):
            rev = " rev" if i % 2 else ""
            if i: rows += '<div class="sep"><i></i><b></b><i></i></div>'
            rows += f'<div class="row{rev}">{medallion(it["name"], d)}<div class="txt">{text_block(it)}</div></div>'
        body = f'<div class="body">{rows}</div>'
    return f"""<div class="page cream">{jali()}{lotus('wm')}{frame()}
<div class="head">{lotus()}<div class="mark">KESAR</div><h1>{E(p['title'])}</h1><div class="sub">{E(p['sub'])}</div></div>
<div class="headrule"></div><div class="headgem"></div>
{body}
<div class="footrule"></div>
<div class="foot">{lotus('fl')}<div class="txt">All prices in thousands of VND.&nbsp;&nbsp;<b>VAT is extra.</b></div><div class="pno">{pno:02d}</div></div>
</div>"""


def cover_frame():
    c = '<div class="cframe"></div><div class="cframe2"></div>'
    for x, y in (("9mm", "9mm"), ("calc(100% - 9mm)", "9mm"), ("9mm", "calc(100% - 9mm)"), ("calc(100% - 9mm)", "calc(100% - 9mm)")):
        c += f'<div class="cdot" style="left:{x};top:{y};margin:-1.7mm 0 0 -1.7mm"></div>'
    return c


ARCH = """<svg class="arch" viewBox="0 0 128 170" fill="none" stroke="currentColor">
<path d="M4 170 V62 C4 30 34 6 64 2 C94 6 124 30 124 62 V170" stroke-width=".45"/>
<path d="M8.5 170 V63 C8.5 33 36 10.5 64 6.5 C92 10.5 119.5 33 119.5 63 V170" stroke-width=".18" opacity=".7"/>
<circle cx="64" cy="2" r="1.4" fill="currentColor" stroke="none"/>
</svg>"""


def cover():
    return f"""<div class="page navy">{jali('#E2C27F')}{cover_frame()}{ARCH}
<div class="center trk" style="top:30mm">THE VEGETARIAN TABLE</div>
<div class="center" style="top:84mm">{lotus('lotus', 'width:62mm;margin:0 auto;color:#E2C27F')}</div>
<div class="center kesar" style="top:118mm">KESAR</div>
<div class="center trkc" style="top:156mm">PURE VEGETARIAN KITCHEN</div>
<div class="center" style="top:170mm"><div style="width:26mm;height:.35mm;background:#C29A4E;margin:0 auto"></div></div>
<div class="center tagline" style="top:180mm">A celebration of India’s culinary heritage</div>
<div class="center trk" style="top:250mm;font-size:8.6pt">MENU&nbsp;&nbsp;/&nbsp;&nbsp;SA PA</div>
<div class="center small" style="top:262mm">VAT is extra.</div>
</div>"""


def back():
    return f"""<div class="page navy">{jali('#E2C27F')}{cover_frame()}{ARCH}
<div class="center trk" style="top:30mm">THE VEGETARIAN TABLE</div>
<div class="center" style="top:84mm">{lotus('lotus', 'width:56mm;margin:0 auto;color:#E2C27F')}</div>
<div class="center kesar" style="top:114mm;font-size:70pt">KESAR</div>
<div class="center trkc" style="top:146mm">PURE VEGETARIAN KITCHEN</div>
<div class="center" style="top:159mm"><div style="width:26mm;height:.35mm;background:#C29A4E;margin:0 auto"></div></div>
<div class="center" style="top:170mm;font:500 15pt 'Cormorant';color:#F3EAD6">07 Hoàng Liên, Sa Pa, Lào Cai, Vietnam</div>
<div class="center" style="top:180mm;font:400 10pt 'Lato';color:#E2C27F;letter-spacing:.05em">kesarsapa@gmail.com</div>
<div class="center trk" style="top:244mm;font-size:7.4pt;letter-spacing:.32em">NORTH INDIAN&nbsp; • &nbsp;SOUTH INDIAN&nbsp; • &nbsp;GUJARATI&nbsp; • &nbsp;RAJASTHANI&nbsp; • &nbsp;JAIN</div>
<div class="center small" style="top:262mm">VAT is extra.</div>
</div>"""


def wrap(body):
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{font_faces()}{CSS}</style></head><body>{body}</body></html>"


def main():
    plan = json.load(open(os.path.join(BASE, "pages_plan.json")))
    pages = [cover()] + [content_page(p, i) for i, p in enumerate(plan, start=2)] + [back()]
    os.makedirs(os.path.join(OUT, "html"), exist_ok=True)
    for i, pg in enumerate(pages, start=1):
        open(os.path.join(OUT, "html", f"p{i:02d}.html"), "w").write(wrap(pg))
    print(len(pages), "pages")


if __name__ == "__main__":
    main()
