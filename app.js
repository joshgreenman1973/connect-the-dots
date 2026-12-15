const $=s=>document.getElementById(s), calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('stage'),work=$('work'),img=$('img'),spots=$('spots'),body=document.body;
const IIIF='https://www.artic.edu/iiif/2/', url=(w,s)=>`${IIIF}${w.i}/full/${s},/0/default.jpg`;
let W,cur,trail=[],busy=false,auto=null,seen=new Set(),pending={},still=false;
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
const getPaint=()=>paintReady??=fetch('paint.bin?v=8').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>{paint=new Uint8Array(b);let o=0;order=dataOrder.map(k=>{const w=W[k];w.o=o;o+=w.g[0]*w.g[1];return w});if(o*STEP!==paint.length)throw new Error('paint size')}).catch(e=>{paintReady=null;throw e});
const STEP=20;let dataOrder;
const kind=w=>/Painting|Drawing/.test(w.y)?'paint':w.y==='Print'?'print':w.y==='Photograph'?'photo':'thing';
const marks=w=>({paint:'brushwork',print:'line work',photo:'texture',thing:'surface'})[w.y==='Drawing and Watercolor'?'print':kind(w)];
function cell(w,i){const[c,r]=w.g;return[(i%c)/c,Math.floor(i/c)/r,1/c,1/r]}
function rgb(w,i){const q=(w.o+i)*STEP,L=paint[q]/2.55,a=paint[q+1]-128,b=paint[q+2]-128,fy=(L+16)/116,g=t=>t**3>.008856?t**3:(t-16/116)/7.787,X=.9505*g(fy+a/500),Y=g(fy),Z=1.089*g(fy-b/200);
  return'rgb('+[3.2406*X-1.5372*Y-.4986*Z,-.9689*X+1.8758*Y+.0415*Z,.0557*X-.204*Y+1.057*Z].map(v=>Math.round(255*Math.min(1,Math.max(0,v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055)))).join(',')+')'}
function shade(w,i){const q=(w.o+i)*STEP,L=paint[q]/2.55,a=paint[q+1]-128,b=paint[q+2]-128,C=Math.hypot(a,b),h=(Math.atan2(b,a)*180/Math.PI+360)%360;
  if(C<7)return L<18?'black':L<40?'dark gray':L<70?'gray':L<88?'pale gray':'white';
  if(h>=40&&h<95&&C<38)return L<45?'brown':L<70?'tan':'cream';
  const n=h<15||h>=345?'pink':h<42?'red':h<68?'orange':h<100?'yellow':h<165?'green':h<215?'teal':h<290?'blue':'purple',m=n==='pink'&&L<50?'red':n==='red'&&L>65?'pink':n==='red'&&C<26?'brown':n;
  return(L<32?'dark ':L>74?'pale ':'')+m}
/* links that come from the label on the wall, not the picture */
const mid=w=>(w.yr[0]+w.yr[1])/2, exact=w=>w.yr&&w.yr[1]-w.yr[0]<=4;
const FACT={
  a:{say:()=>'by this artist',word:(w,t)=>t.a,hit:(w,t)=>w.ai&&t.ai===w.ai},
  y:{say:w=>'from '+Math.abs(w.yr[0])+(w.yr[0]<0?' BCE':''),word:(w,t)=>String(w.yr[0]),hit:(w,t)=>w.yr&&t.yr&&w.yr[0]>0&&w.yr[0]===w.yr[1]&&t.yr[0]===w.yr[0]&&t.yr[1]===w.yr[0]},
  d:{say:()=>'from around the same time',word:()=>'around the same time',hit:(w,t)=>w.yr&&t.yr&&t.yr[1]-t.yr[0]<=Math.max(20,w.yr[1]-w.yr[0])&&Math.abs(mid(w)-mid(t))<=Math.max(5,(w.yr[1]-w.yr[0])/2)},
  h:{say:w=>'from '+w.po,word:w=>w.po,hit:(w,t)=>w.po&&t.po===w.po},
  e:{say:()=>'from a century earlier',word:()=>'a century earlier',hit:(w,t)=>exact(w)&&exact(t)&&Math.abs(mid(w)-100-mid(t))<=6},
  l:{say:()=>'from a century later',word:()=>'a century later',hit:(w,t)=>exact(w)&&exact(t)&&Math.abs(mid(w)+100-mid(t))<=6},
  g:{say:()=>'from the same donor',word:w=>w.dn,hit:(w,t)=>w.dn&&t.dn===w.dn}};
const also=(w,f)=>dataOrder.map(k=>W[k]).filter(t=>t!==w&&FACT[f].hit(w,t));
function ways(w){const n=f=>also(w,f).length,o=[];if(n('a'))o.push('a');o.push(...n('y')?['y']:n('d')?['d']:[]);for(const f of['h','e','l','g'])if(n(f))o.push(f);return o}
const ok=(w,r)=>typeof r==='string'&&FACT[r]?true:typeof r==='number'?!!w.x[r]:r?.[0]==='p'?!!w.p?.[+r.slice(1)]:/^[cb]\d+$/.test(r)&&+r.slice(1)<w.g[0]*w.g[1];
function det(w,r){if(typeof r==='number')return w.x[r];if(FACT[r])return{l:FACT[r].say(w),fact:r};const i=+r.slice(1);if(r[0]==='p')return{l:'pose',...w.p[i]};return{l:r[0]==='c'?(paint?shade(w,i):'color'):marks(w),b:cell(w,i),color:r[0]==='c'?i:null}}
function nearest(w,r){const color=r[0]==='c',s=(w.o+ +r.slice(1))*STEP,P=paint,kd=kind(w);let best=1e12,hit=null;
  for(const t of order){if(t===w||seen.has(t.id)||t.a===w.a)continue;const kt=kind(t);
    if(kd==='paint'?kt!=='paint':!color&&kt!==kd)continue;
    if(!color&&(w.y==='Painting')!==(t.y==='Painting')&&kd==='paint')continue;
    for(let i=0,n=t.g[0]*t.g[1],q=t.o*STEP;i<n;i++,q+=STEP){
      const dL=(P[q]-P[s])/2.55,da=P[q+1]-P[s+1],db=P[q+2]-P[s+2],sp=Math.max(0,P[q+3]-P[s+3])/4,bare=P[q+3]<14&&Math.hypot(P[q+1]-128,P[q+2]-128)<7;
      if(bare&&kt!=='paint')continue;
      let d=color?dL*dL+da*da+db*db+.5*sp*sp:0;if(d>=best)continue;
      let x=0;for(let j=4;j<STEP;j++){const e=P[q+j]-P[s+j];x+=e*e}
      d+=color?.0015*x:x;if(d<best){best=d;hit=[t.id,r[0]+i]}}}
  return hit}

/* where a detail leads: the best match not yet seen on this trail */
const rich=t=>Math.min(3,new Set(t.x.map(d=>d.l)).size+(t.p?1:0));
function target(w,n){const key=w.id+'.'+n;if(pending[key])return pending[key];if(FACT[n]){const A=also(w,n);if(!A.length)return;const U=A.filter(t=>!seen.has(t.id)),R=(U.length?U:A).sort((a,b)=>rich(b)-rich(a)||Math.random()-.5),C=R.slice(0,Math.max(6,R.length>>1));return pending[key]=[C[Math.floor(Math.random()*C.length)].id,n]}if(/^[cb]\d/.test(n))return pending[key]=nearest(w,n);const to=det(w,n).to.map(([a,b])=>[a,n[0]==='p'?'p'+b:b]);return pending[key]=to.find(([id])=>!seen.has(id))||to[Math.floor(Math.random()*to.length)]}

function show(w){
  cur=w;still=true;frame(w);work.style.transform=open(w);img.src=url(w,843);img.alt=w.alt||w.t;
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
  sentence(w)}
function sentence(w){const f=$('follow');f.textContent='';
  const line=(lead,items)=>{if(!items.length)return;const p=document.createElement('p');p.append(lead);items.forEach((b,i)=>p.append(b,i===items.length-1?'.':i===items.length-2?' or ':', '));f.append(p)};
  const word=(t,l,n)=>{const b=document.createElement('button');b.textContent=t;b.dataset.l=l;b.onpointerenter=b.onpointermove=b.onfocus=()=>light(n(),true);b.onpointerleave=b.onblur=()=>light(n(),false);b.onclick=()=>{stop();follow(n())};return b};
  const names=idea=>[...new Set(w.x.filter(d=>!d.b===idea).map(d=>d.l))],pick=(l,idea)=>()=>{const m=(d,n)=>d.l===l&&!d.b===idea,p=w.x.findIndex((d,n)=>m(d)&&!trail.some(t=>t.id===w.id&&t.out===n));return p<0?w.x.findIndex(m):p};
  line('Follow ',names(false).map(l=>word(w.x.find(d=>d.l===l).w?l:'the '+l,l,pick(l,false))));
  const m=[];
  if(w.p?.length===1)m.push(word('the pose','pose',()=>'p0'));
  else if(w.p){const b=document.createElement('button');b.textContent='a pose';b.dataset.mode='pose';b.onclick=()=>{stop();setMode(mode==='pose'?null:'pose')};m.push(b)}
  for(const[k,t]of[['c','the color'],['b','the '+marks(w)]]){const b=document.createElement('button');b.textContent=t;b.dataset.mode=k;b.onpointerenter=()=>getPaint().catch(()=>{});b.onclick=()=>{stop();setMode(mode===k?null:k)};m.push(b)}
  line('Match ',m);
  line('Jump to an idea: ',names(true).map(l=>word(l,l,pick(l,true))));
  line('See another work ',ways(w).map(f=>word(FACT[f].say(w),f,()=>f)))}
function setMode(m){mode=m;body.classList.toggle('paint',m==='c'||m==='b');body.classList.toggle('posing',m==='pose');$('loupe').classList.remove('on');limbs(m==='pose'?cur.p:null);
  document.querySelectorAll('#follow [data-mode]').forEach(b=>{b.classList.toggle('on',b.dataset.mode===m);b.setAttribute('aria-pressed',b.dataset.mode===m)});
  const old=$('tip');old?.remove();if(!m)return;
  const p=document.createElement('p');p.id='tip';p.textContent=m==='pose'?'Now click one of the figures in the picture.':m==='c'?'Now click any spot in the picture to match its color.':`Now click any spot in the picture to match its ${marks(cur)}.`;$('follow').append(p);
  if(m!=='pose')getPaint().catch(()=>{p.textContent='The color data did not load. Try again.'})}
function limbs(list){const v=$('limbs');v.classList.toggle('on',!!list);if(!list)return;v.setAttribute('viewBox','0 0 1 1');v.setAttribute('preserveAspectRatio','none');
  const path=list.map(({k})=>{const mid=(a,b)=>a&&b?[(a[0]+b[0])/2,(a[1]+b[1])/2]:0,neck=mid(k[5],k[6]),head=k[0]||mid(k[3],k[4]);return JOIN.map(([a,b])=>[k[a],k[b]]).concat([[neck,head]]).filter(([a,b])=>a&&b).map(([a,b])=>`M${a}L${b}`).join('')}).join('');
  v.innerHTML=`<path class="u" d="${path}"/><path class="o" d="${path}"/>`}
const at=e=>{const r=work.getBoundingClientRect(),[c,q]=cur.g,x=Math.min(c-1,Math.max(0,Math.floor((e.clientX-r.left)/r.width*c))),y=Math.min(q-1,Math.max(0,Math.floor((e.clientY-r.top)/r.height*q)));return y*c+x};
work.addEventListener('pointermove',e=>{if(busy||mode!=='c'&&mode!=='b')return;const b=cell(cur,at(e)),l=$('loupe');l.classList.add('on');l.style.cssText=`left:${b[0]*100}%;top:${b[1]*100}%;width:${b[2]*100}%;height:${b[3]*100}%`});
work.addEventListener('pointerleave',()=>$('loupe').classList.remove('on'));
work.addEventListener('click',async e=>{if(busy||mode!=='c'&&mode!=='b')return;const r=mode+at(e),w=cur;try{await getPaint()}catch{return}if(cur===w&&!busy)follow(r)});
addEventListener('keydown',e=>{if(e.key==='Escape'&&mode)setMode(null)});
function light(n,on){if(busy||(on&&still))return;const d=det(cur,n);if(d.fact)return;if(n[0]==='p'&&mode!=='pose')limbs(on?[d]:null);else if(n[0]==='p')limbs(on?[d]:cur.p);spots.querySelector(`[data-n="${n}"]`)?.classList.toggle('on',on);
  document.querySelectorAll('#follow button').forEach(b=>{if(b.dataset.l)b.classList.toggle('on',on&&b.dataset.l===d.l)});
  if(on)load(W[(target(cur,n)||[cur.id])[0]],843).catch(()=>{})}
function hint(){if(calm)return;spots.classList.add('hint');setTimeout(()=>spots.classList.remove('hint'),1300)}

async function follow(n){
  if(busy)return;const hop=target(cur,n);if(!hop)return;busy=true;setMode(null);body.classList.add('moving');
  const from=cur,d=det(from,n),[id,k]=hop,next=W[id],e=det(next,k);limbs(d.k?[d]:null);delete pending[from.id+'.'+n];
  const ready=load(next,843);load(next,1686).catch(()=>{});ready.catch(()=>{});
  const word=$('cutword');word.textContent=d.fact?FACT[d.fact].word(from,next):d.l;if(d.color!=null){const t=document.createElement('span');t.textContent=d.l;word.replaceChildren(...[[from,d],[next,e]].map(([w,q])=>{const i=document.createElement('i');i.style.background=rgb(w,q.color);return i}),t)}
  await glide(open(from),close(from,d.b),1150,'cubic-bezier(.6,0,.2,1)');word.classList.add('on');
  try{await Promise.all([ready,wait(calm?250:420)])}catch{word.classList.remove('on');await glide(close(from,d.b),open(from),600,'ease-out');busy=false;body.classList.remove('moving');$('status').textContent='That picture would not load.';seen.add(id);return false}
  const at=trail[trail.length-1];at.out=n;
  trail.push({id,in:k,out:null});seen.add(id);
  show(next);work.style.transform=close(next,e.b);                                   /* the cut */
  limbs(e.k?[e]:null);await wait(calm?500:950);word.classList.remove('on');
  await glide(close(next,e.b),open(next),1500,'cubic-bezier(.5,0,.15,1)');
  limbs(null);busy=false;body.classList.remove('moving');hint();drawTrail();save();
  $('status').textContent=`From ${d.l} in ${from.t} to ${e.l} in ${next.t}, ${next.a}.`;return true}

function thumb(w,b){if(!b){const q=.8*Math.min(1,w.h/w.w),p=.8*Math.min(1,w.w/w.h);b=[.5-q/2,.5-p/2,q,p]}const i=document.createElement('i'),r=w.w/w.h,px=innerWidth>820?58:50,s=Math.max(b[2]*r,b[3])*1.1,H=px/s,Wd=H*r;
  i.style.backgroundImage=`url(${url(w,843)})`;i.style.backgroundSize=`${Wd}px ${H}px`;i.style.backgroundPosition=`${px/2-(b[0]+b[2]/2)*Wd}px ${px/2-(b[1]+b[3]/2)*H}px`;return i}
function drawTrail(){const T=$('trail');T.textContent='';
  if(trail.length<2){const p=document.createElement('p');p.className='empty';p.textContent='Each cut you make is kept here as a pair.';T.append(p);return}
  for(let j=1;j<trail.length;j++){const a=W[trail[j-1].id],b=W[trail[j].id],da=det(a,trail[j-1].out),db=det(b,trail[j].in),s=document.createElement('button');
    s.className='step'+(j===trail.length-1?' here':'');s.title=`${da.l[0].toUpperCase()+da.l.slice(1)}: ${a.t}, then ${b.t}`;s.setAttribute('aria-label','Go back to '+b.t);
    s.append(thumb(a,da.b),thumb(b,db.b));s.onclick=()=>{if(busy||j===trail.length-1)return;stop();trail=trail.slice(0,j+1);trail[j].out=null;show(b);hint();drawTrail();save()};T.append(s)}
  T.scrollLeft=T.scrollWidth}
const save=()=>history.replaceState(null,'','#'+trail.map(t=>[t.id,t.in??'',t.out??''].join('.')).join('~'));
function start(id){stop();trail=[{id,in:null,out:null}];seen=new Set([id]);pending={};show(W[id]);hint();drawTrail();save()}
function random(){const good=Object.values(W).filter(w=>w.s&&w.id!==cur?.id);start(good[Math.floor(Math.random()*good.length)].id)}
function restore(){try{const t=location.hash.slice(1).split('~').map(s=>{const[a,b,c]=s.split('.');const f=v=>v===''||v==null?null:/^\d+$/.test(v)?+v:v;return{id:+a,in:f(b),out:f(c)}});
  if(!t.length||t.some((q,j)=>!W[q.id]||(j&&!ok(W[q.id],q.in))||(j<t.length-1&&!ok(W[q.id],q.out))))return false;
  trail=t;trail[t.length-1].out=null;seen=new Set(t.map(q=>q.id));pending={};show(W[t[t.length-1].id]);hint();drawTrail();return true}catch{return false}}

/* autoplay picks from the most colorful tenth of the picture, not a gray corner */
function vivid(w){const n=w.g[0]*w.g[1],C=[...Array(n).keys()].map(i=>{const q=(w.o+i)*STEP;return[Math.hypot(paint[q+1]-128,paint[q+2]-128),i]}).sort((a,b)=>b[0]-a[0]).slice(0,Math.max(3,n/10|0));return C[Math.floor(Math.random()*C.length)][1]}
function stop(){clearTimeout(auto);auto=null;$('run').setAttribute('aria-pressed','false');$('run').textContent='Let it run'}
async function go(){if(!auto)return;if(!busy&&!document.hidden){const last=trail.length>1?det(cur,trail[trail.length-1].in).l:null,o=[...new Set(cur.x.map(d=>d.l))].filter(l=>l!==last).map(l=>cur.x.findIndex(d=>d.l===l));
    if(cur.p&&last!=='pose')o.push('p'+Math.floor(Math.random()*cur.p.length));
    if(!o.length||Math.random()<.12)try{await getPaint();o.splice(0,99,'c'+vivid(cur))}catch{}
    if(!auto)return;if(o.length)await follow(o[Math.floor(Math.random()*o.length)])}
  if(auto)auto=setTimeout(go,3400)}
$('run').onclick=()=>{if(auto)return stop();$('run').setAttribute('aria-pressed','true');$('run').textContent='Stop';auto=setTimeout(go,300)};
$('rand').onclick=()=>{if(!busy)random()};
$('about').onclick=()=>{stop();$('how').showModal()};$('close').onclick=()=>$('how').close();$('how').onclick=e=>{if(e.target===$('how'))$('how').close()};
new ResizeObserver(()=>{if(cur&&!busy){frame(cur);work.style.transform=open(cur)}}).observe(stage);
addEventListener('hashchange',()=>{if(!busy)restore()});
let notes;
$('more').onclick=async()=>{stop();const w=cur,B=$('factbody');B.textContent='';const el=(t,x)=>{const e=document.createElement(t);e.textContent=x;return e};B.append(el('h2',w.t));const dl=document.createElement('dl');
  for(const[k,v]of[['Date',w.d],['Artist',w.ad],['Place',w.po],['Medium',w.md],['Size',w.dm],['Style',w.st],['Department',w.dp],['Where',w.gt?w.gt+', as of Dec. 15, 2026':''],['Credit',w.cl],['Number',w.rn]])if(v)dl.append(el('dt',k),el('dd',v));
  B.append(dl);const box=document.createElement('div');B.append(box);const a=el('a','See it at the museum');a.href='https://www.artic.edu/artworks/'+w.id;a.target='_blank';a.rel='noopener';const p=el('p','');p.append(a);B.append(p);$('facts').showModal();$('facts').scrollTop=0;
  try{notes??=await fetch('notes.json?v=8').then(r=>r.json());if(notes[w.id]&&cur===w){box.replaceChildren(...notes[w.id].map(t=>el('p',t)));const c=el('p','Text by the Art Institute of Chicago, licensed under ');c.className='src';const l=el('a','CC BY 4.0');l.href='https://creativecommons.org/licenses/by/4.0/';c.append(l,'.');box.append(c)}}catch{notes=undefined}};
$('fclose').onclick=()=>$('facts').close();$('facts').onclick=e=>{if(e.target===$('facts'))$('facts').close()};
fetch('data.json?v=8').then(r=>r.json()).then(d=>{W=d.works;dataOrder=d.order;for(const k in W)W[k].id=+k;$('howtext').innerHTML=d.how;if(!restore())random()}).catch(()=>{$('follow').textContent='The collection did not load. Reload to try again.'});
