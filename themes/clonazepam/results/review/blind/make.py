"""make.py: tasks for the blind second reading. a<N> = trials (numbers and rating), r<N> = other designs (rating only). Run again with a prefix for papers added later: make.py b NT"""
import json, glob, os, random, sys, time
P = sys.argv[1] if len(sys.argv) > 1 else 'a'; only = sys.argv[2] if len(sys.argv) > 2 else ''
KEY = ['left for any reason', 'left because of side effects', 'any side effect', 'serious side effect', 'somnolence', 'fatigue', 'dizziness', 'ataxia or unsteadiness', 'coordination problems', 'memory or concentration problems', 'depression', 'irritability', 'withdrawal symptoms']
R = [json.load(open(f)) | {'_t': os.path.getmtime(f)} for f in sorted(glob.glob('data/*.json'))]
if only: R = [d for d in R if d.get('batch', '').startswith(only)]
Y = [d for d in R if d['core'].get('about_clonazepam') == 'yes' and d['core']['source'] == 'full text']
T = [d for d in Y if d.get('efficacy') or d['core']['design'].startswith('rct') or d['core']['design'] == 'secondary report']; L = []
for d in T:
    c = [dict(comparator=x['comparator'], outcome=x['outcome'], weeks=x.get('weeks'), background=x.get('background', '')) for x in d.get('efficacy') or []]
    h = [k for k in KEY if any(x['term'] == k for x in d.get('harms') or [])]; L.append(dict(paper=d['paper'], comparisons=c, harm_terms=h))
def deal(L, pre, n):
    N = max(1, -(-len(L)//n)); size = lambda t: min(60000, os.path.getsize(f"text/{t['paper'][:180]}.txt")) + 6000*len(t.get('comparisons', [])); B = [[] for _ in range(N)]; w = [0]*N
    for t in sorted(L, key=size, reverse=True): i = w.index(min(w)); B[i].append(t); w[i] += size(t)
    for i, b in enumerate(B): json.dump(b, open(f'blind/task_{pre}{i}.json', 'w'), indent=1, ensure_ascii=False); print(pre, i, len(b), w[i]//1000, 'k')
deal(L, P, 22)
if P == 'a':
    random.seed(12); used = {t['paper'] for t in L}; old = [d for d in Y if d['paper'] not in used]; ds = [d for d in old if d['batch'][0] in 'CBF' and (22, 42) <= time.localtime(d['_t'])[3:5] <= (22, 51)]
    G = lambda S, *k: [d for d in S if d['core']['design'] in k]
    S = G(old, 'meta-analysis', 'network meta-analysis', 'systematic review') + random.sample(G(ds, 'open trial', 'cohort', 'cross-sectional', 'case-control'), 14) + random.sample(G(ds, 'case report', 'case series', 'narrative review'), 8)
    deal([dict(paper=d['paper']) for d in S], 'r', 20)
