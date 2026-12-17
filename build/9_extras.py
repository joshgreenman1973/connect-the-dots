"""Add to the site's data: the museum's facts for each work, the paint grid, and pose matches. Run after 6, 7 and 8."""
import json,os,re,collections,html,duckdb,numpy as np
B=os.path.expanduser('~/personal-projects/connect-the-dots'); J=json.load(open(B+'/site/data.json')); W=J['works']; G=json.load(open(B+'/grid.json'))
assert set(G)==set(W),'paint grid is out of step: rerun 7_paint.py'
W={k:W[k] for k in G}; J['works']=W   # same order as the paint file
R=duckdb.sql(f"select id,artist_display ad,place_of_origin po,medium_display md,dimensions dm,credit_line cl,main_reference_number rn,gallery_title gt,is_on_view ov,description ds,artwork_type_title ty,department_title dp,style_title st,date_start d0,date_end d1,artist_id ai from '{B}/dl/artworks.parquet' where id in ({','.join(W)})").df()
people=set(duckdb.sql(f"select id from '{B}/dl/agents.parquet' where birth_date is not null").df().id.tolist())
R=R.astype(object).where(R.notna(),None); notes={}
def clean(s): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',s))).strip()
for r in R.to_dict('records'):
    w=W[str(r['id'])]; w['g']=G[str(r['id'])]; w['y']=r['ty']
    L=[x.strip() for x in (r['ad'] or '').split('\n') if x.strip()]
    w['ad']=L[0] if L else w['a']
    if len(L)>1: w['ad']+=' ('+', '.join(L[1:])+')' if '(' not in w['ad'] else '; '+'; '.join(L[1:])
    md=(r['md'] or '').replace('\n','; ').strip(); w['md']=md[:1].upper()+md[1:]
    for a,b in(('po','po'),('dm','dm'),('cl','cl'),('rn','rn'),('dp','dp'),('st','st')):
        if r[b]: w[a]=clean(str(r[b]))
    if r['ov'] and r['gt']: w['gt']=r['gt']
    if r['ds']:
        P=[clean(p) for p in re.split(r'</p>|<br\s*/?>\s*<br\s*/?>|\n\n',r['ds'])]; notes[str(r['id'])]=[p for p in P if p]
    if r['ai'] is not None and int(r['ai']) in people: w['ai']=int(r['ai'])
    if r['d0'] is not None: w['yr']=[int(r['d0']),int(r['d1'] if r['d1'] is not None else r['d0'])]
    cl=clean(r['cl'] or ''); m=re.search(r'(?:[Gg]ift of|[Bb]equest of|[Rr]estricted gift of) ([^;,(]+)',cl) or re.match(r'(?:The )?(.+? (?:Collection|Fund|Endowment))',cl)
    if m and len(m[1])<60: w['dn']=m[1].strip()
    w.pop('m',None)
# works that belong together (sets.py) and the museum's own style tags, where the tag names a movement and the date fits it
import sys; sys.path.insert(0,B+'/build'); from sets import SETS,VERSIONS
for f,T in (('se',SETS),('vr',VERSIONS)):
    for n,row in enumerate(T.split('\n')):
        ids=row.split(); assert len(ids)>1 and all(i in W for i in ids),(f,row)
        for i in ids: assert f not in W[i],(f,i,'in two groups'); W[i][f]=n
MOVE={'Impressionism':(1860,1920),'Post-Impressionism':(1880,1912),'Realism':(1840,1900),'Pictorialism':(1885,1920),'Renaissance':(1400,1600),'Mannerism':(1520,1620),'Rococo':(1700,1790),'Neoclassicism':(1750,1830),'Folk Art':(1700,1900),'Barbizon School':(1830,1880)}
for w in W.values():
    m=MOVE.get(w.get('st'))
    if m and w.get('yr') and m[0]<=w['yr'][0] and w['yr'][1]<=m[1]: w['mv']=w['st']
json.dump(notes,open(B+'/site/notes.json','w'),ensure_ascii=False,separators=(',',':'))
# poses
P=[];O=json.load(open(B+'/pose.json')); BODY=list(range(5,17)); wt=np.array([.6,.6,1,1,1.3,1.3,.6,.6,1,1,1,1])
for k,v in O.items():
    if k not in W: continue
    for q in v:
        p=np.array(q['p'],float); x=p[5:,:2]; s=p[5:,2]>.4
        if not(s[0] and s[1] and s[6] and s[7] and s[2:6].sum()>=3 and s[8:10].sum()==2 and s.sum()>=10): continue
        x0,y0=x[s].min(0); x1,y1=x[s].max(0)
        if max(y1-y0,x1-x0)<75: continue
        if p[0,2]>.4: y0=min(y0,p[0,1]-.06*(y1-y0))
        c=(x[s]*wt[s,None]).sum(0)/wt[s].sum(); z=np.sqrt((((x[s]-c)**2).sum(1)*wt[s]).sum()/wt[s].sum()); X=(x-c)/z
        if any(u['k']==k and abs(u['r'][0]-x0)+abs(u['r'][1]-y0)+abs(u['r'][2]-x1)<.25*(y1-y0) for u in P): continue
        P.append(dict(k=k,X=X,s=s,raw=p,r=(x0,y0,x1,y1)))
X=np.stack([p['X'] for p in P]);S=np.stack([p['s'] for p in P]); D=np.zeros((len(P),len(P)))
for i in range(len(P)):
    m=S[i]&S; w_=m*wt; D[i]=np.sqrt((((X[i]-X)**2).sum(2)*w_).sum(1)/w_.sum(1))+(m.sum(1)<10)*9
K=np.array([p['k'] for p in P]); A=np.array([W[k]['a'] for k in K]); dep=np.array([W[k].get('dp','') for k in K])
D[(K[:,None]==K)]=9; D+=.6*(A[:,None]==A); rare=np.sort(D,1)[:,:40].mean(1)
best=D.min(1); print(len(P),'poses in',len(set(K)),'works; nearest-match distance quantiles',np.quantile(best,[.1,.25,.5,.75,.9]).round(2))
np.savez(B+'/posed.npz',D=D); json.dump([dict(k=p['k'],r=[float(v) for v in p['r']]) for p in P],open(B+'/poses.json','w'))
TH=.30; ok=[i for i in range(len(P)) if best[i]<=TH]; by=collections.defaultdict(list)
for i in ok: by[P[i]['k']].append(i)
slot={}
for k,v in by.items():
    v.sort(key=lambda i:-rare[i]); 
    for j,i in enumerate(v): slot[i]=j
use=collections.Counter()
for k,v in by.items():
    d=W[k]; out=[]
    from PIL import Image
    iw,ih=d['w'],d['h']
    for i in v:
        x0,y0,x1,y1=P[i]['r']; pad=.05*max(x1-x0,y1-y0); to=[];g=set()
        for j in np.argsort(D[i]-.03*(dep!=dep[i])+[.01*use[P[q]['k']] for q in range(len(P))]):
            if D[i,j]>TH+.05 or len(to)==4: break
            if int(j) in slot and P[j]['k'] not in g: g.add(P[j]['k']); to.append([int(P[j]['k']),slot[int(j)]])
        if to: use[str(to[0][0])]+=1
        raw=P[i]['raw']; out.append(dict(b=[round(max(0,x0-pad)/iw,4),round(max(0,y0-pad)/ih,4),round((x1-x0+2*pad)/iw,4),round((y1-y0+2*pad)/ih,4)],k=[[round(a/iw,3),round(b/ih,3)] if s>.4 else 0 for a,b,s in raw],to=to))
    d['p']=out
for w in W.values():
    if 'p' in w: assert all(q['to'] for q in w['p'])
J['order']=list(W); J['poses']=len(ok); J['squares']=sum(a*b for a,b in G.values())
h=open(B+'/build/how2.html').read() if os.path.exists(B+'/build/how2.html') else ''
J['how']=J['how'].replace('<!--more-->',h.format(poses=f"{len(ok):,}",squares=f"{J['squares']:,}",fine=f"{json.load(open(B+'/ncolor.json')):,}"))
json.dump(J,open(B+'/site/data.json','w'),ensure_ascii=False,separators=(',',':'))
print('usable poses',len(ok),'in',len(by),'works; notes',len(notes)); print({f:os.path.getsize(B+'/site/'+f)//1024 for f in('data.json','notes.json','paint.bin')})
