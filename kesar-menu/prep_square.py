import cv2,numpy as np
def prep_square(src,dst,size=1200,zoom=1.06,full=False):
    a=cv2.imread(src);h,w=a.shape[:2]
    b=np.concatenate([a[:15].reshape(-1,3),a[-15:].reshape(-1,3),a[:,:15].reshape(-1,3),a[:,-15:].reshape(-1,3)])
    bg=np.percentile(b,70,axis=0).clip(190,255)
    a=np.clip(a.astype(np.float32)*(250.0/bg),0,255).astype(np.uint8)
    hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
    m=((hsv[...,1]>45)&(g<245)|(g<175)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    m=cv2.dilate(m,np.ones((25,25),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    keep=[i for i in range(1,n) if st[i,4]>0.01*h*w]
    mm=np.isin(lab,keep)
    ys,xs=np.where(mm)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    cx,cy=(x0+x1)/2,(y0+y1)/2
    side=int(max(x1-x0,y1-y0)*zoom)
    if full: side=min(h,w)
    side=min(side,h,w)
    X0=int(min(max(cx-side/2,0),w-side));Y0=int(min(max(cy-side/2,0),h-side))
    c=a[Y0:Y0+side,X0:X0+side]
    c=cv2.resize(c,(size,size),interpolation=cv2.INTER_AREA if side>size else cv2.INTER_CUBIC)
    cv2.imwrite(dst,c,[cv2.IMWRITE_JPEG_QUALITY,92])
    return side
