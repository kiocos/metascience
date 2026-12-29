"""analyse.py: merge work/out_*.csv and work/appraise_*.csv into trials.csv (one row per paper and outcome), then pool fluoxetine v placebo per condition
-> pooled.csv. Effects are standardised so that a positive number favours fluoxetine. Every manual choice is in the tables below."""
import glob, os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from pool import *
rd = lambda p: pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(f'{H}/work/{p}_?.csv'))], ignore_index=True)
D = rd('out')
# which statistic to use: 'm' means, 'r' responders turned into an SMD (ln OR x sqrt(3)/pi). Default: means when complete, else responders.
USE = {k: 'r' for k in ('Birmaher 2003', 'Beidel 2007', 'Black 1994', 'FBNC 1992', 'Goldstein 1995', 'Walsh 2000', 'Grilo 2005', 'Cohn 1989', 'Michelson 2001', 'Vanelle 1997',
       'Davidson 2004 fluoxetine v placebo', 'Davidson 2004 fluoxetine added to group CBT', 'Emslie 2002', 'Rabkin 1999', 'Arnold 2002')}
# replaced values: (g, variance) computed from the better numbers in the notes
MAN = {'Goff 1995': (*smd(-1.1, 1.9, 21, -1.6, 1.9, 20), 'change 1.6 v 1.1 points, endpoint SD (baselines differed)'),
       'Fisch 2003 (Hoosier Oncology Group)': (*smd(-.01, 5.37, 64, -.93, 5.7, 64), 'best change'),
       'Riddle 1992': (*smd(-5.4, 7.35, 6, -10.7, 5.87, 7), 'first period')}
SKIP = {'Blumenfield 1997': 'SD derived from p, group sizes doubtful', 'Kratochvil 2005': 'ADHD patients on atomoxetine', 'Mowla 2007': 'printed SDs contradict p'}
POOLS = {  # condition in the report: (conditions in the files, trials)
 'OCD': ['Geller 2001', 'Jenike 1997', 'Liebowitz 2002', 'Montgomery 1993', 'Riddle 1992', 'Tollefson 1994 (two trials pooled)'],
 'PTSD': ['Connor 1999', 'Hertzberg 2000', 'Martenyi 2007', 'Martenyi 2002 acute phase'],
 'Panic disorder': ['Michelson 1998 acute phase', 'Michelson 2001'],
 'Social anxiety, adults': ['Kobak 2002', 'Clark 2003', 'Davidson 2004 fluoxetine v placebo', 'Davidson 2004 fluoxetine added to group CBT'],
 'Childhood anxiety': ['Birmaher 2003', 'Beidel 2007', 'Black 1994'],
 'Bulimia': ['FBNC 1992', 'Goldstein 1995', 'Fichter 1991', 'Mitchell 2001', 'Walsh 2000', 'Goldbloom 1997'],
 'Binge eating disorder': ['Arnold 2002', 'Devlin 2005', 'Grilo 2005'],
 'Premenstrual dysphoria': ['Cohen 2002', 'Miner 2002', 'Steiner 1995', 'Menkes 1992', 'Su 1997'],
 'Autism, repetitive behaviour': ['Hollander 2005', 'Hollander 2012', 'Reddihough 2019 (FAB)', 'SOFIA (Herscu 2020)'],
 'Depression in physical illness': ['Lustman 2000', 'Strik 2000', 'Wiart 2000', 'Robinson 2000', 'Rabkin 1999', 'Rabkin 2004', 'Razavi 1996', 'Targ 1994', 'Fisch 2003 (Hoosier Oncology Group)', 'Choi-Kwon 2006', 'Fruehwald 2003', 'Petracca 2001'],
 'Depression with addiction': ['Cornelius 1997', 'Cornelius 2009', 'Cornelius 2010', 'Findling 2009', 'Petrakis 1998', 'Riggs 2007'],
 'Dysthymia, minor depression': ['Hellerstein 1993', 'Judd 2004', 'Vanelle 1997'],
 'Bipolar depression': ['Cohn 1989', 'Tohen 2003'],
 'Schizophrenia, negative symptoms (add-on)': ['Buchanan 1996', 'Goff 1995', 'Spina 1994'],
 'Alcohol, drinking': ['Cornelius 1997', 'Cornelius 2009', 'Kranzler 1995', 'Naranjo 1990', 'Gorelick 1992']}
FILECOND = {'Depression with addiction': 'depression with substance use', 'Alcohol, drinking': 'alcohol'}
num = lambda s: pd.to_numeric(s, errors='coerce')
def effect(r):
    if r.trial in SKIP: return np.nan, np.nan, 'not pooled: ' + SKIP[r.trial]
    if r.trial in MAN and 'alcohol' not in r.condition: return MAN[r.trial]
    v = {k: float(num(r[k])) if r[k] else np.nan for k in 'mean_flx sd_flx na_flx mean_pbo sd_pbo na_pbo resp_flx resp_n_flx resp_pbo resp_n_pbo'.split()}
    m = not any(np.isnan(v[k]) for k in ('mean_flx', 'sd_flx', 'na_flx', 'mean_pbo', 'sd_pbo', 'na_pbo')); p = not any(np.isnan(v[k]) for k in ('resp_flx', 'resp_n_flx', 'resp_pbo', 'resp_n_pbo'))
    if m and not (USE.get(r.trial) == 'r' and p):
        g, var = smd(v['mean_flx'], v['sd_flx'], v['na_flx'], v['mean_pbo'], v['sd_pbo'], v['na_pbo']); return (g if r['better'] == 'higher' else -g), var, 'means'
    if p:
        o, var = logor(v['resp_flx'], v['resp_n_flx'], v['resp_pbo'], v['resp_n_pbo']); c = np.sqrt(3)/np.pi; return o*c, var*c*c, 'responders'
    return np.nan, np.nan, 'no usable numbers'
D[['g', 'v', 'basis']] = [effect(r) for _, r in D.iterrows()]
ap = rd('appraise') if glob.glob(H + '/work/appraise_?.csv') else pd.DataFrame(columns=['paper', 'supported', 'validity'])
D['g'] = D.g.astype(float); D['v'] = D.v.astype(float)
T = D.merge(ap.drop(columns=['trial'], errors='ignore').drop_duplicates('paper'), on='paper', how='left').fillna({'supported': '', 'validity': ''})
T.to_csv(H + '/trials.csv', index=False)
f = lambda m: f"{m['est']:+.2f} ({m['lo']:+.2f} to {m['hi']:+.2f}) k={m['k']} I2={m['i2']:.0f}% pred {m['pl']:+.2f} to {m['ph']:+.2f} p={m['p']:.2g}"
out = []
for name, tr in POOLS.items():
    q = T[T.trial.isin(tr) & T.g.notna()]
    if name in FILECOND: q = q[q.condition.eq(FILECOND[name])]
    miss = set(tr) - set(q.trial)
    if miss: print('!! missing', name, miss)
    m = meta(q.g, q.v); n = num(q.n_flx).fillna(num(q.na_flx)).sum() + num(q.n_pbo).fillna(num(q.na_pbo)).sum()
    sub = q[q.validity.ne('not reliable')] if q.validity.ne('').any() else q
    m2 = meta(sub.g, sub.v) if len(sub) else None
    out.append(dict(condition=name, trials=m['k'], patients=int(n), g=m['est'], lo=m['lo'], hi=m['hi'], plain_lo=m['plo'], plain_hi=m['phi'], i2=m['i2'], p=m['p'], k_ok=len(sub), g_ok=m2 and m2['est'], lo_ok=m2 and m2['lo'], hi_ok=m2 and m2['hi']))
    if '-v' in sys.argv: print(f"\n{name}: n={int(n)}  {f(m)}" + (f"\n   without 'not reliable': {f(m2)}" if m2 and len(sub) < len(q) else '')); print(q.assign(se=np.sqrt(q.v))[['trial', 'g', 'se', 'basis', 'verdict', 'strength', 'supported', 'validity']].round(2).to_string(index=False))
R = T[T.condition.eq('relapse prevention depression') & T.resp_flx.ne('') & T.eligible.eq('yes')]; rr = [logrr(*map(float, (r.resp_flx, r.resp_n_flx, r.resp_pbo, r.resp_n_pbo))) for _, r in R.iterrows()]
S = T[T.trial.isin(['FOCUS 2019', 'EFFECTS 2020', 'AFFINITY 2020', 'FLAME 2011 (Chollet)'])]; rs = [logrr(*map(float, (r.resp_flx, r.resp_n_flx, r.resp_pbo, r.resp_n_pbo))) for _, r in S.iterrows()]
for lab, q, z in (('relapse prevention, RR of relapse', R, rr), ('new depression after stroke, RR', S, rs)):
    m = meta(*zip(*z)); print('\n', lab, {k: round(float(np.exp(m[k])), 2) for k in ('est', 'lo', 'hi')}, 'k', m['k'], 'I2', round(m['i2'])); a = q[['resp_flx', 'resp_n_flx', 'resp_pbo', 'resp_n_pbo']].astype(float).sum().astype(int).tolist(); print('  crude', a, f"{100*a[0]/a[1]:.1f}% v {100*a[2]/a[3]:.1f}%", list(q.trial))
pd.DataFrame(out).to_csv(H + '/pooled.csv', index=False)
