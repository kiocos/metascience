"""Risperidone: fills the pages of this folder from the result files. Called by ../build.py.
Words live in pages/*.html and conditions.py; every {{name}} is filled from data here, so charts and tables cannot drift from the results."""
import html, json, re, pandas as pd
from common import *
from risperidone.conditions import C, GROUPS
F = ROOT/'themes/risperidone'; R = F/'results/review'
P, CAND, POOL, TR, GR, HARM, FU, H2F, LIFE = rd(R/'papers.csv'), rd(F/'papers.csv'), rd(R/'pooled.csv'), rd(R/'pool_trials.csv'), rd(R/'grade/grade.csv').set_index('id'), rd(R/'harms_pooled.csv'), rd(R/'funding.csv'), rd(R/'head_to_head_funding.csv').set_index('f'), rd(R/'life_pooled.csv').set_index('rater')
V = {}
TYPES = TYPE | {'rct discontinuation': 'Relapse trial'}
js = lambda x: e(json.dumps(x, ensure_ascii=False), quote=True)

# ---------- every paper, one row ----------
GROUP = rd(R/'core.csv').set_index('paper').group
def kind(r): return 'core' if GROUP[r.paper] == 'core' else 'dropped' if r.source == 'wrong file' else 'abstract' if r.source == 'abstract only' else 'passing'
P['kind'] = [kind(r) for r in P.itertuples()]; k = P.kind.value_counts(); full, passing, abst, off = k.core, k.passing, k.abstract, k.dropped; never = len(CAND) - len(P)
assert (full, passing, abst, off, never) == (1381, 473, 4, 1, 371) and CAND.downloaded.eq('').sum() == never, k
COND = {'schizophrenia, relapse prevention': 'Staying well in schizophrenia', 'schizophrenia, youth': 'Schizophrenia in young people', 'schizophrenia, elderly': 'Schizophrenia in older people', 'mania, youth': 'Mania in young people', 'bipolar maintenance': 'Staying well in bipolar disorder', 'disruptive behaviour': 'Severe disruptive behaviour',
 'first-episode psychosis': 'First episode of psychosis', 'psychosis, mixed or unspecified': 'Psychosis, mixed or not stated', 'several': 'Several conditions', 'prodrome or high risk': 'High risk of psychosis', 'stimulant use': 'Cocaine and other stimulants', 'Parkinson disease': 'Parkinson’s disease', 'schizophrenia with substance use': 'Schizophrenia with alcohol or drug use'}
def cond(c):
    if c.startswith('other:'): return 'Other'
    c = COND.get(c, c); return c[:1].upper() + c[1:] if c else 'Not stated'
SLUG = {cond(k): c['slug'] for c in C for k in c['papers']}
PAY = {'maker': 'Maker of risperidone', 'rival maker': 'Maker of a rival drug', 'mixed': 'Company and others', 'public or charity': 'Public, charity or no funding', 'none': 'Public, charity or no funding', 'not stated': 'Funder not known', '': 'Funder not known'}
text = lambda x: re.sub(r'\s+', ' ', x).strip()
TRIAL = P.kind.eq('core') & P.design.str.startswith('rct')   # the 320 randomised trial reports of REPORT.md; further reports of a trial are counted with the other papers
rows, DOI = [], {}
for r in P.assign(trial=TRIAL).itertuples():
    DOI[r.paper] = link(r.doi, r.pmid)
    if r.kind == 'dropped': continue
    c = cond(r.condition); b = r.q_overall if r.q_tool in ('RoB2', 'ROBINS-I') else ''
    rows.append([text(html.unescape(re.sub(r'<[^>]+>', '', r.title))).rstrip('.'), r.year, link(r.doi, r.pmid), TYPES[r.design], c, RATE.index(r.validity) if r.validity in RATE else 4, {'some': 'some concerns'}.get(b, b), text(r.bottom_line), text(r.why_validity), ['core', 'abstract', 'passing'].index(r.kind), SLUG.get(c, ''), PAY[r.funding] if r.trial else ''])
core = [r for r in rows if r[9] == 0]; PC = P[P.kind.eq('core')]; T0 = P[TRIAL]; n = [sum(r[5] == j for r in core) for j in range(4)]
assert len(rows) == 1858 and n == [13, 763, 560, 45], (len(rows), n)
lost = CAND[CAND.downloaded.eq('')]
V |= dict(core=num(full), passing=num(passing), abst=num(abst), support=num(passing + abst), listed=num(len(rows)), found=num(len(CAND)), read=num(len(P)), never=num(never), never_trials=num(lost.type.eq('trial').sum()), n0=str(n[0]), tally='<ul class="tally">' + ''.join(f'<li><span><i class="sw c{j}"></i>{t}</span><b>{num(n[j])}</b><em>{100*n[j]/full:.1f}%</em></li>' for j, t in enumerate(['Reliable', 'Usable, with limits', 'Not reliable', 'Not evidence on patients'])) + '</ul>', field=','.join(map(str, n)))
V['cover'] = stack([('Papers wanted', f'{num(len(CAND))} in all', [full, passing, abst, off, never])], [('Core: full text, mainly about risperidone', 'var(--gain)'), ('Full text, risperidone in passing', 'var(--other)'), ('Abstract only', 'var(--warn)'), ('Wrong file', 'var(--unknown)'), ('Never obtained, not read', 'var(--mid)')])
print('risperidone papers', full, passing, abst, off, never, 'ratings', n)

# ---------- conditions ----------
one = lambda kind, pool, test='main': (lambda q: q.iloc[0] if len(q) else None)(POOL[POOL.kind.eq(kind) & POOL.pool.eq(pool) & POOL.test.eq(test)])
main = lambda pool: one('placebo', pool)
def star(r): return '*' if int(r.k) in (2, 3) else ''
def ci(r): return f'{f2(r.lo)} to {f2(r.hi)}'
def tname(t, paper):
    if paper: t = re.sub(r' \((?:NCT|NTR|IRCT|EudraCT|US part|Canadian part|extension)[^)]*\)', '', t)
    t = re.sub(r' (?:RIS-[A-Z]+-\w+)', '', t); return t.replace(' (pooled by the maker)', ', averaged by the maker')
def tlink(t, paper):
    m = re.search(r'NCT\d{8}', t); u = DOI.get(paper, '') or (f'https://clinicaltrials.gov/study/{m[0]}' if m else ''); return f'<a href="{e(u)}">{e(tname(t, paper))}</a>' if u else e(tname(t, paper))
BIAS = {'high': ('harm', 'High'), 'some': ('warn', 'Some'), 'low': ('gain', 'Low'), 'not rated': ('unknown', 'Not rated')}
# short notes under a trial's name; the other notes concern the arithmetic and stand in EFFICACY.md
def note(t):
    if t.trial == 'Keitner 2009': return '<small>worked out from responders</small>'
    s = t.note
    for a, b in [('numbers from ClinicalTrials.gov', 'numbers from the US register'), ('monthly injection', 'monthly injection'), ('injection; the placebo', 'injection'), ('added to lithium', 'added to lithium or divalproex'), ('added to a mood', 'added to a mood stabiliser'), ('added to a stimulant', 'added to a stimulant and parent training'), ('added to methyl', 'added to methylphenidate'), ('low-dose arm', 'low-dose group'), ('ages 3 to 7', '7 children on placebo'), ('adults, maker', 'by the maker'), ('adults', 'adults'), ('CATIE-AD', 'public money'), ('generalised anxiety, added', 'generalised anxiety; numbers from a review'), ('bipolar disorder with panic', 'with bipolar disorder')]:
        if s.startswith(a): return f'<small>{b}</small>'
    return ''
OUTNOTE = {'effect of 4.4 SD is not believable': 'an effect of 4.4 is not believable', 'stopping trial; 0.35 if change scores are used': 'a trial of stopping', 'stopping trial': 'a trial of stopping', 'only medians': 'printed no averages', 'no means; arm sizes assumed': 'printed no averages', 'measures autism itself (CARS)': 'measures autism itself, not irritability'}
def forest(pool, group=0):
    T = TR[TR.kind.eq('placebo') & TR.pool.eq(pool)]; m = T[T.status.eq('main')].copy(); m['w'] = m.n.astype(float); m = m.sort_values('w', ascending=False)
    g, sd = m.g.astype(float), m.v.astype(float)**.5; r = main(pool); lo, hi = min(-.8, max(-1.6, (g - 1.96*sd).min())), max(1.4, min(2.6, (g + 1.96*sd).max())); mx = m.w.max(); o = ''
    for i, t in enumerate(m.itertuples()):
        x, s = float(t.g), float(t.v)**.5; b = BIAS[t.rob]
        o += f'<div class="r"><span>{tlink(t.trial, t.paper)}{note(t)}</span>{track(lo, hi, x, x-1.96*s, x+1.96*s, 7+9*(t.w/mx)**.5, min(i, 20)*25)}<span class="v"><b>{f2(x)}</b> &nbsp;{num(t.w)} people</span><span class="b"><i style="background:var(--{b[0]})"></i>{b[1]}</span></div>'
    mk = [(v, t) for v, t in [(-1, ''), (0, 'no gain'), (1, 'large'), (2, '')] if lo <= v <= hi]
    head = f'<div class="r hd"><span>Trial</span>{axis(lo, hi, mk)}<span class="v">Gain, size</span><span>Risk of bias</span></div>'
    tot = f'<div class="r sum-r"><span>Combined</span>{track(lo, hi, float(r.est), float(r.lo), float(r.hi), 16)}<span class="v"><b>{f2(r.est)}{star(r)}</b> &nbsp;{num(r.n)} people</span><span class="b"></span></div>' if int(r.k) > 1 else ''
    out = [f'{tlink(t.trial, t.paper)}: {e(OUTNOTE.get(t.note, t.note)) or "kept apart"}' for t in T[T.status.ne('main')].itertuples()]
    return f'<div class="fr g{group}">{head}{o}{tot}</div>', out, len(m)
TEST = {'main': 'All trials', 'without high risk of bias': 'Without trials at high risk of bias', 'with doubtful trials': 'With doubtful trials added', 'trials without numbers entered as no effect': 'Counting trials without printed numbers as no effect', 'tablets only': 'Only tablets, no injections', 'risperidone was the reference drug of a rival': 'Only trials not paid for by the maker', 'trials by the maker of risperidone': 'Only trials by the maker',
 'only trials with a paper on our list': 'Only trials with a paper on our list', 'only trials whose numbers come from the registry': 'Only trials from the US register', 'risperidone alone': 'Only risperidone alone, not added to another drug'}
def tests(pool):
    T = POOL[POOL.kind.eq('placebo') & POOL.pool.eq(pool) & POOL.scale.eq('g')]; o = ''; names = []; own = T.test.eq('risperidone was the reference drug of a rival').any()
    for t in T.itertuples():
        nm = TEST.get(t.test) or ('Without the most favourable trial' if t.test.startswith('without the most favourable') else 'Only trials not paid for by the maker' if t.test == 'not paid by the maker of risperidone' and not own else None)
        if nm: names.append((nm, t))
    if len(names) < 2: return ''
    lo, hi = min(-.6, *(max(-1.4, float(t.lo)) for _, t in names)), max(1.2, *(min(2.4, float(t.hi)) for _, t in names))
    for i, (nm, t) in enumerate(names): k = int(t.k); o += f'<div class="r"><span>{e(nm)}<small>{k} {"result" if pool.startswith("Dementia") else "trial"}{"s" if k > 1 else ""}, {num(t.n)} people</small></span>{track(lo, hi, float(t.est), float(t.lo), float(t.hi), 12, i*70)}<span class="v"><b>{f2(t.est)}{"*" if k in (2, 3) else ""}</b></span><span class="v">{f2(t.lo)} to {f2(t.hi)}</span></div>'
    return f'<div class="fr mid"><div class="r hd"><span>Which trials</span>{axis(lo, hi, [(0, "no gain"), (1, "large")])}<span class="v">Gain</span><span class="v">95% range</span></div>{o}</div>'
def counts(pool): return [(t, *map(int, re.match(r'(\d+)/(\d+) v (\d+)/(\d+)', t.counts).groups())) for t in TR[TR.kind.eq('relapse') & TR.pool.eq(pool)].itertuples()]
def relapse(pool):
    o = ''
    for t, a, b, c, d in counts(pool):
        f, p = 100*a/b, 100*c/d; x = lambda v: v/90*100; L, M = min(f, p), max(f, p)
        o += f'<div class="r"><span>{tlink(t.trial, t.paper)}</span><span class="t2"><i class="ln" style="left:{x(L):.1f}%;width:{x(M)-x(L):.1f}%"></i><i class="q" style="left:{x(p):.1f}%;background:var(--mid)"></i><i class="q" style="left:{x(f):.1f}%;background:var(--gain)"></i></span><span class="v"><b>{f:.0f}</b> v {p:.0f} in 100</span><span class="v">{num(b+d)} people</span></div>'
    return '<div class="lg top"><span><i class="sw gain"></i>Stayed on risperidone</span><span><i class="sw base"></i>Switched to placebo</span><span>People in 100 who relapsed</span></div><div class="fr">' + o + '</div>'
def rtot(pool): q = counts(pool); s = lambda i: sum(x[i] for x in q); return 100*s(1)/s(2), 100*s(3)/s(4), s(2) + s(4), len(q)
certain = lambda c: 'Not rated' if 'cert' not in c else (GR.certainty_matters if c.get('against') else GR.certainty_any)[c['cert']].capitalize()
count = lambda c: sum(r[4] in {cond(k) for k in c['papers']} for r in rows); trials = lambda k: f'{WORD.get(int(k), k)} trial{"s" if int(k) > 1 else ""}'
DS = '<p class="note">'; bodies = {}
# a use is called a benefit only if its range excludes no benefit
for c in C:
    if c['group'] < 2: assert (float(main(c['pool']).lo) > 0 if c.get('pool') else float(one('relapse', c['relapse']).hi) < 1), c['slug']
for i, c in enumerate(C):
    nm = c.get('formal', c['name']); gname = GROUPS[c['group']][0]; mark = f'<span class="tag"><i class="mk" style="background:var(--{COL[c["group"]]})"></i>{gname}</span>'; assert count(c), c['slug']
    b = f'<header class="ph wrap"><p class="crumb"><a href="../conditions.html">Conditions</a> / {e(c["name"])}</p><h1>{e(nm)}</h1><p class="lead">{c["lead"]}</p><p class="tagp">{mark}</p>'
    cert = f'<div><b>{certain(c)}</b><span>certainty {"that any gain is too small to matter" if c.get("against") else "that it does not help" if c["group"] == 4 else "that it helps at all"}</span></div>'
    if c.get('pool'):
        r = main(c['pool']); size = abs(round(float(r.est), 2)); w = 'about none' if size < .1 else 'very small' if size < .2 else 'small' if size < .4 else 'medium' if size < .7 else 'large'; people = 'five trials' if c['slug'] == 'dementia' else trials(r.k)
        b += f'<div class="stats"><div><b>{f2(r.est)}{star(r)}</b><span>average gain over placebo, in standard deviations ({w}{", but not shown" if float(r.lo) <= 0 and size >= .1 else ""}). Likely range {ci(r)}</span></div><div><b>{num(r.n)}</b><span>people in {people}</span></div>{cert}</div>'
    elif c.get('relapse'):
        f, p, m, q = rtot(c['relapse']); b += f'<div class="stats"><div><b>{f:.0f} v {p:.0f}</b><span>in 100 people relapsed, on risperidone and on placebo</span></div><div><b>{num(m)}</b><span>people in {trials(q)}</span></div>{cert}</div>'
    else: b += f'<div class="stats"><div><b>{certain(c)}</b><span>certainty {"that it does not help" if c["group"] == 4 else "of this conclusion"}</span></div><div><b>{num(count(c))}</b><span>paper{"s" if count(c) > 1 else ""} in our list on this condition</span></div></div>'
    b += f'</header><section class="wrap sec txt"><div class="cols"><div><h2>Is the gain big enough to notice?</h2><p>{c["notice"]}</p></div><div><h2>{"Why this certainty?" if "cert" in c else "Why so little evidence?"}</h2><p>{c["why"]}</p></div></div>' + ('<ul class="pts">' + ''.join(f'<li>{p}</li>' for p in c['points']) + '</ul>' if c['points'] else '') + '</section>'
    if c.get('pool'):
        fr, out, k = forest(c['pool'], c['group']); cap = 'Each trial' if k > 1 else 'The one trial'
        b += f'<section class="wrap sec"><h2>{cap}</h2><p>The dot is the trial’s result and the line its 95% range. Bigger dots mean more people. To the right of “no gain”, risperidone did better than placebo.</p>{fr}'; nt = []
        if star(r): nt.append(f'* {"Three results" if c["slug"] == "dementia" else "Two or three trials"}: the true uncertainty is wider than the line shows.')
        if int(r.k) >= 4 and r.pred_lo: nt.append(f'The next trial could plausibly land anywhere from {f2(r.pred_lo)} to {f2(r.pred_hi)}.')
        b += DS + ' '.join(nt) + '</p>' if nt else ''
        if out: b += '<details class="more"><summary>Trials kept out of the average</summary><div class="in-more"><ul class="pts">' + ''.join(f'<li>{x}</li>' for x in out) + '</ul></div></details>'
        b += '</section>'; ts = tests(c['pool'])
        if ts: b += f'<section class="wrap sec"><h2>Does the result hold?</h2><p>The same average, worked out again with different choices of trials.</p>{ts}</section>'
    if c.get('relapse'):
        rr = one('relapse', c['relapse']); g = GR.certainty_any[{'autism': 'A09', 'disruptive-behaviour': 'A11', 'dementia': 'A14', 'depression': 'A18'}.get(c['slug'], c['cert'])]
        b += f'<section class="wrap sec"><h2>{"Does it prevent relapse?" if c.get("pool") else "The trials"}</h2><p>People who had improved on risperidone either stayed on it or were switched to placebo. Stopping suddenly may make the gap look larger.</p>{relapse(c["relapse"])}{DS}Risk of relapse on risperidone compared with placebo: {f2(rr.est)} times ({ci(rr)}).{" The range includes no difference." if float(rr.hi) > 1 else ""} Certainty {"that it does not prevent relapse" if c["slug"] == "depression" else "that it prevents relapse"}: {g}.</p></section>'
    prev, nxt = C[i-1], C[(i+1) % len(C)]
    b += f'<section class="wrap sec"><div class="go2"><a href="../papers.html#{c["slug"]}"><b>The papers</b>{f"All {num(count(c))} papers" if count(c) > 2 else "Both papers" if count(c) == 2 else "The one paper"} on this condition, {"each with its" if count(c) > 1 else "with its"} rating.</a><a href="../safety.html"><b>Side effects</b>What the gain has to be weighed against.</a></div><div class="pn"><a href="{prev["slug"]}.html">← {e(prev["name"])}</a><a href="{nxt["slug"]}.html">{e(nxt["name"])} →</a></div></section>'
    bodies[f'conditions/{c["slug"]}.html'] = (nm, re.sub('<[^>]+>', '', c['lead']), 'conditions.html', b)
chart = [c for c in C if c.get('chart')]
V['cdata'] = json.dumps([[c['group'], c['name'], *(round(float(main(c['pool'])[k]), 2) for k in ('est', 'lo', 'hi')), 5 if c['slug'] == 'dementia' else int(main(c['pool']).k), num(main(c['pool']).n), certain(c).lower(), 1 if star(main(c['pool'])) else 0, c['panel'], c['slug']] for c in chart], ensure_ascii=False).replace('</', '<\\/')
V |= dict(nchart=str(len(chart)), ncond=str(len(C)), cgroups=js([list(GROUPS[j]) for j in range(5)]))
def shown(c):
    if c.get('pool'): r = main(c['pool']); return f2(r.est) + star(r)
    if c.get('relapse'): f, p, *_ = rtot(c['relapse']); return f'{f:.0f} v {p:.0f}'
    return ''
V['clist'] = ''.join(f'<h3 class="gh"><i class="mk" style="background:var(--{COL[g]})"></i>{t}<small>{s}</small></h3><div class="clist">' + ''.join(f'<a href="conditions/{c["slug"]}.html">{e(c["name"])}<span>{shown(c)}</span></a>' for c in C if c['group'] == g) + '</div>' for g, (t, s) in enumerate(GROUPS))
V['relapse_scz'] = relapse('Schizophrenia, relapse')

# ---------- against placebo: who responds, side effects ----------
RESP = POOL[POOL.kind.eq('responders') & POOL.test.eq('main')].set_index('pool'); HP = HARM[HARM.comparator.eq('placebo') & HARM.who.eq('all')].set_index('term')
r0 = lambda x: int(round(float(x))); pair = lambda n, r, good=0: [n, r0(r.pct_pbo if 'pct_pbo' in r else r.pct_cmp), r0(r.pct_ris if 'pct_ris' in r else 0), *([1] if good else [])]
side = lambda n, r: [n, r0(r.pct_cmp), r0(float(r.pct_cmp)*float(r.rr))]   # placebo share times the average ratio: raw totals over trials of different designs mislead
V['home'] = js([pair('Schizophrenia: clearly better', RESP.loc['Schizophrenia, acute, adults'], 1), pair('Mania: clearly better', RESP.loc['Mania, adults'], 1), pair('Stops because it is not helping', HP.loc['left because of no effect'], 1), side('Stops because of side effects', HP.loc['left because of side effects']), side('Sleepiness', HP.loc['somnolence']), side('Movement problems', HP.loc['extrapyramidal symptoms']), side('Weight up by 7% or more', HP.loc['weight gain of 7% or more'])])
TERM = [('raised prolactin', 'Raised prolactin, as reported'), ('hypersalivation', 'Drooling'), ('akathisia', 'Restless legs and body (akathisia)'), ('increased appetite', 'More appetite'), ('fatigue', 'Tiredness'), ('weight gain of 7% or more', 'Weight up by 7% or more'), ('somnolence', 'Sleepiness'), ('antiparkinson medicine used', 'Needing a medicine for movement problems'), ('tremor', 'Tremor'), ('extrapyramidal symptoms', 'Movement problems of any kind'), ('dry mouth', 'Dry mouth'), ('dizziness', 'Dizziness'), ('rhinitis', 'Stuffy or runny nose'),
 ('constipation', 'Constipation'), ('nausea', 'Nausea'), ('anxiety', 'Anxiety'), ('headache', 'Headache'), ('agitation', 'Agitation'), ('insomnia', 'Insomnia'), ('serious side effect', 'Serious event of any kind'), ('any side effect', 'Any side effect'), ('left because of side effects', 'Stopped because of side effects'), ('left because of no effect', 'Stopped because it was not helping'), ('left for any reason', 'Left for any reason')]
V['all'] = js([side({'antiparkinson medicine used': 'Medicine for movement problems', 'akathisia': 'Restlessness (akathisia)', 'left because of side effects': 'Quit because of side effects'}.get(t, dict(TERM)[t]), HP.loc[t]) for t in ['raised prolactin', 'increased appetite', 'weight gain of 7% or more', 'somnolence', 'extrapyramidal symptoms', 'antiparkinson medicine used', 'rhinitis', 'fatigue', 'hypersalivation', 'dry mouth', 'dizziness', 'akathisia', 'tremor', 'left because of side effects']])
def hrow(n, r, who='Risperidone'):
    clear = float(r.lo) > 1 or float(r.hi) < 1; return [n, f'{float(r.pct_ris):.0f}', f'{float(r.pct_cmp):.0f}', f'{f2(r.rr)}{star(pd.Series(dict(k=r.trials)))} ({ci(r)})', r.trials, ('more' if float(r.lo) > 1 else 'fewer') if clear else 'not clear']
HEAD = ['Effect', 'Risperidone, in 100', 'Placebo, in 100', 'Risk compared with placebo', 'Trials', 'Difference']; V['harms'] = table(HEAD, [hrow(n, HP.loc[t]) for t, n in TERM], (1, 2, 3, 4))
HY = HARM[HARM.comparator.eq('placebo') & HARM.who.eq('youth')].set_index('term'); NAMES = dict(TERM)
V['harms_youth'] = table(HEAD, [hrow({'raised prolactin': 'Raised prolactin, as reported', 'vomiting': 'Vomiting'}.get(t, NAMES.get(t, t)), HY.loc[t]) for t in ['raised prolactin', 'hypersalivation', 'dizziness', 'tremor', 'somnolence', 'constipation', 'increased appetite', 'extrapyramidal symptoms', 'fatigue', 'vomiting', 'headache', 'insomnia', 'any side effect', 'left because of side effects', 'left because of no effect', 'left for any reason']], (1, 2, 3, 4))
V |= dict(life_p=f2(LIFE.g['patients or parents']), life_pr=f'{f2(LIFE.lo["patients or parents"])} to {f2(LIFE.hi["patients or parents"])}', life_pk=LIFE.k['patients or parents'], life_c=f2(LIFE.g.clinicians), life_cr=f'{f2(LIFE.lo.clinicians)} to {f2(LIFE.hi.clinicians)}', life_ck=LIFE.k.clinicians)

# ---------- against other drugs ----------
def versus():
    o = ''; lo, hi = -.8, .8
    for i, (pool, nm) in enumerate([('Olanzapine', 'Olanzapine'), ('Haloperidol, 12 mg a day or less', 'Haloperidol, up to 12 mg a day'), ('Haloperidol, more than 12 mg a day', 'Haloperidol, above 12 mg a day'), ('Paliperidone', 'Paliperidone'), ('Quetiapine', 'Quetiapine'), ('Aripiprazole', 'Aripiprazole'), ('Lurasidone', 'Lurasidone'), ('Amisulpride', 'Amisulpride'), ('Clozapine', 'Clozapine')]):
        r = one('other drug', pool); o += f'<div class="r"><span>{nm}<small>{r.k} trials, {num(r.n)} people</small></span>{track(lo, hi, float(r.est), float(r.lo), float(r.hi), 12, i*60)}<span class="v"><b>{f2(r.est)}{star(r)}</b></span><span class="v">{ci(r)}</span></div>'
    return f'<div class="fr mid"><div class="r hd"><span>Compared with</span>{axis(lo, hi, [(-.5, "other drug better"), (0, "equal"), (.5, "risperidone better")])}<span class="v">Difference</span><span class="v">95% range</span></div>{o}</div>'
V['versus'] = versus()
def h2h(term, top):
    o = ''; T = HARM[HARM.term.eq(term) & HARM.who.eq('all') & ~HARM.comparator.isin(['placebo', 'oral risperidone'])]; T = T[T.trials.astype(int).ge(2)].copy(); T['s'] = T.n_ris.astype(float) + T.n_cmp.astype(float)
    for r in T.sort_values('s', ascending=False).itertuples():
        a, b = float(r.pct_ris), float(r.pct_cmp); x = lambda v: v/top*100; clear = float(r.hi) < 1 or float(r.lo) > 1; word = ('fewer' if float(r.hi) < 1 else 'more') + ' on risperidone' if clear else 'not clear'; assert max(a, b) <= top, (term, r.comparator, a, b)
        o += f'<div class="r"><span>{r.comparator.capitalize()}<small>{r.trials} trials, {num(r.s)} people</small></span><span class="t2"><i class="ln" style="left:{x(min(a, b)):.1f}%;width:{x(abs(a-b)):.1f}%;background:var(--pale-line)"></i><i class="q" style="left:{x(b):.1f}%;background:var(--other)"></i><i class="q" style="left:{x(a):.1f}%;background:var(--ink)"></i></span><span class="v"><b>{a:.0f}</b> v {b:.0f} in 100</span><span class="v">{f"<b>{word}</b>" if clear else word}</span></div>'
    return '<div class="lg top"><span><i class="sw" style="background:var(--ink)"></i>Risperidone</span><span><i class="sw" style="background:var(--other)"></i>The other drug</span></div><div class="fr h2">' + o + '</div>'
V |= dict(h_move=h2h('antiparkinson medicine used', 55), h_weight=h2h('weight gain of 7% or more', 40), h_left=h2h('left for any reason', 80))

# ---------- how good the studies are ----------
RC = [('Reliable', 'var(--gain)'), ('Usable, with limits', 'var(--warn)'), ('Not reliable', 'var(--harm)')]
KN = {'Placebo trial': 'Placebo trials', 'Trial against another treatment': 'Trials against another treatment', 'Add-on trial': 'Add-on trials', 'Relapse trial': 'Relapse trials', 'Further report of a trial': 'Further reports of a trial', 'Trial without a comparison group': 'Trials without a comparison group', 'Observational study': 'Observational studies', 'Review with pooled results': 'Reviews with pooled results', 'Systematic review': 'Systematic reviews', 'Case report': 'Case reports'}
V['by_type'] = stack([(b, f'{num(sum(x))} papers', x) for a, b in KN.items() for x in [[sum(r[3] == a and r[5] == j for r in core) for j in range(3)]] if sum(x)], RC)
q = lambda T, tool, order: [int((T.q_tool.eq(tool) & T.q_overall.eq(o)).sum()) for o in order]
rob, rev, obs = q(T0, 'RoB2', ['low', 'some', 'high']), q(PC[PC.design.isin(['meta-analysis', 'network meta-analysis', 'systematic review'])], 'AMSTAR2', ['high', 'moderate', 'low', 'critically low']), q(PC[PC.design.isin(['cohort', 'case-control', 'cross-sectional', 'case series', 'open trial'])], 'ROBINS-I', ['low', 'moderate', 'serious', 'critical']); assert (rob, rev, obs) == ([0, 132, 188], [8, 1, 9, 67], [0, 17, 254, 346]) and len(T0) == 320, (rob, rev, obs)
V['bias'] = stack([('Randomised trials', 'RoB 2: low (none), some concerns, high', rob), ('Studies without randomisation', 'ROBINS-I: moderate, serious, critical', obs[1:]), ('Reviews', 'AMSTAR-2: high or moderate, low, critically low', [rev[0]+rev[1], rev[2], rev[3]])], [('Best rating', 'var(--gain)'), ('Middle rating', 'var(--warn)'), ('Poor rating', 'var(--harm)')])
sup = PC.supported.value_counts(); V['sup'] = stack([('Conclusion supported by the paper’s own data', f'{num(full)} core papers', [sup['yes'], sup['partly'], sup['no'], full - sup['yes'] - sup['partly'] - sup['no']])], [('Yes', 'var(--gain)'), ('Partly', 'var(--warn)'), ('No', 'var(--harm)'), ('Does not apply', 'var(--mid)')])
weak = lambda pool, nm, mark='': (lambda a, b: [nm, *(round(float(v), 2) for v in (a.est, a.lo, a.hi, b.est, b.lo, b.hi)), mark or ('*' if int(b.k) < 4 else '')])(main(pool), one('placebo', pool, 'without high risk of bias'))
V['tw'] = js([weak('Disruptive behaviour, children', 'Severe disruptive behaviour'), weak('Mania, adults', 'Mania in adults'), weak('Schizophrenia, acute, adults', 'Schizophrenia, sudden illness'), weak('Dementia, agitation and psychosis', 'Dementia, agitation and psychosis')])
prob = lambda s: f'{100*PC.problems.str.contains(s, regex=False).mean():.0f}%'; V |= dict(b1=prob('too small'), b2=prob('no control group'), b3=prob('multiple outcomes'), b4=prob('benefit overstated'), b5=prob('confounding'), b6=prob('completers only'), b7=prob('numbers contradict'), b8=prob('null read as equal'), b9=prob('comparator dose unfair'), b10=prob('harms played down'))
PN = list(dict.fromkeys(PAY.values())); T1 = T0.assign(pay=T0.funding.map(PAY), size=pd.to_numeric(T0.t_randomised_n.str.replace(',', ''), errors='coerce')); PC1 = PC.assign(pay=PC.funding.map(PAY)); KEY = ['maker', 'rival maker', 'mixed', 'public or none', 'not stated']; FT = FU[FU.kind.eq('trial')].set_index('funder'); FO = FU[FU.kind.eq('other')].set_index('funder')
V['pay_rate'] = stack([(g, f'{num(len(u))} papers', [int(u.validity.eq(x).sum()) for x in RATE]) for g in PN for u in [PC1[PC1.pay.eq(g)]]], RC + [('Not evidence on patients', 'var(--other)')])
V['pay_bias'] = stack([(g, f'{100*u.q_overall.eq("high").mean():.0f}% at high risk', [int(u.q_overall.eq(x).sum()) for x in ('some', 'high')]) for g in PN for u in [T1[T1.pay.eq(g)]]], [('Some concerns', 'var(--warn)'), ('High', 'var(--harm)')])
bar = lambda n, a, b: f'<span>{n}</span><i style="--w:{100*a/b:.0f}%"></i><b>{100*a/b:.0f}%</b><small>{num(a)} of {num(b)}</small>'
for j, g in enumerate(PN):
    u = T1[T1.pay.eq(g)]; nr, hi = int(u.validity.eq('not reliable').sum()), int(u.q_overall.eq('high').sum()); assert (len(u), nr, hi) == tuple(int(FT[c][KEY[j]]) for c in ('papers', 'not_reliable', 'high_bias')), g
    V |= {f'p{j}n': num(len(u)), f'p{j}hip': f'{100*hi/len(u):.0f}%', f'p{j}sup': f'{FT.pct_fully_supported[KEY[j]].split(".")[0]}%', f'p{j}ca': num(u.t_concealment.eq('adequate').sum()), f'p{j}sz': f'{u["size"].median():.0f}', f'p{j}duo': '<div class="duo">' + bar('Not reliable', nr, len(u)) + bar('High risk of bias', hi, len(u)) + '</div>'}
pc = lambda x: f'{x.split(".")[0]}%'; V |= dict(trials=num(len(T0)), hib=num(rob[2]), hid=num(T0.t_concealment.eq('not described').sum()), guess=num(T0.t_blinding_tested.eq('yes').sum()), comp=num(T0.funding.isin(['maker', 'rival maker', 'mixed']).sum()), o_maker=pc(FO.pct_not_reliable['maker']), o_public=pc(FO.pct_not_reliable['public or none']), miss=f'{100*T0.q_missing.eq("high").mean():.0f}%')
DOM = [('q_missing', 'People left early or results are missing'), ('q_measurement', 'How the results were measured'), ('q_deviations', 'Treatment not followed, or people left out of the analysis'), ('q_selection', 'Results may have been picked from many'), ('q_randomisation', 'How people were assigned to groups')]
V['pay_dom'] = table(['Source of bias', *PN], [[n, *((lambda v: f'<b>{v:.0f}%</b>' if v >= 30 else f'{v:.0f}%')(100*T1[T1.pay.eq(g)][k].eq('high').mean()) for g in PN)] for k, n in DOM], (1, 2, 3, 4, 5))
lean = lambda f: (int(H2F['leans to risperidone'][f]) + int(H2F['risperidone better'][f]), int(H2F['leans to the other'][f]) + int(H2F['the other better'][f]), int(H2F['no clear difference'][f])); assert lean('maker') == (10, 1, 26) and lean('rival maker') == (7, 8, 39)
V |= dict(rv_o=WORD.get(int(H2F['the other better']['rival maker']), ''), rv_c=WORD.get(int(H2F['the other better']['rival maker']) + int(H2F['risperidone better']['rival maker']), ''))
for a, c in (('q', 'quetiapine'), ('a', 'aripiprazole'), ('l', 'lurasidone')): x = HARM[HARM.comparator.eq(c) & HARM.who.eq('all') & HARM.term.eq('raised prolactin')].iloc[0]; V |= {f'pro_{a}': f'{r0(x.pct_ris)} in 100 people, against {r0(x.pct_cmp)}', f'pro_{a}k': WORD.get(int(x.trials), x.trials)}
V['type_out'] = num(full - sum(r[3] in KN and r[5] < 3 for r in core))
V['tilt'] = stack([(nm, f'{num(sum(lean(f)))} comparisons', list(lean(f))) for f, nm in [('maker', 'Paid for by the maker of risperidone'), ('rival maker', 'Paid for by the maker of a rival'), ('public or none', 'Public, charity or no funding')]], [('Better on risperidone, or leaning to it', 'var(--gain)'), ('Better on the other drug, or leaning to it', 'var(--other)'), ('No clear difference', 'var(--mid)')])
md = (F/'REPORT.md').read_text(); md = md[md.index('### Papers whose main claim should not be reused'):md.index('Every rating with its reasons is in')]
ml = lambda t: re.sub(r'\[([^\]]+)\]\(([^()\s]*(?:\([^)]*\)[^()\s]*)*)\)', r'<a href="\2">\1</a>', e(t, quote=False))
fl = [[x.strip() for x in l.strip('|').split('|')] for l in md.splitlines() if l.startswith('| [')]; V['flaws'] = '<div class="flaw">' + ''.join(f'<div><h3>{ml(a)}</h3><p><span>Claims:</span> {ml(b)}<br><span>Problem:</span> {ml(c)}</p></div>' for a, b, c in fl) + '</div>'; V['nflaws'] = str(len(fl))
V['flaws2'] = '<ul class="pts">' + ''.join(f'<li>{ml(l[2:])}</li>' for l in md.splitlines() if l.startswith('- [')) + '</ul>'; assert len(fl) == 11

# ---------- pages ----------
rep = report(F/'REPORT.md', ['themes/risperidone', 'themes/risperidone/results/review']); bodies['report.html'] = (*rep[:3], rep[3].replace('href="EFFICACY.md"', f'href="{GIT}themes/risperidone/EFFICACY.md"'))
SITE = Medicine('risperidone', 'Risperidone', 'Risperdal', bodies, V, rows, icon='obl', details={link(r['doi'], r['pmid']): r for r in P.to_dict('records')},
    nav=[('index.html', 'Overview'), ('conditions.html', 'Conditions'), ('use.html', 'Taking it'), ('compare.html', 'Compared'), ('safety.html', 'Side effects'), ('young-people.html', 'Young people'), ('evidence.html', 'Evidence'), ('papers.html', 'Papers'), ('report.html', 'Report'), ('methods.html', 'Methods')],
    warning='Nobody should start, change or stop risperidone because of this site. Talk to the prescriber first.',
    about='Part of an illustrated website on risperidone (Risperdal), drawn from 1,381 research papers. Pages cover each condition with trial-by-trial charts, dose, side effects, young people, comparisons with other antipsychotics, how reliable the studies are, a searchable list of papers, and methods. Science communication, evidence review.')
