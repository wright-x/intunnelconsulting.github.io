import cv2,numpy as np,subprocess,glob
from PIL import Image
BG=np.array([0x4A,0x12,0x1F],np.float32)
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for k in 'fries breadpakora samosa maggi bhajiya idli vegmomo paneermomo sandwich chai cola water'.split():
    im=Image.open(f'cut/{k}.png'); im.thumbnail((1150,1150),Image.LANCZOS); a=np.asarray(im).astype(np.float32); rgb,al=a[...,:3]/255,a[...,3:]
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV); H,S,V=cv2.split(hsv); pink=k in('fries','breadpakora','samosa','maggi','bhajiya')
    w=sm(H,318,330)*(1-sm(H,352,358)) if pink else sm(H,150,168)*(1-sm(H,212,228))
    w=cv2.GaussianBlur(w*sm(S,.02,.07),(0,0),1.5)[...,None]; L=(rgb@np.array([.3,.59,.11],np.float32))[...,None]
    if k in('water','cola','chai'):   # glass: show the new burgundy through it
        t=np.clip((L-.22)/.62,0,1); new=BG/255*(1-t)+np.array([1,.98,.95],np.float32)*t
    else: new=L*np.array([1.03,1.0,.96],np.float32)*(1.06 if pink else 1)
    rgb=rgb*(1-w)+new*w; rgb=np.clip(rgb*np.array([1.03,1.0,.97],np.float32),0,1)
    Image.fromarray(np.dstack([rgb*255,al]).astype(np.uint8)).save(f'web/{k}.png')
def gold(n,al):
    c_,l_,s_,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8)); W_=al.shape[1]; H_=al.shape[0]; bad=[i for i in range(1,c_) if (n=='kesar' and s_[i,0]+s_[i,2]>.93*W_) or (n=='levant' and (s_[i,0]<6 or s_[i,0]+s_[i,2]>W_-6))]
    al=al*(1-cv2.dilate(np.isin(l_,bad).astype(np.uint8),np.ones((9,9))))
    ys,xs=np.where(al>.25); al=al[max(ys.min()-3,0):ys.max()+4,max(xs.min()-3,0):xs.max()+4]; h,w=al.shape; t=np.linspace(0,1,h)[:,None,None]
    c=(np.array([0xFB,0xE2,0x9A])*(1-t)+np.array([0xD9,0x9A,0x3A])*t)*np.ones((h,w,1)); Image.fromarray(np.dstack([c,np.clip(al,0,1)*255]).astype(np.uint8)).save(f'web/g_{n}.png'); print(n,w,h)
R='/home/claude/intunnelconsulting.github.io/'
subprocess.run(['pdfimages','-j','-f','1','-l','1',R+'kesar-menu/Kesar_Menu_HQ.pdf','/tmp/kcov']); c=cv2.imread('/tmp/kcov-000.jpg').astype(np.float32); h,w=c.shape[:2]
k=c[int(.35*h):int(.505*h),int(.3*w):int(.72*w)]; d=k[...,2]-k[...,0]; r=k[...,2]; b=cv2.GaussianBlur(cv2.erode(r,np.ones((61,61))),(0,0),30); a=sm(r,b+60,b+130); gold('kesar',cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
g=cv2.imread('cut/logo_ik.png',-1)[...,3]/255.; gold('ik',cv2.resize(g,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
v=cv2.imread(R+'levant-menu-photography/references/levant-logo-clean-trimmed.png').astype(np.float32); H,W=v.shape[:2]; v=v[int(.13*H):int(.8*H),int(.16*W):int(.84*W)]; gold('levant',cv2.resize(sm(v[...,2],70,150),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
z=[]
for n in('g_kesar','g_ik','g_levant','water','maggi','vegmomo','chai'):
    i=Image.open(f'web/{n}.png'); i.thumbnail((450,380)); b=Image.new('RGB',(460,390),tuple(int(x) for x in BG)); b.paste(i,(5,5),i); z.append(np.asarray(b))
z.append(z[0]*0); Image.fromarray(np.vstack([np.hstack(z[:4]),np.hstack(z[4:])])).save('/tmp/insp/p2.jpg')
