import json,os
from PIL import Image,ImageDraw,ImageFont
B=os.path.expanduser('~/.vital-city/match-cut'); O=json.load(open(B+'/who.json')); W={str(w['id']):w for w in json.load(open(B+'/works.json'))}
I=sorted([(k.split('|')[1],k.split('|')[0],v) for k,v in O.items() if v],key=lambda x:(x[0],-x[2]['s'])); json.dump([f'{k}|{r}' for r,k,_ in I],open(B+'/whoidx.json','w'))
F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',12); n=112;C=14
for p in range(0,len(I),168):
    q=I[p:p+168]; S=Image.new('RGB',(C*(n+4),-(-len(q)//C)*(n+32)),'white'); d=ImageDraw.Draw(S)
    for i,(r,k,v) in enumerate(q):
        x,y=i%C*(n+4),i//C*(n+32); im=Image.open(f'{B}/img/{k}.jpg').convert('RGB'); z=n/max(im.size); im=im.resize((max(1,int(im.width*z)),max(1,int(im.height*z)))); S.paste(im,(x,y)); d.rectangle([x+v['b'][0]*z,y+v['b'][1]*z,x+v['b'][2]*z,y+v['b'][3]*z],outline='red',width=2)
        d.text((x,y+n),f"{p+i} {r[:13]}",fill='black',font=F); d.text((x,y+n+14),W[k]['title'][:18],fill='#666',font=F)
    S.save(f'{B}/w_{p//168}.png')
print(len(I))
