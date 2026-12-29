"""Builds the website in docs/ from the result files. Run: .venv/bin/python site/build.py
Words live in pages/*.html and conditions.py; every {{name}} is filled from data here, so charts and tables cannot drift from the results."""
import html, json, math, pathlib, re, shutil, pandas as pd
from conditions import C, GROUPS
S = pathlib.Path(__file__).resolve().parent; ROOT = S.parent; OUT = ROOT/'docs'; F = ROOT/'themes/fluoxetine'; R = F/'results/round2'
rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False, encoding='utf-8-sig')
P, A, POOL, TR, GR, HARM, H2H, YOUTH = rd(R/'papers2.csv'), rd(F/'results/all_papers/all_papers.csv'), rd(R/'pools/pooled2.csv'), rd(R/'pools/pool_trials2.csv'), rd(R/'grade/grade.csv').set_index('id'), rd(R/'pools/harms_pooled2.csv'), rd(R/'pools/head_to_head.csv'), rd(R/'pools/serious_youth.csv')
e = html.escape; f2 = lambda v: f'{float(v):.2f}'.replace('-', '−').replace('−0.00', '0.00'); num = lambda n: f'{int(round(float(n))):,}'
GH = 'https://github.com/kiocos/metascience/blob/main/'; COL = ['gain', 'warn', 'mid', 'unknown', 'harm']; WORD = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
V = {}

# ---------- every paper, one row ----------
RATE = ['reliable', 'usable with limits', 'not reliable', 'not evidence on patients']
TYPE = {'rct placebo': 'Placebo trial', 'rct active': 'Trial against another treatment', 'rct add-on': 'Add-on trial', 'rct relapse': 'Relapse trial', 'rct other': 'Other randomised trial', 'secondary report': 'Further report of a trial', 'open trial': 'Trial without a comparison group',
 'cohort': 'Observational study', 'case-control': 'Observational study', 'cross-sectional': 'Observational study', 'case report': 'Case report', 'case series': 'Case report', 'meta-analysis': 'Review with pooled results', 'network meta-analysis': 'Review with pooled results', 'systematic review': 'Systematic review',
 'narrative review': 'General review', 'pharmacology': 'Drug levels and pharmacology', 'laboratory': 'Laboratory study', 'letter or comment': 'Letter or comment', 'other': 'Other', '': 'Other',
 'RCT placebo': 'Placebo trial', 'RCT active comparator': 'Trial against another treatment', 'RCT add-on': 'Add-on trial', 'cohort or case-control': 'Observational study', 'case reports': 'Case report', 'laboratory or environment': 'Laboratory study'}
COND = {'depression adults': 'Depression in adults', 'depression youth': 'Depression in children and teens', 'depression elderly': 'Depression over 60', 'depression medical illness': 'Depression with a physical illness', 'several': 'Several conditions', 'healthy volunteers': 'Healthy volunteers', 'relapse prevention depression': 'Staying well after depression',
 'dysthymia and minor depression': 'Long-lasting mild depression', 'panic': 'Panic disorder', 'body dysmorphic': 'Body dysmorphic disorder', 'premenstrual dysphoria': 'Severe premenstrual symptoms', 'aggression and personality': 'Aggression and personality', 'GAD': 'Generalised anxiety', 'hypochondriasis': 'Severe health anxiety'}
def cond(c):
    c = c.removeprefix('other:').strip(); c = COND.get(c, c); return c[:1].upper() + c[1:] if c else 'Not stated'
def cond1(t):
    t = t.lower()
    for k, v in [('bulimia', 'bulimia'), ('anorexia', 'anorexia'), ('ptsd', 'PTSD'), ('obsessive', 'OCD'), ('premenstrual', 'premenstrual dysphoria'), ('bipolar', 'bipolar depression'), ('mania', 'bipolar depression'), ('pregnancy', 'pregnancy'), ('autis', 'autism'), ('dysthymia', 'dysthymia and minor depression'), ('children', 'depression youth'), ('overweight', 'obesity and diabetes'), ('alcohol', 'depression with substance use'), ('depress', 'depression adults')]:
        if k in t: return v
    return 'several'
def link(doi, pmid): return f'https://doi.org/{doi}' if doi else f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/' if pmid else ''
two = P.set_index('paper'); SLUG = {}
for c in C:
    for k in c['papers']: SLUG.setdefault(cond(k), c['slug'])
PAY = {'maker': 'Maker of Prozac', 'rival maker': 'Maker of a rival drug', 'mixed': 'Company and others', 'public or charity': 'Public, charity or no funding', 'none': 'Public, charity or no funding', 'not stated': 'Funder not known'}
rows, DOI = [], {}
# what counts as what (round2/core.py): core = full text, mainly about fluoxetine; abstract and passing = support; dropped = left out everywhere
KIND = rd(R/'core.csv').set_index('paper').group; CORE = KIND.eq('core')
# second reading changed these ratings of the first round (REPORT.md counts them the same way)
CHANGED = {'10.1016--s2215-0366(19)30215-9': 'Lowered from reliable on a second reading: 153 of the 260 planned people took part, and the range still holds a worthwhile benefit.',
 '10.1016--s0029-7844(02)02166-x': 'Lowered from reliable on a second reading: 26% left the 20 mg group, and the lead over placebo shrank by the third cycle.'}
def put(r, typ, con, src):
    if KIND[r.paper] == 'dropped': return
    val = 'usable with limits' if r.paper in CHANGED else two.validity.get(r.paper, '') or r.validity; why = CHANGED.get(r.paper) or r.why_validity
    v = RATE.index(val) if val in RATE else 4; b = two.q_overall.get(r.paper, '') if two.q_tool.get(r.paper, '') in ('RoB2', 'ROBINS-I') else ''
    b = {'some': 'some concerns'}.get(b, b); c = cond(con); text = lambda x: re.sub(r'\s+', ' ', x).strip()
    rows.append([text(html.unescape(re.sub(r'<[^>]+>', '', r.title))).rstrip('.'), r.year, link(r.doi, r.pmid), TYPE[typ], c, v, b, text(r.bottom_line), text(why), ['core', 'abstract', 'passing'].index(KIND[r.paper]), SLUG.get(c, ''), PAY[two.funding[r.paper]] if two.q_tool.get(r.paper, '') == 'RoB2' else ''])
for r in A.itertuples(): put(r, two.design.get(r.paper, '') or r.kind, two.condition.get(r.paper, '') or cond1(r.topic), two.source.get(r.paper, '') or r.source)
for r in P[P.job.eq('NEW')].itertuples(): put(r, r.design, r.condition, r.source)
for r in list(A.itertuples()) + list(P.itertuples()): DOI[r.paper] = link(r.doi, r.pmid)
core = [r for r in rows if r[9] == 0]; PC2 = P[P.paper.map(CORE)]; n = [sum(r[5] == j for r in core) for j in range(4)]; assert len(rows) == 3419 and n == [36, 1033, 770, 513] and all(r[5] < 4 for r in rows), n
FS = rd(F/'missing/fetch_status.csv'); pm, dd = set(P.pmid) | set(A.pmid), {d.lower() for d in list(P.doi) + list(A.doi) if d}
lost = FS[~FS.pmid.isin(pm) & ~FS.DOI.str.lower().isin(dd)]; src = pd.Series([two.source.get(p, '') or A.set_index('paper').source.get(p, '') for p in set(A.paper) | set(P.paper)]).value_counts()
# six records had not even an abstract, so they were never read; four of them are controlled trials by title and by other papers' citations
NOABS = A[A.validity.str.startswith('cannot be judged')].paper; assert len(NOABS) == 6 and len(set(NOABS) & {'PMID3290940', 'PMID3496625', 'PMID2672072', 'PMID2644343'}) == 4
k = KIND.value_counts(); full, passing, abst, never, off = k.core, k.passing, k.abstract, len(lost) + 6, k.dropped - 6; assert (full, passing, abst, off) == (2352, 668, 399, 124)
V |= dict(core=num(full), passing=num(passing), abst=num(abst), support=num(passing + abst), listed=num(len(rows)), off=num(off), never=num(never), never_trials=str(lost.priority.isin(['1', '3']).sum() + 4), n0=str(n[0]))
print('papers', full, passing, abst, off, never)

# ---------- small drawing helpers ----------
def track(lo, hi, x, l, u, size=10, d=0, zero=0.0):
    X = lambda v: (min(max(v, lo), hi) - lo)/(hi - lo)*100
    cut = ('<i class="cutl"></i>' if l < lo else '') + ('<i class="cutr"></i>' if u > hi else '')
    return f'<span class="trk" style="--z:{X(zero):.2f}%;--d:{d}ms"><i class="zero" style="left:{X(zero):.2f}%"></i><i class="bar" style="left:{X(l):.2f}%;width:{X(u)-X(l):.2f}%"></i><i class="pt" style="left:{X(x):.2f}%;--s:{size:.0f}px"></i>{cut}</span>'
def axis(lo, hi, marks): return '<span class="ax">' + ''.join(f'<span style="left:{(v-lo)/(hi-lo)*100:.2f}%">{t}<br>{f2(v) if v else 0}</span>' for v, t in marks) + '</span>'
def table(head, body, right=()):
    h = ''.join(f'<th{" class=n" if i in right else ""}>{t}</th>' for i, t in enumerate(head))
    return f'<table class="tbl"><thead><tr>{h}</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{" class=n" if i in right else ""}{f" data-l={chr(34)}{e(re.sub("<[^>]+>", "", head[i]))}{chr(34)}" if i else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in body) + '</tbody></table>'
def stack(rows, cols):
    s = ''
    for name, sub, vals in rows:
        t = sum(vals); s += f'<div class="r"><span>{name}<small>{sub}</small></span><span class="bx" role="img" aria-label="{", ".join(f"{num(v)} {c[0].lower()}" for v, c in zip(vals, cols))}">' + ''.join(f'<i style="flex:{v};background:{c[1]}" title="{c[0]}: {num(v)}">{num(v) if v/t > .07 else ""}</i>' for v, c in zip(vals, cols) if v) + '</span></div>'
    return '<div class="lg top">' + ''.join(f'<span><i class="sw" style="background:{c[1]}"></i>{c[0]}</span>' for c in cols) + f'</div><div class="stk">{s}</div>'

# ---------- conditions ----------
def main(pool): return POOL[POOL.pool.eq(pool) & POOL.test.eq('main')].iloc[0]
def star(r): return '*' if int(r.k) in (2, 3) else ''
def ci(r): return f'{f2(r.lo)} to {f2(r.hi)}'
def tname(t):
    t = re.sub(r'([A-Za-z])((?:19|20)\d\d)([a-z]?)\b', r'\1 \2\3', t); t = re.sub(r' - Study Group (\w).*', r', group \1)', t) if 'starting page' in t else t
    return {'Study F1J-MC-HMAQ, group B)': 'Goldstein 2002 (HMAQ, group B)', 'Goldstein 2002 (HMAQ - Study Group A)': 'Goldstein 2002 (HMAQ, group A)'}.get(t, t).replace('LopezRodriguez', 'Lopez-Rodriguez')
def tlink(t, paper):
    m = re.search(r'NCT\d{8}', t); u = DOI.get(paper, '') or (f'https://pubmed.ncbi.nlm.nih.gov/{paper[4:]}/' if paper.startswith('PMID') else '') or (f'https://clinicaltrials.gov/study/{m[0]}' if m else '')
    return f'<a href="{e(u)}">{e(tname(t))}</a>' if u else e(tname(t))
BIAS = {'high': ('harm', 'High'), 'some': ('warn', 'Some'), 'low': ('gain', 'Low'), '': ('unknown', 'Not rated')}
NOTE = {'crossover': 'everyone took both, in turn', 'no numbers in the abstract': 'no numbers printed', 'no numbers; arm sizes assumed': 'no numbers printed'}
MARKS = [(0, 'no gain'), (.5, 'medium'), (1, '')]
def forest(pool):
    T = TR[TR.pool.eq(pool)]; m = T[T.status.eq('main')].copy(); m['w'] = m.n.astype(float); m = m.sort_values('w', ascending=False)
    g, sd = m.g.astype(float), m.v.astype(float)**.5; lo, hi = min(-.8, max(-1.6, (g - 1.96*sd).min())), max(1.4, min(2.6, (g + 1.96*sd).max())); mx = m.w.max(); r = main(pool); o = ''
    for i, t in enumerate(m.itertuples()):
        x, s = float(t.g), float(t.v)**.5; b = BIAS[t.rob]
        o += f'<div class="r"><span>{tlink(t.trial, t.paper)}</span>{track(lo, hi, x, x-1.96*s, x+1.96*s, 7+9*(t.w/mx)**.5, min(i, 20)*25)}<span class="v"><b>{f2(x)}</b> &nbsp;{num(t.w)} people</span><span class="b"><i style="background:var(--{b[0]})"></i>{b[1]}</span></div>'
    mk = [(v, t) for v, t in [(-1, ''), (0, 'no gain'), (1, 'large'), (2, '')] if lo <= v <= hi]
    head = f'<div class="r hd"><span>Trial</span>{axis(lo, hi, mk)}<span class="v">Gain, size</span><span>Risk of bias</span></div>'
    tot = f'<div class="r sum-r"><span>Combined</span>{track(lo, hi, float(r.est), float(r.lo), float(r.hi), 16)}<span class="v"><b>{f2(r.est)}{star(r)}</b> &nbsp;{num(r.n)} people</span><span class="b"></span></div>' if int(r.k) > 1 else ''
    out = [f'{tlink(t.trial, t.paper)}: {e(NOTE.get(t.note, t.note)) or ("no usable numbers printed" if t.status == "silent" else "kept apart")}' for t in T[T.status.ne('main')].itertuples()]
    return f'<div class="fr">{head}{o}{tot}</div>', out, len(m)
CP = rd(R/'core_pools.csv')
def tests(pool):
    T = POOL[POOL.pool.eq(pool) & POOL.scale.eq('g')]; o = ''; names = []
    for t in T.itertuples():
        m = re.match(r'without the most favourable trial \((.*)\)$', t.test)
        nm = {'main': 'All trials', 'without high overall risk of bias': 'Without trials at high risk of bias', 'with doubtful trials': 'With doubtful trials added', 'missing trials entered as no effect': 'Counting trials without printed numbers as no effect', 'without Cohn 1985': 'Without the most extreme trial (Cohn 1985)',
              'trials with 100 or more people': 'Only trials with 100 or more people', 'with special groups': 'With trials in special groups added', 'Cipriani data only (round 1)': 'Only the open data of the 2018 review', 'trials built to test fluoxetine': 'Only trials built to test fluoxetine', 'trials where fluoxetine was the comparator': 'Only trials where it was the yardstick for another drug'}.get(t.test) or (m and f'Without the most favourable trial ({tname(m[1])})')
        if nm: names.append((nm, t))
    names += [('Only trials read in full, without abstracts', t) for t in CP[CP.pool.eq(pool)].itertuples()]
    if len(names) < 2: return ''
    lo, hi = min(-.6, *(max(-1.4, float(t.lo)) for _, t in names)), max(1.2, *(min(2.4, float(t.hi)) for _, t in names))
    for i, (nm, t) in enumerate(names): k = int(t.k); o += f'<div class="r"><span>{e(nm)}<small>{k} trial{"s" if k > 1 else ""}, {num(t.n)} people</small></span>{track(lo, hi, float(t.est), float(t.lo), float(t.hi), 12, i*70)}<span class="v"><b>{f2(t.est)}{"*" if k in (2, 3) else ""}</b></span><span class="v">{f2(t.lo)} to {f2(t.hi)}</span></div>'
    return f'<div class="fr mid"><div class="r hd"><span>Which trials</span>{axis(lo, hi, [(0, "no gain"), (1, "large")])}<span class="v">Gain</span><span class="v">95% range</span></div>{o}</div>'
def relapse(pool):
    o = ''; T = TR[TR.pool.eq(pool)]
    for i, t in enumerate(T.itertuples()):
        a, b, c, d = map(int, re.match(r'(\d+)/(\d+) v (\d+)/(\d+)', t.basis).groups()); f, p = 100*a/b, 100*c/d; x = lambda v: v/80*100
        o += f'<div class="r"><span>{tlink(t.trial, t.paper)}</span><span class="t2"><i class="ln" style="left:{x(f):.1f}%;width:{x(p)-x(f):.1f}%"></i><i class="q" style="left:{x(p):.1f}%;background:var(--mid)"></i><i class="q" style="left:{x(f):.1f}%;background:var(--gain)"></i></span><span class="v"><b>{f:.0f}</b> v {p:.0f} in 100</span><span class="v">{num(b+d)} people</span></div>'
    return '<div class="lg top"><span><i class="sw gain"></i>Stayed on fluoxetine</span><span><i class="sw base"></i>Switched to placebo</span><span>People in 100 who relapsed</span></div><div class="fr">' + o + '</div>'
DS = '<p class="note" style="margin-top:14px">'
count = lambda c: sum(r[4] in {cond(k) for k in c['papers']} for r in rows)
bodies = {}
for i, c in enumerate(C):
    g = GR.loc[c['cert']]; nm = c.get('formal', c['name']); gname = GROUPS[c['group']][0]; mark = f'<span class="tag"><i class="mk" style="background:var(--{COL[c["group"]]})"></i>{gname}</span>'
    b = f'<header class="ph wrap"><p class="crumb"><a href="../conditions.html">Conditions</a> / {e(c["name"])}</p><h1>{e(nm)}</h1><p class="lead">{c["lead"]}</p><p style="margin-top:20px">{mark}</p>'
    if c.get('pool'):
        r = main(c['pool']); size = abs(float(r.est)); w = 'about none' if size < .1 else 'very small' if size < .2 else 'small' if size < .4 else 'medium' if size < .7 else 'large'
        crosses = float(r.lo) <= 0; b += f'<div class="stats"><div><b>{f2(r.est)}{star(r)}</b><span>average gain over placebo, in standard deviations ({w}{", but not shown" if crosses and size >= .1 else ""}). Likely range {ci(r)}</span></div><div><b>{num(r.n)}</b><span>people in {WORD.get(int(r.k), r.k)} trial{"s" if int(r.k) > 1 else ""}</span></div><div><b>{g.certainty.capitalize()}</b><span>certainty {"that it does not help" if c["group"] == 4 else "that it helps at all"}</span></div></div>'
    else: b += f'<div class="stats"><div><b>{g.certainty.capitalize()}</b><span>certainty of this conclusion</span></div><div><b>{num(count(c))}</b><span>papers in our list on this condition</span></div></div>'
    b += f'</header><section class="wrap sec txt"><div class="cols"><div><h2>Is the gain big enough to notice?</h2><p>{c["notice"]}</p></div><div><h2>Why this certainty?</h2><p>{c["why"]}</p></div></div>' + (f'<ul class="pts" style="margin-top:32px">' + ''.join(f'<li>{p}</li>' for p in c['points']) + '</ul>' if c['points'] else '') + '</section>'
    if c.get('pool'):
        fr, out, k = forest(c['pool']); r = main(c['pool']); cap = 'Each trial' if k > 1 else 'The one trial'
        b += f'<section class="wrap sec"><h2>{cap}</h2><p>The dot is the trial’s result and the line its 95% range. Bigger dots mean more people. To the right of “no gain”, fluoxetine did better than placebo.</p>{fr}'
        nt = []
        if star(r): nt.append('* Two or three trials: the true uncertainty is wider than the line shows.')
        if int(r.k) >= 4 and r.pred_lo: nt.append(f'The next trial could plausibly land anywhere from {f2(r.pred_lo)} to {f2(r.pred_hi)}.')
        if c['slug'] == 'bipolar-with-olanzapine': nt.append('Here “placebo” means olanzapine alone.')
        if 'depression-adults' == c['slug']: nt.append('Names without a link are listed as in the open data of the 2018 review.')
        b += DS + ' '.join(nt) + '</p>' if nt else ''
        if out: b += f'<details class="more"><summary>Trials kept out of the average</summary><div class="in-more"><ul class="pts" style="margin-top:0">' + ''.join(f'<li>{x}</li>' for x in out) + '</ul></div></details>'
        b += '</section>'; ts = tests(c['pool'])
        if ts: b += f'<section class="wrap sec"><h2>Does the result hold?</h2><p>The same average, worked out again with different choices of trials.</p>{ts}</section>'
    if c.get('relapse'):
        rr = main(c['relapse']); b += f'<section class="wrap sec"><h2>Staying well</h2><p>People who had improved on fluoxetine either stayed on it or were switched to placebo. Stopping suddenly may make the gap look larger.</p>{relapse(c["relapse"])}{DS}Risk of relapse on fluoxetine compared with placebo: {f2(rr.est)} times ({ci(rr)}).{" The range includes no difference." if float(rr.hi) > 1 else ""}</p></section>'
    prev, nxt = C[i-1], C[(i+1) % len(C)]
    b += f'<section class="wrap sec" style="padding-top:12px"><div class="go2"><a href="../papers.html#{SLUG[cond(c["papers"][0])]}"><b>The papers</b>All {num(count(c))} papers on this condition, each with its rating.</a><a href="../safety.html"><b>Side effects</b>What the gain has to be weighed against.</a></div><div class="pn"><a href="{prev["slug"]}.html">← {e(prev["name"])}</a><a href="{nxt["slug"]}.html">{e(nxt["name"])} →</a></div></section>'
    bodies[f'conditions/{c["slug"]}.html'] = (nm, re.sub('<[^>]+>', '', c['lead']), 'conditions.html', b)
V['cdata'] = json.dumps([[c['group'], c['name'], *(round(float(main(c['pool'])[k]), 2) for k in ('est', 'lo', 'hi')), int(main(c['pool']).k), num(main(c['pool']).n), GR.certainty[c['cert']], 1 if star(main(c['pool'])) else 0, c['panel'], c['slug']] for c in C if c.get('chart')], ensure_ascii=False).replace('</', '<\\/')
V['clist'] = ''.join(f'<h3 class="gh"><i class="mk" style="background:var(--{COL[g]})"></i>{t}<small>{s}</small></h3><div class="clist">' + ''.join(f'<a href="conditions/{c["slug"]}.html">{e(c["name"])}<span>{(f2(main(c["pool"]).est) + star(main(c["pool"]))) if c.get("pool") else ""}</span></a>' for c in C if c['group'] == g) + '</div>' for g, (t, s) in enumerate(GROUPS))
V['relapse_dep'] = relapse('Relapse, Depression'); r = main('Relapse, Depression'); V['relapse_rr'] = f'{f2(r.est)} times ({ci(r)})'

# ---------- side effects ----------
TERM = [('orgasm delay', 'Trouble reaching orgasm, when asked'), ('somnolence', 'Sleepiness'), ('decreased appetite', 'Poor appetite'), ('tremor', 'Tremor'), ('nausea', 'Nausea'), ('insomnia', 'Insomnia'), ('fatigue', 'Tiredness, weakness'), ('sweating', 'Sweating'), ('dyspepsia', 'Indigestion'), ('low libido', 'Low sexual desire'), ('anxiety', 'Anxiety'), ('diarrhoea', 'Diarrhoea'),
 ('headache', 'Headache'), ('nervousness', 'Nervousness'), ('dry mouth', 'Dry mouth'), ('dizziness', 'Dizziness'), ('agitation', 'Agitation'), ('constipation', 'Constipation'), ('blurred vision', 'Blurred vision'), ('vomiting', 'Vomiting'), ('left because of side effects', 'Stopped because of side effects'), ('left because of no effect', 'Stopped because it was not working'), ('left for any reason', 'Left for any reason')]
W = HARM[HARM.who.eq('mental illness, all ages')].set_index('term'); sx = HARM[HARM.term.eq('sexual dysfunction') & HARM.who.eq('mental illness, adults')].iloc[0]
def hrow(n, r): clear = float(r.lo) > 1 or float(r.hi) < 1; return [n, f'{float(r.pct_flx):.0f}', f'{float(r.pct_pbo):.0f}', f'{f2(r.rr)}{star(pd.Series(dict(k=r.trials)))} ({ci(r)})', r.trials, ('more' if float(r.lo) > 1 else 'fewer') if clear else 'not clear']
hr = [hrow(n, W.loc[t]) for t, n in TERM]; hr.insert(1, hrow('Any sexual problem, adults', sx)); V['harms'] = table(['Effect', 'Fluoxetine, in 100', 'Placebo, in 100', 'Risk compared with placebo', 'Trials', 'Difference'], hr, (1, 2, 3, 4))
V['youth'] = table(['Trial', 'Fluoxetine', 'Placebo', 'What happened on fluoxetine'], [[f'<a href="https://clinicaltrials.gov/study/{r.nct}">{e(r.trial)}</a>', f'{r.f_serious} of {r.f_n}', f'{r.p_serious} of {r.p_n}', e(re.sub(r' 1(?=;|$)', '', r.f_terms).replace('; ', ', ').replace(', auditory', ''))] for r in YOUTH.itertuples()], (1, 2))
assert YOUTH.f_serious.astype(int).sum() == 28 and YOUTH.p_serious.astype(int).sum() == 9 and YOUTH.f_n.astype(int).sum() == 979 and YOUTH.p_n.astype(int).sum() == 1131

# ---------- against other drugs ----------
def h2h(kind):
    o = ''; T = H2H[H2H[kind + '_k'].ne('')]; T = T[T[kind + '_k'].astype(float).ge(2)].copy(); T['s'] = T[kind + '_n'].astype(float); T = T.sort_values('s', ascending=False); top = 75 if kind == 'resp' else 20
    for r in T.itertuples():
        g = lambda c: getattr(r, kind + '_' + c); a, b = float(g('flx').strip('%')), float(g('other').strip('%')); x = lambda v: v/top*100; clear = float(g('hi')) < 1 or float(g('lo')) > 1; good = (a > b) == (kind == 'resp')
        word = ('fewer' if a < b else 'more') + ' on fluoxetine' if clear else 'not clear'
        o += f'<div class="r"><span>{r.drug.capitalize()}<small>{num(float(g("k")))} trials, {num(g("n"))} people</small></span><span class="t2"><i class="ln" style="left:{x(min(a, b)):.1f}%;width:{x(abs(a-b)):.1f}%;background:var(--pale-line)"></i><i class="q" style="left:{x(b):.1f}%;background:var(--other)"></i><i class="q" style="left:{x(a):.1f}%;background:var(--ink)"></i></span><span class="v"><b>{a:.0f}</b> v {b:.0f} in 100</span><span class="v">{f"<b>{word}</b>" if clear else word}</span></div>'
    return '<div class="lg top"><span><i class="sw" style="background:var(--ink)"></i>Fluoxetine</span><span><i class="sw" style="background:var(--other)"></i>The other drug</span></div><div class="fr h2">' + o + '</div>'
V['h2h_resp'], V['h2h_se'] = h2h('resp'), h2h('drop_se')

# ---------- how good the studies are ----------
V['tally'] = '<ul class="tally">' + ''.join(f'<li><span><i class="sw c{j}"></i>{t}</span><b>{num(n[j])}</b><em>{100*n[j]/2352:.1f}%</em></li>' for j, t in enumerate(['Reliable', 'Usable, with limits', 'Not reliable', 'Not evidence on patients'])) + '</ul>'
RC = [('Reliable', 'var(--gain)'), ('Usable, with limits', 'var(--warn)'), ('Not reliable', 'var(--harm)')]
kinds = ['Placebo trial', 'Trial against another treatment', 'Relapse trial', 'Trial without a comparison group', 'Observational study', 'Review with pooled results', 'Systematic review', 'Case report']
V['by_type'] = stack([({'Placebo trial': 'Placebo trials', 'Trial against another treatment': 'Trials against another treatment', 'Relapse trial': 'Relapse trials', 'Trial without a comparison group': 'Trials without a comparison group', 'Observational study': 'Observational studies', 'Review with pooled results': 'Reviews with pooled results', 'Systematic review': 'Systematic reviews', 'Case report': 'Case reports'}[k], f'{num(sum(x))} papers', x) for k in kinds for x in [[sum(r[3] == k and r[5] == j for r in core) for j in range(3)]]], RC)
q = lambda tool, order: [int((PC2.q_tool.eq(tool) & PC2.q_overall.eq(o)).sum()) for o in order]
rob, rev, obs = q('RoB2', ['low', 'some', 'high']), q('AMSTAR2', ['high', 'moderate', 'low', 'critically low']), q('ROBINS-I', ['low', 'moderate', 'serious', 'critical']); assert rob == [8, 321, 486], rob
BC = [('Best rating', 'var(--gain)'), ('Middle rating', 'var(--warn)'), ('Poor rating', 'var(--harm)')]
V['bias'] = stack([('Randomised trials', 'RoB 2: low, some concerns, high', rob), ('Studies without randomisation', 'ROBINS-I: moderate, serious, critical', obs[1:]), ('Reviews', 'AMSTAR-2: high or moderate, low, critically low', [rev[0]+rev[1], rev[2], rev[3]])], BC); print('bias', rob, obs, rev)
T2 = PC2[PC2.q_tool.eq('RoB2')]; rt = T2.funding.value_counts(); fund = [rt['maker'], rt['rival maker'], rt['mixed'], rt['public or charity'] + rt['none'], rt['not stated']]; assert sum(fund) == 815, fund
PC = list(dict.fromkeys(PAY.values())); bar = lambda n, a, b: f'<span>{n}</span><i style="--w:{100*a/b:.0f}%"></i><b>{100*a/b:.0f}%</b><small>{num(a)} of {num(b)}</small>'
FU, FM = rd(R/'funding.csv'), rd(R/'funding_model.csv'); FU.index = PC
for c in FU.columns[1:]: FU[c] = FU[c].astype(float)
for j, (g, u) in enumerate(FU.iterrows()):
    mine = [r for r in core if r[11] == g]; assert len(mine) == u.reports == fund[j] and [sum(r[5] == k for r in mine) for k in range(4)] == [u[x] for x in RATE] and sum(r[6] == 'high' for r in mine) == u.bias_high, g
pct = lambda a, b: f'{100*a/b:.0f}%'
FA = rd(R/'funding_all.csv'); FA[FA.columns[2:]] = FA[FA.columns[2:]].astype(int); FT = FA.groupby('group', sort=False)[list(FA.columns[2:])].sum(); FT.index = PC; FO = FA[FA.kind.eq('other')].set_index('group')
assert FT.papers.sum() == len(core) and [int(FT[x].sum()) for x in RATE] == n; judged = lambda g: pct(FO['not reliable'][g], FO.papers[g] - FO['not evidence on patients'][g])
V.update(a4n=num(FT.papers['Funder not known']), a4c=num(FT.case_reports['Funder not known']), o_maker=judged('maker'), o_public=judged('public or none'))
V['pay_rate'] = stack([(g, f'{num(u.papers)} papers', [int(u[x]) for x in RATE]) for g, u in FT.iterrows()], RC + [('Not evidence on patients', 'var(--other)')])
V['pay_bias'] = stack([(g, f'{pct(u.bias_high, u.reports)} at high risk', [int(u[x]) for x in ('bias_low', 'bias_some', 'bias_high')]) for g, u in FU.iterrows()], [('Low', 'var(--gain)'), ('Some concerns', 'var(--warn)'), ('High', 'var(--harm)')])
DOM = [('missing', 'People left early or results are missing'), ('deviations', 'Treatment not followed, or people left out of the analysis'), ('selection', 'Results may have been picked from many'), ('measurement', 'How the results were measured'), ('randomisation', 'How people were assigned to groups')]
def dcell(v): return f'<b>{v:.0f}%</b>' if v >= 30 else f'{v:.0f}%'
V['pay_dom'] = table(['Source of bias', *PC], [[n, *(dcell(100*u['high_' + k]/u.reports) for _, u in FU.iterrows())] for k, n in DOM], (1, 2, 3, 4, 5))
orr = lambda o, g, sz=False: (lambda m: f'{f2(m.odds_ratio)} times the odds, {f2(m.lo)} to {f2(m.hi)}')(FM[FM.outcome.eq(o) & FM.group.eq(g) & FM.adjusted_for.str.endswith('and size').eq(sz)].iloc[0])
for k, g in enumerate(PC):
    u = FU.loc[g]; V.update({f'p{k}n': num(u.reports), f'p{k}nrp': pct(u['not reliable'], u.reports), f'p{k}hip': pct(u.bias_high, u.reports), f'p{k}nr': num(u['not reliable']), f'p{k}hi': num(u.bias_high), f'p{k}ms': pct(u.high_missing, u.reports), f'p{k}ca': num(u.concealment_adequate), f'p{k}ck': num(u.concealment_known), f'p{k}sz': f'{u.median_size:.0f}', f'p{k}sm': pct(u.too_small, u.reports), f'p{k}pn': pct(u.primary_named, u.primary_known), f'p{k}fr': num(u.further_reports), f'p{k}duo': '<div class="duo">' + bar('Not reliable', u['not reliable'], u.reports) + bar('High risk of bias', u.bias_high, u.reports) + '</div>'})
chk = T2.t_concealment.ne(''); V.update(trials=num(len(T2)), hib=num(rob[2]), hid=num(T2.t_concealment.eq('not described').sum()), hidn=num(chk.sum()), guess=num(T2.t_blinding_tested.eq('yes').sum()), comp=num(sum(fund[:3])))
NW = PC2[PC2.job.eq('NEW')]; prob = lambda s: f"{100*NW.problems.str.contains(s).mean():.0f}%"; V.update(newn=num(len(NW)), b1=prob('too small'), b2=prob('no control group'), b3=prob('multiple outcomes'), b4=prob('numbers contradict'), b5=prob('benefit overstated'), b6=prob('null read as'), b7=prob('harms played down'))
V.update(paysz=num(FU.size_known.sum()), or_hi_maker=orr('high risk of bias', 'maker'), or_hi_ns=orr('high risk of bias', 'not stated'), or_nr_maker=orr('not reliable', 'maker'), or_nr_maker_sz=orr('not reliable', 'maker', True), or_nr_rival=orr('not reliable', 'rival maker'), or_nr_rival_sz=orr('not reliable', 'rival maker', True))
sup = lambda v: int(P[P.job.eq('NEW') & P.paper.map(CORE)].supported.eq(v).sum() + A[A.paper.map(CORE)].supported.eq(v).sum()); V['sup'] = stack([('Conclusion supported by the paper’s own data', '2,352 core papers', [sup('yes'), sup('partly'), sup('no'), 2352 - sup('yes') - sup('partly') - sup('no')])], [('Yes', 'var(--gain)'), ('Partly', 'var(--warn)'), ('No', 'var(--harm)'), ('Does not apply or cannot be judged', 'var(--mid)')]); print('supported', sup('yes'), sup('partly'), sup('no'))
md = (F/'REPORT.md').read_text(); md = md[md.index('### Papers whose main claim should not be reused'):md.index('### Do the weak papers')]
ml = lambda t: re.sub(r'\[([^\]]+)\]\(([^()\s]*(?:\([^)]*\)[^()\s]*)*)\)', r'<a href="\2">\1</a>', e(t, quote=False))
fl = [[x.strip() for x in l.strip('|').split('|')] for l in md.splitlines() if l.startswith('| [')]; V['flaws'] = '<div class="flaw">' + ''.join(f'<div><h3>{ml(a)}</h3><p><span>Claims:</span> {ml(b)}<br><span>Problem:</span> {ml(c)}</p></div>' for a, b, c in fl) + '</div>'; V['nflaws'] = str(len(fl))
V['flaws2'] = '<ul class="pts">' + ''.join(f'<li>{ml(l[2:])}</li>' for l in md.splitlines() if l.startswith('- [')) + '</ul>'
V['cover'] = stack([('Papers found', f'{num(3549 + never - 6)} in all', [full, passing, abst, off, never])], [('Core: full text, mainly about fluoxetine', 'var(--gain)'), ('Full text, fluoxetine in passing', 'var(--other)'), ('Abstract only', 'var(--warn)'), ('Another subject, or unusable file', 'var(--unknown)'), ('Never obtained, not read', 'var(--mid)')]); V['field'] = ','.join(map(str, n))

# ---------- pages ----------
NAV = [('conditions.html', 'Conditions'), ('use.html', 'Taking it'), ('compare.html', 'Compared'), ('safety.html', 'Side effects'), ('young-people.html', 'Young people'), ('evidence.html', 'Evidence'), ('papers.html', 'Papers'), ('methods.html', 'Methods')]
HEAD = (S/'pages/_layout.html').read_text()
def write(file, title, desc, active, body, extra=''):
    up = '../' if '/' in file else ''; t = title if file == 'index.html' else f'{title} | Does Prozac work?'
    for k, v in V.items(): body = body.replace('{{' + k + '}}', v)
    s = HEAD
    for k, v in dict(title=e(t), desc=e(desc, quote=True), url='https://kiocos.github.io/metascience/' + ('' if file == 'index.html' else file), nav=''.join(f'<a href="{up}{u}"{" aria-current=page" if u == active else ""}>{n}</a>' for u, n in NAV), foot1=''.join(f'<li><a href="{up}{u}">{n}</a></li>' for u, n in NAV[:4]), foot2=''.join(f'<li><a href="{up}{u}">{n}</a></li>' for u, n in NAV[4:]), body=body, extra=extra.replace('src="', 'src="' + up)).items(): s = s.replace('{{' + k + '}}', v)
    s = s.replace('{{up}}', up); assert '{{' not in s, re.findall(r'\{\{.*?\}\}', s); p = OUT/file; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)
shutil.rmtree(OUT/'conditions', ignore_errors=True)
for f in sorted((S/'pages').glob('[!_]*.html')):
    t = f.read_text(); m = re.match(r'<!--\s*title: (.*?)\n\s*desc: (.*?)\s*-->\n', t, re.S); write(f.name, m[1], m[2], f.name, t[m.end():], '<script src="papers.js"></script>' if f.name == 'papers.html' else '')
for f, (t, d, a, b) in bodies.items(): write(f, t, d, a, b)
for f in ('site.css', 'site.js', 'papers.js'): shutil.copy(S/f, OUT/f)
(OUT/'data').mkdir(exist_ok=True); (OUT/'data/papers.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + '\n]\n')
print(len(list(OUT.rglob('*.html'))), 'pages')
