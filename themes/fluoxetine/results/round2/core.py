"""core.py: which of the 3,549 records count as what -> core.csv (paper, group), and the pooled results without abstract-only trials -> core_pools.csv.
core = mainly about fluoxetine and full text on file; abstract = known only from its abstract; passing = full text, fluoxetine is a minor part; dropped = another subject, wrong or unreadable file, or not even an abstract.
Ratings are reported for the core. Abstract and passing papers stay as support; dropped records are left out of every count."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent/'efficacy')); from pool import *
rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
P, A = rd(H/'papers2.csv').set_index('paper'), rd(H.parent/'all_papers/all_papers.csv').set_index('paper')
def group(k):
    p, a = (P.loc[k] if k in P.index else {}), (A.loc[k] if k in A.index else {}); g = lambda c: p.get(c, '') or a.get(c, '')
    if g('source') in ('wrong file', 'unreadable') or p.get('about_fluoxetine', '') == 'no' or g('validity').startswith('cannot be judged'): return 'dropped'
    if g('source') == 'abstract only': return 'abstract'
    assert g('source') == 'full text' and p.get('about_fluoxetine') in ('yes', 'minor'), k; return 'core' if p.about_fluoxetine == 'yes' else 'passing'
D = pd.DataFrame([(k, group(k)) for k in sorted(set(P.index) | set(A.index))], columns=['paper', 'group']); D.to_csv(H/'core.csv', index=False)
G = D.set_index('paper').group; T = rd(H/'pools/pool_trials2.csv'); T = T[T.status.eq('main')]; T['v'], T['g'], T['n'] = [pd.to_numeric(T[c]) for c in 'vgn']; T['grp'] = T.paper.map(G).fillna('outside data'); rows = []
for k, q in T.groupby('pool'):
    z = q[q.grp.ne('abstract')]
    if len(z) == len(q) or k.startswith('Relapse'): continue
    m = meta(z.g, z.v); few = m['k'] <= 3; rows.append(dict(pool=k, test='only trials read in full', k=m['k'], n=int(z.n.sum()), est=m['est'], lo=m['plo'] if few else m['lo'], hi=m['phi'] if few else m['hi'], scale='g'))
pd.DataFrame(rows).to_csv(H/'core_pools.csv', index=False)
if __name__ == '__main__': print(D.group.value_counts().to_dict(), T.grp.value_counts().to_dict()); print(pd.DataFrame(rows).round(2).to_string())
