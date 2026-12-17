"""Cut every picture into small squares; record each square's average color and the character of its surface.
Surface = early layers of VGG-16 on a grayscale, contrast-normalized image, so color and brightness play no part in it."""
import json,os,numpy as np,torch
from PIL import Image
from torchvision.models import vgg16,VGG16_Weights
B=os.path.expanduser('~/personal-projects/connect-the-dots'); W=json.load(open(B+'/site/data.json'))['works']; N=14
net=vgg16(weights=VGG16_Weights.DEFAULT).features[:16].to('mps').eval()
def lab(a):
    a=a/255.; a=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
    x=a@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/np.array([.9505,1,1.089])
    f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
C=[];T=[];G={}
for n,(k,w) in enumerate(W.items()):
    im=Image.open(f'{B}/img/{k}.jpg').convert('RGB'); R=im.width/im.height
    c,r=(N,max(3,round(N/R))) if R>=1 else (max(3,round(N*R)),N); G[k]=[c,r]
    L=lab(np.asarray(im.resize((c*24,r*24),Image.BOX),dtype=float)).reshape(r,24,c,24,3).transpose(0,2,1,3,4).reshape(r*c,576,3)
    m=L.mean(1); C.append(np.c_[m,np.sqrt(((L-m[:,None])**2).sum(2).mean(1))])
    g=np.asarray(im.convert('L').resize((c*56,r*56),Image.LANCZOS),dtype='float32').reshape(r,56,c,56).transpose(0,2,1,3).reshape(-1,56,56)
    sd=g.std((1,2)); g=(g-g.mean((1,2),keepdims=True))/(sd[:,None,None]+6)
    x=torch.tensor(g)[:,None].repeat(1,3,1,1).to('mps'); f=[]
    with torch.no_grad():
        for i,l in enumerate(net):
            x=l(x)
            if i in(3,8,15): f+=[x[:,:,1:-1,1:-1].mean((2,3)),x[:,:,1:-1,1:-1].std((2,3))]
    T.append(np.c_[np.concatenate([q.cpu().numpy() for q in f],1),np.log(sd+1)[:,None]])
    if n%300==0: print(n,flush=True)
C=np.vstack(C);T=np.vstack(T); sd=T[:,-1:]; T=np.sqrt(np.maximum(T[:,:-1],0)); T=(T-T.mean(0))/(T.std(0)+1e-3)
u,s,v=np.linalg.svd(T[::7],full_matrices=False); P=T@v[:15].T; print('variance kept %.2f'%((s[:15]**2).sum()/(s**2).sum()))
P=P/P[:,:1].std()*34; P=np.c_[P,(sd-sd.mean())/sd.std()*30]
Q=np.c_[C[:,0]*2.55,C[:,1]+128,C[:,2]+128,C[:,3]*4,P+128].round().clip(0,255).astype('uint8')
Q.tofile(B+'/site/paint.bin'); json.dump(G,open(B+'/grid.json','w')); print(Q.shape,Q.nbytes//1024,'KB')
