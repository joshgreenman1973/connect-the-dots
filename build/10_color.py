"""Pack a tiny copy of every picture (64 squares along the long side) into one image. The site reads colors from it."""
import json,os,math,numpy as np
from PIL import Image
B=os.path.expanduser('~/personal-projects/connect-the-dots'); J=json.load(open(B+'/site/data.json')); W=J['works']; N=64; C=45
S=Image.new('RGB',(C*N,-(-len(W)//C)*N)); n=0
for i,k in enumerate(J['order']):
    w=W[str(k)]; R=w['w']/w['h']; h=lambda x:max(1,math.floor(x+.5)); c,r=(N,h(N/R)) if R>=1 else (h(N*R),N); n+=c*r
    a=np.asarray(Image.open(f"{B}/img/{k}.jpg").convert('RGB').resize((c,r),Image.BOX)); a=np.pad(a,((0,N-r),(0,N-c),(0,0)),mode='edge')   # padding keeps JPEG edges clean
    S.paste(Image.fromarray(a),(i%C*N,i//C*N))
S.save(B+'/site/color.jpg',quality=93,subsampling=0); json.dump(n,open(B+'/ncolor.json','w')); print(S.size,f'{n:,} squares',os.path.getsize(B+'/site/color.jpg')//1024,'KB')
