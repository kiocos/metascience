"""make_batches.py: split every paper of papers.csv that is not in results/efficacy/work/batch_*.txt into topic batches -> work/batch_<name>.txt"""
import os, glob, json, collections, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
d = pd.read_csv('papers.csv', dtype=str).fillna(''); low = {x.lower(): x for x in os.listdir('papers')}
d['folder'] = [low.get(x.replace('/', '--').replace(':', '~').lower(), '') if x else '' for x in d.DOI]
done = {l.split('\t')[0] for f in glob.glob('results/efficacy/work/batch_*.txt') for l in open(f) if l.strip()}
d = d[~d.folder.isin(done)]; f = d.folder.ne(''); g = d.group; t = d.type; rev = t.isin(['review', 'class review'])
S = {'dep_reviews': (f & g.eq('Depression') & rev, 4), 'dep_trials': (f & g.eq('Depression') & t.eq('trial'), 5), 'dep_other': (f & g.eq('Depression') & ~rev & t.ne('trial'), 1),
     'anx': (f & g.isin(['Anxiety', 'OCD', 'PTSD', 'Panic disorder', 'Autism, aggression and disruptive behaviour']), 2),
     'bip': (f & g.isin(['Bipolar disorder and mania', 'Schizophrenia and psychosis', 'Alcohol use', 'Other addictions']), 1),
     'weight': (f & g.isin(['Eating disorders and weight', 'Kidney, thyroid and metabolic effects']), 2),
     'women': (f & g.isin(['Pregnancy and lactation', 'Menopause and premenstrual']), 1), 'sexual': (f & g.isin(['Sexual function', 'Sleep', 'Cognition and performance', 'Dementia']), 1),
     'suicide': (f & g.isin(['Suicide and self-harm', 'Withdrawal, dependence and misuse']), 1), 'safety': (f & g.isin(['Safety and tolerability', 'Overdose and toxicity']), 1),
     'pharm': (f & g.eq('Pharmacology and interactions'), 2), 'body': (f & g.isin(['Stroke', 'Fibromyalgia', 'Neuropathic and chronic pain']), 1), 'misc': (f & g.eq('Other'), 2), 'nofile': (~f, 3)}
n = 0; seen = set()
for name, (m, k) in S.items():
    q = d[m].sort_values(['type', 'year']); assert not seen & set(q.index); seen |= set(q.index)
    for i in range(k):
        b = q.iloc[i::k]; n += len(b); nm = name + (str(i+1) if k > 1 else '')
        open(f'results/all_papers/work/batch_{nm}.txt', 'w').writelines(f"{r.folder or '-'}\t{r.year}\t{r.type}\t{r.pmid}\t{r.title}\n" for r in b.itertuples()); print(nm, len(b), dict(collections.Counter(b.type)))
print(n, 'of', len(d), 'left out:', len(d) - len(seen)); print(d[~d.index.isin(seen)][['group', 'title']].to_string())
