import cv2,numpy as np,glob,sys,json,os
SRC=sorted(glob.glob('src/p-*')); J='/home/claude/kesar/final/%02d.png'
def page(i):
    a=cv2.imread(SRC[i-1]); b=cv2.imread(J%i) if os.path.exists(J%i) else None
    return b if b is not None and b.shape==a.shape and np.abs(a.astype(int)-b).mean()<2 else a
def pills(a):
    m=((a[...,0]>35)&(a[...,0]<90)&(a[...,2]<45)&(a[...,1]<60)).astype(np.uint8); m[:,:520]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,25)))
    n,l,s,_=cv2.connectedComponentsWithStats(m); return sorted([tuple(int(v) for v in s[j][:4]) for j in range(1,n) if 85<s[j][2]<135 and 42<s[j][3]<56 and s[j][4]>.8*s[j][2]*s[j][3]],key=lambda b:b[1])
C=[(2,0,119,99),(2,1,119,109),(2,2,129,119),(3,2,109,99),(4,0,109,99),(9,1,149,119),(9,2,199,149),(12,0,219,199),(12,1,219,199),(12,2,229,199),(13,0,209,199),(13,1,219,199),(14,0,159,119),(14,1,179,139),(15,0,189,149),(15,1,199,179),(17,0,189,149),(17,1,209,199),(24,0,179,169),(25,0,199,189),(25,1,199,189),(25,2,199,209),(27,1,179,169),(27,2,189,179),(28,0,199,189),(29,1,219,209),(33,1,199,169),(33,2,199,169),(34,0,209,199),(34,1,189,179),(34,2,199,179),(35,0,199,169),(35,1,209,179)]
# donor pills (page, index)
D={99:(5,0),109:(5,1),119:(44,0),139:(5,2),149:(7,1),169:(10,2),179:(11,2),189:(24,1),199:(24,2),209:(20,0)}
if __name__=='__main__':
    don={}
    for p,(i,j) in D.items():
        a=page(i); b=pills(a)[j]; x,y,w,h=b; don[p]=(a[y-6:y+h+6,x-6:x+w+6].copy(),w,h); print(p,b)
    os.makedirs('final',exist_ok=True); pg={}; R=[]
    for i,j,o,n in C:
        if i not in pg: pg[i]=page(i); 
    orig={i:a.copy() for i,a in pg.items()}; P={i:pills(a) for i,a in pg.items()}
    for i,j,o,n in C:
        a=pg[i]; x,y,w,h=P[i][j]; d,dw,dh=don[n]; left=x>1000   # middle-row pills are left aligned
        if dw<w-6:   # shorter pill: clear old one first
            X0,X1,Y0,Y1=x-10,x+w+10,y-10,y+h+10
            t=np.linspace(0,1,X1-X0)[None,:,None]; L=a[Y0:Y1,X0-6:X0].mean(1)[:,None]; Rr=a[Y0:Y1,X1:X1+6].mean(1)[:,None]; f=L*(1-t)+Rr*t; f=cv2.GaussianBlur(f.astype(np.float32),(0,0),3); rng=np.random.default_rng(i*10+j); g=cv2.GaussianBlur(rng.normal(0,2.2,f.shape[:2]).astype(np.float32),(0,0),.8)[...,None]; m=np.zeros(f.shape[:2],np.float32); m[5:-5,5:-5]=1; m=cv2.GaussianBlur(m,(0,0),2)[...,None]; a[Y0:Y1,X0:X1]=np.clip(a[Y0:Y1,X0:X1]*(1-m)+(f+g)*m,0,255)
        nx=x if left else x+w-dw; ny=y+(h-dh)//2
        m=np.zeros(d.shape[:2],np.uint8); r=dh//2; cv2.rectangle(m,(6+r,6),(6+dw-1-r,6+dh-1),255,-1); cv2.circle(m,(6+r,6+r),r,255,-1); cv2.circle(m,(6+dw-1-r,6+r),r,255,-1); m=cv2.GaussianBlur((cv2.dilate(m,np.ones((5,5))) if dw<w-6 else m).astype(np.float32)/255,(0,0),1.2 if dw<w-6 else .8)[...,None]
        s=np.s_[ny-6:ny-6+d.shape[0],nx-6:nx-6+d.shape[1]]; a[s]=np.clip(a[s]*(1-m)+d*m,0,255)
        q=np.s_[y-22:y+h+22,x-45:x+w+45]; z=np.hstack([orig[i][q],a[q]]); z=cv2.resize(z,(520,115),interpolation=cv2.INTER_AREA); cv2.putText(z,f'p{i} {o}>{n}',(2,12),0,.42,(0,0,200),1); R.append(z)
    for i,a in pg.items(): cv2.imwrite(f'final/{i:02d}.png',a)
    while len(R)%4: R.append(R[0]*0)
    cv2.imwrite('/tmp/insp/kp.jpg',np.vstack([np.hstack(R[k:k+4]) for k in range(0,len(R),4)])); print({i:len(p) for i,p in P.items()})
