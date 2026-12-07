import json

items = json.load(open("/home/user/intunnelconsulting.github.io/levant-menu-photography/items.json", encoding="utf-8"))
by_cat = {}
for it in items:
    by_cat.setdefault(it["category"], []).append(it)

spirit_60ml = {
    'Johnnie Walker Red Label': 269, 'Johnnie Walker Black Label': 299,
    'Jameson': 269, "Jack Daniel's": 299, 'Glenfiddich': 359,
    'Bombay Sapphire': 269, 'Jose Cuervo Gold': 269,
    'Bacardi': 249, 'Captain Morgan': 249,
    'Smirnoff': 229, 'Absolut': 249, 'Grey Goose': 359,
}

# ---------- Line-art SVG illustrations (minimalist single-stroke style) ----------

def svg(inner, vb="0 0 220 150", w=220, h=150):
    return (f'<svg class="lineart" viewBox="{vb}" width="{w}" height="{h}" '
            f'fill="none" stroke="currentColor" stroke-width="1.4" '
            f'stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')

ART_MEZZE_BOWL = svg('''
<ellipse cx="110" cy="95" rx="78" ry="22"/>
<path d="M32,95 C32,118 70,134 110,134 C150,134 188,118 188,95"/>
<path d="M45,92 C45,80 72,70 110,70 C148,70 175,80 175,92"/>
<path d="M60,86 Q75,78 90,86"/>
<path d="M95,82 Q110,72 125,82"/>
<path d="M130,86 Q145,80 158,88"/>
<g>
  <path d="M100,40 C104,52 96,58 100,66"/>
  <path d="M108,36 C113,50 103,58 108,68"/>
  <path d="M94,46 C90,40 92,32 98,28"/>
  <path d="M112,44 C117,38 117,30 112,24"/>
</g>
<circle cx="55" cy="98" r="2.2" fill="currentColor" stroke="none"/>
<circle cx="150" cy="100" r="2.2" fill="currentColor" stroke="none"/>
<circle cx="80" cy="104" r="2" fill="currentColor" stroke="none"/>
''')

ART_BREAD_BASKET = svg('''
<path d="M38,80 Q110,58 182,80 L170,120 Q110,136 50,120 Z"/>
<path d="M50,88 L60,118 M66,84 L74,122 M84,81 L90,126 M110,79 L110,128 M136,81 L130,126 M154,84 L146,122 M170,88 L160,118"/>
<ellipse cx="90" cy="62" rx="34" ry="13"/>
<ellipse cx="128" cy="58" rx="30" ry="12"/>
<path d="M60,58 Q90,46 120,56" />
<path d="M100,52 Q128,42 158,54" />
''')

ART_SALAD_BOWL = svg('''
<path d="M30,86 C30,112 66,130 110,130 C154,130 190,112 190,86"/>
<ellipse cx="110" cy="86" rx="80" ry="20"/>
<path d="M70,78 q6,-18 -4,-30" />
<path d="M82,74 q10,-20 2,-34" />
<path d="M98,72 q2,-22 -8,-32" />
<path d="M118,72 q0,-22 10,-32" />
<path d="M134,74 q-6,-18 6,-30" />
<path d="M148,80 q-10,-14 0,-26" />
<circle cx="92" cy="90" r="3" fill="currentColor" stroke="none"/>
<circle cx="120" cy="94" r="3" fill="currentColor" stroke="none"/>
<circle cx="106" cy="100" r="2.4" fill="currentColor" stroke="none"/>
<circle cx="140" cy="88" r="2.4" fill="currentColor" stroke="none"/>
''')

ART_HUMMUS_SWIRL = svg('''
<ellipse cx="110" cy="92" rx="78" ry="24"/>
<path d="M34,92 C34,116 68,132 110,132 C152,132 186,116 186,92"/>
<path d="M60,88 C80,78 140,78 160,88 C150,98 150,104 160,112"/>
<path d="M70,98 Q110,86 150,100"/>
<circle cx="150" cy="78" r="2" fill="currentColor" stroke="none"/>
<circle cx="130" cy="72" r="2" fill="currentColor" stroke="none"/>
<path d="M170,60 l10,16 M186,58 l4,18 M196,66 l-8,14" />
''')

ART_WRAP = svg('''
<path d="M50,30 C40,30 34,40 38,52 L110,130 C118,138 130,136 134,126 L150,40 C152,30 144,22 134,24 Z"/>
<path d="M56,46 L128,114" stroke-dasharray="1,9"/>
<path d="M66,36 L140,108" stroke-dasharray="1,9"/>
<path d="M44,54 Q90,66 128,116"/>
<circle cx="80" cy="76" r="2.4" fill="currentColor" stroke="none"/>
<circle cx="96" cy="92" r="2.4" fill="currentColor" stroke="none"/>
<circle cx="66" cy="62" r="2" fill="currentColor" stroke="none"/>
''')

ART_TAGINE = svg('''
<path d="M50,110 C50,122 76,130 110,130 C144,130 170,122 170,110"/>
<path d="M44,110 L176,110"/>
<path d="M60,110 C60,92 80,86 110,86 C140,86 160,92 160,110"/>
<path d="M78,86 C78,52 96,30 110,30 C124,30 110,52 122,70 C130,80 150,78 150,60"/>
<circle cx="150" cy="58" r="4"/>
<path d="M70,98 q40,-14 80,0"/>
''')

ART_SKEWERS = svg('''
<path d="M20,40 L150,120"/>
<path d="M30,34 L160,114"/>
<path d="M40,28 L170,108"/>
<g>
  <rect x="55" y="48" width="18" height="18" rx="3" transform="rotate(32 64 57)"/>
  <rect x="80" y="62" width="18" height="18" rx="3" transform="rotate(32 89 71)"/>
  <rect x="105" y="76" width="18" height="18" rx="3" transform="rotate(32 114 85)"/>
</g>
<g transform="translate(14,-6)">
  <rect x="70" y="60" width="16" height="16" rx="7" transform="rotate(32 78 68)"/>
  <rect x="95" y="74" width="16" height="16" rx="7" transform="rotate(32 103 82)"/>
</g>
<path d="M150,120 l14,8 M160,114 l14,8 M170,108 l14,8"/>
''')

ART_RICE_PLATTER = svg('''
<ellipse cx="110" cy="100" rx="92" ry="26"/>
<ellipse cx="110" cy="96" rx="68" ry="18"/>
<path d="M70,90 q40,-10 80,0"/>
<g fill="currentColor" stroke="none">
<circle cx="80" cy="92" r="1.6"/><circle cx="92" cy="98" r="1.6"/><circle cx="104" cy="90" r="1.6"/>
<circle cx="116" cy="97" r="1.6"/><circle cx="128" cy="91" r="1.6"/><circle cx="140" cy="97" r="1.6"/>
<circle cx="98" cy="104" r="1.6"/><circle cx="122" cy="104" r="1.6"/>
</g>
<path d="M100,78 q4,-14 -4,-24"/>
<path d="M112,76 q-2,-16 8,-24"/>
<path d="M60,88 l-10,-18 M160,88 l10,-18"/>
''')

ART_BIRYANI_POT = svg('''
<path d="M46,96 C46,120 74,134 110,134 C146,134 174,120 174,96 L164,70 L56,70 Z"/>
<ellipse cx="110" cy="70" rx="54" ry="14"/>
<ellipse cx="110" cy="56" rx="46" ry="12" transform="rotate(-6 110 56)"/>
<path d="M150,48 Q160,40 168,46"/>
<circle cx="150" cy="46" r="3"/>
<path d="M30,86 L46,96 M190,86 L174,96"/>
<path d="M90,34 q4,-10 -2,-18 M106,30 q4,-12 -4,-20 M122,34 q6,-10 0,-18"/>
''')

ART_TEAPOT = svg('''
<path d="M50,70 C50,50 70,38 94,38 C118,38 136,50 136,70 L132,98 C132,108 114,116 94,116 C74,116 56,108 56,98 Z"/>
<path d="M30,58 C10,58 8,86 32,84"/>
<path d="M136,62 L170,50"/>
<ellipse cx="94" cy="38" rx="20" ry="7"/>
<circle cx="94" cy="30" r="4"/>
<path d="M150,40 q6,10 0,18 M150,40 q-6,10 0,18" opacity="0.001"/>
<g transform="translate(150,78)">
  <path d="M0,0 h26 l-4,34 h-18 Z"/>
  <path d="M-4,0 h34"/>
</g>
<g transform="translate(182,86)">
  <path d="M0,0 h22 l-3,28 h-16 Z"/>
  <path d="M-3,0 h28"/>
</g>
''', vb="0 0 220 140", h=140)

ART_WINE = svg('''
<path d="M70,20 C70,46 60,56 60,76 C60,96 82,104 82,104 L82,130"/>
<path d="M94,20 C94,46 104,56 104,76 C104,96 82,104 82,104"/>
<path d="M60,112 h44"/>
<path d="M66,20 h22"/>
<g transform="translate(118,10)">
  <path d="M10,0 h14 v18 l6,8 v88 c0,8 -8,12 -17,12 c-9,0 -17,-4 -17,-12 V26 l6,-8 Z"/>
  <path d="M10,0 h14"/>
  <path d="M7,40 h20"/>
</g>
''', vb="0 0 170 150", w=170)

ART_OLIVE = svg('''
<path d="M20,80 C70,40 150,40 196,20"/>
<ellipse cx="60" cy="56" rx="16" ry="8" transform="rotate(-28 60 56)"/>
<ellipse cx="92" cy="44" rx="16" ry="8" transform="rotate(-24 92 44)"/>
<ellipse cx="128" cy="34" rx="15" ry="7.5" transform="rotate(-20 128 34)"/>
<ellipse cx="80" cy="78" rx="9" ry="12" transform="rotate(10 80 78)"/>
<ellipse cx="100" cy="86" rx="9" ry="12" transform="rotate(14 100 86)"/>
<ellipse cx="118" cy="92" rx="9" ry="12" transform="rotate(10 118 92)"/>
''', vb="0 0 210 110", h=110)

ICON_LEAF = '''<svg viewBox="0 0 48 48" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M14,34 C14,16 30,10 38,10 C38,22 30,38 14,34 Z"/><path d="M14,34 C18,26 24,18 36,12"/></svg>'''
ICON_PLATTER = '''<svg viewBox="0 0 48 48" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M24,6 C24,6 14,16 14,28 C14,36 18,40 24,40 C30,40 34,36 34,28 C34,16 24,6 24,6 Z"/><path d="M24,10 L24,38"/><path d="M18,18 Q24,22 24,28"/><path d="M30,18 Q24,22 24,28"/></svg>'''
ICON_HEART = '''<svg viewBox="0 0 48 48" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M24,38 C10,28 6,18 13,12 C18,8 24,10 24,16 C24,10 30,8 35,12 C42,18 38,28 24,38 Z"/></svg>'''
ICON_STAR = '''<svg viewBox="0 0 48 48" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M24,8 L28,20 L40,20 L30,28 L34,40 L24,32 L14,40 L18,28 L8,20 L20,20 Z"/></svg>'''

ORNAMENT = '''
<svg class="ornament" viewBox="0 0 220 56" width="150" height="38" fill="none" stroke="currentColor" stroke-width="1.1">
  <path d="M10,28 C40,28 46,14 70,14 C88,14 88,28 70,28" />
  <path d="M210,28 C180,28 174,14 150,14 C132,14 132,28 150,28" />
  <path d="M70,28 L150,28" />
  <ellipse cx="86" cy="22" rx="7" ry="3.6" transform="rotate(-18 86 22)"/>
  <ellipse cx="100" cy="17" rx="7" ry="3.6" transform="rotate(-10 100 17)"/>
  <ellipse cx="120" cy="17" rx="7" ry="3.6" transform="rotate(10 120 17)"/>
  <ellipse cx="134" cy="22" rx="7" ry="3.6" transform="rotate(18 134 22)"/>
  <ellipse cx="103" cy="34" rx="4.4" ry="6" transform="rotate(8 103 34)"/>
  <ellipse cx="117" cy="34" rx="4.4" ry="6" transform="rotate(-8 117 34)"/>
</svg>
'''

CSS = '''
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Amiri:wght@400;700&family=Noto+Serif:ital,wght@0,400;0,600;1,400&display=swap');
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family:'EB Garamond', 'Noto Serif', serif; color:#1c1b19; -webkit-font-smoothing:antialiased; }
.page { width:210mm; height:297mm; padding:16mm 17mm 14mm 17mm; position:relative; page-break-after:always; overflow:hidden; }
.page:last-child{ page-break-after:auto; }

.header { text-align:center; margin-bottom:2mm; color:#1c1b19; }
.header .ornament { color:#8a6d3b; margin:0 auto 2mm auto; display:block; }
.brand { font-family:'Playfair Display', serif; font-weight:700; font-size:28px; letter-spacing:5px; margin:0; }
.brand-rule { display:flex; align-items:center; justify-content:center; gap:10px; margin:4px 0 2px 0; }
.brand-rule .line { width:34px; height:1px; background:#8a6d3b; }
.brand-rule span { font-size:10.5px; letter-spacing:4px; color:#8a6d3b; font-family:'EB Garamond'; }
.tagline { font-size:9.5px; letter-spacing:3px; color:#6b6358; text-transform:uppercase; margin:0 0 3mm 0; }
.section-label { font-size:9px; letter-spacing:4px; color:#8a6d3b; text-transform:uppercase; border-top:1px solid #d8cfb8; border-bottom:1px solid #d8cfb8; padding:2px 0; margin-bottom:6mm; }

.footer { position:absolute; bottom:10mm; left:17mm; right:17mm; border-top:1px solid #d8cfb8; padding-top:3mm; display:flex; justify-content:space-between; font-size:9px; color:#776f62; letter-spacing:0.3px; }
.footer .pageno { font-variant-numeric:tabular-nums; }

.columns { display:flex; gap:14mm; margin-top:1mm; max-height:206mm; overflow:hidden; }
.col { flex:1; min-width:0; }

h2.cat { font-family:'Playfair Display', serif; font-weight:600; font-size:17px; letter-spacing:0.5px; margin:0 0 2mm 0; color:#1c1b19; }
h2.cat.second { margin-top:9mm; }
.rule { border:none; border-top:1px solid #c9bfa0; margin:0 0 4mm 0; }

.item { margin-bottom:4.2mm; }
.item-row { display:flex; justify-content:space-between; align-items:baseline; gap:8px; }
.item-name { font-size:13.5px; font-weight:600; color:#1c1b19; }
.item-name .veg { font-size:9px; color:#4f7a4a; font-weight:500; margin-left:3px; }
.item-ar { font-family:'Amiri', serif; font-size:13.5px; color:#1c1b19; direction:rtl; white-space:nowrap; }
.item-price { font-size:13px; font-weight:600; color:#8a6d3b; white-space:nowrap; font-variant-numeric:tabular-nums; }
.item-desc { font-size:10.5px; color:#6b6358; font-style:italic; margin-top:0.5px; line-height:1.35; }

.lineart-wrap { margin-top:7mm; display:flex; justify-content:center; opacity:0.88; }
.lineart { color:#8a6d3b; }

.cover .ornament-big { color:#8a6d3b; margin:0 auto 4mm auto; display:block; }
.cover .brand { font-size:40px; letter-spacing:8px; }
.cover .tagline { font-size:11px; letter-spacing:4px; margin-bottom:10mm; }
.cover .welcome-label { text-align:center; font-size:10px; letter-spacing:5px; color:#8a6d3b; margin-bottom:10mm; }
.cover h1 { text-align:center; font-family:'Playfair Display', serif; font-style:italic; font-weight:500; font-size:46px; margin:0 0 6mm 0; }
.cover .quote-rule { width:60px; height:1px; background:#c9bfa0; margin:0 auto 8mm auto; }
.cover .lede { text-align:center; font-family:'Playfair Display', serif; font-size:24px; line-height:1.4; margin:0 0 10mm 0; color:#1c1b19; }
.cover .welcome-text { text-align:center; font-size:13.5px; line-height:1.9; color:#3a362f; max-width:130mm; margin:0 auto 10mm auto; }
.cover .welcome-text b { font-weight:600; }
.icon-row { display:flex; justify-content:center; gap:14mm; margin:8mm 0 12mm 0; }
.icon-item { text-align:center; width:34mm; }
.icon-item .icon { color:#8a6d3b; display:flex; justify-content:center; margin-bottom:2mm; }
.icon-item .icon svg { width:30px; height:30px; }
.icon-item .label { font-size:8.5px; letter-spacing:1.5px; text-transform:uppercase; color:#4a4539; line-height:1.4; }
.icon-divider { width:1px; background:#d8cfb8; }
.cover .closing { text-align:center; font-family:'Playfair Display', serif; font-size:19px; font-style:italic; margin:auto 0 8mm 0; color:#1c1b19; }
.cover .contact { text-align:center; font-size:10.5px; color:#4a4539; line-height:1.8; }
.cover .contact .addr { letter-spacing:0.3px; }

.spirits-note { font-size:10px; color:#776f62; font-style:italic; margin-top:-2mm; margin-bottom:4mm; }
'''

def header(label):
    return f'''<div class="header">
      {ORNAMENT}
      <div class="brand">LEVANT</div>
      <div class="brand-rule"><span class="line"></span><span>ARABIC &amp; MEDITERRANEAN KITCHEN</span><span class="line"></span></div>
      <div class="tagline">{label}</div>
      <div class="section-label">FULL MENU</div>
    </div>'''

def footer(pageno, total):
    return f'''<div class="footer">
      <span>Prices in VND. VAT and service charge extra.<br>Credit card payments: 3% extra.</span>
      <span class="pageno">{pageno} / {total}</span>
    </div>'''

def item_html(it, show_ar=True, price_override=None, show_desc=True):
    veg = ' <span class="veg">(V)</span>' if it.get("veg") else ""
    price = price_override if price_override else f"{it['price_k']}K"
    desc = it.get("description", "") if show_desc else ""
    desc_html = f'<div class="item-desc">{desc}</div>' if desc else ''
    return f'''<div class="item">
      <div class="item-row">
        <span class="item-name">{it["name"]}{veg}</span>
        <span class="item-price">{price}</span>
      </div>
      <div class="item-row">
        <span class="item-ar">{it["name_ar"]}</span>
      </div>
      {desc_html}
    </div>'''

def category_block(title, cat_key, second=False, exclude=None, price_overrides=None):
    exclude = exclude or set()
    price_overrides = price_overrides or {}
    cls = "cat second" if second else "cat"
    out = [f'<h2 class="{cls}">{title}</h2><hr class="rule">']
    for it in by_cat.get(cat_key, []):
        if it["name"] in exclude:
            continue
        out.append(item_html(it, price_override=price_overrides.get(it["name"])))
    return "".join(out)

def menu_page(label, left_html, right_html, lineart_left, lineart_right,
              pageno, total, left_count=0, right_count=0):
    art_left = f'<div class="lineart-wrap">{lineart_left}</div>' if (lineart_left and left_count <= 7) else ''
    art_right = f'<div class="lineart-wrap">{lineart_right}</div>' if (lineart_right and right_count <= 7) else ''
    return f'''<div class="page">
      {header(label)}
      <div class="columns">
        <div class="col">
          {left_html}
          {art_left}
        </div>
        <div class="col">
          {right_html}
          {art_right}
        </div>
      </div>
      {footer(pageno, total)}
    </div>'''

TOTAL_PAGES = 8

# ---------------- Cover page ----------------
cover = f'''<div class="page cover">
  {ORNAMENT.replace('class="ornament"', 'class="ornament-big"').replace('width="150" height="40"', 'width="200" height="54"')}
  <div class="brand">LEVANT</div>
  <div class="brand-rule"><span class="line"></span><span>ARABIC &amp; MEDITERRANEAN KITCHEN</span><span class="line"></span></div>
  <div class="tagline" style="margin-bottom:10mm;">Sa Pa</div>
  <div class="welcome-label">W E L C O M E</div>
  <h1>Marhaba!</h1>
  <div class="quote-rule"></div>
  <div class="lede">Good food is best<br>shared with good company.</div>
  <div class="welcome-text">
    Welcome to <b>Levant, Sa Pa</b>.<br><br>
    From smoky charcoal grills to slow-simmered stews, fragrant Arabic rice
    to fresh mezze &mdash; every dish is prepared the way it has been for
    generations across the Levant and the Mediterranean coast.<br><br>
    Join us for a quick bite, or a long meal with family and friends.
  </div>
  <div class="icon-row">
    <div class="icon-item"><div class="icon">{ICON_LEAF}</div><div class="label">Fresh<br>Ingredients</div></div>
    <div class="icon-divider"></div>
    <div class="icon-item"><div class="icon">{ICON_PLATTER}</div><div class="label">Authentic<br>Arabic Flavours</div></div>
    <div class="icon-divider"></div>
    <div class="icon-item"><div class="icon">{ICON_HEART}</div><div class="label">Warm<br>Hospitality</div></div>
    <div class="icon-divider"></div>
    <div class="icon-item"><div class="icon">{ICON_STAR}</div><div class="label">Mediterranean<br>Experience</div></div>
  </div>
  <div class="closing">Come hungry. Leave happy.</div>
  <div class="contact">
    <div class="addr">74b &#272;. Th&#7841;ch S&#417;n, Sa Pa, L&#224;o Cai 330000</div>
    <div>0353 225 557</div>
  </div>
  {footer(1, TOTAL_PAGES)}
</div>'''

# ---------------- Page 2: Soups & Starters | Sides, Bread & Dessert ----------------
left = category_block("Soups &amp; Starters", "SOUPS")
right = category_block("Sides, Bread &amp; Dessert", "SIDES")
page2 = menu_page("FOOD MENU", left, right, ART_MEZZE_BOWL, ART_BREAD_BASKET, 2, TOTAL_PAGES, len(by_cat["SOUPS"]), len(by_cat["SIDES"]))

# ---------------- Page 3: Fresh Salads | Dips & Mezze ----------------
left = category_block("Fresh Salads", "SALADS")
right = category_block("Dips &amp; Mezze", "DIPS")
page3 = menu_page("FOOD MENU", left, right, ART_SALAD_BOWL, ART_HUMMUS_SWIRL, 3, TOTAL_PAGES, len(by_cat["SALADS"]), len(by_cat["DIPS"]))

# ---------------- Page 4: Shawarma & Wraps | Biryani & Other Rice ----------------
left = category_block("Shawarma &amp; Wraps", "WRAPS")
right = category_block("Biryani &amp; Other Rice", "BIRYANI")
page4 = menu_page("FOOD MENU", left, right, ART_WRAP, ART_BIRYANI_POT, 4, TOTAL_PAGES,
                   len(by_cat["WRAPS"]), len(by_cat["BIRYANI"]))

# ---------------- Page 5: All-Day Favourites (split across both columns) ----------------
fav = by_cat["FAVOURITES"]
half = (len(fav) + 1) // 2
left = '<h2 class="cat">All-Day Favourites</h2><hr class="rule">' + "".join(item_html(it) for it in fav[:half])
right = '<h2 class="cat">&nbsp;</h2><hr class="rule" style="visibility:hidden;">' + "".join(item_html(it) for it in fav[half:])
page5 = menu_page("FOOD MENU", left, right, ART_TAGINE, None, 5, TOTAL_PAGES, half, len(fav) - half)

# ---------------- Page 6: Charcoal Grill | Signature Arabic Rice ----------------
left = category_block("Charcoal Grill &amp; Mediterranean", "GRILL")
right = category_block("Signature Arabic Rice", "RICE")
page6 = menu_page("FOOD MENU", left, right, ART_SKEWERS, ART_RICE_PLATTER, 6, TOTAL_PAGES, len(by_cat["GRILL"]), len(by_cat["RICE"]))

# ---------------- Page 7: Drinks (split across both columns) ----------------
drinks = by_cat["DRINKS"]
half = (len(drinks) + 1) // 2
left = '<h2 class="cat">Drinks</h2><hr class="rule">' + "".join(item_html(it) for it in drinks[:half])
right = '<h2 class="cat">&nbsp;</h2><hr class="rule" style="visibility:hidden;">' + "".join(item_html(it) for it in drinks[half:])
page7 = menu_page("DRINKS MENU", left, right, ART_TEAPOT, None, 7, TOTAL_PAGES, half, len(drinks) - half)

# ---------------- Page 8: Spirits, Wines & Beers ----------------
spirit_overrides = {name: f"30ml {it['price_k']}K / 60ml {spirit_60ml[name]}K"
                     for it in by_cat["SPIRITS"] for name in [it["name"]] if name in spirit_60ml}
vodka_names = {"Smirnoff", "Absolut", "Grey Goose"}
left_spirit_items = [it for it in by_cat["SPIRITS"]
                      if it["name"] not in vodka_names | {"White Wine", "Red Wine", "Saigon Beer", "Corona", "Heineken", "Tiger"}]
vodka_items = [it for it in by_cat["SPIRITS"] if it["name"] in vodka_names]
left = '<h2 class="cat">Spirits</h2><hr class="rule">'
left += "".join(item_html(it, price_override=spirit_overrides.get(it["name"]), show_desc=False) for it in left_spirit_items)
right_items = [it for it in by_cat["SPIRITS"] if it["name"] in {"White Wine", "Red Wine"}]
beer_items = [it for it in by_cat["SPIRITS"] if it["name"] in {"Saigon Beer", "Corona", "Heineken", "Tiger"}]
right = '<h2 class="cat">Vodka</h2><hr class="rule">'
right += "".join(item_html(it, price_override=spirit_overrides.get(it["name"]), show_desc=False) for it in vodka_items)
right += '<h2 class="cat second">Wines</h2><hr class="rule">'
right += "".join(item_html(it, show_desc=False) for it in right_items)
right += '<h2 class="cat second">Beers</h2><hr class="rule">'
right += "".join(item_html(it, show_desc=False) for it in beer_items)
right += '<div class="spirits-note">All spirits served as 30ml or 60ml pours.</div>'
page8 = menu_page("SPIRITS, WINES &amp; BEERS", left, right, ART_WINE, ART_OLIVE, 8, TOTAL_PAGES, 9, 9)

html = f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
{cover}{page2}{page3}{page4}{page5}{page6}{page7}{page8}
</body></html>'''

with open("/tmp/levant_designer_menu.html", "w", encoding="utf-8") as f:
    f.write(html)
print("written", len(html), "bytes")
