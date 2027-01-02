import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
B=Path('/home/claude/chaat')
KUL='''<g id="k"><path d="M-3.2-8.2C-6.2-11 -.6-13 -3-16.6M1.6-8.2C-1.4-11.4 4.4-13.6 1.8-17.6" fill="none" stroke="url(#g)" stroke-width="1.7" stroke-linecap="round"/><path d="M-7.6-5.6H7.6L7-2H6.4L4.7 7.2Q4.5 8.2 3.5 8.2H-3.5Q-4.5 8.2-4.7 7.2L-6.4-2H-7Z" fill="#C8581F" stroke="url(#g)" stroke-width=".7" stroke-linejoin="round"/><ellipse cx="0" cy="-5.6" rx="7.6" ry="1.7" fill="#E9A45C" stroke="url(#g)" stroke-width=".7"/><path d="M-3.9 0L-3 6M-1.3 .2L-1 6.2M1.3 .2L1 6.2M3.9 0L3 6" stroke="#8F3A10" stroke-width=".8" stroke-linecap="round"/></g>'''
MT='''<g fill="none" stroke="url(#g)" stroke-width=".5" stroke-linecap="round" stroke-linejoin="round"><path d="M0 9L7 1.5L10 4.4L14-2L21 6L24 3.6L30 9"/><path d="M14-2L13 2L15.4 4M7 1.5L7.4 4.4"/><path d="M-1 11.4Q8 8.6 16 11T32 11M1 13.8Q10 11 17 13.4T30 13.4M4 16Q12 13.8 18 15.8T27 15.6"/></g>'''
def awning():
    n=14;w=210/n;y=47;d=f'M0 0H210V{y}'+''.join(f'Q{210-(i+.5)*w:.2f} {y+7.5} {210-(i+1)*w:.2f} {y}' for i in range(n))+'Z'
    e=f'M210 {y}'+''.join(f'Q{210-(i+.5)*w:.2f} {y+7.5} {210-(i+1)*w:.2f} {y}' for i in range(n))
    folds=''.join(f'<path d="M{i*w:.2f} 0V{y}" stroke="#031f16" stroke-opacity=".28" stroke-width=".35"/>' for i in range(1,n))
    return f'''<svg class="aw" viewBox="0 0 210 56"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FCE7A6"/><stop offset=".5" stop-color="#E8B653"/><stop offset="1" stop-color="#C98B2E"/></linearGradient><linearGradient id="gt" gradientUnits="userSpaceOnUse" x1="0" y1="26" x2="0" y2="36.4"><stop offset="0" stop-color="#FDEBB2"/><stop offset=".55" stop-color="#EBBB5B"/><stop offset="1" stop-color="#CE9134"/></linearGradient><linearGradient id="aw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B4A36"/><stop offset="1" stop-color="#063324"/></linearGradient></defs>
<path d="{d}" fill="#14040A" opacity=".45" transform="translate(0 1.8)"/><path d="{d}" fill="url(#aw)"/>{folds}<path d="{e}" fill="none" stroke="#E8B653" stroke-width="1"/>
<g transform="translate(105 16.6) scale(.8)">{KUL.replace(' id="k"','')}</g>
<g transform="translate(40 7.4) scale(.9)">{MT}</g><g transform="translate(170 7.4) scale(-.9 .9)">{MT}</g>
<text x="105" y="37" text-anchor="middle" class="lgs">INDIAN CHAAT HOUSE</text><text x="105" y="36.4" text-anchor="middle" class="lg">INDIAN CHAAT HOUSE</text>
<text x="105" y="44.2" text-anchor="middle" class="lt">CHAI &#8226; SAMOSAS &#8226; MAGGI &#8226; MOMOS</text></svg>'''
def cell(img,name,price,desc,pc,cx,top,w,ty,dx=0):
    return f'''<img class="ph" src="web/{img}.png" style="left:{cx-w/2+dx}mm;top:{top}mm;width:{w}mm"><div class="it" style="left:{cx-46}mm;top:{ty}mm;width:92mm"><h3>{name}</h3><p class="d">{desc}</p><p class="pr">{price}K{f'<span>{pc}</span>' if pc else ''}</p></div>'''
def glow(x,y,r,o=.34): return f'<div class="gl" style="left:{x-r}mm;top:{y-r}mm;width:{2*r}mm;height:{2*r}mm;background:radial-gradient(closest-side,rgba(226,132,52,{o}),rgba(226,132,52,{o*.45}) 50%,rgba(226,132,52,0))"></div>'
foot='''<div class="note">VAT is extra. 3% extra charge on credit card payments.</div>
<div class="wood"><div class="steel"></div><div class="plq"><p>3 RESTAURANTS IN SA PA</p><div class="pn"><div style="background:#10244A"><img src="web/g_kesar.png" style="height:14mm"><i>Pure Vegetarian</i></div><div style="background:#4E0D1C"><img src="web/g_ik.png" style="height:13mm"><i>Indian Cuisine</i></div><div style="background:#07351F"><img src="web/g_levant.png" style="height:19mm"></div></div></div></div>'''
p1=glow(54,82,52)+glow(156,82,52)+glow(54,146,50)+glow(156,146,50)+glow(66,212,58)+awning()\
 +cell('samosa','Samosa',90,'Crisp pastry, spiced potato filling','2 pcs',54,56,58,101.5)\
 +cell('breadpakora','Bread Pakora',80,'Potato-stuffed, fried in gram batter','1 pc',156,57.5,59,101.5)\
 +cell('fries','French Fries',70,'Tossed in chaat masala','',54,123.5,55,167.5,1)\
 +cell('maggi','Masala Maggi',100,'Spicy street-style noodles','',156,122.3,45,167.5,1)\
 +'<img class="ph" src="web/bhajiya.png" style="left:22mm;top:189.5mm;width:78mm"><div class="it big" style="left:108mm;top:202mm;width:92mm;text-align:left"><h3>Mix Bhajiya</h3><p class="d">Onion, potato and chilli fritters</p><p class="pr">100K</p></div>'+foot
def drink(img,name,price,x,h,tx):
    return f'<img class="ph" src="web/{img}.png" style="left:{x}mm;bottom:55.5mm;height:{h}mm"><div class="dr" style="left:{tx}mm"><h3>{name}</h3><p class="pr">{price}K</p></div>'
p2=glow(54,82,52)+glow(156,82,52)+glow(54,148,50)+glow(156,148,50)+glow(105,222,60,.26)+awning()\
 +cell('vegmomo','Veg Momos',100,'Steamed, with red chilli chutney','6 pcs',54,57,62,102.5)\
 +cell('paneermomo','Paneer Momos',120,'Soft paneer and herb filling','6 pcs',156,59,70,102.5)\
 +cell('idli','Idli Sambhar',100,'With hot sambhar and coconut chutney','',54,125.5,60,169.5)\
 +cell('sandwich','Veg Grilled Sandwich',120,'Green chutney, loaded with veg','',156,125,62,169.5)\
 +'<div class="rule"><span>DRINKS</span></div>'\
 +drink('chai','Masala Chai',50,15,32,45)+drink('cola','Cold Drink',30,91,36,113)+drink('water','Water',20,157,37,173.5)+foot
css='''
@font-face{font-family:Cas;src:url(node_modules/@fontsource/libre-caslon-text/files/libre-caslon-text-latin-700-normal.woff2)}
@font-face{font-family:Bric;src:url(node_modules/@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2);font-weight:200 800}
@page{size:210mm 297mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}
body{width:210mm;font-family:Cas;color:#FFF1D6;-webkit-print-color-adjust:exact}
.pg{position:relative;width:210mm;height:297mm;overflow:hidden;background:#4A121F;page-break-after:always}.pg:last-child{page-break-after:auto}
.aw{position:absolute;left:0;top:0;width:210mm;height:56mm}.ph,.gl,.it,.dr{position:absolute}
.lg,.lgs{font:700 14.2px Cas;letter-spacing:.3px}.lg{fill:url(#gt)}.lgs{fill:#021a12}.lt{font:700 4.5px Cas;letter-spacing:.55px;fill:#FBE6B4}
.it{text-align:center}h3{font:700 16.5pt/1.1 Cas;color:#FFF1D6}.d{font:500 10.5pt/1.25 Bric;color:#F3D3B0;margin-top:.6mm}
.pr{font:700 20pt/1 Cas;color:#F2C25E;margin-top:1.1mm}.pr span{font:600 11pt/1 Bric;color:#FFF1D6;margin-left:2mm}
.big h3{font-size:25pt}.big .d{font-size:13pt;margin-top:1.2mm}.big .pr{font-size:30pt;margin-top:2.4mm}
.rule{position:absolute;left:14mm;right:14mm;top:194.5mm;height:6mm;display:flex;align-items:center;gap:5mm;font:700 15pt/1 Cas;letter-spacing:.12em;color:#F2C25E}.rule:before,.rule:after{content:"";flex:1;height:.35mm;background:#D9A347}
.dr{bottom:64mm}
.note{position:absolute;left:0;right:0;bottom:48.6mm;text-align:center;font:600 10.5pt/1 Bric;color:#FFF1D6}
.wood{position:absolute;left:0;right:0;bottom:0;height:46mm;background:repeating-linear-gradient(90deg,#5E2610 0 .5mm,#9A4A22 .5mm 1.6mm,#B2602F 1.6mm 2.3mm,#7E3817 2.3mm 3mm)}
.steel{position:absolute;left:0;right:0;top:0;height:2.6mm;background:linear-gradient(#F3F1EC,#A9A6A1 55%,#6E6A66)}
.plq{position:absolute;left:12mm;right:12mm;top:6mm;height:35.5mm;background:#4E0D1C;border:.7mm solid #E8B653;outline:1mm solid #3A0813}
.plq p{text-align:center;font:700 13pt/9mm Cas;letter-spacing:.1em;height:9mm;color:#FFF1D6}
.pn{display:flex;height:25.1mm;border-top:.5mm solid #E8B653}.pn>div{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.6mm}.pn>div+div{border-left:.5mm solid #E8B653}
.pn i{font:700 9.5pt/1 Cas;color:#FFF1D6}
'''
(B/'menu.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Indian Chaat House Menu</title><style>{css}</style><body><div class="pg">{p1}</div><div class="pg">{p2}</div></body></html>')
async def go():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=await b.new_page(); await g.goto(f'file://{B}/menu.html'); await g.evaluate('document.fonts.ready')
        await g.pdf(path=str(B/'Indian_Chaat_House_Menu.pdf'),prefer_css_page_size=True,print_background=True); await b.close()
asyncio.run(go())
