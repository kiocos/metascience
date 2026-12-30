"""make_batches2.py: papers in index.csv without a record -> work/batch_N*.txt (second round, 2026-12-30). NT = trials and pooled reviews, NO = the rest about clonazepam, NB = probably one drug among several."""
import glob, os, re, pandas as pd
d = pd.read_csv('index.csv', dtype=str, keep_default_na=False); done = {os.path.basename(f)[:-5] for f in glob.glob('data/*.json')}
if glob.glob('work/batch_N*.txt'): raise SystemExit('batches are fixed')
n = d[~d.folder.map(lambda x: x[:180] in done)].copy(); n['h'] = n.hits.astype(int); n['c'] = n.chars.astype(int)
named = n.title.str.contains(r'clonazepa|rivotril|klonopin|Ro 0?5-4023', case=False)
head = n.title.str.contains('double-blind|placebo in the|comparison of clona|network meta-analysis: |Pharmacological treatments in panic', case=False)
tr = n.type.eq('trial') | head; full = named | n.priority.eq('yes') | (n.type.eq('trial')) | (n.h.ge(25) & n.c.lt(60000)); n['job'] = ['FULL' if f else 'BRIEF' for f in full]
n['tier'] = ['NT' if t else 'NO' if f else 'NB' for t, f in zip(tr, full)]; n['k'] = [min(c, 60000) if j == 'FULL' else min(h*350+6000, 20500) for c, h, j in zip(n.c, n.h, n.job)]
for t, y in n.groupby('tier'):
    y = y.sort_values(['group', 'year']); N = max(1, round(max(y.k.sum()/330000, len(y)/(26 if t == 'NB' else 15)) + .3)); per = y.k.sum()/N; P = [[] for _ in range(N)]; s = 0
    for r in y.itertuples(): P[min(N-1, int(s//per))].append(r); s += r.k
    for i, q in enumerate(P, 1): print(f'{t}{i}', len(q), sum(r.k for r in q)//1000, 'k'); open(f'work/batch_{t}{i}.txt', 'w').write(''.join('\t'.join((r.folder, r.job, r.year, r.type, r.chars, r.title.replace('\t', ' '))) + '\n' for r in q))
