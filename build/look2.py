import sys,os; sys.path.insert(0,os.path.expanduser('~/.vital-city/match-cut/build'))
from sheet import *; import numpy as np,random
c=json.load(open(B+'/kept.json')); random.seed(5); V=np.load(B+'/emb.npz')['V']; v=V[[x['i'] for x in c]]
J=random.sample(range(len(c)),112); sheet([(c[i]['k'],c[i]['b'],f"{c[i]['l']} {c[i]['s']:.2f}") for i in J],f'{B}/s_k.png')
Z=v@v.T; P=[]
L=np.array([x['l'] for x in c]); K=np.array([x['k'] for x in c]); Z[(L[:,None]==L[None])|(K[:,None]==K[None])]=0; Z=np.triu(Z)
used=set()
for q in np.argsort(-Z.ravel())[:4000]:
    i,j=divmod(q,len(c)); 
    if i in used or j in used: continue
    used|={i,j}; P+=[(c[i]['k'],c[i]['b'],c[i]['l']+f" {Z[i,j]:.2f}"),(c[j]['k'],c[j]['b'],c[j]['l'])]
    if len(P)>=112: break
sheet(P,f'{B}/s_r.png')
