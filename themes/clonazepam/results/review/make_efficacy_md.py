"""make_efficacy_md.py: write EFFICACY.md from efficacy.csv with crude effect sizes (Hedges g for means; risk ratio for responders).
Not a substitute for the protocol-driven analysis: crossover rows are shown as if unpaired, and rows with missing numbers are labelled."""
import pathlib, sys, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import smd, logrr
H = pathlib.Path(__file__).resolve().parent; T = H.parents[1]
E = pd.read_csv(H/'efficacy.csv', dtype=str, keep_default_na=False)
num = lambda x: pd.to_numeric(x.replace('', np.nan), errors='coerce')
for c in ['mean_clz','sd_clz','n_clz','mean_cmp','sd_cmp','n_cmp','resp_clz','resp_n_clz','resp_cmp','resp_n_cmp']:
    E[c] = num(E[c])
def eff(r):
    if all(pd.notna(getattr(r,c)) for c in ['mean_clz','sd_clz','n_clz','mean_cmp','sd_cmp','n_cmp']) and r.sd_clz>0 and r.sd_cmp>0 and r.n_clz>0 and r.n_cmp>0:
        g, v = smd(r.mean_clz, r.sd_clz, r.n_clz, r.mean_cmp, r.sd_cmp, r.n_cmp)
        if r.better == 'lower': g = -g
        se = v**.5
        return f'g {g:.2f} ({g-1.96*se:.2f} to {g+1.96*se:.2f})'
    if all(pd.notna(getattr(r,c)) for c in ['resp_clz','resp_n_clz','resp_cmp','resp_n_cmp']) and r.resp_n_clz>0 and r.resp_n_cmp>0:
        g, v = logrr(r.resp_clz, r.resp_n_clz, r.resp_cmp, r.resp_n_cmp); se=v**.5
        return f'RR {np.exp(g):.2f} ({np.exp(g-1.96*se):.2f} to {np.exp(g+1.96*se):.2f})'
    return 'no usable numbers'
def clean(s): return str(s).replace('|','/').replace('\n',' ').strip()
def row(r):
    return f"| {clean(r.condition)} | {clean(r.trial)} | {clean(r.design)} | {clean(r.comparator)} | {clean(r.outcome)} | {eff(r)} | {clean(r.verdict)} | {clean(r.note)[:220]} |"
q = E[(E.about.eq('yes')) & E.validity.ne('')].copy()
placebo = q[q.comparator.eq('placebo')].sort_values(['condition','year' if 'year' in q else 'trial','trial'])
other = q[~q.comparator.eq('placebo')].sort_values(['condition','comparator','trial'])
out = ['# Clonazepam: extracted efficacy results by trial', '',
'> Companion to `REPORT.md`. Generated from `results/review/efficacy.csv`. Extraction and ratings by an AI model; **no person has checked the numbers against the papers**.',
'', 'Effect sizes below are **crude descriptive calculations**: Hedges g for rows with means and SDs (positive = clonazepam better, after flipping signs so higher is always better), or a risk ratio for responder counts. Crossover studies are treated as if the groups were independent, so their intervals are only indicative. The pooled averages (second round) are in the first section; the rows are not pooled indiscriminately because comparators, doses, outcomes and designs differ, and several rows are repeated reports of the same patients. See `REPORT.md` and the notes in each row.', '']
try:
    Z = pd.read_csv(H/'pooled.csv'); G = pd.read_csv(H/'grade/grade.csv').set_index('id')
    out += ['## Pooled averages (second round)', '', 'From `pools.py` (random effects, REML; plain 95% interval for 2 or 3 trials). Positive g = clonazepam better; risk ratios above 1 favour clonazepam. Certainty is in `grade/GRADE.md`.', '', '| Outcome | Test | k | People | Estimate (95% CI) | I2 | Certainty (any / matters) | Verdict |', '|---|---|---|---|---|---|---|---|']
    G2 = G.set_index('pool'); MAP = {'Social anxiety, response': 'Social anxiety', 'Burning mouth, response': 'Burning mouth'}
    def gr(pool): return G2.loc[MAP[pool]] if pool in MAP else (G2.loc[pool] if pool in G2.index else None)
    for r in Z[Z.test.eq('main')].itertuples():
        g = gr(r.pool)
        cert = f'{g.certainty_any} / {g.certainty_matters}' if g is not None else 'not rated'
        est = f'g {r.est:.2f} ({r.lo:.2f} to {r.hi:.2f})' if r.scale == 'g' else f'RR {r.est:.2f} ({r.lo:.2f} to {r.hi:.2f})'
        out.append(f'| {r.pool} | {r.kind} | {r.k} | {r.n} | {est} | {r.i2:.0f} | {cert} | {"" if g is None else g.verdict} |')
    out += ['']
except Exception as e:
    out += [f'(pooled table not available: {e})', '']
out += ['## Placebo-controlled or placebo-augmentation rows', '',
'| Condition | Trial | Design | Comparator | Outcome | Crude effect (95% CI) | Verdict | Note |', '|---|---|---|---|---|---|---|---|']
out += [row(r) for r in placebo.itertuples()]
out += ['', '## Rows with another comparator (active drug, therapy or no added drug)', '',
'| Condition | Trial | Design | Comparator | Outcome | Crude effect (95% CI) | Verdict | Note |', '|---|---|---|---|---|---|---|---|']
out += [row(r) for r in other.itertuples()]
(H/'EFFICACY.md').write_text('\n'.join(out)+'\n')
print(len(placebo), 'placebo rows;', len(other), 'other rows ->', H/'EFFICACY.md')
