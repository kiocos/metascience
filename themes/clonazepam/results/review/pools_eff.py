"""pools_eff.py (PRELIMINARY, superseded by pools.py): exploratory uncurated pooling from efficacy.csv. Kept only for the working history."""
One row per trial is used for means (Hedges g, positive = clonazepam better) where means and SDs are complete;
otherwise responder counts give a log risk ratio (negative = clonazepam better, reported as RR). Not final: manual choices needed."""
import pathlib, sys, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import smd, meta, logrr, logor
H = pathlib.Path(__file__).resolve().parent
E = pd.read_csv(H/'efficacy.csv', dtype=str, keep_default_na=False)
num = lambda x: pd.to_numeric(x.replace('', np.nan), errors='coerce')
for c in ['mean_clz','sd_clz','n_clz','mean_cmp','sd_cmp','n_cmp','resp_clz','resp_n_clz','resp_cmp','resp_n_cmp','dose_mg','weeks']:
    E[c] = num(E[c])
q = E[E.comparator.eq('placebo') & E.validity.ne('') & ~E.design.eq('secondary report')].copy()
rows = []
for r in q.itertuples():
    means = all(pd.notna(getattr(r, c)) for c in ['mean_clz','sd_clz','n_clz','mean_cmp','sd_cmp','n_cmp']) and r.sd_clz > 0 and r.sd_cmp > 0 and r.n_clz > 0 and r.n_cmp > 0
    resp = all(pd.notna(getattr(r, c)) for c in ['resp_clz','resp_n_clz','resp_cmp','resp_n_cmp']) and r.resp_n_clz > 0 and r.resp_n_cmp > 0
    if means:
        g, v = smd(r.mean_clz, r.sd_clz, r.n_clz, r.mean_cmp, r.sd_cmp, r.n_cmp)
        if r.better == 'lower': g = -g
        rows.append(dict(pool=r.condition, trial=r.trial, paper=r.paper, kind='means', est=g, var=v, n=r.n_clz+r.n_cmp, verdict=r.verdict, outcome=r.outcome, analysis=r.analysis, note=r.note))
    elif resp:
        g, v = logrr(r.resp_clz, r.resp_n_clz, r.resp_cmp, r.resp_n_cmp)
        rows.append(dict(pool=r.condition, trial=r.trial, paper=r.paper, kind='responders', est=g, var=v, n=r.resp_n_clz+r.resp_n_cmp, verdict=r.verdict, outcome=r.outcome, analysis=r.analysis, note=r.note))
D = pd.DataFrame(rows)
D.to_csv(H/'efficacy_rows_computed.csv', index=False)
out = []
for pool, z in D.groupby('pool'):
    if len(z) < 1: continue
    m = meta(z['est'], z['var']); few = m['k'] <= 3
    out.append(dict(pool=pool, kind='; '.join(sorted(z.kind.unique())), k=m['k'], trials='; '.join(z.trial), n=int(z.n.sum()), est=m['est'], lo=m['plo'] if few else m['lo'], hi=m['phi'] if few else m['hi'], i2=m['i2']))
Z = pd.DataFrame(out).sort_values('k', ascending=False)
Z.to_csv(H/'efficacy_pooled_prelim.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 240, 'display.max_rows', 200, 'display.max_colwidth', 80)
    print(D.round(3).to_string(index=False)); print('\nPOOLED\n', Z.round(2).to_string(index=False))
