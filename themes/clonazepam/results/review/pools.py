"""pools.py: pooled effects for clonazepam, from efficacy.csv (and the few trials known only through reviews, in outside/trials.json)
-> pooled.csv (results and tests) and pool_trials.csv (every trial, with why it is in or out).
Positive g = clonazepam better. Responder pools are also shown as a risk ratio (above 1 favours clonazepam).
Every choice made by hand is in the lists below: 'paper#row' (row = position of the row within that paper in efficacy.csv).
Status: main | extra = only in the test 'with doubtful trials' | silent = trial without usable numbers, entered as no effect in one test.
This is an exploratory synthesis of small, old and very mixed trials; read it with the notes in REPORT.md."""
import json, pathlib, sys, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import smd, meta, logrr, logor
H = pathlib.Path(__file__).resolve().parent; K = np.sqrt(3)/np.pi
E = pd.read_csv(H/'efficacy.csv', dtype=str, keep_default_na=False); E['row'] = E.groupby('paper').cumcount()
for c in ['mean_clz','sd_clz','n_clz','mean_cmp','sd_cmp','n_cmp','resp_clz','resp_n_clz','resp_cmp','resp_n_cmp','weeks']:
    E[c] = pd.to_numeric(E[c].replace('', np.nan), errors='coerce')
E['key'] = E.paper + '#' + E.row.astype(str); E = E.set_index('key', drop=False)
I = pd.read_csv(H/'papers.csv', dtype=str, keep_default_na=False).set_index('paper')
def fund(p): return I.funding.get(p, '')
def row(key):
    r = E.loc[key]; return r
def t(key, basis='m', status='main', note='', name=None, outcome=None):
    r = row(key)
    if basis == 'm':
        s = -1 if r.better == 'lower' else 1
        a, v = smd(r.mean_clz, r.sd_clz, r.n_clz, r.mean_cmp, r.sd_cmp, r.n_cmp); g = s*a
        md = s*(r.mean_clz - r.mean_cmp); vmd = r.sd_clz**2/r.n_clz + r.sd_cmp**2/r.n_cmp; n = r.n_clz + r.n_cmp
    else:
        g, v = logor(r.resp_clz, r.resp_n_clz, r.resp_cmp, r.resp_n_cmp); g, v = g*K, v*K*K; n = r.resp_n_clz + r.resp_n_cmp
        md = np.nan; vmd = np.nan
    assert np.isfinite(g), key
    return dict(trial=name or r.trial, paper=r.paper, key=key, g=g, v=v, n=n, md=md, vmd=vmd, outcome=outcome or r.outcome,
                basis={'m': 'means', 'r': 'responders'}[basis], counts=f'{r.resp_clz:.0f}/{r.resp_n_clz:.0f} v {r.resp_cmp:.0f}/{r.resp_n_cmp:.0f}' if basis == 'r' else '',
                status=status, note=note, rob=r.q_overall, validity=r.validity, funding=fund(r.paper), weeks=r.weeks)
def x(trial, gv, n, paper, note, status='main', basis='means', rob='', funding='', counts='', md=np.nan, vmd=np.nan, outcome='', validity='', weeks=''):
    return dict(trial=trial, paper=paper, key='', g=gv[0], v=gv[1], n=n, md=md, vmd=vmd, outcome=outcome, basis=basis, counts=counts, status=status, note=note, rob=rob or (I.q_overall.get(paper, '') if paper in I.index else 'not rated'), validity=validity or (I.validity.get(paper, '') if paper in I.index else ''), funding=funding or fund(paper), weeks=weeks)
def from_counts(trial, a, na, c, nc, paper, note, status='main', rob='', funding='', outcome='response', weeks=''):
    g, v = logor(a, na, c, nc); return x(trial, (g*K, v*K*K), na+nc, paper, note, status=status, basis='responders', rob=rob, funding=funding, counts=f'{a}/{na} v {c}/{nc}', outcome=outcome, weeks=weeks)
null = lambda a, b: (0., 1/a + 1/b)
P = '10.'; Y = '10.1176--ajp.'; J = '10.1016--'

# ---- panic disorder: monotherapy, v placebo ----
# Risk of bias as in the Cochrane review: selective reporting high in both, missing data high in Moroz (and Tesar), see outside/trials.json.
# Rosenbaum 1997 and Moroz 1999 were not obtained; their response counts are taken from the Cochrane review (CD010677, Figure 4) and the FDA label.
ros = from_counts('Rosenbaum 1997 (all five doses together)', 210, 344, 28, 69, 'outside/trials.json', 'numbers from the Cochrane review CD010677 (response) and its text; five fixed doses pooled, 1 mg arm 68 v 69 separately', rob='high', funding='maker', outcome='treatment response', weeks=9)
mor = from_counts('Moroz 1999', 150, 230, 85, 225, 'outside/trials.json', 'numbers from the Cochrane review CD010677 and the FDA label; response 65% v 38%', rob='high', funding='maker', outcome='treatment response', weeks=6)
tes = x('Tesar 1991', null(26, 22), 48, 'outside/trials.json', 'no numbers in any source; entered as no effect with its size', status='silent', basis='events', rob='high', funding='not stated', counts='not printed', outcome='attacks, phobia, disability', weeks=6)
PBO = {
 'Panic disorder': [ros, mor, t('10.1097--00004714-199404000-00005#1', 'r', note='primary response; 1/16 placebo v 1/10 in the Discussion text'), t('10.1590--s1516-31802003000200009#0', 'r', note='free of panic attacks at 6 weeks; same 34 patients as Valenca 2002'),
              t('10.1007--bf01182877#0', 'r', note='outcome undefined; random allocation not stated; table prints placebo n=16 though 6+11=17'), t('10.2190--x6n2-8hyg-7llj-x6u2#0', 'r', note='panic attacks halved or none; completers only'), t('10.1177--070674370304800604#0', 'r', note='HAM-A halved; no difference in printed test'), tes],
 'Panic disorder, symptoms': [t('10.1097--00004714-199404000-00005#0', note='CGI severity, adjusted endpoint means'), x('Goddard 2001', smd(12.48, 4.70, 25, 8.54, 4.46, 22), 47, '10.1001--archpsyc.58.7.681', 'PDSS sum at week 1, added to sertraline; means and SE read from the figure in the blind second read; SD from SE', outcome='PDSS sum score at week 1', rob='high', funding='maker', weeks=1),
              t('10.1177--02698811030173009#0', note='PDSS mean item at week 12, added to paroxetine'), t('10.1590--s0004-282x2000000600008#0', note='CGI severity from a secondary report of Valenca 2003; not pooled with the main report row')],
 'Social anxiety': [t('10.1097--00004714-199312000-00008#0', note='LSAS endpoint, baseline-adjusted means'), t('title-estudiocontroladodobleciegoconclonazepamyplaceboen#0', note='CGI severity improvement; full report of the Ontiveros 1994 abstract'),
              t('10.1176--appi.ajp.2013.12101353#0', note='LSAS change; added to sertraline in both arms')],
 'Social anxiety, response': [t('10.1097--00004714-199312000-00008#1', 'r', note='CGI-I 1 or 2; everyone randomised as denominator'), t('title-estudiocontroladodobleciegoconclonazepamyplaceboen#0', 'r', note='CGI-I much or very much improved; full report of the Ontiveros 1994 abstract'),
              t('10.1176--appi.ajp.2013.12101353#1', 'r', note='response (LSAS 50 or less); remission, the primary outcome, was not significant (17/63 v 10/59); added to sertraline in both arms')],
 'Burning mouth': [t('10.1016--j.pain.2003.12.002#0', note='mean pain over 14 days, change; SD from SEM'), t('pmid-22750263#0', note='VAS at 1 month; topical, spat out'),
              t('10.1002--lary.22490#0', note='endpoint at session 5 (9 weeks); both arms 4.5'), t('10.3390--jcm11092516#0', status='extra', note='topical rinse; clonazepam arm not blinded; printed p=0.590 clashes with the means')],
 'Burning mouth, response': [t('10.1016--j.pain.2003.12.002#1', 'r', note='at least 50% less pain'), t('pmid-22750263#0', 'r', note='at least 50% lower VAS; topical, spat out')],
 'Depression, added to fluoxetine': [x('Smith 1998', smd(10.5, 5.33, 40, 7.0, 5.44, 40), 80, '10.1176--ajp.155.10.1339', 'fall in HDRS-17 at day 21; SDs and change taken from a second report of the same 80 people (Papakostas 2010)', outcome='HDRS-17 change, day 21', rob='some', funding='maker', weeks=3),
              t('10.1016--s0165-0327(01)00352-4#0', note='HDRS-17 endpoint at day 84 (end of clonazepam)')],
 'Restless legs, symptoms': [t('10.1111--j.1600-0404.1984.tb07826.x#0', note='paired crossover, a week on each; means and SDs from Table 1; unpaired variance used (too narrow)'),
              t('10.1017--s0317167100036350#0', note='paired crossover, 4 weeks on each; means and SDs from Table 1; unpaired variance used'),
              t('10.1002--ana.23565#0', note='single night; endpoint means, the clonazepam group started 1 point better; unpaired variance used')],
}
# trials with means that can still not be drawn or pooled
NOT = [('10.1002--lary.22490#0', None), ('10.1176--ajp.147.4.445#0', 'only subgroup means and a percent fall are printed')]

rows, D = [], []
def add(kind, pool, test, q, scale='g', c=('g', 'v')):
    if len(q) == 0: return
    m = meta(q[c[0]], q[c[1]]); few = m['k'] <= 3; f = np.exp if scale == 'RR' else (lambda z: z)
    rows.append(dict(kind=kind, pool=pool, test=test, k=m['k'], n=int(q.n.sum()), est=f(m['est']), lo=f(m['plo'] if few else m['lo']), hi=f(m['phi'] if few else m['hi']), i2=m['i2'], pred_lo=f(m['pl']) if m['pl']==m['pl'] else np.nan, pred_hi=f(m['ph']) if m['ph']==m['ph'] else np.nan, p=m['p'], scale=scale))
for k, L in PBO.items():
    q = pd.DataFrame(L); q.insert(0, 'pool', k); q.insert(0, 'kind', 'placebo'); q['n'] = q.n.where(~q.note.str.startswith('paired crossover'), q.n/2); D.append(q); m = q[q.status.eq('main')]; add('placebo', k, 'main', m, 'g')
    if q.status.eq('extra').any(): add('placebo', k, 'with doubtful trials', q[q.status.ne('silent')], 'g')
    if q.status.eq('silent').any(): add('placebo', k, 'trials without numbers entered as no effect', q[q.status.ne('extra')], 'g')
    for lab, f in (('without high risk of bias', ~m.rob.isin(['high', 'not rated'])), ('without the most doubtful trial validity', m.validity.eq('usable with limits')),):
        if 0 < f.sum() < len(m): add('placebo', k, lab, m[f], 'g')
    if k == 'Social anxiety':
        f = ~m.trial.str.startswith('Pollack 2014')
        if 0 < f.sum() < len(m): add('placebo', k, 'clonazepam alone (without the add-on trial)', m[f], 'g')
        f = ~m.trial.str.startswith('Pollack 2014')
        if 0 < f.sum() < len(m): add('placebo', k, 'clonazepam alone, without the full report of Ontiveros', m[f & ~m.trial.str.startswith('Ontiveros')], 'g')
    if len(m) > 2:
        i = m.index[np.argmin([meta(m.g.drop(i), m.v.drop(i))['est'] for i in m.index])]; add('placebo', k, f'without the most favourable trial ({m.trial[i][:30]})', m.drop(i), 'g')
# responder pools (risk ratio), one per pool where responders exist
Dall = pd.concat(D, ignore_index=True)
for k in ['Panic disorder', 'Social anxiety, response', 'Burning mouth, response']:
    q = Dall[Dall.pool.eq(k) & Dall.basis.eq('responders') & Dall.status.eq('main')].copy(); q = q[q.counts.ne('')]
    # counts in q are strings like 'a/n v c/m'
    cc = q.counts.str.extract(r'(\d+)/(\d+) v (\d+)/(\d+)').astype(float); lr = [logrr(*z) for z in cc.values]
    q = q.assign(kind='responders', g=[z[0] for z in lr], v=[z[1] for z in lr], n=cc[1]+cc[3]); add('responders', k, 'main', q, 'RR'); s = cc.sum(); rows[-1].update(pct_clz=100*s[0]/s[1], pct_cmp=100*s[2]/s[3]); D.append(q)
Z = pd.DataFrame(rows); pd.concat(D, ignore_index=True).round(4).to_csv(H/'pool_trials.csv', index=False); Z.round(4).to_csv(H/'pooled.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 240, 'display.max_rows', 400, 'display.max_colwidth', 60)
    print(Z.drop(columns=['pred_lo', 'pred_hi']).round(2).fillna('').to_string(index=False))
    print(); print(pd.concat(D, ignore_index=True)[['kind','pool','trial','basis','g','v','n','status','counts','rob','validity']].round(2).to_string(index=False))
