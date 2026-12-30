"""harms_pool.py: side effects (harms.csv) and body measures (measures.csv) from randomised trials -> harms_pooled.csv, measures_pooled.csv, harms_rows.csv
Risk ratios / mean differences, REML, Hartung-Knapp (plain interval for 2 or 3 trials). One trial counts once per side effect. Left out: secondary reports (unless the main report was not read), crossover trials,
trials where everyone had taken risperidone before being randomised (these overstate or hide harms). Usage: harms_pool.py [-v term]"""
import sys, re, numpy as np, pandas as pd, eff
from eff import meta, logrr
rd = lambda f: pd.read_csv(eff.H/f, dtype=str, keep_default_na=False)
I = rd('papers.csv').set_index('paper'); H = rd('harms.csv'); M = rd('measures.csv')
OKSEC = {'10.1016--j.clineuro.2005.03.013': 'Katz, De Deyn, Brodaty pooled'}   # De Deyn 2005: pooled report used in place of its trials when it gives the term
cross = {p for p in I.index if re.search('yes|cross', I.t_crossover[p].lower()) and not re.match(r'\s*no', I.t_crossover[p].lower())}
SAME = {'10.1016--j.pnpbp.2006.05.010': 'Alvarez 2006'}   # Ciudad 2006 and Alvarez 2006 are two reports of one Spanish trial (21 centres, 250 randomised); the numbers of Alvarez are kept
def key(t): return re.sub(r'\s*\(.*', '', t).strip().lower()[:28]
def clean(D):
    D = D[D.design.isin(['rct placebo', 'rct active', 'rct add-on', 'rct other']) & ~D.paper.isin(cross) & ~D.paper.isin(SAME)].copy(); D['tk'] = D.trial.map(key); D['fund'] = D.paper.map(I.funding); return D
H = clean(H); M = clean(M)
for c in ['n_ris', 'n_cmp', 'events_ris', 'events_cmp']: H[c] = pd.to_numeric(H[c], errors='coerce')
for c in ['mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp']: M[c] = pd.to_numeric(M[c], errors='coerce')
H = H.dropna(subset=['n_ris', 'n_cmp', 'events_ris', 'events_cmp']); H = H[(H.events_ris <= H.n_ris) & (H.events_cmp <= H.n_cmp)].drop_duplicates(['tk', 'comparator', 'term']); H.to_csv(eff.H/'harms_rows.csv', index=False)
SHORT = lambda D: D
def run(q, **k):
    q = q[(q.events_ris + q.events_cmp) > 0]
    if q.empty: return []
    m = meta(*zip(*[logrr(*x) for x in q[['events_ris', 'n_ris', 'events_cmp', 'n_cmp']].to_numpy(float)])); lo, hi = ('plo', 'phi') if m['k'] <= 3 else ('lo', 'hi'); a, n, c, d = q[['events_ris', 'n_ris', 'events_cmp', 'n_cmp']].sum(); rr = np.exp(m['est'])
    return [dict(**k, trials=m['k'], n_ris=int(n), n_cmp=int(d), ev_ris=int(a), ev_cmp=int(c), pct_ris=100*a/n, pct_cmp=100*c/d, rr=rr, lo=np.exp(m[lo]), hi=np.exp(m[hi]), i2=m['i2'], extra_per_100=100*c/d*(rr-1))]
rows = []
for c in ['placebo', 'haloperidol', 'olanzapine', 'quetiapine', 'aripiprazole', 'clozapine', 'amisulpride', 'paliperidone', 'ziprasidone', 'lurasidone', 'oral risperidone']:
    for term, q in H[H.comparator.eq(c)].groupby('term'):
        for who, f in (('all', q.term.ne('')), ('adults', q.population.eq('adults')), ('youth', q.population.eq('youth')), ('elderly', q.population.eq('elderly'))): rows += run(q[f], comparator=c, term=term, who=who)
T = pd.DataFrame(rows).round(3); T.to_csv(eff.H/'harms_pooled.csv', index=False)
rows = []
M = M[(M.sd_ris > 0) & (M.sd_cmp > 0) & (M.n_ris > 1) & (M.n_cmp > 1)].dropna(subset=['mean_ris', 'mean_cmp']); M['o'] = M.kind.ne('change'); M = M.sort_values('o', kind='stable').drop_duplicates(['tk', 'comparator', 'measure'])
M['d'] = M.mean_ris - M.mean_cmp; M['v'] = M.sd_ris**2/M.n_ris + M.sd_cmp**2/M.n_cmp; j = 1; M['sm'] = [eff.smd(*x)[0] for x in M[['mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp']].to_numpy(float)]; M['sv'] = [eff.smd(*x)[1] for x in M[['mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp']].to_numpy(float)]
for (c, me), q in M.groupby(['comparator', 'measure']):
    q = q[q.kind.eq('change')] if me in ('weight, kg', 'BMI', 'waist, cm') else q; sc = 'scale' in me
    for who, f in (('all', q.d.notna()), ('adults', q.population.eq('adults')), ('youth', q.population.eq('youth')), ('elderly', q.population.eq('elderly'))):
        z = q[f]
        if len(z): m = meta(z.sm if sc else z.d, z.sv if sc else z.v); few = m['k'] <= 3; rows.append(dict(comparator=c, measure=me, who=who, trials=m['k'], n=int(z.n_ris.sum()+z.n_cmp.sum()), diff=m['est'], lo=m['plo' if few else 'lo'], hi=m['phi' if few else 'hi'], i2=m['i2'], unit='SD' if sc else 'units', ris_mean=np.average(z.mean_ris, weights=z.n_ris), cmp_mean=np.average(z.mean_cmp, weights=z.n_cmp)))
B = pd.DataFrame(rows).round(3); B.to_csv(eff.H/'measures_pooled.csv', index=False); M.drop(columns=['o']).to_csv(eff.H/'measures_rows.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 230, 'display.max_rows', 900, 'display.max_colwidth', 50)
    if '-v' in sys.argv: t = sys.argv[-1]; print(H[H.term.eq(t)][['trial', 'comparator', 'population', 'events_ris', 'n_ris', 'events_cmp', 'n_cmp', 'note']].sort_values('comparator').to_string(index=False, max_colwidth=50)); q = M[M.measure.eq(t)]; print(q[['trial', 'comparator', 'population', 'kind', 'weeks', 'mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp', 'd', 'note']].sort_values('comparator').to_string(index=False, max_colwidth=40)); print(T[T.term.eq(t)].to_string(index=False)); print(B[B.measure.eq(t)].to_string(index=False))
    else:
        for c in ['placebo']:
            for w in ('all', 'youth', 'elderly'): x = T[T.comparator.eq(c) & T.who.eq(w) & T.trials.ge(2)]; print('\n', c, w); print(x.drop(columns=['comparator', 'who']).round(2).to_string(index=False))
        x = T[~T.comparator.eq('placebo') & T.who.eq('all') & T.trials.ge(3) & ((T.lo > 1) | (T.hi < 1) | T.term.isin(['left for any reason', 'left because of side effects', 'left because of no effect', 'death', 'weight gain of 7% or more', 'akathisia', 'antiparkinson medicine used']))]; print(x.drop(columns=['who']).round(2).to_string(index=False))
        print(B[B.trials.ge(2) & B.who.isin(['all', 'youth']) & B.comparator.isin(['placebo', 'haloperidol', 'olanzapine', 'quetiapine', 'aripiprazole', 'clozapine', 'paliperidone', 'amisulpride'])].round(2).to_string(index=False))
