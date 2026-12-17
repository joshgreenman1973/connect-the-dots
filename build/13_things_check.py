"""Second opinion on step 12: a different model sees each crop alone and must rank the word near the top of everything on the list. Overlapping finds keep only the best word."""
import json,os,sys,numpy as np,torch,collections
from importlib import import_module
from PIL import Image
from transformers import AutoModel,AutoProcessor,AutoImageProcessor
B=os.path.expanduser('~/personal-projects/connect-the-dots'); sys.path.insert(0,B+'/build'); Q=import_module('12_things').Q
R=json.load(open(B+'/things_raw.json')); path=lambda k:next(p for p in(f'{B}/img/{k}.jpg',f'{B}/imgc/{k}.jpg') if os.path.exists(p))
C=[]
for k,v in R.items():
    W,H=Image.open(path(k)).size
    for l,s,b in v:
        w,h=b[2]-b[0],b[3]-b[1]
        if s>=.2 and max(w,h)>=34 and min(w,h)>=9 and w*h>=1100 and w*h<.6*W*H: C.append(dict(k=k,l=l,s=s,b=b))
print(len(C),'candidates',flush=True)
M='google/siglip2-base-patch16-224'; m=AutoModel.from_pretrained(M).to('mps').eval(); ip=AutoImageProcessor.from_pretrained(M); tp=AutoProcessor.from_pretrained(M); ten=lambda o:o if torch.is_tensor(o) else o.pooler_output
def crops(xs):
    o=[];c=(None,None)
    for x in xs:
        if c[0]!=x['k']: c=(x['k'],Image.open(path(x['k'])).convert('RGB'))
        b=x['b'];s=max(b[2]-b[0],b[3]-b[1])*1.18;cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;im=c[1];o.append(im.crop((int(max(0,cx-s/2)),int(max(0,cy-s/2)),int(min(im.width,cx+s/2)),int(min(im.height,cy+s/2)))).resize((224,224)))
    return o
def run(X,f): 
    o=[]
    for i in range(0,len(X),32):
        with torch.no_grad(): o.append(torch.nn.functional.normalize(f(crops(X[i:i+32])),dim=1).float().cpu().numpy())
    return np.vstack(o)
S=run(C,lambda q:ten(m.get_image_features(**ip(images=q,return_tensors='pt').to('mps'))))
DEC='crowd of people,man standing,woman standing,seated figure,naked man,naked woman,human face,human head with hair,beard,human hand,human foot,human leg,human arm,human torso,piece of cloth,dress,robe,sleeve,armor breastplate,building,wall,rock,grass,blurry dark shape,abstract brushstrokes,bare branches,tree,bush,bust of a person,landscape,frame,gold ornament,stick,handle of a vessel,saddle,church interior,ruins,cliff,hill,stone carving,leaf,strap,wood furniture,pattern,letters and writing,horse,dog,cow,sheep,wheel,sword,spear,angel,wing,hat,helmet,crown,veil,basket,bottle,vase,bowl,jug,book,tower,church steeple,window,doorway,staircase,cloud,flower,bird,sailboat,chair,table'.split(',')
L=list(Q); T=[Q[l].split('|') for l in L]+[[d] for d in DEC]; f=[t for v in T for t in v]; own=np.array([i for i,v in enumerate(T) for _ in v])
with torch.no_grad(): t=ten(m.get_text_features(**tp(text=[f'a picture of a {x}' for x in f],padding='max_length',max_length=64,return_tensors='pt').to('mps')))
z=S@torch.nn.functional.normalize(t,dim=1).float().cpu().numpy().T; Z=np.stack([z[:,own==i].max(1) for i in range(len(T))],1)
N=L+DEC; KIN=[{'top hat','bowler hat','bicorne','feathered hat','straw hat','beret','bonnet','hat'},{'sailboat','fishing boat','warship','barge','rowboat','canoe','gondola','raft','steamboat','shipwreck'},{'cart','carriage','sled','sedan chair','wheel','horse'},{'umbrella','parasol'}]
gen={'flower','bird','hat','tree','horse','table','chair','landscape','bowl','basket','building'}
for i,x in enumerate(C):
    j=L.index(x['l']); up=[N[q] for q in np.flatnonzero(Z[i]>Z[i,j])]; x['r']=len([u for u in up if u not in gen]); x['z']=float(Z[i,j]); x['i']=i
np.save(B+'/things_S.npy',S); json.dump(C,open(B+'/things_all.json','w')); print('saved',len(C))
