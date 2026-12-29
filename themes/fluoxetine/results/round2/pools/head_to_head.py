"""head_to_head.py: fluoxetine against each other antidepressant, adults with acute depression, from the open data of Cipriani 2018 (published and unpublished trials) -> head_to_head.csv"""
import os, sys, pathlib, warnings, numpy as np, pandas as pd; warnings.filterwarnings('ignore')
H = pathlib.Path(__file__).resolve().parent; E = H.parents[1]/'efficacy'; sys.path.insert(0, str(E)); from pool import *
x = pd.read_excel(E/'../../../antidepressants-anxiety/papers/10.1016--s0140-6736(17)32802-7/10.1016--s0140-6736(17)32802-7_data_artifacts/10.17632_83rthbp8ys.2/Cipriani_et_al_GRISELDA_Lancet_2018_Open_data.xlsx', header=None, skiprows=3)
x.columns = 'study year drug n resp resp_imp rem rem_imp n_ci rdef remdef drop drop_se scale base weeks n_eff mean sd'.split()
for c in 'n resp rem drop drop_se'.split(): x[c] = pd.to_numeric(x[c], errors='coerce')
x['drug'] = x.drug.astype(str).str.lower().str.strip(); g = x.groupby(['study', 'drug'])[['n', 'resp', 'rem', 'drop', 'drop_se']].agg(lambda s: s.sum() if s.notna().all() else np.nan).reset_index()
F = g[g.drug.eq('fluoxetine')].set_index('study'); out = []; allr = {c: [] for c in ('resp', 'drop', 'drop_se')}
old = {'amitriptyline', 'clomipramine', 'nortriptyline', 'desipramine', 'imipramine', 'doxepin', 'maprotiline', 'trimipramine'}
for d in sorted(set(g.drug) - {'fluoxetine', 'placebo', 'nan'}):
    o = g[g.drug.eq(d) & g.study.isin(F.index)].set_index('study')
    if o.empty: continue
    r = dict(drug=d)
    for c in ('resp', 'drop', 'drop_se'):
        L = [(F.loc[s, c], F.loc[s, 'n'], o.loc[s, c], o.loc[s, 'n']) for s in o.index if pd.notna([F.loc[s, c], F.loc[s, 'n'], o.loc[s, c], o.loc[s, 'n']]).all()]
        if not L: continue
        m = meta(*zip(*[logor(*l) for l in L])); a = np.sum(L, 0)
        r |= {f'{c}_k': m['k'], f'{c}_n': int(a[1]+a[3]), f'{c}_flx': f'{100*a[0]/a[1]:.0f}%', f'{c}_other': f'{100*a[2]/a[3]:.0f}%', f'{c}_or': round(np.exp(m['est']), 2), f'{c}_lo': round(np.exp(m['lo' if m['k'] > 3 else 'plo']), 2), f'{c}_hi': round(np.exp(m['hi' if m['k'] > 3 else 'phi']), 2), f'{c}_i2': round(m['i2'] if m['k'] > 1 else 0)}
    out.append(r)
R = pd.DataFrame(out).sort_values('resp_n', ascending=False); R.to_csv(H/'head_to_head.csv', index=False)
if __name__ == '__main__': pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40); print(R.to_string(index=False))
