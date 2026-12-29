"""cipriani_fluoxetine.py: every fluoxetine v placebo trial in the open data of Cipriani 2018 (published and unpublished, adults, acute depression),
arms of the same drug combined, pooled for response, mean score and dropouts -> cipriani_fluoxetine.csv"""
import os, re, sys, warnings, numpy as np, pandas as pd; warnings.filterwarnings('ignore')
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from pool import *
P = H + '/../../../antidepressants-anxiety/papers/10.1016--s0140-6736(17)32802-7/10.1016--s0140-6736(17)32802-7_data_artifacts/10.17632_83rthbp8ys.2/Cipriani_et_al_GRISELDA_Lancet_2018_Open_data.xlsx'
x = pd.read_excel(P, header=None, skiprows=3)
x.columns = 'study year drug n resp resp_imp rem rem_imp n_ci rdef remdef drop drop_se scale base weeks n_eff mean sd'.split()
for c in 'n resp rem n_ci drop drop_se base n_eff mean sd'.split(): x[c] = pd.to_numeric(x[c], errors='coerce')
x['drug'] = x.drug.astype(str).str.lower().str.strip(); x['study'] = x.study.astype(str).str.strip()
both = set(x[x.drug.eq('fluoxetine')].study) & set(x[x.drug.eq('placebo')].study); rows = []
for s in sorted(both):
    r = dict(study=s, year=x[x.study.eq(s)].year.iloc[0])
    for d, t in (('fluoxetine', 'f'), ('placebo', 'p')):
        a = x[x.study.eq(s) & x.drug.eq(d)]; r[t+'_arms'] = len(a)
        for c in 'n resp rem n_ci drop drop_se'.split(): r[t+'_'+c] = a[c].sum() if a[c].notna().all() else np.nan
        b = a.dropna(subset=['n_eff', 'mean', 'sd'])
        if len(b) == len(a) and len(b):
            N = b.n_eff.sum(); M = (b.n_eff*b['mean']).sum()/N; V = (((b.n_eff-1)*b.sd**2).sum() + (b.n_eff*(b['mean']-M)**2).sum())/(N-1)
            r[t+'_neff'], r[t+'_mean'], r[t+'_sd'] = N, M, V**.5
        r['scale'] = str(a.scale.iloc[0]); r['base'] = a.base.mean() if t == 'f' else r['base']
    rows.append(r)
d = pd.DataFrame(rows); d.to_csv(H + '/cipriani_fluoxetine.csv', index=False)
f = lambda m, g=lambda z: z: f"{g(m['est']):.2f} ({g(m['lo']):.2f} to {g(m['hi']):.2f}), k={m['k']}, I2={m['i2']:.0f}%, prediction {g(m['pl']):.2f} to {g(m['ph']):.2f}, p={m['p']:.1g}"
if __name__ == '__main__':
    print(len(d), 'trials;', int(d.f_n.sum()), 'fluoxetine,', int(d.p_n.sum()), 'placebo'); pd.set_option('display.width', 250)
    print(d[['study','year','f_n','f_resp','p_n','p_resp','scale','base','f_neff','f_mean','f_sd','p_neff','p_mean','p_sd','f_drop','p_drop']].to_string())
    for lab, c in (('response', 'resp'), ('remission', 'rem'), ('dropout, any reason', 'drop'), ('dropout, side effects', 'drop_se')):
        q = d.dropna(subset=['f_'+c, 'p_'+c]); R = [logrr(a, n, b, m) for a, n, b, m in zip(q['f_'+c], q.f_n, q['p_'+c], q.p_n)]; O = [logor(a, n, b, m) for a, n, b, m in zip(q['f_'+c], q.f_n, q['p_'+c], q.p_n)]
        print(f"\n{lab}: {q['f_'+c].sum():.0f}/{q.f_n.sum():.0f} ({100*q['f_'+c].sum()/q.f_n.sum():.0f}%) v {q['p_'+c].sum():.0f}/{q.p_n.sum():.0f} ({100*q['p_'+c].sum()/q.p_n.sum():.0f}%)\n  RR", f(meta(*zip(*R)), np.exp), '\n  OR', f(meta(*zip(*O)), np.exp), '\n  Egger (OR)', 'b=%.2f p=%.2f' % egger(*zip(*O)))
    q = d.dropna(subset=['f_mean', 'p_mean']); S = [smd(r.p_mean, r.p_sd, r.p_neff, r.f_mean, r.f_sd, r.f_neff) for r in q.itertuples()]
    print('\nscore, SMD (positive favours fluoxetine)', f(meta(*zip(*S))), 'Egger b=%.2f p=%.2f' % egger(*zip(*S)))
    h = q[q.scale.str.contains('17|21', regex=True) & q.scale.str.contains('HAM', case=False)]; print('HAM-D points', f(meta(h.p_mean-h.f_mean, h.f_sd**2/h.f_neff + h.p_sd**2/h.p_neff)))
