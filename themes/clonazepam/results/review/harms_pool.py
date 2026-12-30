"""harms_pool.py: side effects from randomised trials (harms.csv) against placebo -> harms_pooled.csv.
Risk ratios, REML, Hartung-Knapp (plain interval for 2 or 3 trials). One trial counts once per side effect.
Left out: secondary reports, crossover trials, and studies that were not randomised trials (pharmacology, other).
Usage: harms_pool.py [-v term]"""
import re, sys, numpy as np, pandas as pd
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import meta, logrr
H = __import__('pathlib').Path(__file__).resolve().parent
rd = lambda f: pd.read_csv(H/f, dtype=str, keep_default_na=False)
I = rd('papers.csv').set_index('paper'); D = rd('harms.csv')
def key(t): return re.sub(r'\s*\(.*', '', t).strip().lower()[:28]
cross = set(I.index[I.t_crossover.str.contains('yes', case=False)]) if 't_crossover' in I else set()
D = D[D.design.isin(['rct placebo', 'rct active', 'rct add-on', 'rct other']) & ~D.paper.isin(cross)].copy()
D['tk'] = D.trial.map(key); D['cross'] = D.paper.map(I.t_crossover)
for c in ['events_clz', 'n_clz', 'events_cmp', 'n_cmp']: D[c] = pd.to_numeric(D[c], errors='coerce')
D = D.dropna(subset=['events_clz', 'n_clz', 'events_cmp', 'n_cmp']); D = D[(D.events_clz <= D.n_clz) & (D.events_cmp <= D.n_cmp)]
D = D.drop_duplicates(['tk', 'comparator', 'term']).copy(); D.to_csv(H/'harms_rows.csv', index=False)
rows = []
for comp in ['placebo', 'paroxetine', 'lorazepam', 'melatonin', 'clobazam', 'alprazolam', 'cognitive-behavioural therapy', 'phenobarbital (active placebo)']:
    for term, q in D[D.comparator.eq(comp)].groupby('term'):
        q = q[(q.events_clz + q.events_cmp) > 0]
        if q.empty: continue
        for who, f in (('all', q.term.ne('')), ('adults', q.population.eq('adults')), ('youth', q.population.eq('youth')), ('elderly', q.population.eq('elderly')), ('healthy volunteers', q.population.eq('healthy volunteers'))):
            z = q[f]
            if z.empty: continue
            m = meta(*zip(*[logrr(*x) for x in z[['events_clz', 'n_clz', 'events_cmp', 'n_cmp']].to_numpy(float)])); lo, hi = ('plo', 'phi') if m['k'] <= 3 else ('lo', 'hi'); a, n, c, d = z[['events_clz', 'n_clz', 'events_cmp', 'n_cmp']].sum(); rr = np.exp(m['est'])
            rows.append(dict(comparator=comp, term=term, who=who, trials=m['k'], n_clz=int(n), n_cmp=int(d), ev_clz=int(a), ev_cmp=int(c), pct_clz=100*a/n, pct_cmp=100*c/d, rr=rr, lo=np.exp(m[lo]), hi=np.exp(m[hi]), i2=m['i2'], extra_per_100=100*c/d*(rr-1), trials_list='; '.join(z.trial.unique())))
T = pd.DataFrame(rows).round(3); T.to_csv(H/'harms_pooled.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 250, 'display.max_rows', 900, 'display.max_colwidth', 60)
    if '-v' in sys.argv:
        t = sys.argv[-1]; print(D[D.term.eq(t)][['trial', 'comparator', 'population', 'events_clz', 'n_clz', 'events_cmp', 'n_cmp', 'note']].sort_values('comparator').to_string(index=False, max_colwidth=50)); print(T[T.term.eq(t)].round(2).to_string(index=False))
    else:
        print(T[(T.comparator.eq('placebo')) & (T.who.isin(['all', 'adults', 'youth', 'elderly'])) & (T.trials >= 2)].drop(columns=['trials_list']).round(2).to_string(index=False))
