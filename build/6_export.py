"""Choose where every detail and every idea leads, and write the site's data file."""
import json,os,sys,collections,random,re,numpy as np
B=os.path.expanduser('~/personal-projects/connect-the-dots'); random.seed(7)
W={str(w['id']):w for w in json.load(open(B+'/works.json'))}; D=json.load(open(B+'/det.json'))
c=json.load(open(B+'/kept.json')); E=np.load(B+'/vis.npz'); V=E['V']; S=E['S']
bad={json.dumps(x) for x in json.load(open(B+'/build/rejects.json'))}   # details struck by eye: [work, word, box]
# then the corrections made while checking every box (names.py)
sys.path.insert(0,B+'/build'); from names import NAMES,FIGURE,fix
for t in {(l,i.split('@')[0]) for l,T in NAMES.items() for v in T.values() for i in v.split() if i!='*'}: assert any((x['l'],x['k'])==t for x in c),('nothing to correct',t)
for x in c:
    if json.dumps([x['k'],x['l'],x['b']]) in bad: x['no']=1
    l=fix(x,D[x['k']]['w'],D[x['k']]['h'])
    if l is None: x['no']=1
    elif l!=x['l']: x['l']=l; x.update({'who':1} if l in FIGURE else {})
# faces come from their own step (11), which looks harder for them and knows how to compare them
if os.path.exists(B+'/faces.json'):
    F=json.load(open(B+'/faces.json')); Z=np.load(B+'/faces.npz'); fb={json.dumps(x) for x in json.load(open(B+'/build/face_rejects.json'))}; N0=len(c)
    c=c+[dict(k=f['k'],l='face',s=.5,b=f['b'],f=j) for j,f in enumerate(F) if json.dumps([f['k'],f['b']]) not in fb]
    A=np.array([f['a'] or [np.nan]*4 for f in F],float); z=lambda M:(M-np.median(M))/M[np.triu_indices(len(M),1)].std()
    gap=lambda i,s:np.minimum(3,np.abs(A[:,None,i]-A[None,:,i])/s)
    LIKE=z(Z['V']@Z['V'].T)+z(Z['S']@Z['S'].T)+.35*z(Z['Q']@Z['Q'].T)-.4*np.nan_to_num(gap(0,.18)+.5*gap(1,.12)+.5*gap(2,.3),nan=1.5)
FIRST=set(json.load(open(B+'/build/openings.json')))   # where the site may open: works whose first few matches were judged strong by eye
IDEAS={'leisure':'leisure','death':'death,mummies,funerary art','love':'love','war':'war,battles,battle','violence':'violence','music':'music,musicians','dance':'dancers,dance,ballet','work':'work,labor','eating':'dining,feast','drinking':'drinking','wealth':'wealth,luxury','prayer':'prayer,praying','motherhood':'mother,mothers,mother and child','fatherhood':'fathers,father','mourning':'mourning','beauty':'beauty','night':'night,night scenes','sleep':'sleep,sleeping','reading':'reading','writing':'writing','winter':'winter,snow','summer':'summer','storms':'storms,storm','travel':'travel','ritual':'ritual,rituals,offering','sacrifice':'sacrifice','ruins':'ruins','hunting':'hunting,hunter','fishing':'fishing,fisherman','reflections':'reflections','youth':'youth','poetry':'poetry','light':'light','farm life':'farm,farm life,agriculture','city life':'urban life','the supernatural':'supernatural,super/natural,mysteries/fantasies,monsters','bathing':'bathers,bathing','royalty':'king,kings,royalty,royal,queens','theater':'performance,performers,actors (performing artists),theater','marriage':'marriages/weddings','self-portraiture':'self-portraits','poverty':'poverty','sewing':'sewing'}
def artist(w):
    a=w['artist_title'] or (w['artist_display'] or '').split('\n')[0]; return a or (w['place_of_origin'] or 'Artist unknown')
# where a picture has the specific thing, don't also offer the vaguer word for it
VAGUE={'hat':'top hat,bowler hat,straw hat,plumed hat,bonnet,turban,helmet','bird':'dove,duck,swallow,crow,crane or heron,peacock,parrot,chicken,rooster','chicken':'rooster','flower':'rose,water lily or lotus,blossoming branch,bouquet','rose':'bouquet','chair':'armchair,park bench','sailboat':'tall ship','rowboat':'canoe','cart or wagon':'carriage','jug':'teapot,kettle','lantern':'streetlight','tower':'steeple','crown':'wreath','deer':'dead game','rabbit':'dead game'}
has=collections.defaultdict(set); [has[x['k']].add(x['l']) for x in c if not x.get('no')]
often=collections.Counter(l for v in has.values() for l in v); vague=lambda x:any(often[l]>=4 and l in has[x['k']] for l in VAGUE.get(x['l'],'').split(','))
X=collections.defaultdict(list); n=collections.Counter()
order=sorted(range(len(c)),key=lambda i:-(9*bool(c[i].get('who'))+5*bool(c[i].get('sy'))+.35*bool(c[i].get('th'))+c[i]['s']+min(.3,((c[i]['b'][2]-c[i]['b'][0])*(c[i]['b'][3]-c[i]['b'][1]))/(D[c[i]['k']]['w']*D[c[i]['k']]['h']))))
for i in order:
    x=c[i]; k=x['k']
    if (x['l']=='face' and 'f' not in x) or vague(x) or x.get('no') or n[k,x['l']]>=(5 if x['l']=='face' else 3) or (n[k,x['l']]==0 and len({y['l'] for y in X[k]})>=12): continue
    n[k,x['l']]+=1; X[k].append(dict(l=x['l'],q=i,who=x.get('who'),sy=x.get('sy')))
for k,w in W.items():
    if k not in D: continue
    T={t.lower() for t in (w['subject_titles'] or [])}; h=[i for i,t in IDEAS.items() if T&set(t.split(','))]
    for i in h[:4]: X[k].append(dict(l=i,q=None))
cnt=collections.defaultdict(set)
for k,v in X.items(): [cnt[(y['l'],y['q'] is None)].add(k) for y in v]
for k in list(X): X[k]=[y for y in X[k] if len(cnt[(y['l'],y['q'] is None)])>=(3 if y.get('who') or y.get('sy') else 4)]
X={k:v for k,v in X.items() if v}; ex={k:len({y['l'] for y in v}) for k,v in X.items()}
# a work with a single exit would trap people in one subject

use=collections.Counter(); by=collections.defaultdict(list)
for k,v in X.items():
    for j,y in enumerate(v): by[(y['l'],y['q'] is None)].append((k,j,y['q']))
yr=lambda k:W[k]['date_start'] if W[k]['date_start'] is not None else 1800
def far(a,b): return .05*(W[a]['dept']!=W[b]['dept'])+.05*(abs(yr(a)-yr(b))>=100)+.03*(W[a]['typ']!=W[b]['typ'])+.07*min(ex[b],4)-.12*(ex[b]==1)-.025*use[b]-(1 if artist(W[a])==artist(W[b]) and W[a]['artist_title'] else 0)
out={}
for k in random.sample(sorted(X),len(X)):
    for y in X[k]:
        P=[p for p in by[(y['l'],y['q'] is None)] if p[0]!=k]
        sc=[] if y['l']=='face' else [(( .6*float(V[y['q']]@V[q])+.4*float(S[y['q']]@S[q]) if q is not None else random.random()*.25)+far(k,a),a,j) for a,j,q in P]
        if y['l']=='face': sc=[(float(LIKE[c[y['q']]['f'],c[q]['f']])+(.03*far(k,a) if far(k,a)>-.5 else -99)-.12*use[a],a,j) for a,j,q in P]   # likeness decides; variety only breaks ties
        sc=[z for z in sc if y['q'] is None or y['l']=='face' or z[0]<1.2]; sc.sort(reverse=True); to=[];g=set()
        for s,a,j in sc:
            if a in g: continue
            g.add(a); to.append([int(a),j]); 
            if len(to)==4: break
        y['to']=to
        for r,(a,_) in enumerate(to[:2]): use[str(a)]+=(.25 if y['l']=='face' else 1)*(1-.5*r)
for k,v in X.items():
    w=W[k]; d=D[k]; m=(w['medium_display'] or '').split(';')[0].split('\n')[0]; m=m[:1].lower()+m[1:]
    o=[]
    for y in v:
        e={'l':y['l'],'to':y['to']}
        if y.get('who'): e['w']=1
        if y['q'] is not None: b=c[y['q']]['b']; e['b']=[round(b[0]/d['w'],4),round(b[1]/d['h'],4),round((b[2]-b[0])/d['w'],4),round((b[3]-b[1])/d['h'],4)]
        o.append(e)
    r=dict(t=re.sub('<[^>]+>','',w['title']),a=artist(w),d=re.sub(r'^n\.?d\.?$','',w['date_display'] or ''),m=m if len(m)<48 else '',i=w['image_id'],w=d['w'],h=d['h'],x=o)
    if w['alt']: r['alt']=w['alt']
    if k in FIRST: r['s']=1
    out[k]=r
nd=sum(1 for v in X.values() for y in v if y['q'] is not None); who={y['l'] for v in X.values() for y in v if y.get('who')}; npeople=sum(1 for v in X.values() for y in v if y.get('who')); nd-=npeople; labels=sorted({y['l'] for v in X.values() for y in v if y['q'] is not None}-who); ideas={y['l'] for v in X.values() for y in v if y['q'] is None}
how=open(B+'/build/how.html').read().format(works=f'{len(out):,}',details=f'{nd:,}',labels=len(labels),ideas=len(ideas),people=f'{npeople:,}',looked=f'{len(D):,}')
why=json.load(open(B+'/build/why.json')); lost=set(why)-{y['l'] for v in X.values() for y in v}; assert not lost,lost
json.dump({'works':out,'how':how,'why':why},open(B+'/site/data.json','w'),ensure_ascii=False,separators=(',',':'))
into=collections.Counter(str(t[0]) for v in X.values() for y in v for t in y['to'])
print(len(out),'works',nd,'details',len(labels),'labels',len(ideas),'ideas; starts',sum('s' in r for r in out.values()),'; never reached',sum(k not in into for k in out),'; most reached',into.most_common(3),'; single exit',sum(ex[k]==1 for k in out)); print(os.path.getsize(B+'/site/data.json')//1024,'KB'); print(len(who),{l:len(cnt[(l,False)]) for l in who}); print({l:len(cnt[(l,True)]) for l in ideas})
