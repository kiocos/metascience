"""life_pool.py: quality of life and functioning v placebo (life.csv) -> life_pooled.csv. Positive = better on risperidone. One result per trial and rater: overall scale first."""
import numpy as np, pandas as pd, eff
from eff import smd, meta
L = pd.read_csv(eff.H/'life.csv', dtype=str, keep_default_na=False); K = ['mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp']; L[K] = L[K].apply(pd.to_numeric, errors='coerce')
pick = {'patients or parents': [('10.1001--jama.2011.1080', 'SF-36V mental'), ('10.1001--jamapsychiatry.2013.1932', 'QLESQ'), ('10.1016--j.ajp.2011.12.001', 'Social Adjustment'), ('10.1016--j.jad.2008.10.005', 'Sheehan'), ('10.7326--0003-4819-147-9-200711060-00003', 'Q-LES-Q'), ('10.1136--bmjopen-2019-036300', 'EQ-5D'), ('10.1176--appi.ajp.2008.07111779', 'Alzheimer Disease Related')],
 'clinicians': [('10.1016--j.ajp.2011.12.001', 'Global Assessment'), ('10.1016--j.euroneuro.2004.06.003', 'Global Assessment'), ('10.1089--cap.2008.0144', 'CGAS'), ('10.1097--00004714-200202000-00006', 'Global Assessment'), ('10.1176--appi.ajp.161.6.1057', 'Global Assessment'), ('10.1176--appi.ajp.163.3.402', "Children's Global"), ('10.1177--08830738060210060801', "Children's Global")]}
rows, T = [], []
def two(m1, s1, n1, m2, s2, n2): n = n1 + n2; m = (m1*n1 + m2*n2)/n; return m, (((n1-1)*s1**2 + (n2-1)*s2**2 + n1*(m1-m)**2 + n2*(m2-m)**2)/(n-1))**.5, n
# Three schizophrenia trials that need a sum first. Nasser 2016: 120 and 90 mg joined. RISE: monthly and two-monthly joined, SD from the printed SE with 183, 179 and 181 people.
# Litman 2023 (PRISMA-3): only means, rounded intervals and p are printed; the effect for the patients' scale comes from p = .0771, the clinicians' scale from the intervals.
nas = two(8.184, 17.54, 114, 5.156, 18.47, 111) + (3.295, 18.31, 112)
rise = two(4.15, 1.03*183**.5, 183, 3.28, 1.06*179**.5, 179) + (-1.75, 1.07*181**.5, 181)
extra = [('patients or parents', 'Nasser 2016 RBP-7000 (NCT02109562)', 'schizophrenia', 'EQ-5D-5L VAS', *smd(*nas), 337), ('patients or parents', 'RISE (Kane 2024)', 'schizophrenia, stopping trial', 'SQLS', *smd(*rise), 543),
 ('patients or parents', 'Correll 2020 PRISMA-3 (Litman 2023)', 'schizophrenia', 'SWN-20', 1.768*(1/288 + 1/145)**.5, 1/288 + 1/145, 433), ('clinicians', 'Correll 2020 PRISMA-3 (Litman 2023)', 'schizophrenia', 'PSP', *smd(10.7, .765*288**.5, 288, 4.8, 1.02*145**.5, 145), 433)]
T += [dict(zip(['rater', 'trial', 'condition', 'instrument', 'g', 'v', 'n'], x)) for x in extra]
for who, P in pick.items():
    for p, s in P:
        r = L[L.paper.eq(p) & L.comparator.eq('placebo') & L.instrument.str.startswith(s)].iloc[0]; g, v = smd(*[r[k] for k in K]); T.append(dict(rater=who, trial=r.trial, condition=r.condition, instrument=r.instrument, g=-g if r.better == 'lower' else g, v=v, n=r.n_ris+r.n_cmp))
T = pd.DataFrame(T); T.round(3).to_csv(eff.H/'life_trials.csv', index=False)
for who, q in T.groupby('rater'): m = meta(q.g, q.v); rows.append(dict(rater=who, k=m['k'], n=int(q.n.sum()), g=m['est'], lo=m['lo'], hi=m['hi'], i2=m['i2']))
pd.DataFrame(rows).round(3).to_csv(eff.H/'life_pooled.csv', index=False); print(T.round(2).to_string()); print(pd.DataFrame(rows).round(2).to_string())
q = T[T.rater.eq('patients or parents')]
for name, d in {'schizophrenia only': q[q.condition.str.startswith('schizo')], 'without the stopping trial': q[~q.trial.str.startswith('RISE')]}.items(): m = meta(d.g, d.v); print(name, m['k'], int(d.n.sum()), round(m['est'], 2), round(m['lo'], 2), round(m['hi'], 2), round(m['i2']))
