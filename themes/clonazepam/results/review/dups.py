"""dups.py: likely duplicate reports and repeated trial names."""
import pandas as pd, re, pathlib, collections
H=pathlib.Path(__file__).resolve().parent
P=pd.read_csv(H/'papers.csv',dtype=str,keep_default_na=False)
q=P[P.trial_name.str.strip().ne('')]
g=collections.defaultdict(list)
for r in q.itertuples():
    k=re.sub(r'\s+',' ',r.trial_name).strip().lower(); g[k].append(r)
print('Trial names appearing in more than one saved paper:')
for k,v in sorted(g.items(), key=lambda x:-len(x[1])):
    if len(v)>1:
        print(f'\n{k} ({len(v)}):')
        for r in v: print(' ',r.paper,'|',r.design,'|',r.condition,'|',r.validity,'|',r.same_trial_as[:110])
print('\nPapers that state they overlap another report:')
for r in P[P.same_trial_as.str.strip().ne('')].itertuples():
    print(r.paper,'|',r.trial_name,'|',r.condition,'|',r.same_trial_as[:180])
