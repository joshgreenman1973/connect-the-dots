import sys,os; sys.path.insert(0,os.path.expanduser('~/.vital-city/match-cut/build'))
from sheet import *; import collections
c=json.load(open(B+'/kept.json')); n=collections.Counter(x['l'] for x in c); skip={'face','foot','hand','vase','hat','horse','beard','mountain','baby','jug','ear','dog'}
I=sorted([i for i,x in enumerate(c) if x['l'] not in skip],key=lambda i:(c[i]['l'],c[i]['s'])); print(len(I))
for p in range(0,len(I),280): sheet([(c[i]['k'],c[i]['b'],f"{i} {c[i]['l']}") for i in I[p:p+280]],f'{B}/r_{p//280}.png',n=84,cols=18)
