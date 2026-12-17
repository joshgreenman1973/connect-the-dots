"""Add the saints, gods, figures and symbols that were located by eye (iconography.py). Run after step 14."""
import json,os,sys,numpy as np,torch
from PIL import Image
from transformers import AutoModel,AutoImageProcessor
B=os.path.expanduser('~/personal-projects/connect-the-dots'); sys.path.insert(0,B+'/build'); from iconography import FIG,SYM,CONV
D=json.load(open(B+'/det.json')); K=json.load(open(B+'/kept.json')); E=np.load(B+'/vis.npz'); assert len(K)==len(E['V'])
keep=[i for i,x in enumerate(K) if not x.get('ic')]; add=[]
for T in (FIG,SYM,CONV):
    for l,rows in T.items():
        for r in rows.split(';'):
            k,*b=r.split(); b=[float(v)/100 for v in b]; assert len(b)==4 and b[0]<b[2]<=1 and b[1]<b[3]<=1,(l,r); w,h=D[k]['w'],D[k]['h']
            add.append(dict(k=k,l=l,s=.9,b=[round(b[0]*w),round(b[1]*h),round(b[2]*w),round(b[3]*h)],ic=1,**({'who':1} if T is FIG else {'sy':1})))
def iou(a,b): i=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1])); return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-6)
# a symbol replaces a plainer word for the same spot (a lamb for a sheep, a crown of thorns for a crown)
PLAIN={'lamb':{'sheep'},'lily':{'flower','bouquet','rose'},'crown of thorns':{'crown','wreath','hat'},'sacred hand gesture':{'hand'},'dove':{'dove','bird'},'jar of ointment':{'vase','jug','glass'},'lotus throne':{'water lily or lotus'},'halo':{'hat'},'swag of curtain':{'curtain'}}
gone={i for i in keep for y in add if y['k']==K[i]['k'] and K[i]['l'] in PLAIN.get(y['l'],()) and iou(K[i]['b'],y['b'])>.2}; keep=[i for i in keep if i not in gone]
ims=[]
for x in add:
    im=Image.open(f"{B}/img/{x['k']}.jpg").convert('RGB'); b=x['b']; s=max(b[2]-b[0],b[3]-b[1])*1.1; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    ims.append(im.crop((int(max(0,cx-s/2)),int(max(0,cy-s/2)),int(min(im.width,cx+s/2)),int(min(im.height,cy+s/2)))).resize((224,224)))
t=lambda o:o if torch.is_tensor(o) else o.pooler_output
def run(a,fn):
    m=AutoModel.from_pretrained(a).to('mps').eval(); p=AutoImageProcessor.from_pretrained(a); o=[]
    for i in range(0,len(ims),32):
        with torch.no_grad(): o.append(torch.nn.functional.normalize(fn(m,p(images=ims[i:i+32],return_tensors='pt').to('mps')),dim=1).cpu().numpy())
    return np.vstack(o)
v=run('facebook/dinov2-base',lambda m,x:m(**x).pooler_output); s=run('google/siglip2-base-patch16-224',lambda m,x:t(m.get_image_features(**x)))
np.savez(B+'/vis.npz',V=np.vstack([E['V'][keep],v]),S=np.vstack([E['S'][keep],s])); json.dump([K[i] for i in keep]+add,open(B+'/kept.json','w'))
print('figures',sum('who' in x for x in add),'symbols',sum('sy' in x for x in add),'replaced',[(K[i]['k'],K[i]['l']) for i in gone])
