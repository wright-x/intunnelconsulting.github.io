import cv2,numpy as np
from rembg import new_session,remove
from PIL import Image
from scipy.interpolate import PchipInterpolator
s=new_session('isnet-general-use')
def shadow(rgb,m,pad=90):
    rgb=np.pad(rgb,((pad,pad),(pad,pad),(0,0)),mode='edge'); m=np.pad(m,pad); sh=cv2.GaussianBlur(np.roll(np.roll(m,26,0),12,1),(0,0),20)*.62; c=cv2.GaussianBlur(np.roll(m,9,0),(0,0),6)*.4; sh=np.maximum(sh,c)*(1-m)
    al=m+sh; o=rgb*(m/np.maximum(al,1e-3))[...,None]+np.array([0x16,2,6])*(sh/np.maximum(al,1e-3))[...,None]; return np.dstack([o,al*255]).clip(0,255).astype(np.uint8)
th=[]
for k in 'samosa breadpakora fries maggi bhajiya vegmomo paneermomo idli sandwich chai'.split():
    im=Image.open(f'raw/CW_{k}.png').convert('RGB'); m=np.asarray(remove(im,session=s,only_mask=True)).astype(np.float32)/255
    n,l,st,_=cv2.connectedComponentsWithStats((m>.4).astype(np.uint8)); keep=np.isin(l,[i for i in range(1,n) if st[i,4]>1500]); m*=cv2.dilate(keep.astype(np.uint8),np.ones((7,7)))
    m=np.clip((m-.12)/.8,0,1)
    A=np.asarray(im).astype(np.float32); V=A.max(2); S=(V-A.min(2))/np.maximum(V,1)
    wh=((V>118)&(S<.17)).astype(np.uint8); wh=cv2.morphologyEx(wh,cv2.MORPH_OPEN,np.ones((5,5))); u=((m>.5)|(wh>0)).astype(np.uint8); u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
    n,l,st,_=cv2.connectedComponentsWithStats(u); core=np.bincount(l[m>.5],minlength=n); u=np.isin(l,[i for i in range(1,n) if core[i]>1500]).astype(np.uint8)
    cs,_=cv2.findContours(u,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(u,cs,-1,1,-1); print(k,'added',round(float(u.sum()/(m>.5).sum()-1),3))
    if k in('breadpakora','paneermomo','samosa','vegmomo','sandwich','bhajiya','idli'): m=np.maximum(m,cv2.GaussianBlur(cv2.erode(u,np.ones((3,3))).astype(np.float32),(0,0),1.1))
    ys,xs=np.where(m>.3); q=np.s_[ys.min()-2:ys.max()+3,xs.min()-2:xs.max()+3]; a=np.asarray(im).astype(np.float32)[q]; m=m[q]
    f=1000/max(m.shape); a=cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); m=cv2.resize(m,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
    a=np.clip(a*1.06,0,255); o=shadow(a,m); Image.fromarray(o).save(f'w4/{k}.png'); print(k,m.shape)
# drinks reuse: clear glass over burgundy
BG=np.array([0x4A,0x0F,0x1E],np.float32); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
for k in('water','cola'):
    im=Image.open(f'cut/{k}.png'); im.thumbnail((900,900),Image.LANCZOS); a=np.asarray(im).astype(np.float32); rgb=a[...,:3]/255; H,S,_=cv2.split(cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)); w=cv2.GaussianBlur(sm(H,140,160)*(1-sm(H,215,232))*sm(S,.015,.05),(0,0),1.5)[...,None]
    L=(rgb@np.array([.3,.59,.11],np.float32))[...,None]; t=np.clip((L-.2)/.6,0,1)**.9; rgb=rgb*(1-w)+(BG/255*(1-t)+t*np.array([1,.99,.97],np.float32))*w; Image.fromarray(np.dstack([np.clip(rgb,0,1)*255,a[...,3]]).astype(np.uint8)).save(f'w4/{k}.png')
# background: clean corner, shallower arch, A4
b=cv2.imread('raw/CW_bg.png'); h,w=b.shape[:2]; cy,cx=int(.83*h),int(.2*w); b[cy:,w-cx:]=b[cy:,:cx][:,::-1]
ys=np.array([0,.1,.345,.86,1])*h; yd=np.array([0,.098,.245,.868,1]); Hn=int(w*297/210); f=PchipInterpolator(yd*Hn,ys); my=np.tile(f(np.arange(Hn)).astype(np.float32)[:,None],(1,w)); mx=np.tile(np.arange(w,dtype=np.float32),(Hn,1)); b=cv2.remap(b,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
b=cv2.resize(b,(2480,3508),interpolation=cv2.INTER_CUBIC)
cv2.imwrite('w4/bg.jpg',b,[cv2.IMWRITE_JPEG_QUALITY,93])
# icons
g=np.asarray(Image.open('web/g_ik.png')); a=g[...,3]; r=np.where(a.max(1)>90)[0]; br=np.split(r,np.where(np.diff(r)>6)[0]+1); i=g[:br[0][-1]+3]; x=np.where(i[...,3].max(0)>90)[0]; Image.fromarray(i[:,x[0]:x[-1]+1]).save('w4/lotus.png')
g=np.asarray(Image.open('web/g_levant.png')); a=g[...,3]; r=np.where(a.max(1)>90)[0]; br=np.split(r,np.where(np.diff(r)>4)[0]+1); print([(z[0],z[-1]) for z in br]); i=g[:br[0][-1]+3]; x=np.where(i[...,3].max(0)>90)[0]; Image.fromarray(i[:,x[0]:x[-1]+1]).save('w4/olive.png'); print(i.shape)
