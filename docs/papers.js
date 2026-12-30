/* The paper list: loads data/papers.json once, filters in the browser. Row: title, year, link, type, condition, rating 0-3 (4 = not rated), bias, summary, reason, group (0 core, 1 abstract only, 2 the drug only in passing), page slug, who paid (randomised trials only).
   The page names its drug in data-drug and data-maker on the list; without them it is Prozac. */
(async()=>{const q=$('#q'),cs=$('#fc'),ty=$('#ft'),so=$('#fs'),pay=$('#fp'),grp=$('#fg'),out=$('#list'),cnt=$('#cnt'),more=$('#more'),chips=$('#chips');
  const DRUG=out.dataset.drug||'fluoxetine',MAKER=out.dataset.maker||'Prozac',NAME=['Reliable','Usable, with limits','Main conclusion not reliable','Not evidence on patients','Not rated'];let D,rate=-1,shown=30,hit=[];
  try{D=await (await fetch('data/papers.json')).json()}catch(e){cnt.textContent='The list could not be loaded. The same data is on GitHub, linked at the bottom of this page.';return}
  const low=D.map(r=>(r[0]+' '+r[1]+' '+r[3]+' '+r[4]+' '+r[7]+' '+r[2]).toLowerCase());
  const fill=(s,i)=>{const m={};D.forEach(r=>r[i]&&(m[r[i]]=(m[r[i]]||0)+1));Object.entries(m).sort((a,b)=>b[1]-a[1]).forEach(([k,n])=>{const o=h('option','',`${k} (${n.toLocaleString('en-US')})`);o.value=k;s.append(o)})};fill(cs,4);fill(ty,3);fill(pay,11);
  const GRP=['Core','Supporting: abstract only',`Supporting: ${DRUG} in passing`];GRP.forEach((t,j)=>{const o=h('option','',`${['Core','Abstract only',DRUG[0].toUpperCase()+DRUG.slice(1)+' in passing'][j]} (${D.filter(r=>r[9]===j).length.toLocaleString('en-US')})`);o.value=j;grp.append(o)});
  const btn=[['All ratings',-1],...NAME.map((n,j)=>[n,j]).filter(([,j])=>j<4||D.some(r=>r[5]===j))].map(([t,j])=>{const b=h('button','pill');if(j>=0)b.append(h('i','sw c'+j));b.append(t);const n=h('b');if(j>=0)b.append(n);b.onclick=()=>{rate=j;run()};chips.append(b);return[b,j,n]});
  function item(r){const li=h('li'),t=h('h3'),m=h('div','m'),k=h('span');if(r[2]){const a=h('a','',r[0]);a.href=r[2];t.append(a)}else t.textContent=r[0];
    k.append(h('i','c'+r[5]),h('b','',NAME[r[5]]));m.append(k);[r[1],r[3],r[4],r[6]&&'Risk of bias: '+r[6],r[11]&&(r[11]==='Funder not known'?'Funder not known':'Paid by: '+r[11].toLowerCase().replace(MAKER.toLowerCase(),MAKER)),r[9]&&GRP[r[9]]].forEach(x=>x&&m.append(h('span','',x)));li.append(t,m);
    if(r[7])li.append(h('p','',r[7]));if(r[8]){const d=h('details','more'),b=h('div','in-more');d.append(h('summary','','Why this rating'),b);b.append(h('p','',r[8]));li.append(d)}return li}
  function run(keep){const w=q.value.toLowerCase().split(/\s+/).filter(Boolean),base=[];D.forEach((r,i)=>{if((!cs.value||r[4]===cs.value)&&(!ty.value||r[3]===ty.value)&&(!pay.value||r[11]===pay.value)&&(!grp.value||r[9]===+grp.value)&&w.every(x=>low[i].includes(x)))base.push(i)});
    btn.forEach(([b,j,n])=>{b.setAttribute('aria-pressed',j===rate);if(j>=0)n.textContent=base.filter(i=>D[i][5]===j).length.toLocaleString('en-US')});
    hit=rate<0?base:base.filter(i=>D[i][5]===rate);const s=so.value,yr=i=>+D[i][1]||0;hit.sort((a,b)=>s==='new'?yr(b)-yr(a):s==='old'?yr(a)-yr(b):(D[a][5]-D[b][5])||yr(b)-yr(a));
    if(!keep)shown=30;cnt.textContent=hit.length?`${hit.length.toLocaleString('en-US')} paper${hit.length>1?'s':''}`:'No paper matches. Try fewer words or another filter.';out.replaceChildren(...hit.slice(0,shown).map(i=>item(D[i])));more.hidden=hit.length<=shown}
  let t;q.oninput=()=>{clearTimeout(t);t=setTimeout(run,140)};cs.onchange=ty.onchange=pay.onchange=grp.onchange=so.onchange=()=>run();
  more.onclick=()=>{const n=shown;shown+=30;out.append(...hit.slice(n,shown).map(i=>item(D[i])));more.hidden=hit.length<=shown};
  const PAID=['Maker of '+MAKER,'Maker of a rival drug','Company and others','Public, charity or no funding','Funder not known'];
  const fromHash=()=>{const s=location.hash.slice(1),p=/^paid-([0-4])$/.exec(s),r=s&&D.find(r=>r[10]===s);if(p){pay.value=PAID[p[1]];grp.value='0';return run()}if(r){cs.value=r[4];run()}};addEventListener('hashchange',fromHash);run();fromHash();
})();
