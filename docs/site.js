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
