const $=s=>document.getElementById(s), calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('stage'),work=$('work'),img=$('img'),spots=$('spots'),body=document.body;
const IIIF='https://www.artic.edu/iiif/2/', url=(w,s)=>`${IIIF}${w.i}/full/${s},/0/default.jpg`;
let W,cur,trail=[],pos=0,busy=false,auto=null,seen=new Set(),pending={},still=false;
addEventListener('pointermove',e=>{if(Math.abs(e.movementX)+Math.abs(e.movementY)>0)still=false},true);
const wait=ms=>new Promise(r=>setTimeout(r,ms)), pics={};
function load(w,s){const u=url(w,s);return pics[u]??=new Promise((ok,no)=>{const i=new Image;i.onload=()=>(i.decode?i.decode().catch(()=>{}):Promise.resolve()).then(()=>ok(u));i.onerror=()=>{delete pics[u];no(new Error(u))};i.src=u})}

/* geometry: the picture always has a resting frame; a zoom is a transform that puts one detail dead center at a fixed size */
function rest(w){const S=stage.getBoundingClientRect(),m=innerWidth>820?24:0,k=Math.min((S.width-2*m)/w.w,S.height/w.h);return{W:w.w*k,H:w.h*k,x:(S.width-w.w*k)/2,y:(S.height-w.h*k)/2,SW:S.width,SH:S.height}}
function close(w,b){const r=rest(w);if(!b){const z=1.3;return`translate(${r.x-r.W*(z-1)/2}px,${r.y-r.H*(z-1)/2}px) scale(${z})`}const bw=b[2]*r.W,bh=b[3]*r.H,z=.58*Math.min(r.SW,r.SH)/Math.max(bw,bh);return`translate(${r.SW/2-(b[0]*r.W+bw/2)*z}px,${r.SH/2-(b[1]*r.H+bh/2)*z}px) scale(${z})`}
const open=w=>{const r=rest(w);return`translate(${r.x}px,${r.y}px) scale(1)`};
function frame(w){const r=rest(w);work.style.width=r.W+'px';work.style.height=r.H+'px'}
function glide(from,to,ms,ease){const a=work.animate([{transform:from},{transform:to}],{duration:calm?0:ms,easing:ease,fill:'forwards'});return a.finished.then(()=>{work.style.transform=to;a.cancel()})}

/* a reference is a number (a named detail or idea), p3 (a figure), or c57 / b57 (a square, matched by color or brushwork) */
const JOIN=[[5,6],[11,12],[5,11],[6,12],[5,7],[7,9],[6,8],[8,10],[11,13],[13,15],[12,14],[14,16]];
let paint=null,order,paintReady=null,mode=null;
const getPaint=()=>paintReady??=fetch('paint.bin?v=21').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>{paint=new Uint8Array(b);let o=0;order=dataOrder.map(k=>{const w=W[k];w.o=o;o+=w.g[0]*w.g[1];return w});if(o*STEP!==paint.length)throw new Error('paint size')}).catch(e=>{paintReady=null;throw e});
const STEP=20;let dataOrder;
const kind=w=>/Painting|Drawing/.test(w.y)?'paint':w.y==='Print'?'print':w.y==='Photograph'?'photo':'thing';
const marks=w=>({paint:'brushwork',print:'line work',photo:'texture',thing:'surface'})[w.y==='Drawing and Watercolor'?'print':kind(w)];
function cell(w,i){const[c,r]=w.g;return[(i%c)/c,Math.floor(i/c)/r,1/c,1/r]}
/* color.jpg holds a tiny copy of every picture, 64 squares along its long side. INK is the same thing in CIELAB plus how much each square differs from its neighbors. */
const T=64,ACROSS=45,SW=T*ACROSS;let INK=null,RAW,inkReady=null;
const half=x=>Math.max(1,Math.floor(x+.5)), fine=w=>w.c??=w.w>=w.h?[T,half(T*w.h/w.w)]:[half(T*w.w/w.h),T];
const getInk=()=>inkReady??=new Promise((ok,no)=>{const i=new Image;i.onload=()=>ok(i);i.onerror=no;i.src='color.jpg?v=21'}).then(i=>{
  dataOrder.forEach((k,n)=>W[k].k=n);const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(i,0,0);RAW=g.getImageData(0,0,c.width,c.height).data;
  const lin=Float32Array.from({length:256},(_,v)=>{v/=255;return v>.04045?((v+.055)/1.055)**2.4:v/12.92}),cb=Float32Array.from({length:4097},(_,v)=>{v/=4096;return v>.008856?Math.cbrt(v):7.787*v+16/116}),P=new Float32Array(RAW.length);
  for(let q=0;q<RAW.length;q+=4){const R=lin[RAW[q]],G=lin[RAW[q+1]],B=lin[RAW[q+2]],x=cb[Math.min(4096,(.4124*R+.3576*G+.1805*B)/.9505*4096|0)],y=cb[Math.min(4096,(.2126*R+.7152*G+.0722*B)*4096|0)],z=cb[Math.min(4096,(.0193*R+.1192*G+.9505*B)/1.089*4096|0)];P[q]=116*y-16;P[q+1]=500*(x-y);P[q+2]=200*(y-z)}
  const d=(a,b)=>Math.abs(P[a]-P[b])+Math.abs(P[a+1]-P[b+1])+Math.abs(P[a+2]-P[b+2]),n=P.length;
  for(let q=0;q<n;q+=4)P[q+3]=Math.max(q+4<n?d(q,q+4):0,q>=4?d(q,q-4):0,q+SW*4<n?d(q,q+SW*4):0,q>=SW*4?d(q,q-SW*4):0);
  INK=P}).catch(e=>{inkReady=null;throw e});
const dot=(w,i)=>{const[c]=fine(w);return 4*(((w.k/ACROSS|0)*T+(i/c|0))*SW+w.k%ACROSS*T+i%c)};
function pin(w,i){const[c,r]=fine(w);return[(i%c)/c,Math.floor(i/c)/r,1/c,1/r]}
function around(w,i){const[x,y,a,b]=pin(w,i);return[x-2.5*a,y-2.5*b,6*a,6*b]}                     /* the zoom shows the square with a little of what surrounds it */
function rgb(w,i){const q=dot(w,i);return`rgb(${RAW[q]},${RAW[q+1]},${RAW[q+2]})`}
function shade(w,i){const q=dot(w,i),L=INK[q],a=INK[q+1],b=INK[q+2],C=Math.hypot(a,b),h=(Math.atan2(b,a)*180/Math.PI+360)%360;
  if(C<7)return L<18?'black':L<40?'dark gray':L<70?'gray':L<88?'pale gray':'white';
  if(h>=40&&h<95&&C<38)return L<45?'brown':L<70?'tan':'cream';
  const n=h<15||h>=345?'pink':h<42?'red':h<68?'orange':h<100?'yellow':h<165?'green':h<215?'teal':h<290?'blue':'purple',m=n==='pink'&&L<50?'red':n==='red'&&L>65?'pink':n==='red'&&C<26?'brown':n;
  return(L<32?'dark ':L>74?'pale ':'')+m}
/* links that come from the label on the wall, not the picture */
const mid=w=>(w.yr[0]+w.yr[1])/2, exact=w=>w.yr&&w.yr[1]-w.yr[0]<=4;
const MOVE={Renaissance:'of the Renaissance','Barbizon School':'of the Barbizon School','Folk Art':'of folk art'};
const FACT={
  s:{say:()=>'from the same series or set',word:()=>'the same series or set',hit:(w,t)=>w.se!=null&&t.se===w.se},
  v:{say:()=>'that’s a version of this one',word:()=>'another version',hit:(w,t)=>w.vr!=null&&t.vr===w.vr},
  a:{say:()=>'by this artist',word:(w,t)=>t.a,hit:(w,t)=>w.ai&&t.ai===w.ai},
  y:{say:w=>'from '+Math.abs(w.yr[0])+(w.yr[0]<0?' BCE':''),word:(w,t)=>String(w.yr[0]),hit:(w,t)=>w.yr&&t.yr&&w.yr[0]>0&&w.yr[0]===w.yr[1]&&t.yr[0]===w.yr[0]&&t.yr[1]===w.yr[0]},
  d:{say:()=>'from around the same time',word:()=>'around the same time',hit:(w,t)=>w.yr&&t.yr&&t.yr[1]-t.yr[0]<=Math.max(20,w.yr[1]-w.yr[0])&&Math.abs(mid(w)-mid(t))<=Math.max(5,(w.yr[1]-w.yr[0])/2)},
  h:{say:w=>'from '+(/^(United|Netherlands|Northern Netherlands|Roman Empire|Democratic Rep|Republic|Pueblo of|District|Deccan|Meuse|Rhine|Southwest$|Peruvian|Eastern Med|Lambayeque)/.test(w.po)?'the ':'')+w.po,word:w=>w.po,hit:(w,t)=>w.po&&t.po===w.po},
  m:{say:w=>MOVE[w.mv]||'of '+w.mv,word:w=>w.mv[0]+w.mv.slice(1).toLowerCase().replace('impress','Impress').replace('school','School'),hit:(w,t)=>w.mv&&t.mv===w.mv&&t.a!==w.a},
  e:{say:()=>'from a century earlier',word:()=>'a century earlier',hit:(w,t)=>exact(w)&&exact(t)&&Math.abs(mid(w)-100-mid(t))<=6},
  l:{say:()=>'from a century later',word:()=>'a century later',hit:(w,t)=>exact(w)&&exact(t)&&Math.abs(mid(w)+100-mid(t))<=6},
  g:{say:()=>'from the same donor',word:w=>w.dn,hit:(w,t)=>w.dn&&t.dn===w.dn}};
const also=(w,f)=>dataOrder.map(k=>W[k]).filter(t=>t!==w&&FACT[f].hit(w,t));
function ways(w){const n=f=>also(w,f).length,o=['v','s'].filter(n);if(n('a'))o.push('a');o.push(...n('y')?['y']:n('d')?['d']:[]);for(const f of['m','h','e','l','g'])if(n(f))o.push(f);return o}
const ok=(w,r)=>typeof r==='string'&&FACT[r]?true:typeof r==='number'?!!w.x[r]:r?.[0]==='p'?!!w.p?.[+r.slice(1)]:/^[cb]\d+$/.test(r)&&+r.slice(1)<(r[0]==='c'?fine(w):w.g).reduce((a,b)=>a*b);
function det(w,r){if(typeof r==='number')return w.x[r];if(FACT[r])return{l:FACT[r].say(w),fact:r};const i=+r.slice(1);if(r[0]==='p')return{l:'pose',...w.p[i]};return r[0]==='c'?{l:INK?shade(w,i):'color',b:around(w,i),color:i}:{l:marks(w),b:cell(w,i)}}
function nearest(w,r){const s=(w.o+ +r.slice(1))*STEP,P=paint,kd=kind(w);let best=1e12,hit=null;
  for(const t of order){if(t===w||seen.has(t.id)||t.a===w.a||kind(t)!==kd)continue;
    if((w.y==='Painting')!==(t.y==='Painting')&&kd==='paint')continue;
    for(let i=0,n=t.g[0]*t.g[1],q=t.o*STEP;i<n;i++,q+=STEP){
      if(kd!=='paint'&&P[q+3]<14&&Math.hypot(P[q+1]-128,P[q+2]-128)<7)continue;
      let x=0;for(let j=4;j<STEP;j++){const e=P[q+j]-P[s+j];x+=e*e}
      if(x<best){best=x;hit=[t.id,r[0]+i]}}}
  return hit}
/* the closest color anywhere, with a nudge toward a patch of it over a stray speck */
function sameColor(w,r){const s=dot(w,+r.slice(1)),P=INK,kd=kind(w),L=P[s],A=P[s+1],B=P[s+2];let best=1e12,hit=null;
  for(const k of dataOrder){const t=W[k];if(t===w||seen.has(t.id)||t.a===w.a)continue;const kt=kind(t);if(kd==='paint'&&kt!=='paint')continue;
    const[c,n]=fine(t),o=dot(t,0);
    for(let y=0;y<n;y++)for(let x=0,q=o+y*SW*4;x<c;x++,q+=4){const dL=P[q]-L,da=P[q+1]-A,db=P[q+2]-B,d=dL*dL+da*da+db*db+.7*Math.min(P[q+3],100);
      if(d<best&&!(kt!=='paint'&&P[q+3]<5&&Math.hypot(P[q+1],P[q+2])<7)){best=d;hit=[t.id,'c'+(y*c+x)]}}}
  return hit}

/* where a detail leads: the best match not yet seen on this trail */
const rich=t=>Math.min(3,new Set(t.x.map(d=>d.l)).size+(t.p?1:0));
function target(w,n){const key=w.id+'.'+n;if(pending[key])return pending[key];if(FACT[n]){const A=also(w,n);if(!A.length)return;const U=A.filter(t=>!seen.has(t.id)),R=(U.length?U:A).sort((a,b)=>rich(b)-rich(a)||Math.random()-.5),C=R.slice(0,Math.max(6,R.length>>1));return pending[key]=[C[Math.floor(Math.random()*C.length)].id,n]}if(/^[cb]\d/.test(n))return pending[key]=(n[0]==='c'?sameColor:nearest)(w,n);const to=det(w,n).to.map(([a,b])=>[a,n[0]==='p'?'p'+b:b]);return pending[key]=to.find(([id])=>!seen.has(id))||to[Math.floor(Math.random()*to.length)]}

function show(w){
  cur=w;still=true;img.src=url(w,843);img.alt=w.alt||w.t;
  load(w,1686).then(u=>{if(cur===w)img.src=u}).catch(()=>{});
  setMode(null);limbs(null);spots.textContent='';
  w.x.map((d,n)=>[d,n]).filter(([d])=>d.b).sort((a,b)=>b[0].b[2]*b[0].b[3]-a[0].b[2]*a[0].b[3]).forEach(([d,n])=>{
    const e=document.createElement('button');e.className='spot';e.dataset.n=n;e.tabIndex=-1;e.setAttribute('aria-hidden','true');
    e.style.cssText=`left:${d.b[0]*100}%;top:${d.b[1]*100}%;width:${d.b[2]*100}%;height:${d.b[3]*100}%`;
    e.onpointerenter=e.onpointermove=()=>light(n,true);e.onpointerleave=()=>light(n,false);e.onclick=()=>{stop();follow(n)};spots.append(e)});
  (w.p||[]).forEach((d,n)=>{const e=document.createElement('button');e.className='spot fig';e.dataset.n='p'+n;e.tabIndex=-1;e.setAttribute('aria-hidden','true');
    e.style.cssText=`left:${d.b[0]*100}%;top:${d.b[1]*100}%;width:${d.b[2]*100}%;height:${d.b[3]*100}%`;
    e.onpointerenter=e.onpointermove=()=>light('p'+n,true);e.onpointerleave=()=>light('p'+n,false);e.onclick=()=>{stop();follow('p'+n)};spots.append(e)});
  const a=document.createElement('a');a.href='https://www.artic.edu/artworks/'+w.id;a.target='_blank';a.rel='noopener';a.textContent=w.t;$('title').replaceChildren(a);
  $('date').textContent=w.d?', '+w.d:'';$('by').textContent=w.ad;$('made').textContent=[w.md,w.dm].filter(Boolean).join('. ');
  sentence(w);$('under').scrollTop=0;frame(w);work.style.transform=open(w)}                /* size the picture last: the words below decide how much room it has */
function sentence(w){const f=$('follow');f.textContent='';
  const line=(lead,items,c)=>{if(!items.length)return;const p=document.createElement('p');p.className=c||'row';p.append(lead);items.forEach((b,i)=>{const s=document.createElement('span'),n=items.length-1-i;s.className='item';s.append(b,n>1?',':n?'':'.');p.append(s,n===1?' or ':n?' ':'')});f.append(p)};
  const word=(t,l,n)=>{const b=document.createElement('button');b.textContent=t;b.dataset.l=l;b.onpointerenter=b.onpointermove=b.onfocus=()=>light(n(),true);b.onpointerleave=b.onblur=()=>light(n(),false);b.onclick=()=>{stop();follow(n())};return b};
  const names=idea=>[...new Set(w.x.filter(d=>!d.b===idea).map(d=>d.l))],pick=(l,idea)=>()=>{const m=(d,n)=>d.l===l&&!d.b===idea,p=w.x.findIndex((d,n)=>m(d)&&!trail.some(t=>t.id===w.id&&t.out===n));return p<0?w.x.findIndex(m):p};
  line('Follow ',names(false).map(l=>word(w.x.find(d=>d.l===l).w?l:'the '+l,l,pick(l,false))),'all');
  const m=[];
  if(w.p?.length===1)m.push(word('the pose','pose',()=>'p0'));
  else if(w.p){const b=document.createElement('button');b.textContent='a pose';b.dataset.mode='pose';b.onclick=()=>{stop();setMode(mode==='pose'?null:'pose')};m.push(b)}
  for(const[k,t]of[['c','the color'],['b','the '+marks(w)]]){const b=document.createElement('button');b.textContent=t;b.dataset.mode=k;b.onpointerenter=()=>ready(k).catch(()=>{});b.onclick=()=>{stop();setMode(mode===k?null:k)};m.push(b)}
  line('Match ',m,'row match');
  line('Jump to an idea: ',names(true).map(l=>word(l,l,pick(l,true))));
  line('See another work ',ways(w).map(f=>word(FACT[f].say(w),f,()=>f)))}
const ready=m=>m==='c'?getInk():getPaint();
function setMode(m){mode=m;body.classList.toggle('paint',m==='c'||m==='b');body.classList.toggle('posing',m==='pose');$('loupe').classList.remove('on');limbs(m==='pose'?cur.p:null);
  document.querySelectorAll('#follow [data-mode]').forEach(b=>{b.classList.toggle('on',b.dataset.mode===m);b.setAttribute('aria-pressed',b.dataset.mode===m)});
  const old=$('tip');old?.remove();if(!m)return;
  const p=document.createElement('p');p.id='tip';const tap=matchMedia('(pointer:coarse)').matches?'tap':'click';p.textContent=m==='pose'?`Now ${tap} one of the figures in the picture.`:m==='c'?`Now ${tap} any spot in the picture to match that exact color.`:`Now ${tap} any spot in the picture to match its ${marks(cur)}.`;$('follow').append(p);const x=document.createElement('button');x.className='sm';x.textContent='Cancel';x.onclick=()=>setMode(null);p.append(' ',x);
  if(m!=='pose')ready(m).catch(()=>{p.textContent='The color data did not load. Try again.'})}
const bones=list=>list.map(({k})=>{const mid=(a,b)=>a&&b?[(a[0]+b[0])/2,(a[1]+b[1])/2]:0,neck=mid(k[5],k[6]),head=k[0]||mid(k[3],k[4]);return JOIN.map(([a,b])=>[k[a],k[b]]).concat([[neck,head]]).filter(([a,b])=>a&&b).map(([a,b])=>`M${a}L${b}`).join('')}).join('');
function limbs(list){const v=$('limbs');v.classList.toggle('on',!!list);if(!list)return;v.setAttribute('viewBox','0 0 1 1');v.setAttribute('preserveAspectRatio','none');
  const path=bones(list);
  v.innerHTML=`<path class="u" d="${path}"/><path class="o" d="${path}"/>`}
const at=e=>{const r=work.getBoundingClientRect(),[c,q]=mode==='c'?fine(cur):cur.g,x=Math.min(c-1,Math.max(0,Math.floor((e.clientX-r.left)/r.width*c))),y=Math.min(q-1,Math.max(0,Math.floor((e.clientY-r.top)/r.height*q)));return y*c+x};
const aim=e=>{if(busy||mode!=='c'&&mode!=='b')return;const i=at(e),b=(mode==='c'?pin:cell)(cur,i),l=$('loupe'),chip=mode==='c'&&INK;l.className='on'+(chip?' chip':'')+(b[0]>.8?' left':'')+(b[1]<.32?' low':'');l.style.cssText=`left:${b[0]*100}%;top:${b[1]*100}%;width:${b[2]*100}%;height:${b[3]*100}%`+(chip?`;--c:${rgb(cur,i)}`:'')};
work.addEventListener('pointermove',aim);work.addEventListener('pointerdown',aim);
work.addEventListener('pointerleave',()=>$('loupe').classList.remove('on'));
work.addEventListener('pointerup',async e=>{if(busy||mode!=='c'&&mode!=='b')return;const r=mode+at(e),w=cur;const R=work.getBoundingClientRect();if(e.button||e.clientX<R.left||e.clientX>R.right||e.clientY<R.top||e.clientY>R.bottom)return;try{await ready(mode)}catch{return}if(cur===w&&!busy)follow(r)});
addEventListener('keydown',e=>{if(e.key==='Escape'&&mode)setMode(null)});
function light(n,on){if(busy||(on&&still))return;const d=det(cur,n);if(d.fact)return;if(n[0]==='p'&&mode!=='pose')limbs(on?[d]:null);else if(n[0]==='p')limbs(on?[d]:cur.p);spots.querySelector(`[data-n="${n}"]`)?.classList.toggle('on',on);
  document.querySelectorAll('#follow button').forEach(b=>{if(b.dataset.l)b.classList.toggle('on',on&&b.dataset.l===d.l)});
  if(on)load(W[(target(cur,n)||[cur.id])[0]],843).catch(()=>{})}
function hint(){if(calm)return;spots.classList.add('hint');setTimeout(()=>spots.classList.remove('hint'),1300)}

async function follow(n){
  if(busy)return;const hop=target(cur,n);if(!hop)return;busy=true;setMode(null);body.classList.add('moving');
  const from=cur,d=det(from,n),[id,k]=hop,next=W[id],e=det(next,k);limbs(d.k?[d]:null);delete pending[from.id+'.'+n];
  const pic=load(next,843);load(next,1686).catch(()=>{});pic.catch(()=>{});
  const word=$('cutword');word.textContent=d.fact?FACT[d.fact].word(from,next):d.l;if(d.color!=null){const t=document.createElement('span');t.textContent=d.l;word.replaceChildren(...[[from,d],[next,e]].map(([w,q])=>{const i=document.createElement('i');i.style.background=rgb(w,q.color);return i}),t)}
  await glide(open(from),close(from,d.b),1150,'cubic-bezier(.6,0,.2,1)');word.classList.add('on');
  try{await Promise.all([pic,wait(calm?250:420)])}catch{word.classList.remove('on');await glide(close(from,d.b),open(from),600,'ease-out');busy=false;body.classList.remove('moving');$('status').textContent='That picture would not load.';seen.add(id);return false}
  trail=trail.slice(0,pos+1);trail[pos].out=n;pos++;
  trail.push({id,in:k,out:null});seen.add(id);
  show(next);work.style.transform=close(next,e.b);                                   /* the cut */
  limbs(e.k?[e]:null);await wait(calm?500:950);word.classList.remove('on');
  await glide(close(next,e.b),open(next),1500,'cubic-bezier(.5,0,.15,1)');
  limbs(null);busy=false;body.classList.remove('moving');hint();drawTrail();save();
  $('status').textContent=`From ${d.l} in ${from.t} to ${e.l} in ${next.t}, ${next.a}.`;return true}

/* a crop of one detail, in a frame A times as wide as it is tall. Everything is in percent, so it fits whatever size the frame turns out to be. */
function crop(w,b,A=1){const r=w.w/w.h,fit=Math.max(1,r/A),s=b?Math.min(fit,Math.max(b[2]*r/A,b[3])*1.12):fit,lim=(c,f,n)=>f>=n?n/2:Math.min(n-f/2,Math.max(f/2,c));
  return{w:s*A,h:s,x:lim(b?(b[0]+b[2]/2)*r:r/2,s*A,r)-s*A/2,y:lim(b?b[1]+b[3]/2:.5,s,1)-s/2,r}}
function frameOf(w,d,A=1,big=false){const c=crop(w,d.b,A),f=document.createElement('i'),p=document.createElement('b'),im=new Image;f.className='crop';f.style.aspectRatio=A;
  p.style.cssText=`left:${-c.x/c.w*100}%;top:${-c.y/c.h*100}%;width:${c.r/c.w*100}%;height:${100/c.h}%`;im.src=url(w,843);im.alt=big?w.alt||w.t:'';p.append(im);f.append(p);
  if(big)load(w,1686).then(u=>im.src=u).catch(()=>{});
  if(big&&d.k){const v=document.createElement('span');v.innerHTML=`<svg viewBox="0 0 1 1" preserveAspectRatio="none"><path class="u" d="${bones([d])}"/><path class="o" d="${bones([d])}"/></svg>`;p.append(v.firstChild)}
  if(big&&d.color!=null&&INK){const h=document.createElement('em');h.style.background=rgb(w,d.color);f.append(h)}
  return f}
/* pair j is the jump from stop j-1 to stop j */
function pair(j){const a=W[trail[j-1].id],b=W[trail[j].id],da=det(a,trail[j-1].out),db=det(b,trail[j].in),t=da.fact?FACT[da.fact].word(a,b):da.l==='pose'?'the same pose':da.l;return{a,b,da,db,t:t[0].toUpperCase()+t.slice(1)}}
function drawTrail(){const T=$('trail');T.textContent='';const put=(t,c,x)=>{const p=document.createElement(t);p.className=c;if(x)p.innerHTML=x;T.append(p);return p};
  if(trail.length<2){put('p','empty','<span class="lg">Each connection you make is kept here as a pair.</span><span class="sm">Pick a detail, a pose or a patch of paint and jump to its match. Your trail builds here.</span>');return}
  const n=trail.length-1,S=put('div','steps'),phone=matchMedia('(max-width:820px)').matches;
  if(n===1)put('p','empty','<span class="lg">Open the pair to see it side by side or share it.</span><span class="sm">Tap the pair to compare or share it.</span>');
  else{const b=put('button','whole','<span class="lg">See the whole path</span><span class="sm">Whole path</span>');b.onclick=()=>{if(!busy)openPath()}}
  /* the pairs shrink a little as the path grows, so more of it stays in view */
  const top=phone?50:58,room=S.clientWidth/n-10;S.style.setProperty('--t',Math.max(phone?34:36,Math.min(top,Math.floor(room/2-1)))+'px');
  for(let j=1;j<=n;j++){const q=pair(j),s=document.createElement('button');s.className='step'+(j===pos?' here':'');s.title=`${q.t}: ${q.a.t}, then ${q.b.t}`;s.setAttribute('aria-label',`See side by side. ${s.title}`);
    s.append(frameOf(q.a,q.da),frameOf(q.b,q.db));s.onclick=()=>{if(!busy)openPair(j)};S.append(s)}
  const h=S.querySelector('.here');if(h)S.scrollLeft=h.offsetLeft+h.offsetWidth-S.clientWidth+4;else S.scrollLeft=0}
/* stepping back keeps the rest of the path; it is only replaced once something new is followed from there */
function visit(j){$('box').close();if(j===pos)return;pos=j;show(W[trail[j].id]);hint();drawTrail()}

const box=$('box'),btn=(t,f,c)=>{const b=document.createElement('button');b.textContent=t;b.onclick=f;if(c)b.className=c;return b};let shown=0,ticket=0;
const year=y=>y<0?-y+' BCE':''+y, quote=w=>`“${w.t}”${w.d?' ('+w.d+')':''}`;
function openBox(){stop();if(mode)setMode(null);if(!box.open)box.showModal();box.scrollTop=0;if(!INK&&trail.some(t=>/^c\d/.test(t.in)))getInk().then(()=>{if(box.open)shown?openPair(shown):openPath()}).catch(()=>{})}
function openPair(j){shown=j;openBox();const q=pair(j),B=$('boxbody'),A=matchMedia('(max-width:820px) and (orientation:portrait)').matches?.6:1;$('boxhead').textContent=q.t;$('boxsub').textContent=WHY[q.da.l]||'';B.className='two';
  B.replaceChildren(...[[q.a,q.da,j-1],[q.b,q.db,j]].map(([w,d,k])=>{const f=document.createElement('figure'),c=document.createElement('figcaption'),t=document.createElement('strong'),y=document.createElement('span');t.textContent=w.t;y.textContent=[w.d,w.a].filter(Boolean).join(', ');
    c.append(t,y,btn(k===pos?'Keep going from here':'Go back to this one',()=>visit(k)));const i=frameOf(w,d,A,true);i.onclick=()=>visit(k);f.append(i,c);return f}));
  const n=trail.length-1;$('boxnav').replaceChildren(...(n>1?[btn('Whole path',openPath)]:[]),...(j>1?[btn('Previous',()=>openPair(j-1))]:[]),...(j<n?[btn('Next',()=>openPair(j+1))]:[]));
  share([j],[trail[j-1],trail[j]],`${q.t}: ${quote(q.a)} and ${quote(q.b)}`)}
const facts=w=>{const f=document.createElement('span');for(const[c,v]of[['n',w.t],['',w.a],['',w.d],['m',w.md]])if(v){const e=document.createElement('span');e.className=c;e.textContent=v;f.append(e)}return f};
function openPath(){shown=0;openBox();const n=trail.length-1,B=$('boxbody'),Y=trail.map(t=>W[t.id].yr).filter(Boolean);$('boxhead').textContent='The whole path';
  const lo=Math.min(...Y.map(y=>y[0])),hi=Math.max(...Y.map(y=>y[1]));$('boxsub').textContent=`${n+1} works`+(Y.length>1&&lo<hi?`, made between ${year(lo)} and ${year(hi)}`:'');B.className='all';
  B.replaceChildren(...Array.from({length:n},(_,i)=>{const j=i+1,q=pair(j),b=document.createElement('button'),t=document.createElement('strong');b.className=j===pos?'here':'';t.textContent=q.t;b.title=`${q.a.t} to ${q.b.t}`;
    const d=document.createElement('div');d.append(frameOf(q.a,q.da),frameOf(q.b,q.db));const c=document.createElement('div');c.className='facts';c.append(facts(q.a),facts(q.b));b.append(d,t,c);b.onclick=()=>openPair(j);return b}));
  $('boxnav').replaceChildren();share(Array.from({length:n},(_,i)=>i+1),trail,`From ${quote(W[trail[0].id])} to ${quote(W[trail[n].id])} in ${n} jumps`)}

/* sharing: a link that opens on the same view, and a picture of it drawn here in the browser */
const open2=(w,s)=>new Promise((ok,no)=>{const i=new Image;i.crossOrigin='anonymous';i.onload=()=>ok(i);i.onerror=()=>s>843?open2(w,843).then(ok,no):no();i.src=url(w,s)});
async function picture(J){const one=J.length===1,cols=one?1:J.length<5?2:3,X=1200,m=36,gap=24,cw=(X-2*m-gap*(cols-1))/cols,s=(cw-6)/2,text=one?176:58,rows=Math.ceil(J.length/cols),Q=J.map(pair),H=m+rows*(s+text)+(rows-1)*gap+64,c=document.createElement('canvas');c.width=X;c.height=Math.round(H);
  const P=await Promise.all(Q.flatMap(q=>[open2(q.a,one?1686:843),open2(q.b,one?1686:843)]));await document.fonts.load('40px Gloock').catch(()=>{});
  const g=c.getContext('2d'),sans='"Helvetica Neue",Helvetica,Arial,sans-serif',say=(t,x,y,w,f,col)=>{g.font=f;g.fillStyle=col;if(g.measureText(t).width>w){while(t&&g.measureText(t+'…').width>w)t=t.slice(0,-1);t=t.trimEnd()+'…'}g.fillText(t,x,y)};
  g.fillStyle='#111311';g.fillRect(0,0,X,c.height);
  Q.forEach((q,n)=>{const x=m+n%cols*(cw+gap),y=m+Math.floor(n/cols)*(s+text+gap);
    [[q.a,q.da],[q.b,q.db]].forEach(([w,d],k)=>{const i=P[2*n+k],z=crop(w,d.b),X0=x+k*(s+6),u=s/z.h;g.save();g.beginPath();g.rect(X0,y,s,s);g.clip();g.fillStyle='#1d1f1c';g.fillRect(X0,y,s,s);g.translate(X0-z.x*u,y-z.y*u);g.drawImage(i,0,0,z.r*u,u);
      if(d.k){const p=new Path2D;p.addPath(new Path2D(bones([d])),new DOMMatrix([z.r*u,0,0,u,0,0]));g.lineCap=g.lineJoin='round';g.lineWidth=one?11:6;g.strokeStyle='rgba(10,11,10,.75)';g.stroke(p);g.lineWidth=one?6:3;g.strokeStyle='#ffc61a';g.stroke(p)}g.restore();
      if(one){say(w.t,X0,y+s+118,s-12,'700 23px '+sans,'#f3f1ea');say([w.d,w.a].filter(Boolean).join(', '),X0,y+s+148,s-12,'21px '+sans,'#a5a69e')}});
    say(q.t,x,y+s+(one?68:38),cw,(one?54:29)+'px Gloock,Georgia,serif','#ffc61a')});
  say('Connect the Dots',m,c.height-28,500,'25px Gloock,Georgia,serif','#f3f1ea');say('joshgreenman1973.github.io/connect-the-dots',m+g.measureText('Connect the Dots').width+18,c.height-28,520,'19px '+sans,'#a5a69e');g.textAlign='right';say('Pictures: Art Institute of Chicago',X-m,c.height-28,600,'19px '+sans,'#a5a69e');
  return new Promise(ok=>c.toBlob(ok,'image/jpeg',.9))}
function share(J,T,text){const me=++ticket,link=location.href.split('#')[0].split('?')[0]+'#see~'+code(T),S=$('boxshare');let file=null;const phone=matchMedia('(pointer:coarse)').matches&&navigator.share;
  const copy=btn('Copy link',async()=>{try{await navigator.clipboard.writeText(link);copy.textContent='Link copied'}catch{prompt('Copy this link',link)}}),name='connect-the-dots.jpg';
  const save=btn('Save picture',()=>{if(!file)return;const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),9e3)});save.hidden=true;
  const send=btn('Share',()=>{const d=file&&navigator.canShare?.({files:[file]})?{files:[file],text:text+'\n'+link}:{text,url:link};navigator.share(d).catch(()=>{})});
  S.replaceChildren(...(phone?[send]:[]),copy,save);
  picture(J).then(b=>{if(!b||me!==ticket)return;file=new File([b],name,{type:'image/jpeg'});save.hidden=!!phone}).catch(()=>{})}
$('boxclose').onclick=()=>box.close();box.onclick=e=>{if(e.target===box)box.close()};box.onclose=()=>ticket++;
box.onkeydown=e=>{if(!shown)return;if(e.key==='ArrowLeft'&&shown>1)openPair(shown-1);if(e.key==='ArrowRight'&&shown<trail.length-1)openPair(shown+1)};
const code=T=>T.map((t,j)=>[t.id,j?t.in??'':'',j<T.length-1?t.out??'':''].join('.')).join('~').replace(/\.+$/,'');
const save=()=>history.replaceState(null,'','#'+code(trail));
function start(id){stop();trail=[{id,in:null,out:null}];pos=0;seen=new Set([id]);pending={};show(W[id]);hint();drawTrail();save()}
function random(){const good=Object.values(W).filter(w=>w.s&&w.id!==cur?.id);start(good[Math.floor(Math.random()*good.length)].id)}
function restore(){try{const parts=location.hash.slice(1).split('~'),shared=parts[0]==='see';if(shared)parts.shift();const t=parts.map(s=>{const[a,b,c]=s.split('.');const f=v=>v===''||v==null?null:/^\d+$/.test(v)?+v:v;return{id:+a,in:f(b),out:f(c)}});
  if(!t.length||t.some((q,j)=>!W[q.id]||(j&&!ok(W[q.id],q.in))||(j<t.length-1&&!ok(W[q.id],q.out))))return false;
  trail=t;pos=t.length-1;trail[pos].out=null;seen=new Set(t.map(q=>q.id));pending={};$('box').close();show(W[t[pos].id]);hint();drawTrail();if(shared&&t.length>1)t.length>2?openPath():openPair(1);return true}catch{return false}}

/* autoplay picks from the most colorful tenth of the picture, not a gray corner */
function vivid(w){const[c,r]=fine(w),C=[...Array(c*r).keys()].map(i=>{const q=dot(w,i);return[Math.hypot(INK[q+1],INK[q+2]),i]}).sort((a,b)=>b[0]-a[0]).slice(0,Math.max(3,c*r/10|0));return C[Math.floor(Math.random()*C.length)][1]}
const RUN=$('run').innerHTML;
function stop(){clearTimeout(auto);auto=null;$('run').setAttribute('aria-pressed','false');$('run').innerHTML=RUN}
async function go(){if(!auto)return;if(!busy&&!document.hidden){const last=pos?det(cur,trail[pos].in).l:null,o=[...new Set(cur.x.map(d=>d.l))].filter(l=>l!==last).map(l=>cur.x.findIndex(d=>d.l===l));
    if(cur.p&&last!=='pose')o.push('p'+Math.floor(Math.random()*cur.p.length));
    if(!o.length||Math.random()<.12)try{await getInk();o.splice(0,99,'c'+vivid(cur))}catch{}
    if(!auto)return;if(o.length)await follow(o[Math.floor(Math.random()*o.length)])}
  if(auto)auto=setTimeout(go,3400)}
$('run').onclick=()=>{if(auto)return stop();$('run').setAttribute('aria-pressed','true');$('run').textContent='Stop';auto=setTimeout(go,300)};
$('rand').onclick=()=>{if(!busy)random()};
$('about').onclick=()=>{stop();$('how').showModal()};$('close').onclick=()=>$('how').close();$('how').onclick=e=>{if(e.target===$('how'))$('how').close()};
new ResizeObserver(()=>{if(cur&&!busy){frame(cur);work.style.transform=open(cur)}}).observe(stage);
let wide=innerWidth;addEventListener('resize',()=>{if(innerWidth!==wide&&cur&&!busy){wide=innerWidth;drawTrail()}});
addEventListener('hashchange',()=>{if(!busy)restore()});
let notes,WHY={};
$('more').onclick=async()=>{stop();const w=cur,B=$('factbody');B.textContent='';const el=(t,x)=>{const e=document.createElement(t);e.textContent=x;return e};B.append(el('h2',w.t));const dl=document.createElement('dl');
  for(const[k,v]of[['Date',w.d],['Artist',w.ad],['Place',w.po],['Medium',w.md],['Size',w.dm],['Style',w.st],['Department',w.dp],['Where',w.gt?w.gt+', as of Dec. 15, 2026':''],['Credit',w.cl],['Number',w.rn]])if(v)dl.append(el('dt',k),el('dd',v));
  B.append(dl);const S=[...new Set(w.x.filter(d=>d.b&&WHY[d.l]).map(d=>d.l))];if(S.length){B.append(el('h3','What to look for'));const s=document.createElement('dl');s.className='signs';for(const l of S)s.append(el('dt',l.replace(/^(an?|the) /,'').replace(/^./,c=>c.toUpperCase())),el('dd',WHY[l]));B.append(s)}
  const box=document.createElement('div');B.append(box);const a=el('a','See it at the museum');a.href='https://www.artic.edu/artworks/'+w.id;a.target='_blank';a.rel='noopener';const p=el('p','');p.append(a);B.append(p);$('facts').showModal();$('facts').scrollTop=0;
  try{notes??=await fetch('notes.json?v=21').then(r=>r.json());if(notes[w.id]&&cur===w){box.replaceChildren(...notes[w.id].map(t=>el('p',t)));const c=el('p','Text by the Art Institute of Chicago, licensed under ');c.className='src';const l=el('a','CC BY 4.0');l.href='https://creativecommons.org/licenses/by/4.0/';c.append(l,'.');box.append(c)}}catch{notes=undefined}};
$('fclose').onclick=()=>$('facts').close();$('facts').onclick=e=>{if(e.target===$('facts'))$('facts').close()};
fetch('data.json?v=21').then(r=>r.json()).then(d=>{W=d.works;WHY=d.why||{};dataOrder=d.order;for(const k in W)W[k].id=+k;$('howtext').innerHTML=d.how;if(!restore())random()}).catch(()=>{$('follow').textContent='The collection did not load. Reload to try again.'});
