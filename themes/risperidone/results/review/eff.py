"""eff.py: efficacy.csv -> one effect per row. g = Hedges g, positive = risperidone better; rr = responders."""
import pathlib, sys, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import smd, meta, logrr, logor
H = pathlib.Path(__file__).resolve().parent
def load(f='efficacy.csv'):
    E = pd.read_csv(H/f, dtype=str, keep_default_na=False); E['row'] = E.groupby('paper').cumcount()
    for c in ['mean_ris','sd_ris','n_ris','mean_cmp','sd_cmp','n_cmp','resp_ris','resp_n_ris','resp_cmp','resp_n_cmp']: E[c] = pd.to_numeric(E[c].replace('', np.nan), errors='coerce')
    g = []; 
    for r in E.itertuples():
        x = dict(g=np.nan, v=np.nan, lrr=np.nan, lv=np.nan, md=np.nan)
        if min(r.sd_ris, r.sd_cmp) > 0 and min(r.n_ris, r.n_cmp) > 1 and pd.notna(r.mean_ris) and pd.notna(r.mean_cmp):
            s = -1 if r.better == 'lower' else 1; a, x['v'] = smd(r.mean_ris, r.sd_ris, r.n_ris, r.mean_cmp, r.sd_cmp, r.n_cmp); x['g'] = s*a; x['md'] = s*(r.mean_ris - r.mean_cmp)
        if min(r.resp_n_ris, r.resp_n_cmp) > 0 and pd.notna(r.resp_ris) and pd.notna(r.resp_cmp): x['lrr'], x['lv'] = logrr(r.resp_ris, r.resp_n_ris, r.resp_cmp, r.resp_n_cmp)
        g.append(x)
    return pd.concat([E, pd.DataFrame(g)], axis=1)
