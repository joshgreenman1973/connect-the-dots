import json,os,sys
from PIL import Image,ImageDraw,ImageFont
B=os.path.expanduser('~/.vital-city/match-cut')
F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',13)
def crop(k,b,n,pad=.25):
    im=Image.open(f'{B}/img/{k}.jpg').convert('RGB'); x0,y0,x1,y1=b; s=max(x1-x0,y1-y0)*(1+pad); cx,cy=(x0+x1)/2,(y0+y1)/2
    return im.crop((int(cx-s/2),int(cy-s/2),int(cx+s/2),int(cy+s/2))).resize((n,n))
def sheet(items,out,n=104,cols=14):
    rows=-(-len(items)//cols); S=Image.new('RGB',(cols*(n+4),rows*(n+20)),'white'); d=ImageDraw.Draw(S)
    for i,(k,b,t) in enumerate(items):
        x,y=i%cols*(n+4),i//cols*(n+20); S.paste(crop(k,b,n),(x,y)); d.text((x,y+n+2),t[:17],fill='black',font=F)
    S.save(out)
