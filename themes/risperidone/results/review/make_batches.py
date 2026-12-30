"""make_batches.py: index.csv -> work/batch_<name>.txt. T = trials and reviews about risperidone (read first), O = open, observational and other studies about it, B = probably one drug among several (short record)."""
import glob, os, re, pandas as pd
d = pd.read_csv('index.csv', dtype=str, keep_default_na=False).drop_duplicates('folder'); d['h'] = d.hits.astype(int); d['c'] = d.chars.astype(int)
named = d.title.str.contains('risper', case=False); w = d.relevance
full = named | d.priority.eq('yes') | w.str.startswith('Randomized trial that') | w.str.startswith('Landmark') | (w.str.startswith('Observational or safety study that') & d.h.ge(45)); d['job'] = ['FULL' if f else 'BRIEF' for f in full]
trial = d.type.eq('trial') & ~w.str.startswith('Open') & ~w.str.startswith('Recent'); d['tier'] = ['B' if j == 'BRIEF' else 'T' if t or y in ('review', 'class review') else 'O' for j, t, y in zip(d.job, trial, d.type)]
G = {'Schizophrenia and psychosis': 'sz', 'Autism, aggression and disruptive behaviour': 'child', 'Pharmacology and interactions': 'pharm', 'Bipolar disorder and mania': 'mood', 'Dementia': 'dem', 'Depression': 'mood', 'Kidney, thyroid and metabolic effects': 'harm', 'Safety and tolerability': 'harm', 'Withdrawal, dependence and misuse': 'harm', 'Overdose and toxicity': 'harm', 'Eating disorders and weight': 'harm', 'Pregnancy and lactation': 'harm', 'Sexual function': 'harm'}
d['top'] = d.group.map(G).fillna('oth'); out = {}
if glob.glob('data/*.json'): raise SystemExit('reading has started: batches are fixed')
for f in glob.glob('work/batch_*.txt'): os.remove(f)
for (tier, top), y in d.groupby(['tier', 'top']):
    y = y.assign(k=(y.c*.85).clip(upper=60000) if tier != 'B' else (y.h*350 + 6000).clip(upper=20500)).sort_values(['group', 'year', 'folder']); most = 26 if tier == 'B' else 14; cap = 330000
    n = max(1, round(max(y.k.sum()/cap, len(y)/most) + .35)); per = y.k.sum()/n; parts = [[] for _ in range(n)]; s = 0
    for r in y.itertuples(): parts[min(n-1, int(s//per))].append(r); s += r.k
    for i, q in enumerate([q for q in parts if q], 1):
        b = f'{tier}_{top}{i}'; out[b] = (len(q), int(sum(r.k for r in q)/1000)); open(f'work/batch_{b}.txt', 'w').write(''.join('\t'.join((r.folder, r.job, r.year, r.type, r.chars, r.title.replace('\t', ' '))) + '\n' for r in q))
print(len(out), sum(v[0] for v in out.values())); [print(t, sum(k[0] == t for k in out), sum(v[0] for k, v in out.items() if k[0] == t), sum(v[1] for k, v in out.items() if k[0] == t), 'k chars') for t in 'TOB']; print(out)
