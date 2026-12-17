"""Find people in each picture and trace their joints (17 points: nose, eyes, ears, shoulders, elbows, wrists, hips, knees, ankles)."""
import json,os,torch
from PIL import Image
from transformers import AutoProcessor,RTDetrForObjectDetection,RTDetrImageProcessor,VitPoseForPoseEstimation
B=os.path.expanduser('~/personal-projects/connect-the-dots'); W=json.load(open(B+'/site/data.json'))['works']; dev='mps'
f=B+'/pose.json'; O=json.load(open(f)) if os.path.exists(f) else {}
D='PekingU/rtdetr_r50vd_coco_o365'; dp=RTDetrImageProcessor.from_pretrained(D); dm=RTDetrForObjectDetection.from_pretrained(D).to(dev).eval()
V='usyd-community/vitpose-base-simple'; vp=AutoProcessor.from_pretrained(V); vm=VitPoseForPoseEstimation.from_pretrained(V).to(dev).eval()
for n,k in enumerate(W):
    if k in O: continue
    im=Image.open(f'{B}/img/{k}.jpg').convert('RGB')
    with torch.no_grad(): o=dm(**dp(images=im,return_tensors='pt').to(dev))
    o.logits=o.logits.cpu(); o.pred_boxes=o.pred_boxes.cpu()
    r=dp.post_process_object_detection(o,target_sizes=torch.tensor([[im.height,im.width]]),threshold=.4)[0]
    bx=[b.tolist() for b,l in zip(r['boxes'],r['labels']) if l==0]; bx=[[a,b,c-a,d-b] for a,b,c,d in bx if d-b>70 and c-a>25]
    bx=sorted(bx,key=lambda b:-b[2]*b[3])[:8]; O[k]=[]
    if bx:
        i=vp(im,boxes=[bx],return_tensors='pt').to(dev)
        with torch.no_grad(): q=vm(**i)
        q.heatmaps=q.heatmaps.cpu()
        for b,p in zip(bx,vp.post_process_pose_estimation(q,boxes=[bx],threshold=0.0)[0]):
            s=torch.zeros(17); X=torch.zeros(17,2); s[p['labels']]=p['scores'].float(); X[p['labels']]=p['keypoints'].float()
            O[k].append(dict(b=[round(v) for v in b],p=[[round(a),round(c),round(float(t),2)] for (a,c),t in zip(X.tolist(),s)]))
    if n%200==0: json.dump(O,open(f,'w')); print(n,len(W),sum(map(len,O.values())),flush=True)
json.dump(O,open(f,'w')); print('done',len(O),sum(map(len,O.values())))
