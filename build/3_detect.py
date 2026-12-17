"""Find nameable things in each picture with an open-vocabulary detector (OWLv2), run on this machine."""
import json,os,sys,time,torch
from PIL import Image
from transformers import Owlv2Processor, Owlv2ForObjectDetection
from torchvision.ops import batched_nms
B=os.path.expanduser('~/personal-projects/connect-the-dots')
L=[x.strip() for x in """hand, foot, human ear, beard, braided hair, wing, skull, human face in profile, dog, cat, horse, horse head, bird, fish, lion, snake, cow, sheep, goat, monkey, elephant, butterfly, dragon, rabbit, deer, camel, owl, rooster, duck, swan, turtle, insect, seashell, frog, pig, peacock, lobster, donkey,
hat, crown, helmet, umbrella, hand fan, open book, letter, mirror, candle, lantern, chair, bed, table, ladder, wheel, sailboat, rowing boat, anchor, sword, bow, bell, clock, basket, bottle, drinking glass, teapot, bowl, jug, vase, lute, violin, flute, drum, harp, mask, shoe, necklace, earring, smoking pipe, flag, ball, horse-drawn carriage, train, spear, shield, scissors, palette, globe, playing cards, knife, barrel, ribbon bow, halo, cross,
sun, moon, tree, palm tree, flower, rose, apple, orange, grapes, lemon, pear, cloud, mountain, waterfall, ocean wave, fire, smoke, bridge, church steeple, tower, window, doorway, staircase, arch, column, fence, windmill, smokestack, haystack, tent, dome, well, fountain, baby, angel, skeleton, curtain, pillow, parasol, veil, gloves, buttons, coin""".replace('\n',' ').split(',')]
dev='mps'; M='google/owlv2-base-patch16-ensemble'
p=Owlv2Processor.from_pretrained(M); m=Owlv2ForObjectDetection.from_pretrained(M).to(dev).eval()
text=p.tokenizer(['a '+l if l[0] not in 'aeiou' else 'an '+l for l in L],padding='max_length',max_length=16,return_tensors='pt').to(dev)
f=B+'/det.json'; D=json.load(open(f)) if os.path.exists(f) else {}
W=json.load(open(B+'/works.json')); lim=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
t=time.time(); n=0
for w in W:
    k=str(w['id']); q=f'{B}/img/{k}.jpg'
    if k in D or not os.path.exists(q): continue
    try: im=Image.open(q).convert('RGB')
    except Exception: continue
    px=p.image_processor(images=im,return_tensors='pt').pixel_values.to(dev)
    with torch.no_grad(): o=m(input_ids=text.input_ids,attention_mask=text.attention_mask,pixel_values=px)
    s=o.logits[0].sigmoid().cpu(); b=o.pred_boxes[0].cpu(); mx,lab=s.max(1); keep=mx>.2
    S=max(im.size); cx,cy,bw,bh=(b[keep]*S).unbind(1); bx=torch.stack([cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2],1)
    i=batched_nms(bx,mx[keep],lab[keep],.5)
    D[k]={'w':im.width,'h':im.height,'d':[[L[lab[keep][j]],round(mx[keep][j].item(),3),[round(v) for v in bx[j].tolist()]] for j in i.tolist()]}
    n+=1
    if n%50==0: json.dump(D,open(f,'w')); print(n,round(time.time()-t),flush=True)
    if n>=lim: break
json.dump(D,open(f,'w')); print('done',len(D),round(time.time()-t))
