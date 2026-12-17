"""A second, wider look for nameable things, with several wordings for each. Same detector as step 3."""
import json,os,time,torch,numpy as np
from PIL import Image
from transformers import Owlv2Processor,Owlv2ForObjectDetection
B=os.path.expanduser('~/personal-projects/connect-the-dots'); M='google/owlv2-base-patch16-ensemble'
Q=dict(x.split('=') if '=' in x else (x,x) for x in (y.strip() for y in """streetlight=street lamp|lamppost|gas streetlight on a pole
bicycle=bicycle|tricycle
carriage=horse-drawn carriage|stagecoach
cart=horse-drawn cart|farm wagon|hand cart
car=automobile
train=train|steam locomotive
railroad track=railroad track
steamboat=steamboat|steamship
gondola=gondola boat
sailboat
rowboat=rowing boat
canoe=canoe|kayak
fishing boat
warship=sailing warship with cannons|three-masted ship
barge=barge|river barge
raft
shipwreck
sled=sled|sleigh
wheelbarrow
sedan chair=sedan chair|palanquin
cannon
sign=shop sign|street sign
poster=poster on a wall
awning
balcony
bench=park bench
gate=iron gate|city gate
chimney
windmill
lighthouse
clothesline=laundry hanging on a line
telegraph pole=telegraph pole|utility pole
crane=construction crane
scaffolding
pyramid
obelisk
tombstone=tombstone|gravestone
coffin
fountain=water fountain
well=stone water well
statue=statue on a pedestal
pagoda
lantern=paper lantern|hanging lantern
torch=flaming torch
candle=candle|candlestick
chandelier
fireplace
stove
campfire
clock=clock|clock tower face
hourglass
eyeglasses
monocle
top hat
turban
bonnet
straw hat
crutch
cane=walking stick
apron
mustache
ruff=ruff collar
bow tie
necktie=necktie|cravat
shawl
scarf=neck scarf
sash=sash around the waist
medal=medal pinned to a coat
epaulette=epaulette|military shoulder decoration
brooch
pearls=pearl necklace
hair ribbon=hair bow|ribbon in hair
tiara
bowler hat
beret
bicorne=bicorne hat|tricorne hat
feathered hat=hat with a feather
fur muff=fur hand muff
glove=glove|mitten
hand fan=folding fan
parasol
cape
kimono
corset
stockings
earring
bracelet
ring=finger ring
pocket watch
handbag=handbag|purse
suitcase=suitcase|luggage trunk
bucket
broom
axe
hammer
scythe=scythe|sickle
plow
rake=rake|pitchfork
shovel
saw
anvil
whip
spinning wheel
fishing rod
fishing net
oar
rope=coiled rope
birdcage
easel=painter's easel
paint palette
piano
guitar
trumpet=trumpet|horn instrument
cello
bagpipes
tambourine
lute
violin
double bass=double bass|viola da gamba
harp
lyre
flute=flute|recorder
panpipes
oboe=oboe|clarinet
bugle=bugle|hunting horn
trombone
tuba
drum=drum|kettledrum
cymbals
triangle instrument
harpsichord=harpsichord|spinet
pipe organ
hurdy-gurdy
accordion=accordion|concertina
banjo
mandolin
shamisen
koto=koto zither
zither
biwa=biwa lute
sitar=sitar|veena
hand drum
gong
bell
conch shell trumpet
castanets
music stand
sheet music
newspaper
scroll=unrolled scroll
quill=quill pen
key
kite
swing
doll
toy=toy horse|toy
hoop=rolling hoop
dice
chessboard
pistol=pistol|revolver
rifle=rifle|musket
bow and arrow
quiver=quiver of arrows
bread=loaf of bread
cheese=wheel of cheese
wine=glass of wine
lemon
cherries=bunch of cherries
peach=peach fruit|apricot
apple=apple fruit
pear=pear fruit
orange=orange fruit
grapes=bunch of grapes
plum=plum fruit
fig=fig fruit
pomegranate=pomegranate|cut pomegranate
strawberries=strawberry|bowl of strawberries
raspberries=raspberry|blackberry
banana
walnut=walnut|hazelnut
olive
quince
cabbage=cabbage|lettuce
onion=onion|garlic bulb
carrot
artichoke
asparagus=bunch of asparagus
cucumber
corn=ear of corn
mushroom
turnip=turnip|radish
pea pod
egg=egg|bowl of eggs
ham=ham|piece of meat
dead rabbit=dead hare
dead bird=dead bird hanging|dead game bird
fish=dead fish on a plate
pie=pie|cake
salt cellar
pitcher=pewter pitcher|silver pitcher
copper pot=copper pot|cooking pot
pumpkin
melon=melon|watermelon
pineapple
oyster=oyster|clam
kettle
plate=dinner plate
bouquet
wreath=laurel wreath
sunflower
lily=lily flower
tulip=tulip flower
iris=iris flower
peony=peony flower
poppy=poppy flower
carnation=carnation flower
daisy=daisy flower
chrysanthemum=chrysanthemum flower
water lily=water lily|lotus flower
rose=rose flower
orchid
daffodil=daffodil|narcissus flower
hyacinth
morning glory=morning glory|bindweed flower
hydrangea
wisteria
cherry blossom=cherry blossom branch|plum blossom branch
magnolia
violet=violet flower|pansy
lilac
foxglove
hollyhock
dahlia
geranium
crown imperial=fritillary flower
anemone=anemone flower
snowball flower=viburnum flower
honeysuckle
marigold
nasturtium
camellia
dandelion
columbine=columbine flower
bellflower
petunia
amaryllis
thistle
ivy
bear
tiger
leopard
wolf
fox
squirrel
mouse=mouse|rat
bat=bat animal
spider
snail
crab
lobster
frog
turtle
parrot
eagle
owl
peacock
swan
turkey
crane bird=crane bird|heron
dove=dove|pigeon
crow=crow|raven
sparrow
finch=goldfinch|canary
pheasant
quail=quail|partridge
duck
goose
gull=seagull
hen=hen|chicken
rooster
swallow bird
hawk=hawk|falcon
stork
pelican
flamingo
ostrich
kingfisher
magpie
hummingbird
woodpecker
vulture
nest=bird's nest
bee=bee|fly insect
dragonfly
dolphin
whale
centaur
unicorn
mermaid
cigarette=cigarette|cigar
high-heeled shoe
boot
sandal
armchair
hammock
cradle=baby cradle
tent
hot-air balloon
globe
telescope
camera=camera on a tripod
typewriter
sewing machine
rainbow
lightning
star=star in the sky
snowman
iceberg
volcano
cactus""".split('\n')))
T=[('an ' if t[0] in 'aeiou' else 'a ')+t for v in Q.values() for t in v.split('|')]; own=[l for l,v in Q.items() for _ in v.split('|')]
if __name__=='__main__':
    f=B+'/things_raw.json'; O=json.load(open(f)) if os.path.exists(f) else {}
    p=Owlv2Processor.from_pretrained(M); m=Owlv2ForObjectDetection.from_pretrained(M).to('mps',torch.float16).eval(); tx=p.tokenizer(T,padding='max_length',max_length=16,return_tensors='pt').to('mps')
    with torch.no_grad(): e=m.owlv2.get_text_features(**tx); e=e if torch.is_tensor(e) else e.pooler_output; e=(e/e.norm(dim=-1,keepdim=True))[None]   # the words are read once, not once per picture
    mu,sd=np.array(p.image_processor.image_mean,'float32'),np.array(p.image_processor.image_std,'float32'); t0=time.time(); col=torch.tensor([list(Q).index(l) for l in own]); L=list(Q)
    A=[(str(w['id']),f"{B}/img/{w['id']}.jpg") for w in json.load(open(B+'/works.json'))]
    if os.path.exists(B+'/cand2.json'): A+=[(str(w['id']),f"{B}/imgc/{w['id']}.jpg") for w in json.load(open(B+'/cand2.json'))]
    for n,(k,q) in enumerate(A):
        if k in O or not os.path.exists(q): continue
        try: im=Image.open(q).convert('RGB')
        except Exception: print('unreadable',k,flush=True); continue
        q=Image.new('RGB',(max(im.size),)*2,(128,128,128)); q.paste(im,(0,0)); x=(np.asarray(q.resize((960,960),Image.BILINEAR),'float32')/255-mu)/sd
        with torch.no_grad():
            h=m.image_embedder(torch.tensor(x).permute(2,0,1)[None].to('mps',torch.float16))[0]; g=h.reshape(1,-1,h.shape[-1]); z=m.class_predictor(g,e)[0][0].float().sigmoid().cpu(); b=m.box_predictor(g,h)[0].float().cpu().numpy()*max(im.size)
        s=torch.full((len(z),len(L)),0.).index_reduce_(1,col,z,'amax').numpy(); r=[]; top=s.max(0)
        for j,l in enumerate(L):
            if top[j]<.15: continue
            got=[]
            for i in np.argsort(-s[:,j])[:60].tolist():
                v=float(s[i,j])
                if v<.15 or len(got)>=3: break
                cx,cy,bw,bh=b[i].tolist(); g=[max(0,cx-bw/2),max(0,cy-bh/2),min(im.width,cx+bw/2),min(im.height,cy+bh/2)]; a=(g[2]-g[0])*(g[3]-g[1])
                if a<=0 or any(max(0,min(g[2],h[2])-max(g[0],h[0]))*max(0,min(g[3],h[3])-max(g[1],h[1]))>.5*min(a,(h[2]-h[0])*(h[3]-h[1])) for h in got): continue
                got.append(g); r.append([l,round(v,3),[round(x) for x in g]])
        O[k]=r
        if n%100==0: json.dump(O,open(f,'w')); print(n,round(time.time()-t0),flush=True)
    json.dump(O,open(f,'w')); print('done',len(O))
