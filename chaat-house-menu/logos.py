import cv2,numpy as np
R='/home/claude/intunnelconsulting.github.io/'
def save(n,al,rgb=None):
    ys,xs=np.where(al>.1); s=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1]; al=al[s]
    o=np.zeros(al.shape+(4,),np.uint8); o[...,3]=np.clip(al*255,0,255); o[...,:3]=(0x24,0x10,0x3A); cv2.imwrite(f'cut/logo_{n}.png',o); print(n,o.shape)
g=cv2.imread(R+'indian-kitchen-menu-photography/references/sapa-logo.png',0); a=1-g/255.; rows=np.where(a.max(1)>.5)[0]; br=np.split(rows,np.where(np.diff(rows)>15)[0]+1); print([(b[0],b[-1]) for b in br]); save('ik',a[:br[1][-1]+3] if len(br)>1 else a)
t=cv2.imread(R+'theater-menu-photography/references/brand-logo-alpha.png',-1); save('theater',t[...,3]/255.)
v=cv2.imread(R+'levant-menu-photography/references/levant-logo-clean-trimmed.png'); print(v.shape)
g=v.min(2); ff=(g>200).astype(np.uint8); n,l=cv2.connectedComponents(ff); bgm=np.isin(l,[l[0,0],l[0,-1],l[-1,0],l[-1,-1]]); al=cv2.GaussianBlur((~cv2.dilate(bgm.astype(np.uint8),np.ones((5,5))).astype(bool)).astype(np.float32),(0,0),1.2)
o=np.dstack([v,(al*255).astype(np.uint8)]); cv2.imwrite('cut/logo_levant.png',cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
