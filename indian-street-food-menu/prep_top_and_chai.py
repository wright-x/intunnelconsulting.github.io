import cv2,numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
b=cv2.imread('raw/CW_bg.png'); h,w=b.shape[:2]; cy,cx=int(.83*h),int(.2*w); b[cy:,w-cx:]=b[cy:,:cx][:,::-1]
f=b.astype(np.float32); gold=lambda a:np.clip((a[...,1]-45)/75,0,1)
bot=f[int(.80*h):].copy(); plain=np.median(f[int(.8*h):int(.95*h),int(.3*w):int(.7*w)].reshape(-1,3),0); print('plain',plain[::-1])
# outside-the-arch area -> plain burgundy like the footer
g=(f[...,1]>62).astype(np.uint8); cut=int(.1015*h); g[:cut]=0
G=gold(f); G[:cut]=0; n_,l_,st_,_=cv2.connectedComponentsWithStats((G>.55).astype(np.uint8)); g=np.isin(l_,[i for i in range(1,n_) if st_[i,2]>.5*w or st_[i,3]>.3*h]).astype(np.uint8); wall=cv2.dilate(g,np.ones((5,5))); ff=wall.copy(); m=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,m,(w//2,5),2); out=(ff==2); print('outside frac',out.mean(), 'inside leaked', out[int(.5*h),w//2])
sc=cv2.GaussianBlur(cv2.dilate(out.astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),1.5)[...,None]; rng=np.random.default_rng(1)
al=gold(f); al[:cut]=0; n_,l_,st_,_=cv2.connectedComponentsWithStats((al>.55).astype(np.uint8)); big=np.isin(l_,[i for i in range(1,n_) if st_[i,2]>.5*w or st_[i,3]>.3*h]); al=(al*cv2.GaussianBlur(cv2.dilate(big.astype(np.uint8),np.ones((5,5))).astype(np.float32),(0,0),1))[...,None]; base=plain+rng.normal(0,1.2,(h,w,1)).astype(np.float32); f2=f*(1-sc)+(base*(1-al)+f*al)*sc; f2[:cut]=base[:cut]
Hn=int(w*297/210); ys=np.array([0,.1015,.345,.86,1])*h; yd=np.array([0,.068,.212,.868,1])*Hn
my=np.tile(PchipInterpolator(yd,ys)(np.arange(Hn)).astype(np.float32)[:,None],(1,w)); mx=np.tile(np.arange(w,dtype=np.float32),(Hn,1)); o=cv2.remap(f2,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# footer corners + frame line, mirrored to the top
fl=o[int(.872*Hn):][::-1].copy(); n=fl.shape[0]; a=gold(fl)[...,None]; a[int(n*.9):]*=np.linspace(1,0,n-int(n*.9))[:,None,None]; o[:n]=o[:n]*(1-a)+fl*a
# side rails between corner and arch foot
x=[int(c) for c in np.where(gold(o[int(.5*Hn):int(.5*Hn)+20]).mean(0)>.35)[0]]; r=int(.215*Hn); s=o[int(.5*Hn):int(.5*Hn)+1]
top=int(np.where(gold(o[:n,w//2-20:w//2+20]).mean(1)>.4)[0][0])
for c in x: o[top:r,c]=np.maximum(o[top:r,c],s[0,c])
cv2.imwrite('w4/bg.jpg',cv2.resize(np.clip(o,0,255).astype(np.uint8),(2480,3508),interpolation=cv2.INTER_CUBIC),[cv2.IMWRITE_JPEG_QUALITY,93])
# thela glass
im=Image.open('cut/chai.png'); im.thumbnail((1000,1000),Image.LANCZOS); A=np.asarray(im).astype(np.float32); rgb=A[...,:3]/255; H,S,V=cv2.split(cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
W=cv2.GaussianBlur(sm(H,85,120)*(1-sm(H,215,235))*sm(S,.03,.09),(0,0),2.2)[...,None]; L=(rgb@np.array([.3,.59,.11],np.float32))[...,None]; t=np.clip((L-.24)/.55,0,1); new=np.array([0x58,0x18,0x22])/255*(1-t)+t*np.array([1,.97,.93]); W[:, :]*=(A[...,3:]>0); rgb=rgb*(1-W)+new*W
Image.fromarray(np.dstack([np.clip(rgb*1.05,0,1)*255,A[...,3]]).astype(np.uint8)).save('w4/chai.png')
