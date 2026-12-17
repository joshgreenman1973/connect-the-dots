"""Pick ~2,000 public-domain works with images from the museum's own dataset, with a quota per type."""
import duckdb, os, json
B=os.path.expanduser('~/personal-projects/connect-the-dots')
Q={'Painting':720,'Print':470,'Drawing and Watercolor':210,'Photograph':110,'Sculpture':150,'Vessel':70,'Ceramics':70,
'Textile':80,'Armor':15,'Arms':20,'Religious/Ritual Object':20,'Funerary Object':20,'Miniature Painting':20,'Furniture':15,
'Costume and Accessories':20,'Architectural fragment':15,'Decorative Arts':15,'Glass':15,'Book':10,'Metalwork':20}
d=duckdb.sql(f"""select id,title,artist_title,artist_display,date_display,date_start,date_end,place_of_origin,medium_display,department_title dept,
 artwork_type_title typ,image_id::varchar image_id,short_description,is_on_view,is_boosted,subject_titles,term_titles,credit_line,
 thumbnail.alt_text alt, thumbnail.width w, thumbnail.height h,
 (is_boosted::int*50+coalesce((boost_rank is not null)::int,0)*20+is_on_view::int*3+(short_description is not null)::int*6+(description is not null)::int*3
  +(not has_not_been_viewed_much)::int*5+least(len(subject_titles),8)*0.4 + (hash(id)%1000)/1000.0) s
 from '{B}/dl/artworks.parquet' where is_public_domain and image_id is not null""").df()
d=d.sort_values('s',ascending=False).drop_duplicates('image_id')
out=[]
for t,n in Q.items():
    g=d[d.typ==t]
    g=g[g.groupby(g.artist_title.fillna('x'+g.id.astype(str))).cumcount()<22]           # no artist swamps the pool
    g=g[g.groupby([g.title.str[:14],g.artist_title.fillna('')]).cumcount()<3]
    out.append(g.head(n))
import pandas as pd
o=pd.concat(out).sort_values('s',ascending=False); o.to_json(B+'/works.json',orient='records')
print(len(o)); print(o.dept.value_counts()); print(o.artist_title.value_counts().head(12)); print(o.title.head(30).tolist())
