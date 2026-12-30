/* The analysis of one paper. The address names it after the #: paper.html#10.1000/xyz. Data: data/analysis/<n>.json, made by analysis() in common.py.
   r: the paper's row (see papers.js); q: the authors' conclusion; s, w: is it supported, and why; p: problems; d: risk of bias [source, rating, note]; on: the result judged; dn: note; rv: quality of a review; ca: a case report's link; f: facts; ab: only the abstract was read */
(()=>{const box=$('#paper'),wait=box.innerHTML,N=+box.dataset.n,NAME=['Reliable','Usable, with limits','Main conclusion not reliable','Not evidence on patients','Not rated'],cap=s=>s[0].toUpperCase()+s.slice(1);
  const COL={low:'gain',some:'warn','some concerns':'warn',moderate:'warn',high:'harm',serious:'harm',critical:'harm','critically low':'harm'},SAY={some:'Some concerns','no information':'Cannot tell'},RV={high:'gain',moderate:'warn',low:'harm','critically low':'harm'};
  const dot=(c,t)=>{const s=h('span','dot'),i=h('i');i.style.background=`var(--${c||'unknown'})`;s.append(i,t);return s},link=(u,t,c='')=>{const a=h('a',c,t);a.href=u;return a};
  const sec=(t,...x)=>{const s=h('section','wrap sec txt');s.append(h('h2','',t),...x);return s},col=(t,...x)=>{const d=h('div');d.append(h('h2','',t),...x);return d};
  const missing=t=>{box.innerHTML=wait;$('#wait').replaceChildren(t+' ',link('papers.html','Search all papers'))};
  async function show(){let k;try{k=decodeURIComponent(location.hash.slice(1)).toLowerCase()}catch(e){k=''}if(!k)return missing('No paper was chosen.');
    let D;try{D=(await(await fetch(`data/analysis/${[...k].reduce((a,c)=>a+c.charCodeAt(0),0)%N}.json`)).json())[k]}catch(e){return missing('The analysis could not be loaded.')}
    if(!D)return missing('This paper is not in our list.');
    const r=D.r,head=h('header','ph wrap one'),cr=h('p','crumb'),m=h('p','meta'),tag=h('p','tagp'),tg=h('span','tag');document.title=r[0]+' | Our analysis';
    cr.append(link('papers.html','Papers'),' / Analysis');[r[1],r[3],r[4],r[9]===2?'Mentions the medicine only in passing':'',D.ab?'Only the abstract was read':''].forEach(x=>x&&m.append(h('span','',x)));
    tg.append(h('i','mk c'+r[5]),NAME[r[5]]);tag.append(tg);const go=link(r[2],'Read the paper','pill');tag.append(go);if(r[10])tag.append(link('conditions/'+r[10]+'.html','About this condition','pill'));
    head.append(cr,h('h1','',r[0]),m,tag);if(r[7])head.append(h('p','lead',r[7]));const out=[head];
    const c=h('div','cols'),s=h('section','wrap sec txt');if(r[8])c.append(col('Why this rating',h('p','',r[8])));
    if(D.w)c.append(col('Does the evidence support the conclusion?',dot({yes:'gain',partly:'warn',no:'harm'}[D.s],D.s?cap(D.s):'Not rated'),h('p','',D.w)));if(c.children.length){s.append(c);out.push(s)}
    if(D.q)out.push(sec('What the authors conclude',h('p','',`“${D.q}”`)));
    if(D.p)out.push(sec('Problems we found',(()=>{const u=h('ul','pts');D.p.forEach(x=>u.append(h('li','',x)));return u})()));
    if(D.d){const t=h('table','tbl bias'),b=h('tbody'),hd=h('tr'),th=h('thead');['Source of bias','Risk','Why'].forEach(x=>hd.append(h('th','',x)));th.append(hd);
      [...D.d,...(r[6]?[['Overall',r[6],D.dn||'']]:[])].forEach(([n,v,w])=>{const q=h('tr'),a=h('td');a.append(dot(COL[v],SAY[v]||cap(v)));q.append(h('td','',n),a,h('td','',w));b.append(q)});t.append(th,b);
      out.push(sec('Risk of bias',h('p','','What could have tilted the result, whether or not it did.'+(D.on?` Judged for this result: ${D.on}.`:'')),t))}
    else if(D.rv||D.ca||D.dn){const x=[];if(D.rv){const p=h('p');p.append(dot(RV[D.rv],`Quality of the review: ${D.rv}`));x.push(p)}if(D.ca)x.push(h('p','',`Did the medicine cause it? ${cap(D.ca)}.`));if(D.dn)x.push(h('p','',D.dn));out.push(sec(D.rv?'How well the review was done':'Limits of the method',...x))}
    if(D.f){const t=h('table','tbl facts'),b=h('tbody');D.f.forEach(([a,v])=>{const q=h('tr');q.append(h('td','',a),h('td','',v));b.append(q)});t.append(b);out.push(sec('About the study',t))}
    const e=h('section','wrap sec'),i=h('div','infobox');i.append('An AI model wrote this analysis, and ',h('b','','no person has checked it yet'),'. It may be wrong. It judges what the paper prints, never the people who wrote it. ',link('evidence.html#ratings','What the ratings mean'));e.append(i);out.push(e);box.replaceChildren(...out)}
  addEventListener('hashchange',()=>{show();scrollTo(0,0)});show()})();
