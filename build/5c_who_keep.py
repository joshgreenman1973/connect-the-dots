"""Add the located people to the kept details, minus the ones struck by eye."""
import json,os,numpy as np,torch
from PIL import Image
from transformers import AutoModel,AutoImageProcessor
B=os.path.expanduser('~/personal-projects/connect-the-dots'); O=json.load(open(B+'/who.json')); K=json.load(open(B+'/kept.json')); I=[i for i,x in enumerate(K) if not x.get('who') and not x.get('ic')]; c=[K[i] for i in I]; E=np.load(B+'/vis.npz'); assert len(K)==len(E['V']); V,S=E['V'][I],E['S'][I]
no=set(json.load(open(B+'/build/who_rejects.json'))); box=json.load(open(B+'/build/who_boxes.json')) if os.path.exists(B+'/build/who_boxes.json') else {}
NAME={'a king':'a king or emperor','a Hindu god':'a Hindu god or goddess','Bacchus':'Bacchus or a satyr','the devil':'the devil or a demon','a gambler':'a card or chess player'}
NAMED=lambda r:NAME.get(r,r)
n=[dict(k=key.split('|')[0],l=NAMED(key.split('|')[1]),s=.9,b=box.get(key,v['b']),who=1) for key,v in O.items() if v and key not in no and not key.endswith('|the Buddha')]   # the Buddha and bodhisattvas are told apart in 5d
ims=[]
for x in n:
    im=Image.open(f"{B}/img/{x['k']}.jpg").convert('RGB'); b=x['b']; s=max(b[2]-b[0],b[3]-b[1])*1.1; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    ims.append(im.crop((int(max(0,cx-s/2)),int(max(0,cy-s/2)),int(min(im.width,cx+s/2)),int(min(im.height,cy+s/2)))).resize((224,224)))
def run(m,p,fn):
    out=[]
    for i in range(0,len(ims),32):
        with torch.no_grad(): out.append(torch.nn.functional.normalize(fn(m,p(images=ims[i:i+32],return_tensors='pt').to('mps')),dim=1).cpu().numpy())
    return np.vstack(out)
t=lambda o:o if torch.is_tensor(o) else o.pooler_output
a='facebook/dinov2-base'; v2=run(AutoModel.from_pretrained(a).to('mps').eval(),AutoImageProcessor.from_pretrained(a),lambda m,x:m(**x).pooler_output)
a='google/siglip2-base-patch16-224'; s2=run(AutoModel.from_pretrained(a).to('mps').eval(),AutoImageProcessor.from_pretrained(a),lambda m,x:t(m.get_image_features(**x)))
np.savez(B+'/vis.npz',V=np.vstack([V,v2]),S=np.vstack([S,s2])); json.dump(c+n,open(B+'/kept.json','w')); print(len(c),'things +',len(n),'people')
