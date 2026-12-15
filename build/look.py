import sys,os; sys.path.insert(0,os.path.expanduser('~/.vital-city/match-cut/build'))
from sheet import *; import numpy as np,random
c=json.load(open(B+'/crops.json')); r=np.load(B+'/emb.npz')['r']; random.seed(2)
for nm,f in {'a':lambda i:c[i]['s']<.3 and r[i]==0,'b':lambda i:c[i]['s']<.3 and 1<=r[i]<4,'c':lambda i:c[i]['s']>=.3 and r[i]==0,'d':lambda i:c[i]['s']>=.3 and 1<=r[i]<5}.items():
    I=[i for i in range(len(c)) if f(i)]; print(nm,len(I)); J=random.sample(I,min(56,len(I)))
    sheet([(c[i]['k'],c[i]['b'],f"{c[i]['l']} {c[i]['s']:.2f}") for i in J],f'{B}/s_{nm}.png')
