"""compare.py: first reading v blind second reading -> compare.csv; prints every disagreement"""
import json, glob, pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path.insert(0, str(R)); import eff
from eff import smd, logrr
E = eff.load(); E['key'] = E.paper + '#' + E.row.astype(str); E = E.set_index('key'); D = pd.read_csv(R/'pool_trials.csv', dtype=str, keep_default_na=False)
O = {}
for f in sorted(glob.glob(str(H/'out_*.json'))):
    for x in json.load(open(f)): O[x['id']] = x
T = [t for f in sorted(glob.glob(str(H/'task_*.json'))) for t in json.load(open(f))]; print(len(T), 'tasks', len([t for t in T if t['id'] not in O]), 'missing')
n = lambda x: np.nan if x is None or x == '' else float(x); rows, hr = [], []
HH = pd.read_csv(R/'harms_rows.csv', dtype=str, keep_default_na=False); MM = pd.read_csv(R/'measures_rows.csv', dtype=str, keep_default_na=False)
for t in T:
    x = O[t['id']]; e = E.loc[t['id']]; b = set(D[D.key.eq(t['id'])].basis); r = dict(id=t['id'], trial=t['trial'][:26], cmp=e.comparator, basis='/'.join(sorted(b)), same=x.get('same_as_task'), g1=e.g, g2=np.nan, rr1=e.lrr, rr2=np.nan, note=str(x.get('note') or ''))
    m = [n(x.get(k)) for k in ('mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp')]
    if all(np.isfinite(m)) and m[1] > 0 and m[4] > 0: r['g2'] = smd(*m)[0]*(-1 if x.get('better') == 'lower' else 1)
    c = [n(x.get(k)) for k in ('resp_ris', 'resp_n_ris', 'resp_cmp', 'resp_n_cmp')]
    if all(np.isfinite(c)) and c[1] > 0 and c[3] > 0: r['rr2'] = logrr(*c)[0]
    r['first'] = f'{e.mean_ris}({e.sd_ris:.2f}){e.n_ris:.0f} v {e.mean_cmp}({e.sd_cmp:.2f}){e.n_cmp:.0f} | {e.resp_ris}/{e.resp_n_ris} v {e.resp_cmp}/{e.resp_n_cmp}'; r['second'] = '{}({}){} v {}({}){} | {}/{} v {}/{}'.format(*[x.get(k) for k in ('mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp', 'resp_ris', 'resp_n_ris', 'resp_cmp', 'resp_n_cmp')]); r['sdsrc'] = x.get('sd_source'); rows.append(r)
    for h in (x.get('harms') or []) if isinstance(x.get('harms'), list) else []:
        term = h.get('term')
        if 'ev_ris' in h:
            q = HH[HH.paper.eq(t['paper']) & HH.comparator.eq(e.comparator) & HH.term.eq(term)]
            if len(q): z = q.iloc[0]; a = [float(z[k]) for k in ('events_ris', 'n_ris', 'events_cmp', 'n_cmp')]; hr.append(dict(paper=t['paper'], trial=t['trial'][:26], cmp=e.comparator, term=term, a=a, b=[n(h.get(k)) for k in ('ev_ris', 'n_ris', 'ev_cmp', 'n_cmp')]))
        else:
            q = MM[MM.paper.eq(t['paper']) & MM.comparator.eq(e.comparator) & MM.measure.eq(term)]
            if len(q): z = q.iloc[0]; K = ('mean_ris', 'sd_ris', 'n_ris', 'mean_cmp', 'sd_cmp', 'n_cmp'); hr.append(dict(paper=t['paper'], trial=t['trial'][:26], cmp=e.comparator, term=term, a=[float(z[k]) for k in K], b=[n(h.get(k)) for k in K]))
C = pd.DataFrame(rows); C.to_csv(H/'compare.csv', index=False); S = pd.DataFrame(hr); S.to_csv(H/'compare_harms.csv', index=False)
C['dg'] = (C.g1-C.g2).abs(); C['dr'] = (C.rr1-C.rr2).abs(); u = C.basis.str.contains('means'); w = C.basis.str.contains('events|responders')
print('means used', u.sum(), 'both', (u & C.dg.notna()).sum(), 'within .05', (u & (C.dg <= .05)).sum(), 'within .1', (u & (C.dg <= .1)).sum(), '| counts used', w.sum(), 'both', (w & C.dr.notna()).sum(), 'within 5%', (w & (C.dr <= .05)).sum(), 'within 10%', (w & (C.dr <= .1)).sum())
def hd(r):
    a, b = r.a, r.b
    if any(np.isnan(b)): return np.nan
    if len(a) == 4: return abs(logrr(*a)[0]-logrr(*b)[0]) if a[1]*a[3]*b[1]*b[3] and (a[0]+a[2])*(b[0]+b[2]) else (0 if a[0]+a[2] == b[0]+b[2] else 9)
    return abs((a[0]-a[3])-(b[0]-b[3]))/max(.1, abs(a[0]-a[3]))
S['d'] = S.apply(hd, axis=1); print('harm numbers', len(S), 'both', S.d.notna().sum(), 'within 5%', (S.d <= .05).sum(), 'within 20%', (S.d <= .2).sum())
if __name__ == '__main__':
    q = C[(u & ((C.dg > .07) | C.g2.isna())) | (w & ((C.dr > .07) | C.rr2.isna()))]
    for r in q.itertuples(): print(f'\n## {r.id} {r.trial} v {r.cmp} [{r.basis}] g {r.g1:.2f}/{r.g2:.2f} lrr {r.rr1:.2f}/{r.rr2:.2f} same={r.same}\n 1: {r.first}\n 2: {r.second} [{r.sdsrc}]\n   {r.note[:420]}')
    print('\nHARMS'); [print(r.trial, '|', r.cmp, '|', r.term, r.a, r.b) for r in S[(S.d > .1) | S.d.isna()].itertuples()]
