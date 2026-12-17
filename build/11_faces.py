"""Find faces and describe each one: likeness (SFace), overall look including head covering (DINOv2, SigLIP 2), and the angle of the head. Compares pictures only; names nobody."""
import json,os,cv2,numpy as np,torch
from PIL import Image
from transformers import AutoModel,AutoImageProcessor
B=os.path.expanduser('~/personal-projects/connect-the-dots'); W=json.load(open(B+'/site/data.json'))['works']
det=cv2.FaceDetectorYN.create(B+'/facemodels/face_detection_yunet_2023mar.onnx','',(320,320),.72,.3,500); rec=cv2.FaceRecognizerSF.create(B+'/facemodels/face_recognition_sface_2021dec.onnx','')
F=[];Q=[];crops=[]
for k in W:
    im=cv2.imread(f'{B}/img/{k}.jpg'); H,Wd=im.shape[:2]; found=[]
    for z in(1,.5):          # the half-size pass catches faces that fill the frame
        a=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_AREA) if z<1 else im; det.setInputSize((a.shape[1],a.shape[0])); r=det.detect(a)[1]
        for f in(r if r is not None else []):
            g=f.copy(); g[:14]/=z; x,y,w,h=g[:4]
            if min(w,h)<34 or any(abs(x+w/2-o[0]-o[2]/2)<.5*max(w,o[2]) and abs(y+h/2-o[1]-o[3]/2)<.5*max(h,o[3]) for o in found): continue
            found.append(g)
    found.sort(key=lambda g:-g[2]*g[3])
    for g in found[:8]:
        x,y,w,h=[float(v) for v in g[:4]]; e1,e2,ns,m1,m2=g[4:14].reshape(5,2); eye=(e1+e2)/2; mo=(m1+m2)/2; u=mo-eye; L=float(np.linalg.norm(u))+1e-6
        t=float((ns-eye)@np.array([u[1],-u[0]])/L**2)               # nose left or right of the face's midline: which way the head turns
        p=float((ns-eye)@u/L**2); roll=float(np.arctan2(u[0],u[1])); wide=float(np.linalg.norm(e2-e1)/L)
        v=rec.feature(rec.alignCrop(im,g)).ravel(); v=v/np.linalg.norm(v); v2=rec.feature(rec.alignCrop(cv2.flip(im,1),np.r_[Wd-x-w,y,w,h,[Wd-e2[0],e2[1],Wd-e1[0],e1[1],Wd-ns[0],ns[1],Wd-m2[0],m2[1],Wd-m1[0],m1[1]],g[14]].astype('float32'))).ravel(); v=v+v2/np.linalg.norm(v2); v/=np.linalg.norm(v)
        s=max(w,h)*1.75; cx,cy=x+w/2,y+h/2-.1*h; c=im[int(max(0,cy-s/2)):int(min(H,cy+s/2)),int(max(0,cx-s/2)):int(min(Wd,cx+s/2))]
        F.append(dict(k=k,b=[round(max(0,x)),round(max(0,y)),round(min(Wd,x+w)),round(min(H,y+h))],s=round(float(g[14]),3),a=[round(q,3) for q in(t,p,roll,wide)])); Q.append(v); crops.append(Image.fromarray(c[:,:,::-1]).convert('L').convert('RGB').resize((224,224)))   # gray, so the color of the paper doesn't decide it
# faces only the first detector saw: masks, carvings, strict profiles
bad={json.dumps(x) for x in json.load(open(B+'/build/rejects.json'))}
for x in json.load(open(B+'/kept.json')):
    b=x['b']
    if x['l']!='face' or x['k'] not in W or json.dumps([x['k'],'face',b]) in bad: continue
    cx,cy,h=(b[0]+b[2])/2,(b[1]+b[3])/2,max(b[2]-b[0],b[3]-b[1])
    if any(f['k']==x['k'] and abs((f['b'][0]+f['b'][2])/2-cx)<.5*h and abs((f['b'][1]+f['b'][3])/2-cy)<.5*h for f in F): continue
    im=cv2.imread(f"{B}/img/{x['k']}.jpg"); s=h*1.45; c=im[int(max(0,cy-s/2)):int(cy+s/2),int(max(0,cx-s/2)):int(cx+s/2)]
    F.append(dict(k=x['k'],b=b,s=0,a=None)); Q.append(np.zeros_like(Q[0])); crops.append(Image.fromarray(c[:,:,::-1]).convert('L').convert('RGB').resize((224,224)))
def run(a,fn):
    m=AutoModel.from_pretrained(a).to('mps').eval(); p=AutoImageProcessor.from_pretrained(a); o=[]
    for i in range(0,len(crops),32):
        with torch.no_grad(): q=fn(m,p(images=crops[i:i+32],return_tensors='pt').to('mps')); q=q if torch.is_tensor(q) else q.pooler_output; o.append(torch.nn.functional.normalize(q,dim=1).cpu().numpy())
    return np.vstack(o)
np.savez(B+'/faces.npz',Q=np.array(Q),V=run('facebook/dinov2-base',lambda m,x:m(**x)),S=run('google/siglip2-base-patch16-224',lambda m,x:m.get_image_features(**x))); json.dump(F,open(B+'/faces.json','w')); print(len(F),'faces in',len({f['k'] for f in F}),'works')
