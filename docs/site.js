const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)], NS='http://www.w3.org/2000/svg';
const el=(t,a={},p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p&&p.append(e);return e};
const h=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches||!('IntersectionObserver' in window), narrow=matchMedia('(max-width:900px)');
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
if(!calm)document.documentElement.classList.add('mv');
addEventListener('beforeprint',()=>{document.documentElement.classList.remove('mv');$$('details:not(.pick)').forEach(d=>d.open=true)});
/* dark unless the reader chose light; paper is always light */
const root=document.documentElement,paint=light=>{light?root.dataset.theme='light':delete root.dataset.theme;$('meta[name="theme-color"]').content=css('--ground');dispatchEvent(new Event('theme'))};
let chosen=root.dataset.theme==='light';paint(chosen);
$('.theme').onclick=()=>{chosen=!chosen;paint(chosen);try{localStorage.theme=chosen?'light':'dark'}catch(e){}};
addEventListener('beforeprint',()=>paint(true));addEventListener('afterprint',()=>paint(chosen));
/* run once when an element comes into view */
const seen=(e,f,m='-12%')=>{if(calm)return f();const o=new IntersectionObserver(x=>{if(x.some(y=>y.isIntersecting||y.boundingClientRect.top<0)){o.disconnect();f()}},{rootMargin:`0px 0px ${m} 0px`});o.observe(e)};
const play=e=>{e.classList.add('go');seen(e,()=>e.classList.add('in'),'-18%')};
/* count the first number of a text up to its printed value */
function count(e){const n=[...e.childNodes].find(x=>x.nodeType===3&&/\d/.test(x.data));if(!n||calm)return;const full=n.data,m=full.match(/\d[\d,]*/),to=+m[0].replace(/,/g,'');
  const put=v=>n.data=full.replace(m[0],Math.round(v).toLocaleString('en-US'));put(0);
  seen(e,()=>{const t0=performance.now(),T=1300;(function f(t){const k=Math.min(1,Math.max(0,(t-t0)/T));k<1?(put(to*(1-(1-k)**4)),requestAnimationFrame(f)):n.data=full})(t0)})}

/* ---- one hundred people, some of them marked ---- */
function hundred(host,n,label){const s=el('svg',{viewBox:'0 0 200 50',class:'hundred',role:'img','aria-label':label});for(let i=0;i<100;i++)el('circle',{cx:(i/5|0)*10+5,cy:i%5*10+5,r:3.7,...(i<n&&{class:'on'})},s);host.replaceChildren(s)}
if($('#capAsk')){hundred($('#capAsk'),58,'58 of 100 dots marked');hundred($('#capTell'),8,'8 of 100 dots marked')}
$$('[data-hundred]').forEach(e=>hundred(e,+e.dataset.hundred,e.dataset.hundred+' of 100 dots marked'));

/* ---- conditions: numbers come from the page's own data block. #rows may name its drug, its groups, the end of the scale and the condition shown first; without them it is fluoxetine ---- */
if($('#rows')){
const own=$('#rows').dataset,DRUG=own.drug||'Fluoxetine',G=own.groups?JSON.parse(own.groups):[['Probably helps','moderate certainty'],['May help','low certainty'],['Not shown to help','low or very low certainty']];
const C=JSON.parse($('#cdata').textContent);
const LO=-.6,HI=+(own.hi||1.4),X=v=>(v-LO)/(HI-LO)*100;
[[0,'no gain'],[.2,'small'],[.5,'medium'],[.8,'large']].forEach(([v,t])=>{const s=h('span','',v.toFixed(1).replace('0.0','0'));s.style.left=X(v)+'%';if(!v){s.style.transform='translateX(calc(-100% + 4px))';s.style.textAlign='right'}s.prepend(document.createTextNode(t),document.createElement('br'));$('#axis').append(s)});
const phi=x=>Math.exp(-x*x/2), cdf=z=>{const t=1/(1+.2316419*Math.abs(z)),q=.39894228*Math.exp(-z*z/2)*t*(.31938153+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));return z>0?1-q:q};
const panel=$('#panel'),btns=[],first=+(own.first||5);let cur=first;
/* the drug's curve slides from the last condition's gain to the new one */
const curve=(()=>{const s=el('svg',{viewBox:'0 0 360 176',role:'img'});
  const x=v=>180+(v-.3)*52,y=v=>146-v*122,path=m=>{let p='';for(let i=0;i<=80;i++){const v=-3.1+i*6.8/80;p+=(i?'L':'M')+x(v).toFixed(1)+' '+y(phi(v-m)).toFixed(1)}return p};
  el('path',{d:path(0),fill:'var(--mid)','fill-opacity':.28,stroke:'var(--mid)','stroke-width':2.5},s);const f=el('path',{fill:'var(--gain)','fill-opacity':.38,stroke:'var(--gain)','stroke-width':2.5},s);
  el('line',{x1:x(0),x2:x(0),y1:y(1),y2:146,stroke:'var(--mid)','stroke-width':1.5,'stroke-dasharray':'2 4'},s);const l=el('line',{y1:y(1),y2:146,stroke:'var(--gain)','stroke-width':1.5,'stroke-dasharray':'2 4'},s);
  el('line',{x1:4,x2:356,y1:146,y2:146,stroke:'var(--pale-line)'},s);
  [['Feeling worse',4,'start'],['Feeling better',356,'end']].forEach(([t,a,k])=>{el('text',{x:a,y:168,'text-anchor':k,fill:'var(--ink3)','font-size':14},s).textContent=t});
  let now=0,run=0;const put=v=>{now=v;f.setAttribute('d',path(v));l.setAttribute('x1',x(v));l.setAttribute('x2',x(v))};
  return {s,to(v){s.setAttribute('aria-label',`Two bell curves. The ${DRUG.toLowerCase()} curve sits ${v.toFixed(2)} standard deviations further towards better.`);const id=++run,a=now,t0=performance.now();if(calm)return put(v);
    (function g(t){if(id!==run)return;const k=Math.min(1,Math.max(0,(t-t0)/800)),e=1-(1-k)**4;put(a+(v-a)*e);if(k<1)requestAnimationFrame(g)})(t0)}}})();
function place(){narrow.matches?btns[cur].parentNode.append(panel):$('.cond').append(panel)}
function show(i){cur=i;const c=C[i],n=Math.round(cdf(c[2]/Math.SQRT2)*100);
  const k=h('div','ckey');[['base','Placebo'],['gain',DRUG]].forEach(([a,t])=>{const s=h('span');s.append(h('i','sw '+a),t);k.append(s)});
  const p=h('p','pair');p.append('Choose one person at random from each group. The person on '+DRUG.toLowerCase()+' does better ',h('b','',n+' in 100 such pairs'),'. A coin toss would give 50.');
  const few=c[8]?'*':'',f=v=>v.toFixed(2).replace('-','−');
  const go=h('p');const lk=h('a','','See every trial');lk.href='conditions/'+c[10]+'.html';go.append(lk);
  panel.replaceChildren(h('h3','',c[1]),curve.s,k,p,h('p','',c[9]),go,h('p','note',`Gain ${f(c[2])} (${f(c[3])} to ${f(c[4])})${few}. ${c[5]} trials, ${c[6]} people. Certainty: ${c[7]}. The curves are an illustration and assume bell-shaped score distributions.`));
  curve.to(c[2]);btns.forEach((b,j)=>b.setAttribute('aria-expanded',i===j));place()}
G.forEach(([t,sub],g)=>{const box=h('div','grp g'+g),hd=h('h3');hd.append(h('i','mk'),t,h('small','',sub));const ul=h('ul');box.append(hd,ul);$('#rows').append(box);let n=0;
  C.forEach((c,i)=>{if(c[0]!==g)return;const li=h('li'),b=h('button','row');b.setAttribute('aria-controls','panel');
    const tr=h('span','trk'),z=h('i','zero'),br=h('i','bar'),pt=h('i','pt');tr.style.cssText=`--z:${X(0)}%;--d:${n++*70}ms`;z.style.left=X(0)+'%';br.style.left=X(c[3])+'%';br.style.width=X(Math.min(c[4],HI))-X(c[3])+'%';pt.style.left=X(c[2])+'%';tr.append(z,br,pt);if(c[4]>HI)tr.append(h('i','cutr'));
    const nm=h('span','',c[1]);if(own.people)nm.append(h('small','',c[6]+' people'));b.append(nm,tr,h('span','val',c[2].toFixed(2)+(c[8]?'*':'')));b.onclick=()=>show(i);btns[i]=b;li.append(b);ul.append(li)});play(box)});
show(first);narrow.addEventListener('change',place);
}

/* ---- with and without the weakest trials. The list may bring its own rows and scale ---- */
if($('#tw')){const own=$('#tw').dataset,lo=+(own.lo||-.12),span=+(own.span||1.7);(own.rows?JSON.parse(own.rows):[['Severe premenstrual symptoms',.88,.42,1.35,.74,-.02,1.50,''],['Obsessive-compulsive disorder',.50,.26,.73,.61,.31,.91,''],['Depression with a physical illness',.42,.21,.64,.54,.16,.91,''],['Long-lasting mild depression',.42,.06,.78,.46,.21,.70,'*'],['Bulimia',.36,.18,.55,.40,.06,.74,'*'],['Depression in adults',.24,.15,.33,.21,.14,.29,'†']]).forEach(([n,a,al,ah,b,bl,bh,m],i)=>{
  const x=v=>(v-lo)/span*100,li=h('li'),t=h('span','t'),z=h('i','z');z.style.left=x(0)+'%';t.append(z);
  [[a,al,ah,'var(--mid)',4],[b,bl,bh,'var(--gain)',22]].forEach(([e,l,u,c,y],j)=>{const B=h('i','b'+(j?' two':'')),D=h('i','d'+(j?' two':''));
    B.style.cssText=`left:${x(l)}%;width:${x(u)-x(l)}%;top:${y+5}px;background:${c};--from:${x(al)}%;--fw:${x(ah)-x(al)}%;--ft:9px;--d:${.35+i*.12}s`;D.style.cssText=`left:${x(e)}%;top:${y}px;background:${c};--from:${x(a)}%;--ft:4px;--d:${.35+i*.12}s`;t.append(B,D)});
  const v=h('span','v');v.append(a.toFixed(2)+' → ',h('b','',b.toFixed(2)+m));li.append(h('span','',n),t,v);$('#tw').append(li)});play($('#tw'))}

/* ---- weeks ---- */
if($('#wk')){[['Week 2',3],['Week 4',5],['Week 6',15]].forEach(([w,n])=>{const li=h('li'),box=h('span'),pod=h('span','pod');for(let i=0;i<n;i++){const b=h('i',i?'':'on');b.style.setProperty('--n',i);pod.append(b)}pod.setAttribute('role','img');pod.setAttribute('aria-label',`about 1 in ${n}`);box.append(pod,h('span','',` 1 in ${n}`));li.append(h('span','',w),box);$('#wk').append(li)});play($('#wk'))}

/* ---- side effects. A list may bring its own rows: name, placebo, drug, 1 if the difference is good ---- */
const DB={all:[['Trouble reaching orgasm*',9,29],['Any sexual problem',13,28],['Nausea',11,18],['Insomnia',10,17],['Sleepiness',7,16],['Tiredness',8,14],['Poor appetite',4,13],['Diarrhoea',9,12],['Tremor',2,10],['Anxiety',6,10],['Sweating',3,9],['Quit because of side effects',4,9]],
  home:[['Depression score falls by half',38,48,1],['Stops because it is not helping',12,6,1],['Stops because of side effects',4,9],['Nausea',11,18],['Insomnia',10,18],['Sexual problems, when asked',13,28]]};
$$('.db').forEach(host=>{(host.dataset.rows?JSON.parse(host.dataset.rows):DB[host.dataset.set]).forEach(([n,p,f,good],i,a)=>{
  const x=v=>(v+3)/(host.dataset.max||36)*100,li=h('li',host.dataset.set==='all'&&i===a.length-1?'last':''),t=h('span','t'),ln=h('i','ln'),P=h('i','p'),F=h('i','f'),pl=h('span','pl',p),fl=h('span','fl',f);t.style.cssText=`--from:${x(p)}%;--d:${i*60}ms`;
  const L=Math.min(p,f),M=Math.max(p,f);ln.style.left=x(L)+'%';ln.style.width=x(M)-x(L)+'%';if(good){F.style.background='var(--gain)';ln.style.background='var(--gain)'}
  if(f<p){fl.classList.add('rev');pl.classList.add('rev');}P.style.left=x(p)+'%';F.style.left=x(f)+'%';if(f<p){pl.style.left=x(p)+'%';fl.style.right=100-x(f)+'%'}else{pl.style.right=100-x(p)+'%';fl.style.left=x(f)+'%'}
  t.append(ln,P,F,pl,fl);li.append(h('span','',n),t);host.append(li)});play(host)});

/* ---- crowds: one dot per participant, position arbitrary ---- */
function crowd(host,n,k,seed,label){const cols=39,rows=Math.ceil(1131/cols),s=el('svg',{viewBox:`0 0 ${cols*10} ${rows*10}`,role:'img','aria-label':label});$(host).append(s);
  let a=seed;const rnd=()=>(a=(a*16807)%2147483647)/2147483647,hit=new Set();
  while(hit.size<k){const q=Math.floor(rnd()*n),qx=q%cols,qy=q/cols|0;if([...hit].every(o=>Math.hypot(o%cols-qx,(o/cols|0)-qy)>2.2))hit.add(q)}
  let off='';for(let i=0;i<n;i++)if(!hit.has(i))off+=`M${i%cols*10+5} ${(i/cols|0)*10+5}h0`;
  el('path',{d:off,stroke:'var(--night-dot)','stroke-width':5.6,'stroke-linecap':'round',fill:'none'},s);
  let j=0;for(const i of hit){const c=el('circle',{cx:i%cols*10+5,cy:(i/cols|0)*10+5,r:4.4,class:'hit'},s);c.style.setProperty('--d',.3+j++*.05+'s')}play(s)}
if($('#crowdF')){crowd('#crowdF',979,28,4711,'979 dots, 28 highlighted');crowd('#crowdP',1131,10,1987,'1,131 dots, 10 highlighted')}

/* ---- every core paper: one dot each, grouped by rating ---- */
if($('#field'))(()=>{const host=$('#field'),cv=h('canvas'),c=cv.getContext('2d'),S=$('#field').dataset.n.split(',').map(Number),K=[[S[0],'gain','reliable'],[S[1],'warn','usable with limits'],[S[2],'harm','not reliable'],[S[3],'other','not evidence on patients']],N=S.reduce((a,b)=>a+b);
  cv.setAttribute('role','img');cv.setAttribute('aria-label',`${N.toLocaleString('en-US')} dots, one per paper: ${K.map(k=>k[0].toLocaleString('en-US')+' '+k[2]).join(', ')}`);host.append(cv);
  const kind=[];K.forEach(([n],j)=>{for(let i=0;i<n;i++)kind.push(j)});
  let W,H,g,cols,rows;const dpr=Math.min(2,devicePixelRatio||1);
  const xy=i=>cols>60?[(i/rows|0)*g+g/2,i%rows*g+g/2]:[i%cols*g+g/2,(i/cols|0)*g+g/2];
  function size(){W=host.clientWidth;cols=W>620?84:42;rows=Math.ceil(N/cols);g=W/cols;H=rows*g;cv.width=W*dpr;cv.height=H*dpr;cv.style.height=H+'px';draw()}
  function draw(){const col=K.map(k=>css('--'+k[1]));c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);
    K.forEach((_,j)=>{const dots=new Path2D(),r=g*.37;
      for(let i=0;i<N;i++){if(kind[i]!==j)continue;const [x,y]=xy(i);dots.moveTo(x+r,y);dots.arc(x,y,r,0,7)}
      c.fillStyle=col[j];c.fill(dots)})}
  new ResizeObserver(size).observe(host);addEventListener('theme',draw);size()})();

/* ---- share bars ---- */
$$('.faults li').forEach(li=>{const n=li.querySelector('.n'),m=h('span','meter');m.style.setProperty('--p',n.textContent);m.append(h('i'));n.before(m);play(m)});
$$('#twice li').forEach(li=>{const [a,b]=li.querySelector('b').textContent.match(/\d+/g),m=h('span','meter');m.style.setProperty('--p',a/b*100+'%');m.setAttribute('aria-hidden','true');m.append(h('i'));li.querySelector('h4').after(m);play(m)});
$$('.crowds figcaption b').forEach(count);

/* ---- drawings written by the build script play the same way ---- */
$$('.fr').forEach(play);
$$('.meter[style]').forEach(play);

/* ---- top bar: steps aside while reading down, returns on scrolling up ---- */
(()=>{const bar=$('.topbar'),pick=$('.pick'),b=$('.burger'),l=$('.links');let was=scrollY,q=0; /* the front page has no page menu, only the choice of medicine */
  const fold=()=>{if(b){l.classList.remove('open');b.setAttribute('aria-expanded','false')}},shut=()=>{fold();pick.open=false};
  if(b)b.onclick=()=>{pick.open=false;b.setAttribute('aria-expanded',l.classList.toggle('open'))};pick.addEventListener('toggle',()=>pick.open&&fold());
  document.addEventListener('keydown',e=>{if(e.key!=='Escape')return;if(pick.open&&pick.contains(document.activeElement))pick.firstElementChild.focus();shut()});
  document.addEventListener('click',e=>{if(!bar.contains(e.target))shut();else if(!pick.contains(e.target))pick.open=false});
  addEventListener('scroll',()=>{if(!q)q=requestAnimationFrame(()=>{q=0;const y=scrollY;if(y<80||y<was-4)bar.classList.remove('off');else if(y>was+4&&!bar.matches(':focus-within')){bar.classList.add('off');shut()}was=y})},{passive:true})})();
