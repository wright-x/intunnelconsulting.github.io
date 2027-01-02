import asyncio,sys
from PIL import Image
from playwright.async_api import async_playwright
from pathlib import Path
B=Path('/home/claude/chaat')
for p in (B/'cut').glob('*.png'):
    im=Image.open(p); (B/'web').mkdir(exist_ok=True); im.thumbnail((1150,1150),Image.LANCZOS); im.save(B/'web'/(p.stem+'.png'))
def dish(img,name,price,desc,pc,x,y,w,tx,ty,tw,al='left',cls=''):
    return f'''<img class="ph" src="web/{img}.png" style="left:{x}mm;top:{y}mm;width:{w}mm">
<div class="it {cls}" style="left:{tx}mm;top:{ty}mm;width:{tw}mm;text-align:{al}"><h3>{name}</h3><p class="d">{desc}</p><p class="pr">{price}K{f'<span>{pc}</span>' if pc else ''}</p></div>'''
def awning(h,a,b,n=14):
    w=210/n; s=''
    for i in range(n):
        c=a if i%2==0 else b
        s+=f'<path d="M{i*w:.3f} 0H{(i+1)*w+.05:.3f}V{h-w/2:.3f}A{w/2:.3f} {w/2:.3f} 0 0 1 {i*w:.3f} {h-w/2:.3f}Z" fill="{c}"/>'
    return f'<svg class="aw" viewBox="0 0 210 {h+2}" style="height:{h+2}mm"><g transform="translate(0 1.6)" opacity=".28">'+s.replace(a,'#1a0612').replace(b,'#1a0612')+f'</g>{s}</svg>'
foot='''<div class="note">VAT is extra. 3% extra charge on credit card payments.</div>
<div class="ft"><p>Our 3 restaurants in Sa Pa</p><div class="lg"><img src="web/logo_kesar.png" style="height:15mm"><img src="web/logo_ik.png" style="height:13.5mm"><img src="web/logo_levant.png" style="height:18.5mm"></div></div>'''
Y,C='#FFB81C','#FFF3DC'
def cell(img,name,price,desc,pc,cx,top,w,ty,dx=0):
    return dish(img,name,price,desc,pc,cx-w/2+dx,top,w,cx-45,ty,90,'center')
page1=awning(17,Y,C)+'<div class="t1"><span class="a">Indian</span><span class="b">Chaat</span><span class="c">House</span></div>'\
 +dish('samosa','Samosa',90,'Crisp pastry with spiced potato','2 pcs',110,25,96,0,0,0,cls='hide')\
 +'<div class="it" style="left:118mm;top:100mm;width:84mm;text-align:center"><h3>Samosa</h3><p class="d">Crisp pastry with spiced potato</p><p class="pr">90K<span>2 pcs</span></p></div>'\
 +cell('fries','French Fries',70,'Tossed in chaat masala','',52,98,70,156,2)\
 +cell('breadpakora','Bread Pakora',80,'Potato-stuffed, fried in gram batter','1 pc',160,126,76,183)\
 +cell('maggi','Masala Maggi',100,'Spicy street-style noodles','',52,182,0,0)\
 +foot
CUP='''<svg class="cup" viewBox="-9 -19 18 28"><path d="M-3.2-8.2C-6.2-11 -.6-13 -3-16.6M1.6-8.2C-1.4-11.4 4.4-13.6 1.8-17.6" fill="none" stroke="#FFF3DC" stroke-width="1.8" stroke-linecap="round"/><path d="M-7.6-5.6H7.6L7-2H6.4L4.7 7.2Q4.5 8.2 3.5 8.2H-3.5Q-4.5 8.2-4.7 7.2L-6.4-2H-7Z" fill="#E0662A" stroke="#FFF3DC" stroke-width=".8" stroke-linejoin="round"/><ellipse cx="0" cy="-5.6" rx="7.6" ry="1.7" fill="#F0B06A" stroke="#FFF3DC" stroke-width=".8"/><path d="M-3.9 0L-3 6M-1.3 .2L-1 6.2M1.3 .2L1 6.2M3.9 0L3 6" stroke="#9A3F12" stroke-width=".9" stroke-linecap="round"/></svg>'''
# --- page 1
page1=awning(17,Y,C)+'<div class="t1"><span class="a">Indian</span><span class="b">Chaat</span><span class="c">House</span>'+CUP+'</div>'\
 +cell('samosa','Samosa',90,'Crisp pastry, spiced potato filling','2 pcs',160,23.5,75,83.5)\
 +cell('breadpakora','Bread Pakora',80,'Potato-stuffed, fried in gram batter','1 pc',160,108,71,161.5)\
 +cell('bhajiya','Mix Bhajiya',100,'Onion, potato and chilli fritters','',160,183.5,72,232.8)\
 +cell('fries','French Fries',70,'Tossed in chaat masala','',54,97,68,153,1)\
 +cell('maggi','Masala Maggi',100,'Spicy street-style noodles','',54,175.5,54,232.8)+foot
# --- page 2
page2=awning(17,Y,C)+'<div class="t2">'+CUP+'<span>Indian <b>Chaat</b> House</span></div>'\
 +cell('vegmomo','Veg Momos',100,'Steamed, with red chilli chutney','6 pcs',54,44,75,98.5)\
 +cell('paneermomo','Paneer Momos',120,'Soft paneer and herb filling','6 pcs',156,48,86,98.5)\
 +cell('idli','Idli Sambhar',100,'With hot sambhar and coconut chutney','',54,125,73,178.5)\
 +cell('sandwich','Veg Grilled Sandwich',120,'Green chutney, loaded with veg','',156,124,75,178.5)
def drink(img,name,price,x,w,bot,tx):
    return f'<img class="ph" src="web/{img}.png" style="left:{x}mm;bottom:{bot}mm;width:{w}mm"><div class="dr" style="left:{tx}mm"><h3>{name}</h3><p class="pr">{price}K</p></div>'
page2+='<div class="dh" style="left:12mm;top:205mm;font-size:28pt;line-height:1">Drinks</div>'+drink('water','Water',20,17,14,39,34)+drink('cola','Cold Drink',30,69,20.5,39,92)+drink('chai','Masala Chai',50,131,28,39,160)+foot
css='''
@font-face{font-family:Shri;src:url(node_modules/@fontsource/shrikhand/files/shrikhand-latin-400-normal.woff2)}
@font-face{font-family:Bric;src:url(node_modules/@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2);font-weight:200 800}
@font-face{font-family:Gloock;src:url(fonts/Gloock-Regular.ttf)}
@font-face{font-family:WS;src:url(fonts/WorkSans-Bold.ttf)}
@page{size:210mm 297mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}
body{width:210mm;font-family:Bric;color:#FFF3DC;-webkit-print-color-adjust:exact}
.pg{position:relative;width:210mm;height:297mm;overflow:hidden;page-break-after:always}.pg:last-child{page-break-after:auto}
.p1{background:#B3124F;--sh:#5E0728}.p2{background:#0A5A5C;--sh:#032C2E}
.aw{position:absolute;left:0;top:0;width:210mm;z-index:5}.ph{position:absolute}.hide{display:none}
.it{position:absolute}.it h3,.dr h3{font:400 19.5pt/1.05 Shri;color:#FFF3DC}
.d{font:500 10.5pt/1.3 Bric;margin-top:.9mm;color:#FFE3C2}
.pr{font:400 25pt/1 Shri;color:#FFB81C;margin-top:1.1mm}.pr span{font:700 11pt/1 Bric;color:#FFF3DC;margin-left:2mm}
.t1{position:absolute;left:10mm;top:25mm;width:110mm;height:72mm;font-family:Shri;transform:rotate(-5deg);transform-origin:0 50%}
.t1 span{position:absolute;white-space:nowrap}
.t1 .a,.t1 .c{font-size:38pt;line-height:1;color:#FFF3DC;text-shadow:.35mm .35mm 0 var(--sh),.7mm .7mm 0 var(--sh),1mm 1mm 0 var(--sh)}
.t1 .b{font-size:98pt;line-height:1;color:#FFB81C;text-shadow:.5mm .5mm 0 var(--sh),1mm 1mm 0 var(--sh),1.5mm 1.5mm 0 var(--sh),2mm 2mm 0 var(--sh)}
.t1 .a{left:1mm;top:3mm}.t1 .b{left:-1mm;top:14mm}.t1 .c{left:50mm;top:49mm}
h2,.dh{position:absolute;font-family:Shri;font-weight:400;color:#FFB81C;text-shadow:.4mm .4mm 0 var(--sh),.8mm .8mm 0 var(--sh),1.2mm 1.2mm 0 var(--sh)}
h2{left:12mm;font-size:42pt;line-height:1}
.t1 .cup{position:absolute;left:66mm;top:2mm;height:19mm}.t2{position:absolute;left:0;right:0;top:20.5mm;height:20mm;display:flex;align-items:center;justify-content:center;gap:3.5mm;font:400 38pt/1 Shri;color:#FFF3DC;text-shadow:.35mm .35mm 0 var(--sh),.7mm .7mm 0 var(--sh),1mm 1mm 0 var(--sh)}.t2 b{font-weight:400;color:#FFB81C}.t2 .cup{height:18mm}
.note{position:absolute;left:0;right:0;bottom:33mm;text-align:center;font:600 10.5pt/1 Bric;color:#FFF3DC}
.ft{position:absolute;left:0;right:0;bottom:0;height:30mm;background:#FFF3DC;color:#3A1024}
.ft p{text-align:center;font:600 9.5pt/1 Bric;padding-top:3.2mm}.lg{display:flex;align-items:center;justify-content:space-around;padding:0 14mm;height:21mm}
.lg img{display:block}.b5{text-align:center}.b5 b{display:block;font:400 21pt/1 Gloock;letter-spacing:.02em;color:#3A1024}.b5 i{display:block;font:normal 6pt/1 WS;letter-spacing:.2em;margin-top:1.2mm;color:#3A1024}
.dr{position:absolute;bottom:47mm}.dr h3{font-size:17pt}
'''
html=f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Indian Chaat House Menu</title><style>{css}</style><body><div class="pg p1">{page1}</div><div class="pg p2">{page2}</div></body></html>'
(B/'menu.html').write_text(html)
async def go():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); g=await b.new_page(); await g.goto(f'file://{B}/menu.html'); await g.evaluate('document.fonts.ready')
        await g.pdf(path=str(B/'Indian_Chaat_House_Menu.pdf'),prefer_css_page_size=True,print_background=True); await b.close()
asyncio.run(go())
