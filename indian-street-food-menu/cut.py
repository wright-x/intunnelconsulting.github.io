import cv2,numpy as np
from rembg import new_session,remove
from PIL import Image
PINK=np.array([0xB3,0x12,0x4F],float); TEAL=np.array([0x0A,0x5A,0x5C],float)
s=new_session('isnet-general-use')
K='fries breadpakora samosa maggi bhajiya idli vegmomo paneermomo sandwich chai cola water'.split(); th=[]
for k in K:
    im=Image.open(f'raw/CH_{k}.png').convert('RGB'); m=np.asarray(remove(im,session=s,only_mask=True,post_process_mask=False)).astype(np.float32)/255
    n,l,st,_=cv2.connectedComponentsWithStats((m>.4).astype(np.uint8)); keep=np.isin(l,[i for i in range(1,n) if st[i,4]>1500]); m*=cv2.dilate(keep.astype(np.uint8),np.ones((9,9)))
    a=np.asarray(im).astype(np.float32)
    # shadow: luminance under a smooth bg fit
    L=cv2.GaussianBlur(a.max(2) if k in K[:5] else a[...,1:].mean(2),(0,0),6)
    far=cv2.dilate((m>.05).astype(np.uint8),np.ones((3,3)),iterations=130)==0
    yy,xx=np.mgrid[:2048,:2048]/1024.-1; A=np.dstack([xx*0+1,xx,yy,xx*yy,xx**2,yy**2,xx**3,yy**3,xx*xx*yy,xx*yy*yy]); far[1850:,1850:]=0
    q=np.linalg.lstsq(A[far][::40],L[far][::40],rcond=None)[0]; B=A@q
    sh=np.clip(1-L/B-.05,0,.75); near=cv2.GaussianBlur(cv2.dilate((m>.5).astype(np.uint8),np.ones((3,3)),iterations=60).astype(np.float32),(0,0),30)
    yc=np.where(m>.5)[0]; ramp=np.clip((np.arange(2048)-(yc.min()+.3*(yc.max()-yc.min())))/150,0,1)[:,None]; sh=cv2.GaussianBlur((sh*ramp*near*(1-m)).astype(np.float32),(0,0),5)
    al=m+(1-m)*sh; rgb=a*m[...,None]/np.maximum(al,1e-3)[...,None]
    # edge decontam: pull edge colour from inside
    o=np.dstack([np.clip(rgb,0,255),al*255]).astype(np.uint8)
    ys,xs=np.where(al>.03); x0,x1,y0,y1=max(xs.min()-4,0),xs.max()+5,max(ys.min()-4,0),ys.max()+5
    o=o[y0:y1,x0:x1]; Image.fromarray(o).save(f'cut/{k}.png'); print(k,o.shape)
    pg=PINK if k in K[:5] else TEAL; f=o[...,3:]/255.; c=(o[...,:3]*f+pg*(1-f)).astype(np.uint8)
    z=min(480/c.shape[0],480/c.shape[1]); c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_AREA); t=np.tile(pg,(480,480,1)).astype(np.uint8); t[:c.shape[0],:c.shape[1]]=c; th.append(t)
cv2.imwrite('/tmp/insp/cut.jpg',np.vstack([np.hstack(th[i:i+4]) for i in(0,4,8)])[...,::-1])
