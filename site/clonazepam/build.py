"""Clonazepam: fills the pages of this folder from the result files. Called by ../build.py.
Pooled averages exist for the five conditions with comparable placebo trials (results/review/pooled.csv, pools.py) and GRADE certainty lives in
results/review/grade/grade.csv. Every condition page still shows its trials one by one, in a chart (gains worked out by results/review/forest.py; run that first
if a trial changes) and in a table."""
import json, sys
from common import *
from clonazepam.conditions import C, GROUPS
F = ROOT/'themes/clonazepam'; R = F/'results/review'
sys.path.insert(0, str(ROOT/'themes/fluoxetine/results/efficacy')); from pool import meta, logrr
P, EF, HA, CAND = rd(R/'papers.csv'), rd(R/'efficacy.csv'), rd(R/'harms.csv'), rd(F/'papers.csv')
HP = rd(R/'harms_pooled.csv'); HP = HP[HP.comparator.eq('placebo') & HP.who.eq('all')].copy().set_index('term').rename(columns={'trials':'k'}); HP['n'] = HP.n_clz.astype(int) + HP.n_cmp.astype(int)
POOL, GR = rd(R/'pooled.csv'), rd(R/'grade/grade.csv').set_index('id')
V = {}

# ---------- every paper, one row ----------
KIND = P.source.eq('full text').map({True: 'core', False: 'abstract'}).where(P.about_clonazepam.eq('yes') | P.source.ne('full text'), 'passing').where(P.about_clonazepam.ne('no'), 'dropped')
P['kind'] = KIND; PC = P[P.kind.eq('core')]; k = P.kind.value_counts(); never = len(CAND) - len(P)
assert (k.core, k.passing, k.abstract, k.dropped, never) == (792, 484, 24, 25, 773), k
COND = {'epilepsy, children': 'Epilepsy', 'epilepsy, adults': 'Epilepsy', 'epilepsy, all ages': 'Epilepsy', 'panic': 'Panic disorder', 'GAD': 'Generalised and mixed anxiety', 'anxiety, mixed or unspecified': 'Generalised and mixed anxiety', 'bipolar and mania': 'Bipolar disorder and mania',
 'several': 'Several conditions', 'hyperekplexia': 'Startle disease (hyperekplexia)', 'Tourette and tics': 'Tics and Tourette syndrome', 'burning mouth': 'Burning mouth', 'neuropathic pain': 'Other long-lasting pain', 'other pain': 'Other long-lasting pain', 'other:migraine': 'Other long-lasting pain', 'other:headache': 'Other long-lasting pain', 'jaw and muscle pain': 'Other long-lasting pain', 'chorea': 'Chorea'}
often = P.condition.value_counts()
def cond(c):
    if c in COND: return COND[c]
    if c.startswith('other:') and often.get(c, 0) < 3: return 'Other subjects'
    c = c.removeprefix('other:').strip(); return c[:1].upper() + c[1:] if c else 'Not stated'
SLUG = {cond(x): c['slug'] for c in C for x in c['papers']}
TYPES = TYPE | {'rct discontinuation': 'Relapse trial', 'pharmacology': 'Drug levels and pharmacology'}
PAY = {'maker': 'Maker of clonazepam', 'rival maker': 'Maker of a rival drug', 'mixed': 'Company and others', 'public or charity': 'Public, charity or no funding', 'none': 'Public, charity or no funding', 'not stated': 'Funder not known'}
text = lambda x: re.sub(r'\s+', ' ', x).strip(); rows = []; DOI = {}
for r in P.itertuples():
    DOI[r.paper] = link(r.doi, r.pmid)
    if r.kind == 'dropped': continue
    b = {'some': 'some concerns'}.get(r.q_overall, r.q_overall) if r.q_tool in ('RoB2', 'ROBINS-I') else ''; c = cond(r.condition)
    rows.append([text(html.unescape(re.sub(r'<[^>]+>', '', r.title))).rstrip('.'), r.year, DOI[r.paper], TYPES[r.design], c, RATE.index(r.validity) if r.validity in RATE else 4, b, text(r.bottom_line), text(r.why_validity), ['core', 'abstract', 'passing'].index(r.kind), SLUG.get(c, ''), PAY[r.funding] if r.q_tool == 'RoB2' else ''])
core = [r for r in rows if r[9] == 0]; n = [sum(r[5] == j for r in core) for j in range(4)]; assert n == [4, 352, 394, 42], n
V |= dict(core=num(k.core), passing=num(k.passing), abst=num(k.abstract), support=num(k.passing + k.abstract), off=num(k.dropped), never=num(never), listed=num(len(rows)), found=num(len(CAND)), read=num(len(P)), nconds=str(len(C)), n0=WORD[n[0]].capitalize(), n1=num(n[1]), n2=num(n[2]))
V['cases'] = num(PC.design.isin(['case report', 'case series']).sum()); V['casep'] = f"{100*PC.design.isin(['case report', 'case series']).mean():.0f}"

# ---------- conditions ----------
BIAS = {'high': ('harm', 'High'), 'serious': ('harm', 'Serious'), 'critical': ('harm', 'Critical'), 'some': ('warn', 'Some'), 'low': ('gain', 'Low'), '': ('unknown', 'Not rated')}
SAY = {'clonazepam better': ('gain', 'Clonazepam better'), 'leans to clonazepam': ('warn', 'Leans to clonazepam'), 'no clear difference': ('mid', 'No clear difference'), 'leans to comparator': ('warn', 'Leans to the other'), 'comparator better': ('harm', 'The other better')}
dot = lambda c, t: f'<span class="dot"><i style="background:var(--{c})"></i>{t}</span>'
tname = lambda t: re.sub(r'\s*\(.*', '', t)
def find(t):
    m = EF[EF.trial.str.startswith(t['trial']) & EF.comparator.str.startswith(t['versus']) & EF.outcome.str.contains(t['outcome'], regex=False)]
    if len(m) > 1: m = m[m.design.ne('secondary report')]
    if m.outcome.nunique() > 1: m = m[m.outcome.str.startswith(t['outcome'])]
    if m[['paper', 'comparator', 'outcome']].drop_duplicates().shape[0] == 1: m = m.head(1)   # one trial, two doses: the first dose listed
    assert len(m) == 1, (t, m[['trial', 'comparator', 'outcome']].values.tolist()); return m.iloc[0]
g1 = lambda v: f'{float(v):g}'.replace('-', '−')
VS = {'cognitive-behavioural therapy': 'talking therapy (CBT)', 'cognitive-behavioural group therapy': 'group therapy (CBT)', 'manasamitra vataka (ayurvedic tablet)': 'an Ayurvedic tablet', 'phenobarbital (active placebo)': 'phenobarbital', 'needle-rolling therapy (acupuncture)': 'a form of acupuncture', 'noma syrup (lettuce leaf extract)': 'lettuce leaf syrup', 'etifoxine 150 mg/day': 'etifoxine', 'antiparkinsonian drug': 'the usual drug'}
def trials(L, names=None):
    out = []
    for i, t in enumerate(L):
        r = find(t); a = b = 'not printed'
        if t['show'] == 'people': assert r.resp_clz and r.resp_cmp, t; a, b = f'{r.resp_clz} of {r.resp_n_clz}', f'{r.resp_cmp} of {r.resp_n_cmp}'
        elif r.mean_clz and r.mean_cmp: a, b = g1(r.mean_clz), g1(r.mean_cmp)
        s = SAY[r.verdict]
        if t['result']: s = next((x for x in SAY.values() if x[1] == t['result']), ('unknown', t['result']))
        u = DOI[r.paper]; out.append([f'<a href="{e(u)}">{e(tname(r.trial))}</a>', *([names[i]] if names else []), e(VS.get(r.comparator, r.comparator)), t['label'], a, b, dot(*s), dot(*BIAS[r.q_overall])])
    j = bool(names); return table(['Trial', *(['Condition'] if names else []), 'Compared with', 'What was measured', 'Clonazepam', 'The other', 'Result', 'Risk of bias'], out, (3 + j, 4 + j))
# forest plots: one line per trial, never an average
FO = rd(R/'forest.csv'); FD = FO[FO.drawn.eq('yes')].copy(); FD[['est', 'lo', 'hi', 'n']] = FD[['est', 'lo', 'hi', 'n']].astype(float)
TURN = 'everyone took both, in turn'; ref = lambda r: f'<a href="{e(DOI[r.paper])}">{e(tname(r.trial))}</a>'
assert {(c['slug'], t['trial']) for c in C for t in c['trials']} <= set(zip(FO.slug, FO.trial)), 'trial in a table but not in forest.csv'
def forest(groups):
    """groups: (heading or '', rows, small text of a row). One shared scale; bigger dots mean more people."""
    A = pd.concat([T for _, T, _ in groups]); lo, hi = max(-1.8, min(-.8, A.lo.min())), min(2.6, max(1.4, A.hi.max())); o = ''; i = 0
    for head, T, small in groups:
        if head: o += f'<h3 class="sub">{head}</h3>'
        for r in T.itertuples():
            b = BIAS[r.bias]; dag = '†' if r.note.startswith(TURN) else ''
            o += f'<div class="r"><span>{ref(r)}{dag}<small>{small(r)}</small></span>{track(lo, hi, r.est, r.lo, r.hi, 7 + 9*(r.n/180)**.5, min(i, 20)*25)}<span class="v"><b>{f2(r.est)}</b> &nbsp;{num(r.n)} people</span><span class="b"><i style="background:var(--{b[0]})"></i>{b[1]}</span></div>'; i += 1
    mk = [(v, t) for v, t in [(-1, ''), (0, 'no difference'), (1, 'large'), (2, '')] if lo <= v <= hi]
    return f'<div class="fr"><div class="r hd"><span>Trial</span>{axis(lo, hi, mk)}<span class="v">Gain, size</span><span>Risk of bias</span></div>{o}</div>'
def vs(r): return e(VS.get(r.versus, r.versus))
HOW = 'The dot is the trial’s result and the line its 95% range. Bigger dots mean more people. To the right of “no difference”, clonazepam did better. If the line crosses it, the result could be chance.'
DAG = '† Everyone took both treatments, in turn.'
def chart(slug):
    T = FD[FD.slug.eq(slug)]; out = FO[FO.slug.eq(slug) & FO.drawn.eq('no')]; g = [(h, x, s) for h, x, s in [('Against placebo', T[T.against.eq('placebo')], lambda r: e(r.label)), ('Against another treatment', T[T.against.eq('other')], lambda r: f'against {vs(r)}: {e(r.label)}')] if len(x)]
    why = ''.join(f'<li>{ref(r)} is not drawn. {e(r.note)}.</li>' for r in out.itertuples())
    if not len(T): return f'<p>There is no chart, because no trial here prints numbers that can be drawn.</p><ul class="pts">{why}</ul>' if why else ''
    extra = [(r, r.note.removeprefix(TURN).strip('; ')) for r in T.itertuples()]; seen = dict.fromkeys(f'<li>{ref(r)}: {e(x)}.</li>' for r, x in extra if x)
    return f'<p>{HOW}</p>{forest(g)}' + (f'<p class="note">{DAG}</p>' if T.note.str.startswith(TURN).any() else '') + (f'<ul class="pts">{"".join(seen)}{why}</ul>' if seen or why else '') + '<h3 class="sub">The numbers behind it</h3>'
count = lambda c: sum(r[4] in {cond(x) for x in c['papers']} for r in rows)
bodies = {}
for i, c in enumerate(C):
    nm = c.get('formal', c['name']); mine = [r for r in core if r[4] in {cond(x) for x in c['papers']}]; rnd = PC[PC.condition.isin(c['papers']) & PC.q_tool.eq('RoB2') & PC.design.ne('secondary report')]; good = sum(r[5] < 2 for r in mine); cs = sum(r[3] == 'Case report' for r in mine)
    c['n'] = count(c); gname, gsub = GROUPS[c['group']]; many = lambda k, w: f'{w} {num(k)} ' if k > 1 else ''
    b = f'<header class="ph wrap"><p class="crumb"><a href="../conditions.html">Conditions</a> / {e(c["name"])}</p><h1>{e(nm)}</h1><p class="lead">{c["lead"]}</p><p><span class="tag"><i class="mk" style="background:var(--{COL[c["group"]]})"></i>{gname}</span></p>'
    b += f'<div class="stats"><div><b>{num(c["n"])}</b><span>papers in our list, {num(len(mine))} of them mainly about clonazepam and read in full</span></div><div><b>{num(len(rnd))}</b><span>{many(len(mine), "of those")}report{"s" if len(rnd) == 1 else ""} on a randomised trial. {num(cs) if cs else "None"} {"are case reports" if cs != 1 else "is a case report"}</span></div><div><b>{num(good)}</b><span>{many(len(mine), "of the")}{"are" if good != 1 else "is"} reliable, or usable with limits</span></div></div></header>'
    if c.get('pool'):
        z = POOL[POOL.kind.eq('placebo') & POOL.pool.eq(c['pool']) & POOL.test.eq('main')].iloc[0]; g = GR.loc[c['cert']]
        big = f'{f2(z.est)}{"*" if int(z.k) <= 3 else ""}</b><span>average gain over placebo, in standard deviations (likely range {f2(z.lo)} to {f2(z.hi)}; {num(int(z.k))} trials, {num(int(z.n))} people)'
        if c['slug'] == 'panic-disorder': y = POOL[POOL.kind.eq('responders') & POOL.pool.eq(c['pool']) & POOL.test.eq('main')].iloc[0]; big = f'{f2(y.est)} times</b><span>as likely to respond as on placebo (likely range {f2(y.lo)} to {f2(y.hi)}; {num(int(y.k))} trials, {num(int(y.n))} people)'   # all seven trials only count responders
        b += f'<section class="wrap sec"><div class="stats"><div><b>{big}</span></div><div><b>{g.certainty_any.capitalize()}</b><span>certainty (GRADE) that it helps at all; {g.certainty_matters} that the gain is big enough to notice</span></div></div>{"<p class=note>* Two or three trials: the true range is wider than shown.</p>" if int(z.k) <= 3 else ""}</section>'
    b += f'<section class="wrap sec txt"><div class="cols"><div><h2>What is known?</h2><p>{c["known"]}</p></div><div><h2>Why be careful?</h2><p>{c["care"]}</p></div></div>' + (f'<ul class="pts">' + ''.join(f'<li>{p}</li>' for p in c['points']) + '</ul>' if c['points'] else '') + '</section>'
    if c['trials']:
        one = len({t['trial'] for t in c['trials']}) == 1
        avg = f' The number at the top is the average over comparable trials.' if c.get('pool') else ' We did not average trials, because they are too few and too different.'
        b += f'<section class="wrap sec"><h2>{"The trial" if one else "Trial by trial"}</h2><p>{"One trial tested" if one else "The main trials that tested"} clonazepam against something else. “Leans to” means the numbers favour one side, but chance or a flaw could explain it.{avg}</p>{chart(c["slug"])}{trials(c["trials"])}</section>'
    p, q = C[i-1], C[(i+1) % len(C)]
    b += f'<section class="wrap sec"><div class="go2"><a href="../papers.html#{c["slug"]}"><b>The papers</b>All {num(c["n"])} papers on this condition, each with a summary.</a><a href="../stopping.html"><b>Stopping</b>Why it has to be slow, and what helps.</a></div><div class="pn"><a href="{p["slug"]}.html">← {e(p["name"])}</a><a href="{q["slug"]}.html">{e(q["name"])} →</a></div></section>'
    bodies[f'conditions/{c["slug"]}.html'] = (nm, re.sub('<[^>]+>', '', c['lead']), 'conditions.html', b)
V['clist'] = ''.join(f'<h3 class="gh"><i class="mk" style="background:var(--{COL[g]})"></i>{t}<small>{s}</small></h3><div class="clist">' + ''.join(f'<a href="conditions/{c["slug"]}.html">{e(c["name"])}<span>{num(c["n"])} papers</span></a>' for c in C if c['group'] == g) + '</div>' for g, (t, s) in enumerate(GROUPS))

# all placebo trials on one scale, and all trials against another treatment
PF = FD[FD.against.eq('placebo') & FD.also.eq('')]; OF = FD[FD.against.eq('other')].sort_values('n', ascending=False); PAGE = {c['slug']: f'<a href="conditions/{c["slug"]}.html">{e(c["name"])}</a>' for c in C}
V['placebo_all'] = forest([(PAGE[c['slug']], T, lambda r: e(r.label)) for c in C for T in [PF[PF.slug.eq(c['slug'])]] if len(T)]); V['placebo_n'] = str(PF.trial.nunique()); V['placebo_clear'] = str(PF[PF.lo.gt(0)].trial.nunique()); V['how'], V['dag'] = HOW, DAG
nodraw = FO[FO.drawn.eq('no') & FO.against.eq('placebo')]; V['placebo_out'] = str(len(nodraw)); V['versus_out'] = ', '.join(ref(r) for r in FO[FO.drawn.eq('no') & FO.against.eq('other')].itertuples()); V['versus_all'] = forest([('', OF, lambda r: f'{PAGE[r.slug]}, against {vs(r)}')])
print('forest: placebo trials', V['placebo_n'], 'clearly better', V['placebo_clear'], 'not drawn', V['placebo_out'], '| against another treatment', len(OF))
one = {}   # every trial against another treatment, once, with its first listed result
for c in C:
    for t in c['trials']:
        if t['versus'] not in ('placebo', 'sham laser'): one.setdefault(t['trial'], (t, f'<a href="conditions/{c["slug"]}.html">{e(c["name"])}</a>'))
V['versus'] = trials([t for t, _ in one.values()], [x for _, x in one.values()])
yn = lambda a, n: [a, n - a]
V['taper'] = stack([('Slow taper with CBT', f'<a href="{DOI["10.1176--ajp.150.10.1485"]}">First trial</a>, 17 people', yn(13, 17)), ('Slow taper alone', '16 people', yn(4, 16)), ('Slow taper with CBT', f'<a href="{DOI["10.1016--j.brat.2010.04.002"]}">Second trial</a>, 16 people', yn(10, 16)), ('Slow taper with relaxation', '16 people', yn(2, 16)), ('Slow taper alone', '15 people', yn(4, 15))], [('Stopped', 'var(--gain)'), ('Did not stop, or started again', 'var(--mid)')])

# ---------- side effects ----------
HR = rd(R/'harms_rows.csv'); H = HR[HR.comparator.eq('placebo') & HR.term.eq('somnolence')].copy()
H['a'] = H.events_clz.astype(float); H['b'] = H.n_clz.astype(float); H['c'] = H.events_cmp.astype(float); H['d'] = H.n_cmp.astype(float)
H[['a', 'b', 'c', 'd']] = H[['a', 'b', 'c', 'd']].astype(int)
Z = H.copy(); Z['s'] = Z.b + Z.d; Z = Z[(Z.a + Z.c) > 0].sort_values('s', ascending=False); o = ''
for r in Z.itertuples():
    x, y = 100*r.a/r.b, 100*r.c/r.d; lo, hi = min(x, y), max(x, y)
    o += f'<div class="r"><span><a href="{e(DOI[r.paper])}">{e(tname(r.trial))}</a><small>{e(cond(r.condition))}{", children" if r.population == "youth" else ""}</small></span><span class="t2"><i class="ln" style="left:{lo:.1f}%;width:{hi-lo:.1f}%;background:var(--harm)"></i><i class="q" style="left:{y:.1f}%;background:var(--mid)"></i><i class="q" style="left:{x:.1f}%;background:var(--harm)"></i></span><span class="v"><i class="sw harm"></i><b>{int(x+.5)}%</b> ({r.a} of {r.b})</span><span class="v"><i class="sw base"></i><b>{int(y+.5)}%</b> ({r.c} of {r.d})</span></div>'
nm, ne = int((Z.a*Z.d > Z.c*Z.b).sum()), int((Z.a*Z.d == Z.c*Z.b).sum())
V['sleepm'] = WORD.get(nm, str(nm)); V['sleepe'] = WORD.get(ne, str(ne)); V['sleep_equal'] = f'In the other {V["sleepe"]} there was no difference.' if ne else 'In every trial more people were sleepy on clonazepam.'
assert not (Z.a*Z.d < Z.c*Z.b).any() and 1.7 < float(HP.loc['somnolence'].rr) < 1.9   # the words on the page depend on these
V['sleepy'] = '<h3 class="sub">How many people got sleepy in each study</h3><div class="lg top"><span><i class="sw harm"></i>Sleepy on clonazepam</span><span><i class="sw base"></i>Sleepy on placebo (a pill without the drug)</span></div><div class="fr h2 sl"><div class="r hd"><span>Study</span><span class="ax"><span style="left:0">0%</span><span class="way" style="left:50%">More people sleepy = worse →</span><span style="left:100%">100%</span></span><span class="v">Clonazepam</span><span class="v">Placebo</span></div>' + o + '</div>'
def rr(z): m = meta(*zip(*[logrr(r.a, r.b, r.c, r.d) for r in z.itertuples()])); return [2.718281828459045**m[x] for x in ('est', 'lo', 'hi')]
s = HP.loc['somnolence']; assert abs(rr(Z)[0] - float(s.rr)) < .01 and len(Z) == int(s.k)
V.update(som=f2(s.rr), somr=f'{f2(s.lo)} to {f2(s.hi)}', somk=s.k); print('sleepiness, all', V['som'], V['somr'], 'trials', V['somk'])
TERM = [('somnolence', 'Sleepiness'), ('any side effect', 'Any side effect'), ('ataxia or unsteadiness', 'Unsteadiness'), ('memory or concentration problems', 'Memory or concentration problems'), ('fatigue', 'Tiredness'), ('dizziness', 'Dizziness'), ('sexual dysfunction', 'Sexual problems'), ('dry mouth', 'Dry mouth'), ('headache', 'Headache'), ('nausea', 'Nausea'), ('left because of side effects', 'Stopped because of side effects'), ('left for any reason', 'Left for any reason')]
V['harms'] = table(['Effect', 'Risk compared with placebo', 'Trials', 'People', 'Difference'], [[t, f'{f2(r.rr)}{"*" if int(r.k) < 4 else ""} ({f2(r.lo)} to {f2(r.hi)})', r.k, r.n, 'more' if float(r.lo) > 1 else 'fewer' if float(r.hi) < 1 else 'not clear'] for x, t in TERM for r in [HP.loc[x]]], (1, 2, 3))

# ---------- how good the studies are ----------
V['field'] = ','.join(map(str, n))
V['tally'] = '<ul class="tally">' + ''.join(f'<li><span><i class="sw c{j}"></i>{t}</span><b>{num(n[j])}</b><em>{100*n[j]/len(core):.1f}%</em></li>' for j, t in enumerate(['Reliable', 'Usable, with limits', 'Not reliable', 'Not evidence on patients'])) + '</ul>'
RC = [('Reliable', 'var(--gain)'), ('Usable, with limits', 'var(--warn)'), ('Not reliable', 'var(--harm)')]
KINDS = {'Placebo trial': 'Placebo trials', 'Trial against another treatment': 'Trials against another treatment', 'Trial without a comparison group': 'Trials without a comparison group', 'Observational study': 'Observational studies', 'Case report': 'Case reports and series', 'Review with pooled results': 'Reviews with pooled results', 'Systematic review': 'Systematic reviews', 'Drug levels and pharmacology': 'Drug levels and pharmacology'}
V['by_type'] = stack([(t, f'{num(sum(x))} papers', x) for a, t in KINDS.items() for x in [[sum(r[3] == a and r[5] == j for r in core) for j in range(3)]]], RC)
V['type_out'] = num(len(core) - sum(r[3] in KINDS and r[5] < 3 for r in core))
sp = PC.supported.value_counts(); V['sup'] = stack([('Conclusion supported by the paper’s own data', f'{num(len(core))} core papers', [sp.yes, sp.partly, sp.no, len(core) - sp.yes - sp.partly - sp.no])], [('Yes', 'var(--gain)'), ('Partly', 'var(--warn)'), ('No', 'var(--harm)'), ('Does not apply', 'var(--mid)')])
q = lambda tool, order: [int((PC.q_tool.eq(tool) & PC.q_overall.isin(o)).sum()) for o in order]
rob = q('RoB2', [['low'], ['some'], ['high']]); assert rob == [0, 44, 73], rob
V['bias'] = stack([('Randomised trials', 'RoB 2: low, some concerns, high', rob), ('Studies without randomisation', 'ROBINS-I: moderate, serious, critical', q('ROBINS-I', [['moderate'], ['serious'], ['critical']])), ('Reviews', 'AMSTAR-2: high or moderate, low, critically low', q('AMSTAR2', [['high', 'moderate'], ['low'], ['critically low']]))], [('Best rating', 'var(--gain)'), ('Middle rating', 'var(--warn)'), ('Poor rating', 'var(--harm)')])
T2 = PC[PC.q_tool.eq('RoB2')]; chk = T2.t_concealment.ne(''); V.update(trials=num(len(T2)), hib=num(rob[2]), some=num(rob[1]), hid=num(T2.t_concealment.eq('not described').sum()), hidn=num(chk.sum()), guess=WORD[int(T2.t_blinding_tested.eq('yes').sum())], checklist=num(T2.t_harms_method.isin(['checklist', 'both']).sum()))
who = T2.funding.map(PAY); V['pay'] = stack([(g, f'{num(sum(x))} trial report{"s" if sum(x) > 1 else ""}', x) for g in dict.fromkeys(PAY.values()) for x in [[int((who.eq(g) & T2.validity.eq(v)).sum()) for v in RATE]]], RC + [('Not evidence on patients', 'var(--other)')]); V['nofund'] = num(who.eq('Funder not known').sum())
prob = PC.problems.map(lambda x: {y.strip() for y in x.split(';')}); share = lambda t: f'{100*prob.map(lambda x: t in x).mean():.0f}%'
V.update(b1=share('too small'), b2=share('no control group'), b3=share('before-after only'), b4=share('harms not measured well'), b5=share('benefit overstated'), b6=share('numbers contradict'))
V['cover'] = stack([('Papers found', f'{num(len(CAND))} in all', [k.core, k.passing, k.abstract, k.dropped, never])], [('Core: full text, mainly about clonazepam', 'var(--gain)'), ('Full text, clonazepam in passing', 'var(--other)'), ('Abstract only', 'var(--warn)'), ('Another subject, or unusable file', 'var(--unknown)'), ('Never obtained, not read', 'var(--mid)')])
V['never_trials'] = num(int((CAND.downloaded.eq('') & CAND.type.eq('trial')).sum())); print('clonazepam papers', dict(k), 'never', never, 'of them trials', V['never_trials'])

# ---------- pages ----------
bodies['report.html'] = report(ROOT/'themes/clonazepam/REPORT.md', ['themes/clonazepam', 'themes/clonazepam/results/review'])
SITE = Medicine('clonazepam', 'Clonazepam', 'Klonopin, Rivotril', bodies, V, rows, icon='tab', reader='AI models, DeepSeek and Claude,', details={link(r['doi'], r['pmid']): r for r in P.to_dict('records')},
    nav=[('index.html', 'Overview'), ('conditions.html', 'Conditions'), ('use.html', 'Taking it'), ('compare.html', 'Compared'), ('safety.html', 'Side effects'), ('stopping.html', 'Stopping'), ('evidence.html', 'Evidence'), ('papers.html', 'Papers'), ('report.html', 'Report'), ('methods.html', 'Methods')],
    warning='Nobody should start, change or stop clonazepam because of this site. Stopping suddenly can cause seizures. Talk to the prescriber first.',
    about='Part of an illustrated website on clonazepam (Klonopin, Rivotril), drawn from more than 1,000 research papers. Pages cover each condition with its trials, loss of effect, side effects, stopping, comparisons, how reliable the studies are, a searchable list of papers, and methods. Science communication, evidence review.')
