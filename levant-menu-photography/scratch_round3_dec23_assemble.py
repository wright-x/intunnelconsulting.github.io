import cv2,numpy as np,os,sys
sys.argv=['x']; exec(open('pmerge.py').read().split('def run')[0])
P='/home/claude/intunnelconsulting.github.io/levant-menu-photography/pages_output/'
SRC={'grill-hero':'r3/LVQ_grill-hero.png','grill-2':'r3/LVQ_grill-2.png','rice-2':'r3/LVR_rice-2.png','rice-3':'r3/LVR_rice-3.png','vegetarian-2':'r3/LVQ_vegetarian-2.png'}
os.makedirs('final3',exist_ok=True)
for k,s in SRC.items():
    orig=cv2.imread(P+k+'.png'); H,W=orig.shape[:2]
    g=cv2.resize(cv2.imread(s),(W,H),interpolation=cv2.INTER_CUBIC)
    m=np.zeros((H,W),np.float32); m[H-190:,W-260:]=1; m=cv2.GaussianBlur(m,(41,41),0)[...,None]
    g=(g*(1-m)+orig*m).astype(np.uint8)
    cv2.imwrite('final3/%s.png'%k,g)
    print(k,'old',[b[0] for b in boxes(orig)],'\n   new',[b[0] for b in boxes(g)])
