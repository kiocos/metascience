"""pools_harms.py (PRELIMINARY, superseded by harms_pool.py, which also excludes crossover and non-randomised rows): exploratory pooling of harms.csv."""
import pathlib, sys, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import meta, logrr
H = pathlib.Path(__file__).resolve().parent
D = pd.read_csv(H/'harms.csv', dtype=str, keep_default_na=False)
for c in ['events_clz','n_clz','events_cmp','n_cmp']: D[c] = pd.to_numeric(D[c].replace('', np.nan), errors='coerce')
D = D[D.comparator.eq('placebo') & D[['events_clz','n_clz','events_cmp','n_cmp']].notna().all(axis=1)].copy()
rows = []
for r in D.itertuples():
    if r.n_clz <= 0 or r.n_cmp <= 0: continue
    est, var = logrr(r.events_clz, r.n_clz, r.events_cmp, r.n_cmp)
    rows.append(dict(term=r.term, population=r.population, trial=r.trial, paper=r.paper, est=est, var=var, events_clz=r.events_clz, n_clz=r.n_clz, events_cmp=r.events_cmp, n_cmp=r.n_cmp))
R = pd.DataFrame(rows); R.to_csv(H/'harms_rows_computed.csv', index=False)
out = []
for term, z in R.groupby('term'):
    if len(z) < 2: continue
    m = meta(z['est'], z['var']); few = m['k'] <= 3
    out.append(dict(term=term, k=m['k'], n=int(z.n_clz.sum()+z.n_cmp.sum()), rr=np.exp(m['est']), lo=np.exp(m['plo'] if few else m['lo']), hi=np.exp(m['phi'] if few else m['hi']), i2=m['i2'], trials='; '.join(z.trial.unique())))
Z = pd.DataFrame(out).sort_values('k', ascending=False)
Z.to_csv(H/'harms_pooled_prelim.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 240, 'display.max_rows', 200, 'display.max_colwidth', 100)
    print(Z.round(2).to_string(index=False))
