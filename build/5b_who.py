"""Find each person the museum's records name. The record says who is there; the detector only says where."""
import sys,os,json,re,torch; B=os.path.expanduser('~/personal-projects/connect-the-dots'); sys.path.insert(0,B+'/build')
from roles import WHO; from PIL import Image; from transformers import Owlv2Processor,Owlv2ForObjectDetection
M='google/owlv2-base-patch16-ensemble'; p=Owlv2Processor.from_pretrained(M); m=Owlv2ForObjectDetection.from_pretrained(M).to('mps').eval()
f=B+'/who.json'; O=json.load(open(f)) if os.path.exists(f) else {}
tx={r:p.tokenizer(v[2],padding='max_length',max_length=16,return_tensors='pt').to('mps') for r,v in WHO.items()}
D=json.load(open(B+'/det.json')); n=0
for w in json.load(open(B+'/works.json')):
    k=str(w['id'])
    if k not in D: continue
    t=(w['title'] or '')+' . '+(w['alt'] or ''); g=[x.lower() for x in w['subject_titles'] or []]
    R=[r for r,(a,b,_) in WHO.items() if re.search(a,t,re.I) or any(re.search(b,x) for x in g)]
    R=[r for r in R if f'{k}|{r}' not in O]
    if not R: continue
    im=Image.open(f'{B}/img/{k}.jpg').convert('RGB'); px=p.image_processor(images=im,return_tensors='pt').pixel_values.to('mps'); S=max(im.size)
    with torch.no_grad(): o=m(input_ids=torch.cat([tx[r].input_ids for r in R]),attention_mask=torch.cat([tx[r].attention_mask for r in R]),pixel_values=px)
    Z=o.logits[0].sigmoid().cpu(); b=o.pred_boxes[0].cpu()*S; at=0
    for r in R:
        s=Z[:,at:at+len(WHO[r][2])].max(1).values; at+=len(WHO[r][2]); best=None
        for i in s.argsort(descending=True)[:40].tolist():
            cx,cy,bw,bh=b[i].tolist(); x0,y0,x1,y1=max(0,cx-bw/2),max(0,cy-bh/2),min(im.width,cx+bw/2),min(im.height,cy+bh/2); a=(x1-x0)*(y1-y0)/(im.width*im.height)
            if x1-x0<24 or y1-y0<24 or a<.004 or a>.93: continue
            best=dict(s=round(s[i].item(),3),b=[round(v) for v in(x0,y0,x1,y1)]); break
        O[f'{k}|{r}']=best; n+=1
    if n%100<len(R): json.dump(O,open(f,'w'))
json.dump(O,open(f,'w')); print(len(O),'pairs;',sum(v is None for v in O.values()),'not found')
