import os, sys, cv2, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/claude/kesar')
import build
KP = '/home/claude/kpages'; OUT = '/home/claude/kesar/final'
os.makedirs(OUT, exist_ok=True)
W, H = 1752, 2336
LOT = build.LOTUS

def lotus(w, color):
    return f'<div style="width:{w}px;color:{color};line-height:0">{LOT.replace("<svg ", "<svg style=\'width:100%;height:auto\' ")}</div>'

BASECSS = build.font_faces() + "html,body{margin:0;background:transparent}.c{position:absolute;left:0;width:%dpx;text-align:center}" % W

def overlay_content(num):
    return f"""<html><head><style>{BASECSS}</style></head><body style="width:{W}px;height:{H}px;position:relative">
<div style="position:absolute;left:{876-75}px;top:2128px">{lotus(150,'#C29A4E')}</div>
<div style="position:absolute;right:{W-1600}px;top:2196px;font:600 38px Cormorant;color:#13253F;letter-spacing:2px">{num:02d}</div>
</body></html>"""

GOLD = '#D9B66A'; CREAM = '#F4E9D2'
def overlay_cover():
    return f"""<html><head><style>{BASECSS}</style></head><body style="width:{W}px;height:{H}px;position:relative">
<div class="c" style="top:215px;font:400 34px Lato;letter-spacing:14px;color:{GOLD}">THE VEGETARIAN TABLE</div>
<div style="position:absolute;left:{876-190}px;top:830px">{lotus(300,GOLD)}</div>
<div class="c" style="top:990px;font:500 175px Cormorant;letter-spacing:16px;color:{GOLD};padding-left:16px">KESAR</div>
<div class="c" style="top:1215px;font:400 30px Lato;letter-spacing:10px;color:{CREAM}">PURE VEGETARIAN KITCHEN</div>
<div style="position:absolute;left:{876-110}px;top:1285px;width:220px;height:2px;background:{GOLD}"></div>
<div class="c" style="top:1320px;font:italic 400 46px Cormorant;color:{CREAM}">A celebration of India&#8217;s culinary heritage</div>
<div class="c" style="top:1560px;font:400 32px Lato;letter-spacing:14px;color:{GOLD}">MENU &nbsp;/&nbsp; SA PA</div>
<div class="c" style="top:1800px;font:400 26px Lato;letter-spacing:2px;color:{CREAM}">VAT is extra.</div>
</body></html>"""

def overlay_back():
    return f"""<html><head><style>{BASECSS}</style></head><body style="width:{W}px;height:{H}px;position:relative">
<div class="c" style="top:200px;font:400 34px Lato;letter-spacing:14px;color:{GOLD}">THE VEGETARIAN TABLE</div>
<div style="position:absolute;left:{876-150}px;top:1150px">{lotus(300,GOLD)}</div>
<div class="c" style="top:1300px;font:500 200px Cormorant;letter-spacing:22px;color:{GOLD};padding-left:22px">KESAR</div>
<div class="c" style="top:1550px;font:400 34px Lato;letter-spacing:12px;color:{CREAM}">PURE VEGETARIAN KITCHEN</div>
<div style="position:absolute;left:{876-110}px;top:1625px;width:220px;height:2px;background:{GOLD}"></div>
<div class="c" style="top:1670px;font:400 52px Cormorant;color:{CREAM}">07 Ho&#224;ng Li&#234;n, Sa Pa, L&#224;o Cai, Vietnam</div>
<div class="c" style="top:1750px;font:400 36px Lato;letter-spacing:2px;color:{GOLD}">kesarsapa@gmail.com</div>
<div class="c" style="top:1880px;font:400 27px Lato;letter-spacing:7px;color:{CREAM}">NORTH INDIAN &#8226; SOUTH INDIAN &#8226; GUJARATI &#8226; RAJASTHANI &#8226; JAIN</div>
<div class="c" style="top:1960px;font:400 28px Lato;letter-spacing:2px;color:{CREAM}">VAT is extra.</div>
</body></html>"""

def dewatermark(img):
    x0,y0,x1,y1=1552,2138,1712,2298
    roi=img[y0:y1,x0:x1]
    g=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY).astype(np.int16)
    bg=cv2.medianBlur(cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY),61).astype(np.int16)
    s=cv2.cvtColor(roi,cv2.COLOR_BGR2HSV)[:,:,1]
    m=((g-bg)>3)&(s<60)
    yy,xx=np.nonzero(m)
    d=np.hypot(xx-80,yy-80); sel=d<30
    if sel.sum()>15: cx,cy=xx[sel].mean()+x0,yy[sel].mean()+y0
    else: cx,cy=1632,2218
    R,r=27,9
    pts=[]
    for k in range(8):
        a=np.pi/2*k/2 - np.pi/2; rad=R if k%2==0 else r
        pts.append((cx+rad*np.cos(a),cy+rad*np.sin(a)))
    mask=np.zeros(img.shape[:2],np.uint8)
    cv2.fillPoly(mask,[np.int32(np.round(pts))],255)
    mask=cv2.dilate(mask,np.ones((7,7),np.uint8))
    return cv2.inpaint(img,mask,9,cv2.INPAINT_TELEA),(round(cx),round(cy))

def main():
    order = ['pcover'] + ['p%02d' % i for i in range(48)] + ['pback']
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": W, "height": H})
        for idx, name in enumerate(order, start=1):
            if name in ('pcover','pback'):
                img = cv2.imread(f'{KP}/{name}_clean.png'); hit='clean'
            else:
                img = cv2.imread(f'{KP}/{name}.png'); img, hit = dewatermark(img)
            html = overlay_cover() if name == 'pcover' else overlay_back() if name == 'pback' else overlay_content(idx)
            open('/tmp/ov.html', 'w').write(html)
            pg.goto('file:///tmp/ov.html'); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(100)
            pg.screenshot(path='/tmp/ov.png', omit_background=True)
            base = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA')
            ov = Image.open('/tmp/ov.png').convert('RGBA')
            Image.alpha_composite(base, ov).convert('RGB').save(f'{OUT}/{idx:02d}.png')
            print(idx, hit, end=' ')
        b.close()

if __name__ == '__main__':
    main()
