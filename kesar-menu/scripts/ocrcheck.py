import json,re,subprocess,sys
from PIL import Image
pages=json.load(open('/home/claude/kesar/gem_pages.json'))
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
out={}
for i,pg in enumerate(pages):
    im=Image.open('/home/claude/kpages/p%02d.png'%i).convert('L')
    im=im.resize((im.width*2,im.height*2))
    im.save('/tmp/ocr.png')
    txt=subprocess.run(['tesseract','/tmp/ocr.png','-','--psm','11'],capture_output=True,text=True).stdout
    t=norm(txt)
    probs=[]
    for it in pg['items']:
        if norm(it['name']) not in t: probs.append('NAME?'+it['name'])
        if norm(it['price']) not in t: probs.append('PRICE?'+it['name']+' '+it['price'])
        # description first 4 words
        d=norm(' '.join(it['desc'].split()[:4]))
        if d not in t: probs.append('DESC?'+it['name'])
    prices=re.findall(r'\b(\d{2,3})\s?K\b',txt)
    out[i]=probs
    print(i,probs if probs else 'ok', sorted(set(prices)))
