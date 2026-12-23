# paste only what Gemini really changed onto the full-quality original page
import cv2,numpy as np,sys,os
P='/home/claude/intunnelconsulting.github.io/indian-kitchen-menu-photography/pages_output/'
def run(k,pre='IKE_'):
    o=cv2.imread(P+k+'.png'); H,W=o.shape[:2]
    g=cv2.resize(cv2.imread('out/%s%s.png'%(pre,k)),(W,H),interpolation=cv2.INTER_CUBIC)
    G=lambda a:cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32)
    sh,_=cv2.phaseCorrelate(G(o),G(g))
    if max(map(abs,sh))<6: g=cv2.warpAffine(g,np.float32([[1,0,-sh[0]],[0,1,-sh[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    bo,bg=[cv2.GaussianBlur(a,(0,0),5).astype(np.int16) for a in (o,g)]
    d=np.abs(bo-bg).max(2); m=(d>14).astype(np.uint8)
    m[H-200:,W-270:]=0                      # Gemini sparkle corner always stays original
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
    f=cv2.GaussianBlur(m.astype(np.float32),(25,25),0)[...,None]
    r=(o*(1-f)+g*f).astype(np.uint8); cv2.imwrite('final/%s.png'%k,r)
    print(k,'shift',[round(s,2) for s in sh],'changed %.0f%%'%(100*m.mean()))
    return o,r,m
if __name__=='__main__':
    rows=[]
    for k in sys.argv[1:]:
        o,r,m=run(k); v=o.copy(); c,_=cv2.findContours(m,0,2); cv2.drawContours(v,c,-1,(0,255,255),5)
        rows.append(np.hstack([cv2.resize(x,(480,643),interpolation=cv2.INTER_AREA) for x in (v,r)]))
    while len(rows)%2: rows.append(np.zeros_like(rows[0]))
    for i in range(0,len(rows),4): cv2.imwrite('/tmp/insp/mg%d.jpg'%(i//4),np.vstack([np.hstack(rows[j:j+2]) for j in range(i,min(i+4,len(rows)),2)]))
