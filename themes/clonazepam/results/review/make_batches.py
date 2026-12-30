"""make_batches.py: index.csv -> work/batch_<name>.txt. F = mainly about clonazepam, C = case reports and letters mainly about it, B = probably only in passing (short record)."""
import glob, os, pandas as pd
d = pd.read_csv('index.csv', dtype=str, keep_default_na=False); d['c'] = d.chars.astype(int); d['h'] = d.hits.astype(int)
full = d.relevance.isin(['named in title', 'main subject in the index', 'first list']) | (d.h >= 22) | (d.type.eq('trial') & (d.h >= 8)); d['job'] = ['FULL' if f else 'BRIEF' for f in full]
G = {'Epilepsy': 'epi', 'Movement disorders': 'mov', 'Sleep': 'sleep', 'Burning mouth and mouth pain': 'pain', 'Neuropathic and chronic pain': 'pain', 'Tinnitus and vertigo': 'pain', 'Surgery and acute pain': 'pain', 'Pharmacology and interactions': 'pharm', 'Cognition and performance': 'pharm', 'Withdrawal, dependence and misuse': 'dep', 'Prescribing and use': 'dep',
     'Overdose and toxicity': 'dep', 'Safety and tolerability': 'dep', 'Dementia': 'dep', 'Pregnancy and lactation': 'preg', 'Kidney, thyroid and metabolic effects': 'pharm'}
d['top'] = d.group.map(G).fillna('psy'); d.loc[d.group.eq('Other'), 'top'] = 'other'; out = {}
def pack(x, pre, cap, most, cost):
    x = x.assign(k=cost(x)).sort_values(['top', 'group', 'year', 'folder'])
    for top, y in x.groupby('top'):
        cur, s, parts = [], 0, []
        for r in y.itertuples():
            if cur and (s + r.k > cap or len(cur) >= most): parts.append(cur); cur, s = [], 0
            cur.append(r); s += r.k
        parts.append(cur)
        if len(parts) > 1 and len(parts[-1]) < 6: z = parts.pop(); parts[-1] += z
        for i, q in enumerate(parts, 1):
            n = f'{pre}_{top}{i}'; out[n] = (len(q), sum(r.k for r in q)); open(f'work/batch_{n}.txt', 'w').write(''.join('\t'.join((r.folder, r.job, r.year, r.type, r.chars, r.title.replace('\t', ' '))) + '\n' for r in q))
if glob.glob('data/*.json'): raise SystemExit('reading has started: batches are fixed')
for f in glob.glob('work/batch_*.txt'): os.remove(f)
F = d[d.job.eq('FULL')]; c = F.type.isin(['case report', 'letter'])
pack(F[~c], 'F', 520000, 18, lambda x: x.c.clip(upper=90000)); pack(F[c], 'C', 520000, 34, lambda x: x.c.clip(upper=60000)); pack(d[d.job.eq('BRIEF')], 'B', 520000, 45, lambda x: (x.h*500 + 6000).clip(upper=22000))
print(len(out), sum(v[0] for v in out.values()), out)
