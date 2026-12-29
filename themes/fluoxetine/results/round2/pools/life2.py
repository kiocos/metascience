"""life2.py: round 1 functioning and quality-of-life pools (../all_papers/life.py) plus the placebo trials added in round 2 -> life_pooled2.csv. Positive = better on fluoxetine. Numbers from life2.csv."""
import sys, pathlib, pandas as pd, numpy as np
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1]/'all_papers')); import life as L; from pool import *
S = {**L.SELF, 'Andreoli 2002': (L.ms(31.9, 9.4, 100, 27.2, 9.8, 99), 'depression', 'SASS, social functioning', 0), 'Huss 2025 (Findling 2022 / Arango 2022 trials)': (L.ms(6.8, 7.9, 78, 6.2, 7.9, 136), 'depression', 'PQ-LES-Q, young people', 0),
     'Lam 2016': (L.ms(12.1, 16.9, 30, 11.3, 16.2, 30), 'depression', 'Q-LES-Q', 0), 'Dean 2002': (L.ms(91.7, 17.9, 25, 94.2, 22, 24), 'depression', 'SF-36; methadone', 0)}
C = {**L.CLIN, 'Huss 2025 (Findling 2022 / Arango 2022 trials)': (L.ms(16.3, 10.8, 78, 12.7, 10.8, 136), 'depression', 'CGAS, young people', 0), 'Melvin 2017': (L.ms(59.7, 9.4, 20, 58.7, 10.8, 17), 'anxiety, OCD, PTSD', 'GAF; both arms had CBT', 0)}
G = {**L.PGI, 'Sheehan 2009': (39, 93, 32, 89)}; out = []
def add(lab, who, T):
    m = meta([v[0][0] for v in T.values()], [v[0][1] for v in T.values()]); f = m['k'] <= 3; out.append(dict(rated_by=lab, who=who, k=m['k'], g=m['est'], lo=m['plo' if f else 'lo'], hi=m['phi' if f else 'hi'], i2=m['i2'], trials='; '.join(T)))
for lab, T in (('patients or parents', S), ('clinicians', C)):
    add(lab, 'all', T); add(lab, 'all, without selectively printed results', {k: v for k, v in T.items() if not v[3]})
    for c in dict.fromkeys(v[1] for v in T.values()): add(lab, c, {k: v for k, v in T.items() if v[1] == c and not v[3]})
m = meta(*zip(*[logrr(*x) for x in G.values()])); a = np.array(list(G.values())).sum(0); out.append(dict(rated_by="patients: 'much or very much better', risk ratio", who='all', k=m['k'], g=np.exp(m['est']), lo=np.exp(m['lo']), hi=np.exp(m['hi']), i2=m['i2'], trials=f'{a[0]}/{a[1]} v {a[2]}/{a[3]}'))
O = pd.DataFrame(out).round(3); O.to_csv(H/'life_pooled2.csv', index=False); print(O.drop(columns='trials').to_string()); print(list(L.SELF)); print(list(L.CLIN)); print(O.trials.iloc[-1])
