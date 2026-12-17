"""Top up the pool with works picturing kinds of people it was short on."""
import duckdb,json,os,re,sys,collections
B=os.path.expanduser('~/personal-projects/connect-the-dots'); sys.path.insert(0,B+'/build'); from roles import WHO
WANT={'a president':45,'a farmer':45,'a miner':15,'a worker':55,'a king':20,'a queen':20,'a beggar':25,'a fisherman':25,'a hunter':20,'a servant':15,'a doctor':15,'a gambler':12,'the devil':15,'a witch':10,'a musician':20,'a dancer':15,'an actor':20,'the Buddha':15,'a Hindu god':10,'Hercules':8,'Diana':8,'a sailor':15,'a reader':12,'an artist':20,'a shepherd':10,'a courtesan':10}
old=json.load(open(B+'/works.json')); have={w['id'] for w in old}; pics={w['image_id'] for w in old}
if any(w.get('x') for w in old): sys.exit('already topped up')
d=duckdb.sql(f"""select id,title,artist_title,artist_display,date_display,date_start,date_end,place_of_origin,medium_display,department_title dept,artwork_type_title typ,image_id::varchar image_id,
 short_description,is_on_view,is_boosted,subject_titles,term_titles,credit_line,thumbnail.alt_text alt,thumbnail.width w,thumbnail.height h,
 ((not has_not_been_viewed_much)::int*5+(description is not null)::int*3+is_on_view::int*3+(artwork_type_title in('Painting','Photograph'))::int*4+(hash(id)%1000)/400.0) s
 from '{B}/dl/artworks.parquet' where is_public_domain and image_id is not null and artwork_type_title in('Painting','Print','Drawing and Watercolor','Photograph','Sculpture','Miniature Painting')""").df()
d=d[~d.id.isin(have)&~d.image_id.isin(pics)].sort_values('s',ascending=False); rows=json.loads(d.to_json(orient='records')); got=collections.Counter(); art=collections.Counter(); new=[]
for w in rows:
    t=w['title'] or ''
    for r,n in WANT.items():
        if got[r]<n and re.search(WHO[r][0],t,re.I) and art[r,w['artist_title']]<4 and w['image_id'] not in pics:
            got[r]+=1; art[r,w['artist_title']]+=1; pics.add(w['image_id']); w['x']=r; new.append(w); break
json.dump(old+new,open(B+'/works.json','w')); print(len(new),dict(got))
for r in('a president','a worker','a farmer'): print(r,[w['title'][:50] for w in new if w['x']==r])
