import cv2,numpy as np
from PIL import Image
W=np.array([0x1D,0x0B,0x45],np.float32)  # BGR wine burgundy
b=cv2.imread('w4/bg_red.jpg').astype(np.float32); h,w=b.shape[:2]
# gold line-work stays gold: compare to the local smooth background
s=cv2.resize(b,(w//8,h//8),interpolation=cv2.INTER_AREA); med=np.dstack([cv2.medianBlur(s[...,i].astype(np.uint8),31) for i in range(3)]).astype(np.float32); med=cv2.resize(cv2.GaussianBlur(med,(0,0),6),(w,h),interpolation=cv2.INTER_CUBIC)
al=np.clip((b[...,1]-med[...,1]-48)/50,0,1); al=cv2.GaussianBlur(al,(0,0),.6)[...,None]
lum=b@np.array([.2,.45,.35],np.float32); flat=float(np.median(lum[60:160,300:2200])); r=np.clip(lum/flat,.6,3)
wine=W*(np.minimum(r,1.7)**.95)[...,None]; wine=np.where(al>0,W*((med@np.array([.2,.45,.35],np.float32)/flat).clip(.6,1.7)**.95)[...,None],wine)
o=wine*(1-al)+b*al; cv2.imwrite('w4/bg.jpg',np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
# clear glass should show the new colour through it
for k in('water','cola','chai'):
    a=np.asarray(Image.open(f'w4/{k}.png')).astype(np.float32); hsv=cv2.cvtColor(a[...,:3]/255,cv2.COLOR_RGB2HSV); H,S,V=cv2.split(hsv); m=((H>325)|(H<4)).astype(np.float32)*(S>.06); m=cv2.GaussianBlur(m,(0,0),1.2)
    H2=np.where((H>325)|(H<4),342,H); n=cv2.cvtColor(np.dstack([H2,S,V]).astype(np.float32),cv2.COLOR_HSV2RGB)*255; a[...,:3]=a[...,:3]*(1-m[...,None])+n*m[...,None]; Image.fromarray(a.clip(0,255).astype(np.uint8)).save(f'w4/{k}.png')
