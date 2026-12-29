"""funding.py: ratings of the randomised trial reports in the core set (core.csv: full text, mainly about fluoxetine) by who paid -> funding.csv (one row per group) and funding_model.csv.
funding_all.csv: the reliability ratings of every core paper by who paid, randomised trial reports and other papers apart. Risk of bias is compared for trial reports only, because other designs were rated with other checklists.
The model asks whether a group differs from publicly funded reports after allowing for study design and year (logistic regression; standard errors clustered by trial)."""
import pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
P = rd(H/'papers2.csv'); A = rd(H.parent/'all_papers/all_papers.csv').set_index('paper')
G = ['maker', 'rival maker', 'mixed', 'public or none', 'not stated']
t = P[P.q_tool.eq('RoB2')].copy(); t['f'] = t.funding.replace({'none': 'public or none', 'public or charity': 'public or none'}); C = rd(H/'core.csv').set_index('paper').group; t = t[t.paper.map(C).eq('core')].copy(); assert len(t) == 815 and set(t.f) == set(G)
t['val'] = [v or A.validity.get(p, '') for v, p in zip(t.validity, t.paper)]
t.loc[t.paper.isin(['10.1016--s0029-7844(02)02166-x', '10.1016--s2215-0366(19)30215-9']), 'val'] = 'usable with limits'  # lowered on the second reading, see REPORT.md
t['pr'] = [p or A.problems.get(k, '') for p, k in zip(t.problems, t.paper)]; t['y'] = pd.to_numeric(t.year, errors='coerce'); t['size'] = pd.to_numeric(t.n, errors='coerce'); out = []
for g in G:
    q = t[t.f.eq(g)]; r = dict(group=g, reports=len(q), further_reports=q.design.eq('secondary report').sum(), median_year=int(q.y.median()), size_known=q['size'].notna().sum(), median_size=q['size'].median())
    for v in ('reliable', 'usable with limits', 'not reliable', 'not evidence on patients'): r[v] = q.val.eq(v).sum()
    for v in ('low', 'some', 'high'): r['bias_'+v] = q.q_overall.eq(v).sum()
    for d in ('randomisation', 'deviations', 'missing', 'measurement', 'selection'): r['high_'+d] = q['q_'+d].eq('high').sum()
    r['concealment_adequate'], r['concealment_known'] = q.t_concealment.eq('adequate').sum(), q.t_concealment.ne('').sum(); r['too_small'] = q.pr.str.contains('too small').sum(); r['primary_named'], r['primary_known'] = q.t_primary_named.eq('yes').sum(), q.t_primary_named.ne('').sum(); out.append(r)
pd.DataFrame(out).to_csv(H/'funding.csv', index=False)
w = P[P.paper.map(C).eq('core')].copy(); w['f'] = w.funding.replace({'none': 'public or none', 'public or charity': 'public or none'}); w['val'] = [v or A.validity.get(p, '') for v, p in zip(w.validity, w.paper)]; w.loc[t.index, 'val'] = t.val
w['kind'] = np.where(w.q_tool.eq('RoB2'), 'trial report', 'other'); assert len(w) == 2352 and set(w.f) == set(G)
al = pd.DataFrame([dict(group=g, kind=k, papers=len(q), case_reports=q.design.isin(['case report', 'case series']).sum(), **{v: q.val.eq(v).sum() for v in ('reliable', 'usable with limits', 'not reliable', 'not evidence on patients')}) for g in G for k in ('trial report', 'other') for q in [w[w.f.eq(g) & w.kind.eq(k)]]]); al.to_csv(H/'funding_all.csv', index=False)
def model(q, y, size=False):
    q = q[q['size'].gt(0)] if size else q; y = y.loc[q.index].astype(float).values; ks = [g for g in G if g != 'public or none']; X = [np.ones(len(q))] + [q.f.eq(k).astype(float).values for k in ks]
    X += [z for z in (q.design.eq(d).astype(float).values for d in ('rct active', 'rct add-on', 'rct other', 'rct relapse', 'secondary report', 'pharmacology')) if z.sum() > 5]
    yy = ((q.y-2003)/10).fillna(0).values; X += [yy, yy**2] + ([np.log(q['size'].values)] if size else []); X = np.column_stack(X); b = np.zeros(X.shape[1])
    for _ in range(80): p = 1/(1+np.exp(-X@b)); I = np.linalg.pinv(X.T@(X*(p*(1-p))[:, None])); b = b + I@(X.T@(y-p))
    c = [n or k for n, k in zip(q.trial_name, q.paper)]; S = pd.DataFrame(X*(y-p)[:, None]).groupby(c).sum().values; m = len(S); se = np.sqrt(np.diag(I@(S.T@S)@I)*m/(m-1))
    return [(k, len(q), *np.exp([b[i], b[i]-1.96*se[i], b[i]+1.96*se[i]]).round(2)) for i, k in enumerate(ks, 1)]
e = t[t.val.ne('not evidence on patients')]; M = [('high risk of bias', '', t, t.q_overall.eq('high')), ('high risk of bias', 'and size', t, t.q_overall.eq('high')), ('not reliable', '', e, e.val.eq('not reliable')), ('not reliable', 'and size', e, e.val.eq('not reliable'))]
m = pd.DataFrame([(o, 'design, year ' + s, *r) for o, s, q, y in M for r in model(q, y, bool(s))], columns='outcome adjusted_for group reports odds_ratio lo hi'.split()); m.to_csv(H/'funding_model.csv', index=False)
if __name__ == '__main__': print(pd.DataFrame(out).T.to_string()); print(al.to_string()); print(m.to_string())
