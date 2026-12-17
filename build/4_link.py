"""Second-check each detection, describe each crop visually, and choose where each detail leads."""
import json,os,re,collections,numpy as np,torch
from PIL import Image
from transformers import AutoModel,AutoProcessor,AutoImageProcessor
B=os.path.expanduser('~/personal-projects/connect-the-dots'); dev='mps'
D=json.load(open(B+'/det.json')); W={str(w['id']):w for w in json.load(open(B+'/works.json'))}
MERGE={'parasol':'umbrella','horse head':'horse','ribbon bow':'ribbon','human face in profile':'profile','human ear':'ear','open book':'book','hand fan':'fan','drinking glass':'glass','smoking pipe':'pipe','church steeple':'steeple','braided hair':'braid','rowing boat':'rowboat','horse-drawn carriage':'carriage','ocean wave':'wave','buttons':'button','playing cards':'playing card','gloves':'glove'}
VIS={v:k for k,v in MERGE.items() if v not in('umbrella','horse')}
DROP={'curtain','table','tree','cloud','coin','globe'}                      # too vague, or wrong too often
c=[]
for k,v in D.items():
    if k not in W: continue
    A=v['w']*v['h']; got=[]
    for l,s,b in sorted(v['d'],key=lambda x:-x[1]):
        l=MERGE.get(l,l); x0,y0,x1,y1=max(0,b[0]),max(0,b[1]),min(v['w'],b[2]),min(v['h'],b[3]); w,h=x1-x0,y1-y0
        if l in DROP or s<.25 or w<22 or h<22 or w*h<A*.0012 or w*h>A*.6: continue
        def iou(g):
            a,b_,c_,d_=g; i=max(0,min(x1,c_)-max(x0,a))*max(0,min(y1,d_)-max(y0,b_)); return i/(w*h+(c_-a)*(d_-b_)-i)
        if any(iou(g[2])>.6 for g in got) or sum(g[0]==l for g in got)>=6: continue
        got.append((l,s,(x0,y0,x1,y1)))
    c+=[dict(k=k,l=l,s=s,b=b) for l,s,b in got]
print('crops',len(c))
sm=AutoModel.from_pretrained('google/siglip2-base-patch16-224').to(dev).eval(); sp=AutoImageProcessor.from_pretrained('google/siglip2-base-patch16-224')
ten=lambda o:o if torch.is_tensor(o) else o.pooler_output
def crop(im,b,pad=.18):
    x0,y0,x1,y1=b; s=max(x1-x0,y1-y0)*(1+pad); cx,cy=(x0+x1)/2,(y0+y1)/2
    return im.crop((int(max(0,cx-s/2)),int(max(0,cy-s/2)),int(min(im.width,cx+s/2)),int(min(im.height,cy+s/2)))).resize((224,224))
def run(items,fn,name):
    out=[];cur=(None,None)
    for i in range(0,len(items),32):
        ims=[]
        for x in items[i:i+32]:
            if cur[0]!=x['k']: cur=(x['k'],Image.open(f"{B}/img/{x['k']}.jpg").convert('RGB'))
            ims.append(crop(cur[1],x['b']))
        with torch.no_grad(): out.append(torch.nn.functional.normalize(fn(ims),dim=1).cpu().numpy())
        if i%1600==0: print(name,i,len(items),flush=True)
    return np.vstack(out)
if __name__=='__main__':
    key=lambda x:(x['k'],x['l'],tuple(x['b'])); old={}
    if os.path.exists(B+'/crops.json'):
        O=json.load(open(B+'/crops.json')); Z=np.load(B+'/emb.npz')['S']
        if len(O)==len(Z): old={key(x):z for x,z in zip(O,Z)}
    new=[x for x in c if key(x) not in old]; print('new crops',len(new),flush=True)
    if new:
        S=run(new,lambda q:ten(sm.get_image_features(**sp(images=q,return_tensors='pt').to(dev))),'siglip'); old.update({key(x):z for x,z in zip(new,S)})
    np.savez(B+'/emb.npz',S=np.stack([old[key(x)] for x in c])); json.dump(c,open(B+'/crops.json','w'))
