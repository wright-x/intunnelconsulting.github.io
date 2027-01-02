import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
B=Path('/home/claude/chaat')
logo='<div class="logo"><span class="a">Indian</span><span class="b">Chaat</span><span class="c">House</span></div>'
def it(name,price,desc,pc): return f'<h3>{name}</h3><p class="d">{desc}</p><p class="pr">{price}K{f"<span>{pc}</span>" if pc else ""}</p>'
def cell(img,name,price,desc,pc,cx,base,w,ty,dx=0):
    return f'<img class="ph" src="w4/{img}.png" style="left:{cx-w/2+dx}mm;bottom:{297-base}mm;width:{w}mm"><div class="it" style="left:{cx-44}mm;top:{ty}mm;width:88mm">{it(name,price,desc,pc)}</div>'
foot='''<div class="ft"><div><img src="w4/lotus.png"><b>KESAR</b><i>100% Pure Vegetarian</i></div><div><img src="w4/lotus.png"><b>INDIAN KITCHEN</b><i>Indian Cuisine</i></div><div><img src="w4/olive.png"><b>LEVANT</b><i>Arabic &amp; Mediterranean<br>Halal Kitchen</i></div></div><div class="note">VAT is extra. 3% extra charge on credit card payments.</div>'''
p1=logo+cell('samosa','Samosa',90,'Crisp pastry, spiced potato filling','2 pcs',58,113,58,110.5)\
 +cell('breadpakora','Bread Pakora',80,'Potato-stuffed, fried in gram batter','1 pc, cut in 2',152,113.5,55,110.5)\
 +cell('fries','French Fries',70,'Tossed in chaat masala','',58,173.5,44,171,1)\
 +cell('maggi','Masala Maggi',100,'Spicy street-style noodles','',152,174,53,171)\
 +'<img class="ph" src="w4/bhajiya.png" style="left:28mm;bottom:50mm;width:76mm"><div class="it big" style="left:108mm;top:205mm;width:84mm;text-align:left">'+it('Mix Bhajiya',100,'Onion, potato and chilli fritters','')+'</div>'+foot
def drink(img,name,price,x,h,tx): return f'<img class="ph" src="w4/{img}.png" style="left:{x}mm;bottom:51mm;height:{h}mm"><div class="it" style="left:{tx}mm;bottom:60mm;text-align:left"><h3 style="font-size:16pt">{name}</h3><p class="pr">{price}K</p></div>'
p2=logo+cell('vegmomo','Veg Momos',100,'Steamed, with red chilli chutney','6 pcs',58,113,56,110.5)\
 +cell('paneermomo','Paneer Momos',120,'Soft paneer filling','6 pcs',152,113,66,110.5)\
 +cell('idli','Idli Sambhar',100,'With hot sambhar and coconut chutney','',58,174,59,171)\
 +cell('sandwich','Veg Grilled Sandwich',120,'Green chutney, loaded with veg','',152,173.5,53,171,2)\
 +'<div class="rule"><span>Drinks</span></div>'+drink('chai','Masala Chai',50,15,28,55.5)+drink('cola','Cold Drink',30,99,36,120.5)+drink('water','Water',20,158,37,173.5)+foot
css='''
@font-face{font-family:Shri;src:url(node_modules/@fontsource/shrikhand/files/shrikhand-latin-400-normal.woff2)}
@font-face{font-family:Cas;src:url(node_modules/@fontsource/libre-caslon-text/files/libre-caslon-text-latin-700-normal.woff2)}
@font-face{font-family:Bric;src:url(node_modules/@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2);font-weight:200 800}
@page{size:210mm 297mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}
body{width:210mm;color:#FFF3DC;-webkit-print-color-adjust:exact;--sh:#240510}
.pg{position:relative;width:210mm;height:297mm;overflow:hidden;background:#4A0F1E url(w4/bg.jpg) 0 0/210mm 297mm no-repeat;page-break-after:always}.pg:last-child{page-break-after:auto}
.ph,.it{position:absolute}.it{text-align:center}
h3{font:400 18pt/1.05 Shri;color:#FFF3DC;white-space:nowrap}.d{font:500 10.5pt/1.25 Bric;margin-top:.5mm;color:#FFE3C2}
.pr{font:400 22pt/1 Shri;color:#FFB81C;margin-top:.9mm}.pr span{font:700 10.5pt/1 Bric;color:#FFF3DC;margin-left:2mm}
.big h3{font-size:27pt}.big .d{font-size:13pt;margin-top:1mm}.big .pr{font-size:33pt;margin-top:2mm}
.logo{position:absolute;left:50%;top:36.5mm;width:110mm;height:42mm;margin-left:-55mm;font-family:Shri;transform:rotate(-4deg)}
.logo span{position:absolute;white-space:nowrap;line-height:1}
.logo .a,.logo .c{font-size:25pt;color:#FFF3DC;text-shadow:.3mm .3mm 0 var(--sh),.6mm .6mm 0 var(--sh),.9mm .9mm 0 var(--sh)}
.logo .b{font-size:70pt;color:#FFB81C;text-shadow:.45mm .45mm 0 var(--sh),.9mm .9mm 0 var(--sh),1.35mm 1.35mm 0 var(--sh),1.8mm 1.8mm 0 var(--sh)}
.logo .a{left:21mm;top:0}.logo .b{left:16mm;top:6mm}.logo .c{left:57mm;top:28.5mm}
.rule{position:absolute;left:18mm;right:18mm;top:196mm;display:flex;align-items:center;gap:5mm;font:400 20pt/1 Shri;color:#FFB81C}.rule:before,.rule:after{content:"";flex:1;height:.3mm;background:#D9A94E}
.ft{position:absolute;left:33mm;right:33mm;top:250.5mm;height:25mm;display:grid;grid-template-columns:1fr 1.1fr 1fr}.ft>div{text-align:center}.ft>div+div{border-left:.25mm solid #B98A3E}
.ft img{display:block;height:7mm;margin:0 auto 1.4mm}.ft b{display:block;font:700 12.5pt/1 Cas;letter-spacing:.04em;color:#F2C568;white-space:nowrap}.ft i{display:block;font:600 8.5pt/1.25 Bric;margin-top:1.3mm;color:#FFF3DC}
.note{position:absolute;left:0;right:0;top:279.5mm;text-align:center;font:600 9.5pt/1 Bric;color:#FFF3DC}
'''
(B/'menu.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Indian Chaat House Menu</title><style>{css}</style><body><div class="pg">{p1}</div><div class="pg">{p2}</div></body></html>')
async def go():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=await b.new_page(); await g.goto(f'file://{B}/menu.html'); await g.evaluate('document.fonts.ready')
        await g.pdf(path=str(B/'Indian_Chaat_House_Menu.pdf'),prefer_css_page_size=True,print_background=True); await b.close()
asyncio.run(go())
