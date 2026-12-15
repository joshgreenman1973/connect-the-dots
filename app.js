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

/* where a detail leads: the best match not yet seen on this trail */
function target(w,n){const key=w.id+'.'+n;if(pending[key])return pending[key];const to=w.x[n].to;return pending[key]=to.find(([id])=>!seen.has(id))||to[Math.floor(Math.random()*to.length)]}

function paint(w){
  cur=w;still=true;frame(w);work.style.transform=open(w);img.src=url(w,843);img.alt=w.alt||w.t;
  load(w,1686).then(u=>{if(cur===w)img.src=u}).catch(()=>{});
  spots.textContent='';
  w.x.map((d,n)=>[d,n]).filter(([d])=>d.b).sort((a,b)=>b[0].b[2]*b[0].b[3]-a[0].b[2]*a[0].b[3]).forEach(([d,n])=>{
    const e=document.createElement('button');e.className='spot';e.dataset.n=n;e.tabIndex=-1;e.setAttribute('aria-hidden','true');
    e.style.cssText=`left:${d.b[0]*100}%;top:${d.b[1]*100}%;width:${d.b[2]*100}%;height:${d.b[3]*100}%`;
    e.onpointerenter=e.onpointermove=()=>light(n,true);e.onpointerleave=()=>light(n,false);e.onclick=()=>{stop();follow(n)};spots.append(e)});
  const a=document.createElement('a');a.href='https://www.artic.edu/artworks/'+w.id;a.target='_blank';a.rel='noopener';a.textContent=w.t;$('title').replaceChildren(a);
  $('by').textContent=[w.a,w.d,w.m].filter(Boolean).join(', ');
  const f=$('follow');f.textContent='';
  for(const idea of [false,true]){const names=[...new Set(w.x.filter(d=>!d.b===idea).map(d=>d.l))];if(!names.length)continue;
  f.append(idea?(f.childNodes.length?' Or an idea: ':'Follow an idea: '):'Follow ');
  names.forEach((l,i)=>{const b=document.createElement('button');b.textContent=idea?l:'the '+l;b.dataset.l=l;
    const pick=()=>w.x.findIndex((d,n)=>d.l===l&&!d.b===idea&&!trail.some(t=>t.id===w.id&&t.out===n)),n=()=>{const p=pick();return p<0?w.x.findIndex(d=>d.l===l&&!d.b===idea):p};
    b.onpointerenter=b.onpointermove=b.onfocus=()=>light(n(),true);b.onpointerleave=b.onblur=()=>light(n(),false);b.onclick=()=>{stop();follow(n())};
    f.append(b,i===names.length-1?'.':i===names.length-2?' or ':', ')})}
}
function light(n,on){if(busy||(on&&still))return;const d=cur.x[n];spots.querySelector(`[data-n="${n}"]`)?.classList.toggle('on',on);
  document.querySelectorAll('#follow button').forEach(b=>b.classList.toggle('on',on&&b.dataset.l===d.l));
  if(on)load(W[target(cur,n)[0]],843).catch(()=>{})}
function hint(){if(calm)return;spots.classList.add('hint');setTimeout(()=>spots.classList.remove('hint'),1300)}

async function follow(n){
  if(busy)return;busy=true;body.classList.add('moving');
  const from=cur,d=from.x[n],[id,k]=target(from,n),next=W[id],e=next.x[k];delete pending[from.id+'.'+n];
  const ready=load(next,843);load(next,1686).catch(()=>{});ready.catch(()=>{});
  const word=$('cutword');word.textContent=d.l===e.l?d.l:`${d.l}, ${e.l}`;
  await glide(open(from),close(from,d.b),1150,'cubic-bezier(.6,0,.2,1)');word.classList.add('on');
  try{await Promise.all([ready,wait(calm?250:420)])}catch{word.classList.remove('on');await glide(close(from,d.b),open(from),600,'ease-out');busy=false;body.classList.remove('moving');$('status').textContent='That picture would not load.';seen.add(id);return false}
  const at=trail[trail.length-1];at.out=n;
  trail.push({id,in:k,out:null});seen.add(id);
  paint(next);work.style.transform=close(next,e.b);                                   /* the cut */
  await wait(calm?500:950);word.classList.remove('on');
  await glide(close(next,e.b),open(next),1500,'cubic-bezier(.5,0,.15,1)');
  busy=false;body.classList.remove('moving');hint();drawTrail();save();
  $('status').textContent=`From ${d.l} in ${from.t} to ${e.l} in ${next.t}, ${next.a}.`;return true}

function thumb(w,b){if(!b){const q=.8*Math.min(1,w.h/w.w),p=.8*Math.min(1,w.w/w.h);b=[.5-q/2,.5-p/2,q,p]}const i=document.createElement('i'),r=w.w/w.h,px=innerWidth>820?58:50,s=Math.max(b[2]*r,b[3])*1.1,H=px/s,Wd=H*r;
  i.style.backgroundImage=`url(${url(w,843)})`;i.style.backgroundSize=`${Wd}px ${H}px`;i.style.backgroundPosition=`${px/2-(b[0]+b[2]/2)*Wd}px ${px/2-(b[1]+b[3]/2)*H}px`;return i}
function drawTrail(){const T=$('trail');T.textContent='';
  if(trail.length<2){const p=document.createElement('p');p.className='empty';p.textContent='Each cut you make is kept here as a pair.';T.append(p);return}
  for(let j=1;j<trail.length;j++){const a=W[trail[j-1].id],b=W[trail[j].id],da=a.x[trail[j-1].out],db=b.x[trail[j].in],s=document.createElement('button');
    s.className='step'+(j===trail.length-1?' here':'');s.title=`${da.l[0].toUpperCase()+da.l.slice(1)}: ${a.t}, then ${b.t}`;s.setAttribute('aria-label','Go back to '+b.t);
    s.append(thumb(a,da.b),thumb(b,db.b));s.onclick=()=>{if(busy||j===trail.length-1)return;stop();trail=trail.slice(0,j+1);trail[j].out=null;paint(b);hint();drawTrail();save()};T.append(s)}
  T.scrollLeft=T.scrollWidth}
const save=()=>history.replaceState(null,'','#'+trail.map(t=>[t.id,t.in??'',t.out??''].join('.')).join('~'));
function start(id){stop();trail=[{id,in:null,out:null}];seen=new Set([id]);pending={};paint(W[id]);hint();drawTrail();save()}
function random(){const good=Object.values(W).filter(w=>w.s&&w.id!==cur?.id);start(good[Math.floor(Math.random()*good.length)].id)}
function restore(){try{const t=location.hash.slice(1).split('~').map(s=>{const[a,b,c]=s.split('.');return{id:+a,in:b===''||b==null?null:+b,out:c===''||c==null?null:+c}});
  if(!t.length||t.some((q,j)=>!W[q.id]||(j&&!W[q.id].x[q.in])||(j<t.length-1&&!W[q.id].x[q.out])))return false;
  trail=t;trail[t.length-1].out=null;seen=new Set(t.map(q=>q.id));pending={};paint(W[t[t.length-1].id]);hint();drawTrail();return true}catch{return false}}

function stop(){clearTimeout(auto);auto=null;$('run').setAttribute('aria-pressed','false');$('run').textContent='Let it run'}
async function go(){if(!auto)return;if(!busy&&!document.hidden){const ls=[...new Set(cur.x.map(d=>d.l))],last=trail.length>1?cur.x[trail[trail.length-1].in].l:null,o=ls.filter(l=>l!==last),l=(o.length?o:ls)[Math.floor(Math.random()*(o.length||ls.length))];await follow(cur.x.findIndex(d=>d.l===l))}
  if(auto)auto=setTimeout(go,3400)}
$('run').onclick=()=>{if(auto)return stop();$('run').setAttribute('aria-pressed','true');$('run').textContent='Stop';auto=setTimeout(go,300)};
$('rand').onclick=()=>{if(!busy)random()};
$('about').onclick=()=>{stop();$('how').showModal()};$('close').onclick=()=>$('how').close();$('how').onclick=e=>{if(e.target===$('how'))$('how').close()};
new ResizeObserver(()=>{if(cur&&!busy){frame(cur);work.style.transform=open(cur)}}).observe(stage);
addEventListener('hashchange',()=>{if(!busy)restore()});
fetch('data.json?v=4').then(r=>r.json()).then(d=>{W=d.works;for(const k in W)W[k].id=+k;$('howtext').innerHTML=d.how;if(!restore())random()}).catch(()=>{$('follow').textContent='The collection did not load. Reload to try again.'});
