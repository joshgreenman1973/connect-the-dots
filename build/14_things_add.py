"""Add the finds from steps 12-13 that survived a look by eye (things_keep.json). A specific word replaces a vaguer one on the same spot."""
import json,os,numpy as np,torch
from PIL import Image
from transformers import AutoModel,AutoImageProcessor
B=os.path.expanduser('~/personal-projects/connect-the-dots'); c=json.load(open(B+'/kept.json')); E=np.load(B+'/vis.npz'); assert len(c)==len(E['V'])
NEW={'lute':'lute or guitar','violin':'violin or cello','orange':'orange or lemon','seashell':'seashell or oyster'}; P=json.load(open(B+'/build/things_keep.json')); keep=[i for i,x in enumerate(c) if not x.get('th')]
for x in c: x['l']=NEW.get(x['l'],x['l'])
def iou(a,b): i=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1])); return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-6)
by={}; [by.setdefault(c[i]['k'],[]).append(i) for i in keep]; drop=set(); add=[]
for x in P:
    near=[i for i in by.get(x['k'],[]) if not c[i].get('who') and c[i]['l']!='face' and iou(c[i]['b'],x['b'])>.5]
    if any(c[i]['l']==x['l'] for i in near) or any(y['k']==x['k'] and iou(y['b'],x['b'])>.5 for y in add): continue
    drop|=set(near); add.append(dict(x,s=.8,th=1))
keep=[i for i in keep if i not in drop]; ims=[]
for x in add:
    im=Image.open(f"{B}/img/{x['k']}.jpg").convert('RGB'); b=x['b']; s=max(b[2]-b[0],b[3]-b[1])*1.18; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    ims.append(im.crop((int(max(0,cx-s/2)),int(max(0,cy-s/2)),int(min(im.width,cx+s/2)),int(min(im.height,cy+s/2)))).resize((224,224)))
t=lambda o:o if torch.is_tensor(o) else o.pooler_output
def run(a,fn):
    m=AutoModel.from_pretrained(a).to('mps').eval(); p=AutoImageProcessor.from_pretrained(a); o=[]
    for i in range(0,len(ims),32):
        with torch.no_grad(): o.append(torch.nn.functional.normalize(fn(m,p(images=ims[i:i+32],return_tensors='pt').to('mps')),dim=1).cpu().numpy())
    return np.vstack(o)
v=run('facebook/dinov2-base',lambda m,x:m(**x).pooler_output); s=run('google/siglip2-base-patch16-224',lambda m,x:t(m.get_image_features(**x)))
np.savez(B+'/vis.npz',V=np.vstack([E['V'][keep],v]),S=np.vstack([E['S'][keep],s])); json.dump([c[i] for i in keep]+add,open(B+'/kept.json','w')); print('replaced',len(drop),'added',len(add))
