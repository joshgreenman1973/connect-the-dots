"""One image at a time, one second apart, at the 843px size the museum asks people to use."""
import json,os,time,requests
B=os.path.expanduser('~/personal-projects/connect-the-dots'); s=requests.Session(); s.headers['User-Agent']='match-cut-art-project/1.0'
bad=0
# works the server already refused once are left alone
skip={l.split()[0] for f in('fetch1.log',) if os.path.exists(B+'/'+f) for l in open(B+'/'+f) if len(l.split())==2}
for i,w in enumerate(json.load(open(B+'/works.json'))):
    if str(w['id']) in skip: continue
    p=f"{B}/img/{w['id']}.jpg"
    if os.path.exists(p): continue
    try:
        r=s.get(f"https://www.artic.edu/iiif/2/{w['image_id']}/full/843,/0/default.jpg",timeout=40)
        if r.ok and r.headers.get('content-type','').startswith('image'): open(p,'wb').write(r.content); bad=0
        else:
            print(w['id'],r.status_code,flush=True); bad+=1
            if bad>=10: raise SystemExit('ten failures in a row, stopping')
    except requests.RequestException as e: print(w['id'],e,flush=True)
    time.sleep(1)
    if i%100==0: print(i,flush=True)
