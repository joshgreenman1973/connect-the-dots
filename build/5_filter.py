"""Keep a detail only if a second model, seeing the crop alone, also picks that word over every other word AND over the decoys."""
import json,os,numpy as np,torch
from transformers import AutoModel,AutoProcessor
B=os.path.expanduser('~/personal-projects/connect-the-dots'); c=json.load(open(B+'/crops.json')); S=np.load(B+'/emb.npz')['S']
VIS={'ribbon':'ribbon bow','profile':'human face','ear':'human ear','book':'book','fan':'folding hand fan','glass':'drinking glass','pipe':'smoking pipe','steeple':'church steeple','braid':'braided hair','rowboat':'rowing boat','carriage':'horse-drawn carriage','wave':'ocean wave','bow':'bow and arrow','foot':'human foot','hand':'human hand','ball':'round ball to play with','angel':'winged angel','orange':'orange fruit','pillow':'pillow','button':'clothing button','glove':'leather glove','shoe':'shoe','column':'stone column','wing':'bird or angel wing','bell':'ringing bell','horse':'horse','baby':'baby','mask':'mask'}
DEC='crowd of people,man standing,woman standing,seated figure,naked man,naked woman,group of figures,human leg,human arm,human torso,human shoulder,piece of cloth,dress,robe,sleeve,armor breastplate,building,wall,rock,grass,blurry dark shape,abstract brushstrokes,bare branches,bush,plate,statue,bust of a person,human hair,landscape,frame,gold ornament,stick,rope,handle of a vessel,saddle,church interior,ruins,cliff,hill,pot lid,box,stone carving,leaf,vegetable,peach,melon,strap,collar,scarf,buttocks,human knee,human neck,wood furniture,pattern,letters and writing'.split(',')
labs=sorted({x['l'] for x in c}); txt=[VIS.get(l,l) for l in labs]+DEC
m=AutoModel.from_pretrained('google/siglip2-base-patch16-224').eval(); p=AutoProcessor.from_pretrained('google/siglip2-base-patch16-224')
with torch.no_grad():
    o=m.get_text_features(**p(text=[f'a picture of a {t}' for t in txt],padding='max_length',max_length=64,return_tensors='pt')); o=o if torch.is_tensor(o) else o.pooler_output
Z=S@torch.nn.functional.normalize(o,dim=1).numpy().T
keep=[]
OK={'umbrella':['hat'],'horse':['donkey','saddle'],'profile':['beard','bust of a person','human hair','crown'],'vase':['jug','teapot'],'jug':['vase','teapot'],'hand':['human arm'],'foot':['human leg'],'flower':['rose','vase'],'mountain':['landscape','cliff','hill'],'hat':['umbrella'],'cow':['horse'],'sailboat':['rowboat'],'rowboat':['sailboat'],'tower':['building','steeple'],'bridge':['arch']}
for i,x in enumerate(c):
    z=Z[i]; q=z[labs.index(x['l'])]; beat=[(labs+DEC)[j] for j in np.argsort(-z) if z[j]>q]
    beat=[b for b in beat if b not in OK.get(x['l'],[])]
    a=sum(b in labs for b in beat); d=len(beat)-a; s=x['s']
    ok=(s>=.5 and a<=1 and d<=8) or (s>=.35 and a==0 and d<=4) or (s>=.28 and a==0 and d<=1) or (s>=.21 and not beat)
    if x['l'] in('angel','skeleton','spear','bell','pig','veil') : ok=ok and a+d<=1 and s>=.3
    if ok: keep.append(i)
cut={'profile':'face'}; out=[]
for i in keep: c[i]['l']=cut.get(c[i]['l'],c[i]['l']); c[i]['i']=i; out.append(c[i])
# any label needs at least five different works
import collections
n=collections.defaultdict(set); [n[x['l']].add(x['k']) for x in out]
drop={l for l in n if len(n[l])<5}; out=[x for x in out if x['l'] not in drop]
import sys; from PIL import Image
from transformers import AutoImageProcessor
dm=AutoModel.from_pretrained('facebook/dinov2-base').to('mps').eval(); dp=AutoImageProcessor.from_pretrained('facebook/dinov2-base'); V=[]
def crop(k,b):
    im=Image.open(f'{B}/img/{k}.jpg').convert('RGB'); s=max(b[2]-b[0],b[3]-b[1])*1.18; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    return im.crop((int(max(0,cx-s/2)),int(max(0,cy-s/2)),int(min(im.width,cx+s/2)),int(min(im.height,cy+s/2)))).resize((224,224))
for i in range(0,len(out),32):
    with torch.no_grad(): V.append(torch.nn.functional.normalize(dm(**dp(images=[crop(x['k'],x['b']) for x in out[i:i+32]],return_tensors='pt').to('mps')).pooler_output,dim=1).cpu().numpy())
np.savez(B+'/vis.npz',V=np.vstack(V),S=S[[x['i'] for x in out]])
json.dump(out,open(B+'/kept.json','w')); print(len(out),'in',len({x['k'] for x in out}),'works; dropped',drop)
print(sorted([(l,len(n[l])) for l in n if l not in drop],key=lambda a:-a[1]))
