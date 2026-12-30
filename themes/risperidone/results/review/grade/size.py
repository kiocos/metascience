"""size.py: how many people and events stand behind each placebo result -> size.md, for the second round of ratings."""
import pathlib, sys, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); from eff import meta
import numpy as np
T = pd.read_csv(H.parent/'pool_trials.csv', keep_default_na=False)
ID = {'A01': 'Schizophrenia, acute, adults', 'A02': 'Schizophrenia, youth', 'A03': 'Schizophrenia, relapse', 'A04': 'Schizophrenia, added to clozapine or for resistant illness', 'A05': 'Mania, adults', 'A06': 'Mania, youth', 'A07': 'Bipolar disorder, relapse', 'A08': 'Autism, irritability and behaviour', 'A09': 'Autism, relapse after stopping', 'A10': 'Disruptive behaviour, children', 'A11': 'Disruptive behaviour, relapse after stopping', 'A12': 'Intellectual disability, aggression', 'A13': 'Dementia, agitation and psychosis', 'A14': 'Dementia, relapse after stopping', 'A15': 'OCD, added to an antidepressant', 'A16': 'PTSD', 'A17': 'Depression, added to an antidepressant', 'A18': 'Depression, relapse after stopping', 'A19': 'Tourette and tics', 'A28': 'Anxiety'}
o = ['| Outcome | trials | people | size of each | events | Hartung-Knapp interval (2 or 3 trials) | people in trials not paid by the maker |', '|---|---|---|---|---|---|---|']
for i, p in ID.items():
    t = T[T.pool.eq(p) & T.kind.isin(['placebo', 'relapse']) & T.status.eq('main')]; n = t.n.astype(float); rel = t.kind.iloc[0] == 'relapse'; ev = hk = ''
    if rel: c = t.counts.str.extract(r'(\d+)/(\d+) v (\d+)/(\d+)').astype(int); ev = str(int(c[0].sum() + c[2].sum()))
    if len(t) in (2, 3): m = meta(t.g.astype(float).values, t.v.astype(float).values); f = np.exp if rel else (lambda z: z); hk = f"{f(m['lo']):.2f} to {f(m['hi']):.2f}"
    o.append(f"| {i} {p} | {len(t)} | {n.sum():.0f} | {', '.join(f'{x:.0f}' for x in sorted(n, reverse=True))} | {ev} | {hk} | {n[~t.funding.isin(['maker', 'mixed', 'not stated'])].sum():.0f} |")
(H/'size.md').write_text('# People and events behind each result\n\n' + '\n'.join(o) + '\n'); print('\n'.join(o))
