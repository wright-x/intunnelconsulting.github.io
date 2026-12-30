import cv2,numpy as np,subprocess,re,sys,json,os
P='/home/claude/intunnelconsulting.github.io/levant-menu-photography/pages_output/'
def boxes(img):
    g=img.max(axis=2); g=cv2.resize(g,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    g=255-g
    cv2.imwrite('/tmp/ocr.png',g)
    out=subprocess.run(['tesseract','/tmp/ocr.png','-','--psm','11','tsv'],capture_output=True,text=True).stdout
    res=[]
    for line in out.splitlines()[1:]:
        f=line.split('\t')
        if len(f)<12: continue
        t=f[11].strip()
        m=re.search(r'(\d{2,3})K',t)
        if m:
            x,y,w,h=[int(v)//2 for v in f[6:10]]
            res.append((m.group(1)+'K',x,y,w,h))
    return res
def run(k):
    o=cv2.imread(P+k+'.png'); H,W=o.shape[:2]
    g=cv2.resize(cv2.imread('pout/LVP_%s.png'%k),(W,H),interpolation=cv2.INTER_CUBIC)
    sh,_=cv2.phaseCorrelate(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32),cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype(np.float32))
    g=cv2.warpAffine(g,np.float32([[1,0,-sh[0]],[0,1,-sh[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    bo=boxes(o); bn=boxes(g)
    out=o.copy()
    for (t,x,y,w,h) in bo:
        pad=14
        x0,y0,x1,y1=max(0,x-pad),max(0,y-pad),min(W,x+w+pad*3),min(H,y+h+pad)
        m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(15,15),0)[...,None]
        out=(out*(1-m)+g*m).astype(np.uint8)
    bf=boxes(out)
    os.makedirs('pfinal',exist_ok=True); cv2.imwrite('pfinal/%s.png'%k,out)
    print(k,'shift',[round(s,2) for s in sh],'\n  old:',[b[0] for b in bo],'\n  gem:',[b[0] for b in bn],'\n  final:',[b[0] for b in bf])
for k in sys.argv[1:]: run(k)
