"""sensitivity.py: do the placebo trials that EFFICACY.md missed change its results? Only trials with printed counts can be added."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../efficacy'); from pool import *
T = pd.read_csv(H + '/../efficacy/trials.csv'); src = open(H + '/../efficacy/analyse.py').read(); P = eval(src[src.index('POOLS = {')+8:src.index('FILECOND')].split('\n', 1)[0].split('#')[0] + '\n' + src[src.index('POOLS = {')+8:src.index('FILECOND')].split('\n', 1)[1]); c = np.sqrt(3)/np.pi
def r2(a, n, b, m): o, v = logor(a, n, b, m); return o*c, v*c*c
sh = lambda m: f"{m['est']:.2f} ({m['lo']:.2f} to {m['hi']:.2f}), k={m['k']}, I2={m['i2']:.0f}%"
ADD = {'Premenstrual dysphoria': {'Stone 1991 (9/10 v 2/10)': r2(9, 10, 2, 10), 'PMID 2274633 (8/9 v 1/6)': r2(8, 9, 1, 6)}, 'PTSD': {'van der Kolk 2007 (-0.04, n 52, from Hoskins 2021)': (-.04, 4/52)}, 'Schizophrenia, negative symptoms (add-on)': {}}
for k, new in ADD.items():
    if not new: continue
    q = T[T.trial.isin(P[k]) & T.g.notna()]; print(k, '| before', sh(meta(q.g, q.v)), '| after', sh(meta([*q.g, *[x[0] for x in new.values()]], [*q.v, *[x[1] for x in new.values()]])), '| added', list(new))
R = T[T.condition.eq('relapse prevention depression') & T.resp_flx.notna() & T.eligible.eq('yes')]; rr = [logrr(*x) for x in R[['resp_flx', 'resp_n_flx', 'resp_pbo', 'resp_n_pbo']].astype(float).to_numpy()]; e = lambda m: f"{np.exp(m['est']):.2f} ({np.exp(m['lo']):.2f} to {np.exp(m['hi']):.2f}), k={m['k']}, I2={m['i2']:.0f}%"
print('Relapse, RR | before', e(meta(*zip(*rr))), '| after', e(meta(*zip(*(rr + [logrr(49, 189, 61, 122)])))), '| added Schmidt 2000, 20 mg daily (49/189 v 61/122, counts from Hansen 2008)')
# without the papers rated not reliable: side effects (mental illness, all ages) and efficacy (the k_ok columns of ../efficacy/pooled.csv)
A = pd.read_csv(H + '/all_papers.csv', dtype=str, keep_default_na=False); bad = set(A[A.validity.eq('not reliable')].paper)
h = pd.read_csv(H + '/harms.csv', dtype=str, keep_default_na=False); h = h[h.use.eq('pooled') & h.group.eq('mental illness')].drop_duplicates(['trial', 'paper', 'term']); C = ['events_flx', 'n_flx', 'events_cmp', 'n_cmp']; h[C] = h[C].apply(pd.to_numeric)
print('\nSide effects, RR: all | without papers rated not reliable')
for t in ['nausea', 'insomnia', 'somnolence', 'fatigue', 'decreased appetite', 'tremor', 'sweating', 'diarrhoea', 'low libido', 'sexual dysfunction', 'anxiety', 'dyspepsia', 'any side effect', 'left because of side effects', 'left for any reason', 'left because of no effect']:
    q = h[h.term.eq(t) & (h.events_flx + h.events_cmp > 0)]; print(f'{t:30}', *(e(meta(*zip(*[logrr(*x) for x in z[C].to_numpy()]))) for z in (q, q[~q.paper.isin(bad)])), sep=' | ')
print('\nEfficacy: all | without papers rated not reliable')
for r in pd.read_csv(H + '/../efficacy/pooled.csv').itertuples(): print(f'{r.condition:42} {r.g:.2f}, k={r.trials} | {r.g_ok:.2f} ({r.lo_ok:.2f} to {r.hi_ok:.2f}), k={r.k_ok}')
l = pd.read_csv(H + '/life.csv', dtype=str, keep_default_na=False); b2 = {t for t, p in zip(l.trial, l.paper) if p in bad}; lt = pd.read_csv(H + '/life_trials.csv'); drop = [t for t in lt.trial if any(t.split(' (')[0].split(',')[0] == b.split(' (')[0].split(',')[0] for b in b2)]
for w in ('self', 'clinician'): q = lt[lt.rated_by.eq(w) & lt.selective.eq(0)]; z = q[~q.trial.isin(drop)]; print('Quality of life,', w, sh(meta(q.g, q.se**2)), '|', sh(meta(z.g, z.se**2)), '| dropped', sorted(set(q.trial) - set(z.trial)))
