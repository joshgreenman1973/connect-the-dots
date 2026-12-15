import sys,os,json,re,collections; B=os.path.expanduser('~/.vital-city/match-cut'); sys.path.insert(0,B+'/build'); from roles import WHO
D=json.load(open(B+'/det.json')); n=collections.defaultdict(list)
for w in json.load(open(B+'/works.json')):
    if str(w['id']) not in D: continue
    t=(w['title'] or '')+' . '+(w['alt'] or ''); g=[x.lower() for x in w['subject_titles'] or []]
    for k,(a,b,_) in WHO.items():
        if re.search(a,t,re.I) or any(re.search(b,x) for x in g): n[k].append(w['title'][:45])
for k,v in sorted(n.items(),key=lambda x:-len(x[1])): print(k,len(v),'|',' ; '.join(v[::max(1,len(v)//4)][:4]))
print(len(set(WHO)-set(n)),sum(map(len,n.values())))
