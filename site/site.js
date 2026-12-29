const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)], NS='http://www.w3.org/2000/svg';
const el=(t,a={},p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p&&p.append(e);return e};
const h=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches||!('IntersectionObserver' in window), narrow=matchMedia('(max-width:900px)');
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
if(!calm)document.documentElement.classList.add('mv');
addEventListener('beforeprint',()=>{document.documentElement.classList.remove('mv');$$('details').forEach(d=>d.open=true)});
/* run once when an element comes into view */
const seen=(e,f,m='-12%')=>{if(calm)return f();const o=new IntersectionObserver(x=>{if(x.some(y=>y.isIntersecting||y.boundingClientRect.top<0)){o.disconnect();f()}},{rootMargin:`0px 0px ${m} 0px`});o.observe(e)};
const play=e=>{e.classList.add('go');seen(e,()=>e.classList.add('in'),'-18%')};
/* count the first number of a text up to its printed value */
function count(e){const n=[...e.childNodes].find(x=>x.nodeType===3&&/\d/.test(x.data));if(!n||calm)return;const full=n.data,m=full.match(/\d[\d,]*/),to=+m[0].replace(/,/g,'');
  const put=v=>n.data=full.replace(m[0],Math.round(v).toLocaleString('en-US'));put(0);
  seen(e,()=>{const t0=performance.now(),T=1300;(function f(t){const k=Math.min(1,Math.max(0,(t-t0)/T));k<1?(put(to*(1-(1-k)**4)),requestAnimationFrame(f)):n.data=full})(t0)})}

const LANES=[13,14,15,16,15,14,13],PITCH=58,LANE=57,LEN=984,WID=436,RB=28;
if($('.cap')){
/* ---- the opening capsule: exactly 100 beads, in lanes of 13,14,15,16,15,14,13 ----
   u runs along the capsule (0 = closed end), v across it. It stands upright on wide screens and lies down on narrow ones. */
const Q=[
 {b:38,x:10,k:'gain',l:['improve on placebo as well','more improve on fluoxetine','do not improve by half'],n:'Adults with depression in trials that mostly lasted 6 to 12 weeks. “Improve” means their depression score fell by half or more: 48 in 100 on fluoxetine, 38 in 100 on placebo. No one can yet tell in advance who will benefit. Most of the flaws we found would tend to make the drug look better than it is.'},
 {b:26,x:19,k:'gain',l:['relapse on either','more stay well on fluoxetine','stay well on either'],n:'People who had already got well on fluoxetine, then either stayed on it or were switched to placebo. 26 in 100 relapsed on fluoxetine and 45 on placebo. Some of that gap may come from stopping the drug abruptly.'},
 {b:11,x:7,k:'harm',l:['feel sick on placebo as well','more feel sick on fluoxetine','do not feel sick'],n:'Adults in placebo-controlled trials in mental illness: 18 in 100 on fluoxetine, 11 on placebo.'},
 {b:13,x:15,k:'harm',l:['have a problem on placebo as well','more have one on fluoxetine','have no sexual problem'],n:'Adults in trials where people were asked directly: 28 in 100 on fluoxetine, 13 on placebo. When people are not asked, many cases go unnoticed.'}];
const heroCap=(()=>{
  const box=$('.cap'),slot=$('.cap .slot'),cv=h('canvas');cv.setAttribute('role','img');box.append(cv);
  const c=cv.getContext('2d'),dpr=Math.min(2,devicePixelRatio||1),PAD=150;
  const B=[];LANES.forEach((n,i)=>{for(let k=0;k<n;k++)B.push({tu:LEN/2+(k-(n-1)/2)*PITCH,tv:WID/2+(i-3)*LANE})});
  B.sort((a,b)=>a.tu-b.tu||a.tv-b.tv);
  B.forEach((b,i)=>{b.u=b.tu;b.v=b.tv;b.pu=b.pv=0;b.a=b.z='pale';b.m=1;b.wait=0;b.on=true;b.i=i});
  /* one lit sphere per state, drawn once and reused */
  const tone={mid:['#dfe4f3','#949db8','#4d5673'],gain:['#b9ffe6','#2fbf95','#0b5e4c'],harm:['#ffc3d4','#e84d78','#75163a'],pale:null},SP={};
  for(const k in tone){const s=document.createElement('canvas'),Z=s.width=s.height=160,g=s.getContext('2d'),R=72;g.translate(80,80);
    g.beginPath();g.arc(0,0,R,0,7);
    if(tone[k]){const r=g.createRadialGradient(-24,-28,4,-6,-8,R*1.15);r.addColorStop(0,tone[k][0]);r.addColorStop(.42,tone[k][1]);r.addColorStop(1,tone[k][2]);g.fillStyle=r;g.fill();
      const e=g.createRadialGradient(18,30,30,14,22,R);e.addColorStop(0,'rgba(255,255,255,0)');e.addColorStop(1,'rgba(255,255,255,.22)');g.fillStyle=e;g.fill()}
    else{const r=g.createRadialGradient(-20,-24,6,0,0,R);r.addColorStop(0,'rgba(190,206,255,.10)');r.addColorStop(.7,'rgba(150,170,230,.04)');r.addColorStop(1,'rgba(190,206,255,.12)');g.fillStyle=r;g.fill();g.lineWidth=3;g.strokeStyle='rgba(190,206,255,.24)';g.stroke()}
    if(tone[k]){g.beginPath();g.ellipse(-24,-32,17,10,-.65,0,7);g.fillStyle='rgba(255,255,255,.6)';g.fill()}SP[k]=s}
  const glow={};for(const [k,r] of [['gain','47,191,149'],['harm','232,77,120']]){const s=document.createElement('canvas');s.width=s.height=128;const g=s.getContext('2d'),q=g.createRadialGradient(64,64,6,64,64,64);q.addColorStop(0,`rgba(${r},.55)`);q.addColorStop(1,`rgba(${r},0)`);g.fillStyle=q;g.fillRect(0,0,128,128);glow[k]=s}
  let up=true,s=1,W=0,H=0,lid=0,vl=0,lidTo=0,rot=0,vr=0,hue='gain',ptr=null,last=0,live=false,raf=0;
  function size(){up=!narrow.matches;const r=slot.getBoundingClientRect(),q=box.getBoundingClientRect();s=(up?r.height:r.width)/LEN;W=r.width+PAD*2;H=r.height+PAD*2;
    cv.width=W*dpr;cv.height=H*dpr;cv.style.cssText=`width:${W}px;height:${H}px;left:${r.left-q.left-PAD}px;top:${r.top-q.top-PAD}px`;draw()}
  const at=(u,v)=>up?[v*s,(LEN-u)*s]:[u*s,v*s];
  /* path of a half capsule in u,v: closed round end at e, open end at o */
  function half(e,o,g){const r=WID/2+g,m=WID/2,d=o>e?1:-1,x=e+d*(WID/2);c.beginPath();
    for(let i=0;i<=28;i++){const a=Math.PI/2+i/28*Math.PI,[X,Y]=at(x+d*Math.cos(a)*r,m+Math.sin(a)*r);i?c.lineTo(X,Y):c.moveTo(X,Y)}
    const [a1,b1]=at(o,m-r),[a2,b2]=at(o,m+r);c.lineTo(a1,b1);c.lineTo(a2,b2);c.closePath()}
  function lin(v0,v1,st){const a=at(LEN/2,v0),b=at(LEN/2,v1),g=c.createLinearGradient(a[0],a[1],b[0],b[1]);st.forEach(([o,k])=>g.addColorStop(o,k));return g}
  function draw(){
    c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);
    const w=W-PAD*2,q=H-PAD*2;c.translate(PAD+w/2,PAD+q/2);c.rotate(rot);c.translate(-w/2,-q/2);
    const seam=LEN*.5,tint=hue==='gain'?'47,191,149':'232,77,120';
    half(-18,seam+(lid>8?30:0),18);c.fillStyle=lin(-18,WID+18,[[0,'rgba(200,214,255,.20)'],[.2,'rgba(120,140,200,.09)'],[.75,'rgba(90,110,180,.07)'],[1,'rgba(200,214,255,.17)']]);c.fill();c.lineWidth=1.6;c.strokeStyle='rgba(205,218,255,.3)';c.stroke();
    c.save();c.globalAlpha=Math.max(0,1-lid/520);half(LEN+22+lid,seam+lid,24);c.fillStyle=lin(-24,WID+24,[[0,`rgba(${tint},.22)`],[.25,`rgba(${tint},.08)`],[.75,`rgba(${tint},.06)`],[1,`rgba(${tint},.18)`]]);c.fill();c.restore();
    const d=RB*2*s*(160/144);
    c.globalCompositeOperation='lighter';for(const b of B)if(b.on&&glow[b.z]){const [x,y]=at(b.u,b.v);c.globalAlpha=b.m*.55;c.drawImage(glow[b.z],x-d*1.15,y-d*1.15,d*2.3,d*2.3)}
    c.globalCompositeOperation='source-over';
    for(const b of B){if(!b.on)continue;const [x,y]=at(b.u,b.v);if(b.m<1){c.globalAlpha=1-b.m;c.drawImage(SP[b.a],x-d/2,y-d/2,d,d)}c.globalAlpha=b.m;c.drawImage(SP[b.z],x-d/2,y-d/2,d,d)}
    c.globalAlpha=1;
    half(-18,seam+(lid>8?30:0),18);c.fillStyle=lin(-18,WID+18,[[0,'rgba(255,255,255,0)'],[.07,'rgba(255,255,255,.02)'],[.11,'rgba(255,255,255,.13)'],[.17,'rgba(255,255,255,.05)'],[.5,'rgba(255,255,255,0)'],[.93,'rgba(255,255,255,0)'],[.97,'rgba(255,255,255,.07)'],[1,'rgba(255,255,255,0)']]);c.fill();
    c.globalAlpha=Math.max(0,1-lid/520);half(LEN+22+lid,seam+lid,24);c.fill();c.lineWidth=2;c.strokeStyle='rgba(222,231,255,.42)';c.stroke();c.globalAlpha=1}
  function step(dt){let busy=Math.abs(lid-lidTo)+Math.abs(vl)>.5;
    vl+=((lidTo-lid)*70-vl*13)*dt;lid+=vl*dt;vr+=(-rot*60-vr*5)*dt;rot+=vr*dt;busy=busy||Math.abs(rot)+Math.abs(vr)>.0008;
    for(const b of B){if(b.wait>0){b.wait-=dt;busy=true;if(b.wait>0)continue;if(!b.on){b.on=true;b.u=LEN+260+Math.random()*60;b.v=WID/2+(Math.random()-.5)*190;b.pu=-700;b.pv=0}if(b.nx){b.a=b.z;b.z=b.nx;b.nx=0;b.m=0}}
      if(!b.on)continue;if(b.m<1){b.m=Math.min(1,b.m+dt*3.4);busy=true}
      let fu=(b.tu-b.u)*95-b.pu*11,fv=(b.tv-b.v)*95-b.pv*11;
      if(ptr){const du=b.u-ptr[0],dv=b.v-ptr[1],r=Math.hypot(du,dv)||1;if(r<120){const f=(120-r)*52;fu+=du/r*f;fv+=dv/r*f}}
      b.pu+=fu*dt;b.pv+=fv*dt;b.u+=b.pu*dt;b.v+=b.pv*dt;
      const R=WID/2-RB,e=b.u<WID/2?WID/2-b.u:0,o=b.v-WID/2,r=Math.hypot(e,o);if(b.u<LEN-WID/2&&r>R){const k=R/r;b.v=WID/2+o*k;if(e)b.u=WID/2-e*k;b.pu*=.6;b.pv*=.6}
      if(Math.abs(b.pu)+Math.abs(b.pv)>3)busy=true}
    return busy||ptr}
  function loop(t){const dt=Math.min(.034,(t-last)/1000||.016);last=t;const busy=step(dt/2)|step(dt/2);draw();raf=live&&busy?requestAnimationFrame(loop):0}
  const wake=()=>{if(live&&!raf&&!calm){last=performance.now();raf=requestAnimationFrame(loop)}};
  function set(base,extra,kind,label,first){cv.setAttribute('aria-label',label);hue=kind;
    B.forEach((b,i)=>{const z=i<base?'mid':i<base+extra?kind:'pale';if(calm){b.z=z;b.m=1;return}
      if(first){b.z=z;b.m=1;b.on=false;b.wait=.55+i*.013}else{b.nx=z;b.wait=.05+i*.004;b.pu+=(Math.random()-.5)*900;b.pv+=(Math.random()-.5)*900}});
    if(!calm){if(first){lid=lidTo=620;setTimeout(()=>{lidTo=0;wake();setTimeout(()=>{vr+=.35;wake()},260)},2250)}else vr+=(Math.random()<.5?-1:1)*.42}
    draw();wake()}
  box.addEventListener('pointermove',e=>{if(calm||e.pointerType==='touch')return;const r=slot.getBoundingClientRect(),x=(e.clientX-r.left)/s,y=(e.clientY-r.top)/s;ptr=up?[LEN-y,x]:[x,y];wake()});
  box.addEventListener('pointerleave',()=>{ptr=null;wake()});
  slot.addEventListener('click',()=>{if(calm)return;B.forEach(b=>{b.pu+=(Math.random()-.5)*1500;b.pv+=(Math.random()-.5)*1500});vr+=.5;wake()});
  new ResizeObserver(size).observe(slot);
  if(!calm)new IntersectionObserver(x=>{live=x[0].isIntersecting;wake()}).observe(box);
  size();
  return {set,mean:(a,b)=>{let t=0;for(let i=a;i<b;i++)t+=B[i].tu;return 1-t/(b-a)/LEN}}
})();
function hero(i,first){const q=Q[i],r=100-q.b-q.x;$('.hero').dataset.mood=q.k;
  heroCap.set(q.b,q.x,q.k,`Capsule of 100 beads. ${q.b} ${q.l[0]}, ${q.x} ${q.l[1]}, ${r} ${q.l[2]}.`,first);
  const y=[heroCap.mean(0,q.b),heroCap.mean(q.b,q.b+q.x),heroCap.mean(q.b+q.x,100)];
  y[0]=Math.min(y[0],.925);y[1]=Math.min(y[1],y[0]-.17);y[2]=Math.min(y[2],y[1]-.18);
  const key=$('#heroKey');if(!key.children.length)for(let j=0;j<3;j++){const li=h('li',j===1?'x':'');li.append(h('b'),h('span'));key.append(li)}
  [[q.b,'var(--mid)'],[q.x,`var(--${q.k})`],[r,'var(--pale)']].forEach(([n,c],j)=>{const li=key.children[j],b=li.firstChild,from=+b.textContent||0;li.style.top=y[j]*100+'%';li.style.setProperty('--dot',c);li.style.setProperty('--ring',j===2?'inset 0 0 0 2px var(--pale-line)':'none');li.lastChild.textContent=q.l[j];
    if(calm){b.textContent=n;return}const id=li.run=(li.run||0)+1,t0=performance.now()+(first?700:0),T=first?1500:700;b.textContent=from;(function f(t){if(li.run!==id)return;const k=Math.min(1,Math.max(0,(t-t0)/T));b.textContent=Math.round(from+(n-from)*(1-(1-k)**3));if(k<1)requestAnimationFrame(f)})(performance.now())});
  $('#heroNote').textContent=q.n;
  $$('.ask .pill').forEach((b,j)=>b.setAttribute('aria-pressed',i===j))}
$$('.ask .pill').forEach((b,i)=>b.onclick=()=>hero(i));hero(0,true);
}

/* ---- small capsules ---- */
let uid=0;
function capsule(host,n,label){
  const W=LEN,H=WID,id='c'+(uid++),s=el('svg',{viewBox:`-10 -10 ${W+20} ${H+20}`,class:'capsule',role:'img','aria-label':label});host.replaceChildren(s);
  const d=el('defs',{},s),g=el('radialGradient',{id:id+'b',cx:.34,cy:.28,r:.75},d);
  [[0,'#fff',.55],[.45,'#fff',.05],[1,'#000',.25]].forEach(([o,c,a])=>el('stop',{offset:o,'stop-color':c,'stop-opacity':a},g));
  el('rect',{x:-6,y:-6,width:W+12,height:H+12,rx:H/2+6,fill:'rgba(169,191,255,.07)',stroke:'rgba(205,218,255,.4)','stroke-width':4},s);
  const p=[];LANES.forEach((m,i)=>{for(let k=0;k<m;k++)p.push([W/2+(k-(m-1)/2)*PITCH,H/2+(i-3)*LANE])});p.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
  const beads=p.map(([x,y])=>{const c=el('circle',{cx:x,cy:y,r:26.5,class:'bead','stroke-width':3},s);c.style.fill='var(--pale)';c.style.stroke='var(--pale-line)';return c});
  p.forEach(([x,y])=>el('circle',{cx:x,cy:y,r:26.5,fill:`url(#${id}b)`,opacity:.8},s));
  seen(host,()=>beads.slice(0,n).forEach((c,i)=>{c.style.transitionDelay=i*18+'ms';c.style.fill=c.style.stroke='var(--harm)'}),'-20%')}
if($('#capAsk')){capsule($('#capAsk'),58,'58 of 100 beads filled');capsule($('#capTell'),8,'8 of 100 beads filled')}

/* ---- conditions: numbers come from the page's own data block ---- */
if($('#rows')){
const G=[['Probably helps','moderate certainty'],['May help','low certainty'],['Not shown to help','low or very low certainty']];
const C=JSON.parse($('#cdata').textContent);
const LO=-.6,HI=1.4,X=v=>(v-LO)/(HI-LO)*100;
[[0,'no gain'],[.2,'small'],[.5,'medium'],[.8,'large']].forEach(([v,t])=>{const s=h('span','',v.toFixed(1).replace('0.0','0'));s.style.left=X(v)+'%';if(!v){s.style.transform='translateX(calc(-100% + 4px))';s.style.textAlign='right'}s.prepend(document.createTextNode(t),document.createElement('br'));$('#axis').append(s)});
const phi=x=>Math.exp(-x*x/2), cdf=z=>{const t=1/(1+.2316419*Math.abs(z)),q=.39894228*Math.exp(-z*z/2)*t*(.31938153+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));return z>0?1-q:q};
const panel=$('#panel'),btns=[];let cur=5;
/* the fluoxetine curve slides from the last condition's gain to the new one */
const curve=(()=>{const s=el('svg',{viewBox:'0 0 360 176',role:'img'}),d=el('defs',{},s);
  [['cm','var(--mid)',.5],['cg','var(--gain)',.6]].forEach(([i,c,o])=>{const g=el('linearGradient',{id:i,x1:0,y1:0,x2:0,y2:1},d);el('stop',{offset:0,'stop-color':c,'stop-opacity':o},g);el('stop',{offset:1,'stop-color':c,'stop-opacity':.04},g)});
  const x=v=>180+(v-.3)*52,y=v=>146-v*122,path=m=>{let p='';for(let i=0;i<=80;i++){const v=-3.1+i*6.8/80;p+=(i?'L':'M')+x(v).toFixed(1)+' '+y(phi(v-m)).toFixed(1)}return p};
  el('path',{d:path(0),fill:'url(#cm)',stroke:'var(--mid)','stroke-width':2.5},s);const f=el('path',{fill:'url(#cg)',stroke:'var(--gain)','stroke-width':2.5},s);
  el('line',{x1:x(0),x2:x(0),y1:y(1),y2:146,stroke:'var(--mid)','stroke-width':1.5,'stroke-dasharray':'2 4'},s);const l=el('line',{y1:y(1),y2:146,stroke:'var(--gain)','stroke-width':1.5,'stroke-dasharray':'2 4'},s);
  el('line',{x1:4,x2:356,y1:146,y2:146,stroke:'var(--pale-line)'},s);
  [['Feeling worse',4,'start'],['Feeling better',356,'end']].forEach(([t,a,k])=>{el('text',{x:a,y:168,'text-anchor':k,fill:'var(--ink3)','font-size':14},s).textContent=t});
  let now=0,run=0;const put=v=>{now=v;f.setAttribute('d',path(v));l.setAttribute('x1',x(v));l.setAttribute('x2',x(v))};
  return {s,to(v){s.setAttribute('aria-label',`Two bell curves. The fluoxetine curve sits ${v.toFixed(2)} standard deviations further towards better.`);const id=++run,a=now,t0=performance.now();if(calm)return put(v);
    (function g(t){if(id!==run)return;const k=Math.min(1,Math.max(0,(t-t0)/800)),e=1-(1-k)**4;put(a+(v-a)*e);if(k<1)requestAnimationFrame(g)})(t0)}}})();
function place(){narrow.matches?btns[cur].parentNode.append(panel):$('.cond').append(panel)}
function show(i){cur=i;const c=C[i],n=Math.round(cdf(c[2]/Math.SQRT2)*100);
  const k=h('div','ckey');[['base','Placebo'],['gain','Fluoxetine']].forEach(([a,t])=>{const s=h('span');s.append(h('i','sw '+a),t);k.append(s)});
  const p=h('p','pair');p.append('Choose one person at random from each group. The person on fluoxetine does better ',h('b','',n+' in 100 such pairs'),'. A coin toss would give 50.');
  const few=c[8]?'*':'',f=v=>v.toFixed(2).replace('-','−');
  const go=h('p');const lk=h('a','','See every trial');lk.href='conditions/'+c[10]+'.html';go.append(lk);
  panel.replaceChildren(h('h3','',c[1]),curve.s,k,p,h('p','',c[9]),go,h('p','note',`Gain ${f(c[2])} (${f(c[3])} to ${f(c[4])})${few}. ${c[5]} trials, ${c[6]} people. Certainty: ${c[7]}. The curves are an illustration and assume bell-shaped score distributions.`));
  curve.to(c[2]);btns.forEach((b,j)=>b.setAttribute('aria-expanded',i===j));place()}
G.forEach(([t,sub],g)=>{const box=h('div','grp g'+g),hd=h('h3');hd.append(h('i','mk'),t,h('small','',sub));const ul=h('ul');box.append(hd,ul);$('#rows').append(box);let n=0;
  C.forEach((c,i)=>{if(c[0]!==g)return;const li=h('li'),b=h('button','row');b.setAttribute('aria-controls','panel');
    const tr=h('span','trk'),z=h('i','zero'),br=h('i','bar'),pt=h('i','pt');tr.style.cssText=`--z:${X(0)}%;--d:${n++*70}ms`;z.style.left=X(0)+'%';br.style.left=X(c[3])+'%';br.style.width=X(c[4])-X(c[3])+'%';pt.style.left=X(c[2])+'%';tr.append(z,br,pt);
    b.append(h('span','',c[1]),tr,h('span','val',c[2].toFixed(2)+(c[8]?'*':'')));b.onclick=()=>show(i);btns[i]=b;li.append(b);ul.append(li)});play(box)});
show(5);narrow.addEventListener('change',place);
}

/* ---- with and without the weakest trials ---- */
if($('#tw')){[['Severe premenstrual symptoms',.88,.42,1.35,.74,-.02,1.50,''],['Obsessive-compulsive disorder',.50,.26,.73,.61,.31,.91,''],['Depression with a physical illness',.42,.21,.64,.54,.16,.91,''],['Long-lasting mild depression',.42,.06,.78,.46,.21,.70,'*'],['Bulimia',.36,.18,.55,.40,.06,.74,'*'],['Depression in adults',.24,.15,.33,.21,.14,.29,'†']].forEach(([n,a,al,ah,b,bl,bh,m],i)=>{
  const x=v=>(v+.12)/1.7*100,li=h('li'),t=h('span','t'),z=h('i','z');z.style.left=x(0)+'%';t.append(z);
  [[a,al,ah,'var(--mid)',4],[b,bl,bh,'var(--gain)',22]].forEach(([e,l,u,c,y],j)=>{const B=h('i','b'+(j?' two':'')),D=h('i','d'+(j?' two':''));
    B.style.cssText=`left:${x(l)}%;width:${x(u)-x(l)}%;top:${y+5}px;background:${c};--from:${x(al)}%;--fw:${x(ah)-x(al)}%;--ft:9px;--d:${.35+i*.12}s`;D.style.cssText=`left:${x(e)}%;top:${y}px;background:${c};--from:${x(a)}%;--ft:4px;--d:${.35+i*.12}s`;t.append(B,D)});
  const v=h('span','v');v.append(a.toFixed(2)+' → ',h('b','',b.toFixed(2)+m));li.append(h('span','',n),t,v);$('#tw').append(li)});play($('#tw'))}

/* ---- weeks ---- */
if($('#wk')){[['Week 2',3],['Week 4',5],['Week 6',15]].forEach(([w,n])=>{const li=h('li'),box=h('span'),pod=h('span','pod');for(let i=0;i<n;i++){const b=h('i',i?'':'on');b.style.setProperty('--n',i);pod.append(b)}pod.setAttribute('role','img');pod.setAttribute('aria-label',`about 1 in ${n}`);box.append(pod,h('span','',` 1 in ${n}`));li.append(h('span','',w),box);$('#wk').append(li)});play($('#wk'))}

/* ---- side effects ---- */
const DB={all:[['Trouble reaching orgasm*',9,29],['Any sexual problem',13,28],['Nausea',11,18],['Insomnia',10,17],['Sleepiness',7,16],['Tiredness',8,14],['Poor appetite',4,13],['Diarrhoea',9,12],['Tremor',2,10],['Anxiety',6,10],['Sweating',3,9],['Quit because of side effects',4,9]],
  home:[['Depression score falls by half',38,48,1],['Stops because it is not working',12,6,1],['Stops because of side effects',4,9],['Nausea',11,18],['Insomnia',10,18],['Sexual problems, when asked',13,28]]};
$$('.db').forEach(host=>{DB[host.dataset.set].forEach(([n,p,f,good],i,a)=>{
  const x=v=>(v+3)/(host.dataset.max||36)*100,li=h('li',host.dataset.set==='all'&&i===a.length-1?'last':''),t=h('span','t'),ln=h('i','ln'),P=h('i','p'),F=h('i','f'),pl=h('span','pl',p),fl=h('span','fl',f);t.style.cssText=`--from:${x(p)}%;--d:${i*60}ms`;
  const L=Math.min(p,f),M=Math.max(p,f);ln.style.left=x(L)+'%';ln.style.width=x(M)-x(L)+'%';if(good){F.style.background='var(--gain)';ln.style.background='linear-gradient(90deg,transparent,var(--gain))'}
  if(f<p){fl.classList.add('rev');pl.classList.add('rev');if(good)ln.style.background='linear-gradient(270deg,transparent,var(--gain))'}P.style.left=x(p)+'%';F.style.left=x(f)+'%';if(f<p){pl.style.left=x(p)+'%';fl.style.right=100-x(f)+'%'}else{pl.style.right=100-x(p)+'%';fl.style.left=x(f)+'%'}
  t.append(ln,P,F,pl,fl);li.append(h('span','',n),t);host.append(li)});play(host)});

/* ---- crowds: one dot per participant, position arbitrary ---- */
function crowd(host,n,k,seed,label){const cols=39,rows=Math.ceil(1131/cols),s=el('svg',{viewBox:`0 0 ${cols*10} ${rows*10}`,role:'img','aria-label':label});$(host).append(s);
  let a=seed;const rnd=()=>(a=(a*16807)%2147483647)/2147483647,hit=new Set();
  while(hit.size<k){const q=Math.floor(rnd()*n),qx=q%cols,qy=q/cols|0;if([...hit].every(o=>Math.hypot(o%cols-qx,(o/cols|0)-qy)>2.2))hit.add(q)}
  let off='';for(let i=0;i<n;i++)if(!hit.has(i))off+=`M${i%cols*10+5} ${(i/cols|0)*10+5}h0`;
  el('path',{d:off,stroke:'var(--wine-dot)','stroke-width':5.6,'stroke-linecap':'round',fill:'none'},s);
  let j=0;for(const i of hit){const c=el('circle',{cx:i%cols*10+5,cy:(i/cols|0)*10+5,r:4.4,class:'hit'},s);c.style.setProperty('--d',.3+j++*.05+'s')}play(s)}
if($('#crowdF')){crowd('#crowdF',979,28,4711,'979 dots, 28 highlighted');crowd('#crowdP',1131,10,1987,'1,131 dots, 10 highlighted')}

/* ---- every paper: 3,549 dots that start mixed and sort themselves by rating ---- */
if($('#field'))(()=>{const host=$('#field'),cv=h('canvas'),c=cv.getContext('2d'),K=[[42,'gain','Reliable'],[1569,'warn','Usable, with limits'],[1171,'harm','Not reliable'],[667,'other','Not evidence on patients'],[100,'unknown','Not rated']],N=3549;
  cv.setAttribute('role','img');cv.setAttribute('aria-label','3,549 dots, one per paper: 42 reliable, 1,569 usable with limits, 1,171 not reliable, 667 not evidence on patients, 100 not rated');host.append(cv);
  const col=K.map(k=>css('--'+k[1])),grey=css('--unknown'),kind=[];K.forEach(([n],j)=>{for(let i=0;i<n;i++)kind.push(j)});
  const mix=[...Array(N).keys()];let a=99;const rnd=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};for(let i=N-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[mix[i],mix[j]]=[mix[j],mix[i]]}
  const late=mix.map(()=>.5+rnd()*1.1);let W,H,g,cols,rows,T=calm?9:-1,pick=-1,dim=K.map(()=>1),raf=0,t0=0;const dpr=Math.min(2,devicePixelRatio||1);
  const xy=i=>cols>60?[(i/rows|0)*g+g/2,i%rows*g+g/2]:[i%cols*g+g/2,(i/cols|0)*g+g/2];
  function size(){W=host.clientWidth;cols=W>620?91:45;rows=Math.ceil(N/cols);g=W/cols;H=rows*g;cv.width=W*dpr;cv.height=H*dpr;cv.style.height=H+'px';draw()}
  function draw(){c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);
    K.forEach((_,j)=>{const wait=new Path2D(),done=new Path2D();let w=0;
      for(let i=0;i<N;i++){if(kind[i]!==j)continue;const d=late[i],k=Math.min(1,Math.max(0,(T-d)/1.1)),e=k<.5?4*k*k*k:1-(-2*k+2)**3/2,p=xy(mix[i]),q=xy(i),x=p[0]+(q[0]-p[0])*e,y=p[1]+(q[1]-p[1])*e-Math.sin(e*Math.PI)*g*3,r=g*(j?.36:.45);
        const P=k>0||T>.45+j*.1?done:(w++,wait);P.moveTo(x+r,y);P.arc(x,y,r,0,7)}
      c.globalAlpha=dim[j];if(w){c.fillStyle=grey;c.fill(wait)}c.fillStyle=col[j];if(!j&&dim[0]>.5){c.shadowColor=col[0];c.shadowBlur=14*dpr}c.fill(done);c.shadowBlur=0});c.globalAlpha=1}
  function loop(t){T=Math.max(T,Math.min(9,T<3?(t-t0)/1000:9));let busy=T<9;dim=dim.map((v,j)=>{const to=pick<0||pick===j?1:.13,n=v+(to-v)*.16;if(Math.abs(to-n)>.01){busy=true;return n}return to});draw();raf=busy?requestAnimationFrame(loop):0}
  const wake=()=>{if(calm){dim=dim.map((v,j)=>pick<0||pick===j?1:.13);return draw()}if(!raf)raf=requestAnimationFrame(loop)};
  const chips=$('#chips');[['All papers',-1],...K.map((k,j)=>[k[2],j])].forEach(([t,j])=>{const b=h('button','pill');if(j>=0)b.append(h('i','sw c'+j));b.append(t);if(j>=0)b.append(h('b','',K[j][0].toLocaleString('en-US')));b.setAttribute('aria-pressed',j<0);b.onclick=()=>{pick=j;[...chips.children].forEach(x=>x.setAttribute('aria-pressed',x===b));if(T>0)wake()};chips.append(b)});
  new ResizeObserver(size).observe(host);size();
  if(!calm)seen(cv,()=>{t0=performance.now();T=0;wake()},'-35%')})();

/* ---- share bars ---- */
$$('.faults li').forEach(li=>{const n=li.querySelector('.n'),m=h('span','meter');m.style.setProperty('--p',n.textContent);m.append(h('i'));n.before(m);play(m)});
$$('#twice li').forEach(li=>{const [a,b]=li.querySelector('b').textContent.match(/\d+/g),m=h('span','meter');m.style.setProperty('--p',a/b*100+'%');m.setAttribute('aria-hidden','true');m.append(h('i'));li.querySelector('h4').after(m);play(m)});
$$('.crowds figcaption b').forEach(count);

/* ---- things rise into place once ---- */
$$('.sum li,.go2 a,.stats>div,.use>div,.rare>div,.dtext p,.acc li,.card,.six li,.panel,.told').forEach(e=>{if(e.closest('details'))return;const i=[...e.parentNode.children].indexOf(e);e.classList.add('rv');e.style.setProperty('--d',e.matches('li,.use>div,.rare>div,.dtext p,.card')?i%3*90+'ms':'0ms');seen(e,()=>e.classList.add('in'),'-6%')});

/* ---- drawings written by the build script play the same way ---- */
$$('.fr').forEach(play);
$$('.meter[style]').forEach(play);

/* ---- top bar: steps aside while reading down, returns on scrolling up ---- */
(()=>{const bar=$('.topbar'),b=$('.burger'),l=$('.links');let was=scrollY,q=0;
  const shut=()=>{l.classList.remove('open');b.setAttribute('aria-expanded','false')};
  b.onclick=()=>b.setAttribute('aria-expanded',l.classList.toggle('open'));
  document.addEventListener('keydown',e=>{if(e.key==='Escape')shut()});document.addEventListener('click',e=>{if(!bar.contains(e.target))shut()});
  addEventListener('scroll',()=>{if(!q)q=requestAnimationFrame(()=>{q=0;const y=scrollY;if(y<80||y<was-4)bar.classList.remove('off');else if(y>was+4&&!bar.matches(':focus-within')){bar.classList.add('off');shut()}was=y})},{passive:true})})();
