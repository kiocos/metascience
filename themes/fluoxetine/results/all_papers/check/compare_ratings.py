"""compare_ratings.py: ratings in all_papers.csv against a blind second rating of 36 random full-text papers (check/rate_ans_*.csv): agreement and weighted kappa"""
import glob, os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); A = pd.read_csv(H + '/../all_papers.csv', dtype=str, keep_default_na=False).set_index('paper'); B = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(H + '/rate_ans_?.csv'))]).set_index('paper'); A = A.loc[B.index]
for c, lev in (('supported', ['no', 'partly', 'yes']), ('validity', ['not reliable', 'usable with limits', 'reliable'])):
    x, y = [s[c].map({l: i for i, l in enumerate(lev)}) for s in (A, B)]; O = pd.crosstab(A[c], B[c]).reindex(index=lev, columns=lev, fill_value=0); o = O.to_numpy()/len(A); e = np.outer(o.sum(1), o.sum(0)); w = np.abs(np.subtract.outer(range(3), range(3)))
    print(f'\n{c}: same {(x == y).sum()}/{len(A)}, one step apart {((x-y).abs() == 1).sum()}, opposite {((x-y).abs() == 2).sum()}, linear weighted kappa {1-(w*o).sum()/(w*e).sum():.2f}, second rater stricter {(y < x).sum()}, milder {(y > x).sum()}'); print(O)
    for p in A.index[(x != y)]: print('  -', p, '|', A.title[p][:60], '|', A.loc[p, c], '->', B.loc[p, c], '|', (B.why_supported if c == 'supported' else B.why_validity)[p][:260])
