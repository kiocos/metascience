"""youth_fluoxetine.py: 12 fluoxetine v placebo trials in depressed children and adolescents (data set of Plöderl 2026, OSF wux24), with its
standard deviations corrected (SD = SE x sqrt(n), see findings_checked.csv) and TADS taken from the 2025 RIAT reanalysis; plus YoDA-C as SMD"""
import glob, os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from pool import *
d = pd.read_excel(glob.glob(H + '/../../papers/10.1016--j.jclinepi.2025.112016/*_data_artifacts/*/fluoxetine.xlsx')[0])
for a in 'dc': d['sd_'+a] = np.where(d['se_'+a].notna(), d['se_'+a]*np.sqrt(d['n_'+a]), d['sd_'+a])
d['base'] = d.fluox_exp_or_comp
def rep(d, riat):
    d = d.copy(); t = d.study.eq('March_2004')
    if riat: d.loc[t, ['m_d', 'sd_d', 'n_d', 'm_c', 'sd_c', 'n_c']] = riat
    else: d.loc[t, ['sd_d', 'sd_c']] = [10.16, 10.5]     # printed SDs are of model-predicted scores; baseline SDs instead
    d['md'] = d.m_c - d.m_d; d['v'] = d.sd_d**2/d.n_d + d.sd_c**2/d.n_c
    s = [smd(r.m_c, r.sd_c, r.n_c, r.m_d, r.sd_d, r.n_d) for r in d.itertuples()]; d['g'], d['vg'] = zip(*s); return d
f = lambda m: f"{m['est']:.2f} ({m['lo']:.2f} to {m['hi']:.2f}), k={m['k']}, I2={m['i2']:.0f}%, prediction {m['pl']:.2f} to {m['ph']:.2f}, p={m['p']:.2g}"
if __name__ == '__main__':
    o = pd.read_csv(H + '/work/out_D.csv', dtype=str, keep_default_na=False); r = o[o.paper.eq('10.1177--09246479251337879')].iloc[0]
    print('RIAT row:', {k: r[k] for k in 'kind mean_flx sd_flx na_flx mean_pbo sd_pbo na_pbo sd_source p_printed effect_other notes'.split()})
    riat = [float(r[k]) for k in 'mean_flx sd_flx na_flx mean_pbo sd_pbo na_pbo'.split()] if r.mean_flx else None
    for lab, R in (('TADS as published', None), ('TADS from RIAT', riat)):
        x = rep(d, R); print('\n', lab, f"{int(x.n_d.sum())} fluoxetine, {int(x.n_c.sum())} placebo")
        if R is riat: print(x[['study', 'base', 'n_d', 'n_c', 'md', 'g', 'vg']].round(2).to_string())
        print(' CDRS-R points', f(meta(x.md, x.v))); print(' SMD', f(meta(x.g, x.vg)))
        for b in x.base.unique(): q = x[x.base.eq(b)]; print('  ', b, 'points', f(meta(q.md, q.v)))
        yo = smd(-13.7, 10.3, 77, -15.1, 10.0, 76); print(' SMD with YoDA-C added', f(meta(list(x.g)+[yo[0]], list(x.vg)+[yo[1]])))
