import cv2,numpy as np,os
P='/home/claude/intunnelconsulting.github.io/levant-menu-photography/pages_output/'
O='out/'; F='final/'; os.makedirs(F,exist_ok=True)
SRC={'soups-1':'LVE','starters-2':'LVE','salads-2':'LVE','dips-1':'LVE','favourites-hero':'LVF','favourites-2':'LVF',
'favourites-4':'LVE','grill-1':'LVF','grill-2':'LVF','grill-3':'LVE','rice-hero':'LVE','rice-1':'LVE','rice-2':'LVF','rice-3':'LVF',
'biryani-2':'LVE','bread':'LVE','vegetarian-1':'LVE','vegetarian-2':'LVE','spirits-list':'LVE'}
def paste_crop(g, crop, box):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    c=cv2.resize(cv2.imread(crop),(w,h),interpolation=cv2.INTER_AREA)
    ga=cv2.cvtColor(g[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32); gb=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32)
    sh,_=cv2.phaseCorrelate(ga,gb); print(crop,'shift',sh)
    c=cv2.warpAffine(c,np.float32([[1,0,-sh[0]],[0,1,-sh[1]]]),(w,h),borderMode=cv2.BORDER_REPLICATE)
    m=np.zeros((h,w),np.float32); cv2.ellipse(m,(w//2,h//2),(int(w*0.47),int(h*0.45)),0,0,360,1,-1)
    m=cv2.GaussianBlur(m,(51,51),0)[...,None]
    g[y0:y1,x0:x1]=(g[y0:y1,x0:x1]*(1-m)+c*m).astype(np.uint8)
for k,s in SRC.items():
    g=cv2.imread(O+'%s_%s.png'%(s,k))
    if k=='grill-1': paste_crop(g,O+'LVC_lamb.png',(952,1500,1752,2100))
    if k=='grill-2': paste_crop(g,O+'LVC_souv.png',(900,830,1752,1469))
    orig=cv2.imread(P+k+'.png'); H,W=orig.shape[:2]
    g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
    # replace bottom-right corner (watermark) with original clean corner, feathered
    y0,x0=H-190,W-260
    m=np.zeros((H,W),np.float32); m[y0:,x0:]=1; m=cv2.GaussianBlur(m,(41,41),0)[...,None]
    g=(g*(1-m)+orig*m).astype(np.uint8)
    cv2.imwrite(F+k+'.png',g)
print('done')
