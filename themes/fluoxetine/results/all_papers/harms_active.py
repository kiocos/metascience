"""harms_active.py: side effects and stopping, fluoxetine v other antidepressants, from harms.csv -> harms_active.csv. Randomised, parallel arms, depression and related disorders. Arms of the same group within a trial are added together."""
import os, re, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../efficacy'); from pool import *
D = pd.read_csv(H + '/harms.csv', dtype=str, keep_default_na=False)
G = {'tricyclics': ['imipramine', 'amitriptyline', 'desipramine', 'nortriptyline', 'clomipramine', 'doxepin', 'dothiepin', 'lofepramine', 'amitriptyline, imipramine or doxepin', 'tricyclic antidepressants', 'tricyclic antidepressant', 'tricyclic (nortriptyline or desipramine)'],
     'other SSRIs': ['sertraline', 'paroxetine', 'citalopram', 'fluvoxamine', 'escitalopram'], 'sertraline': ['sertraline'], 'paroxetine': ['paroxetine'], 'venlafaxine': ['venlafaxine'], 'bupropion': ['bupropion'], 'mirtazapine': ['mirtazapine']}
BAD = 'crossover|not randomised|cohort|do not count twice|do not add|do not pool|overlap|allocated by weekday|healthy|relapse|second six weeks|people who had not responded|part of|only the patients over 65|subset'
DUP = ['Schone 1993', 'Flament 1999 (Bennie 1995)', 'Finkel 1999 (70+ subgroup of the 236-patient US trial)', 'Jenike 1990 cross-study comparison', 'Pigott 1990 crossover', 'Ricca 2001', 'Liston 2002', 'Corya 2006 (HGIE)', 'Amsterdam & Shults 2010', 'Katona 1995', 'pooled comparative trials', 'double-blind phases only', 'trials with placebo and tricyclic arms', 'GPRD cohort 1995-2005']
n = lambda s: pd.to_numeric(s, errors='coerce')
def isbad(r): return bool(re.search(BAD, r.note, re.I)) or r.trial in DUP or bool(re.search('volunteer|migraine|headache|fibromyalgia|sleep apn|pregnan|cohort', r.condition + ' ' + r.trial, re.I)) or r.population == 'pregnancy'
D['bad'] = D.apply(isbad, axis=1)
for c in ('n_flx', 'n_cmp', 'events_flx', 'events_cmp'): D[c] = n(D[c])
D = D.dropna(subset=['n_flx', 'n_cmp', 'events_flx', 'events_cmp']); D = D[D.n_flx.lt(3000) & D.trial.ne('Robinson 2000')]; rows = []; used = []
for g, cs in G.items():
    q = D[D.comparator.isin(cs) & ~D.bad].drop_duplicates(['trial', 'comparator', 'term'])
    for t, x in q.groupby('term'):
        x = x.groupby('trial').agg(n_flx=('n_flx', 'max'), events_flx=('events_flx', 'max'), n_cmp=('n_cmp', 'sum'), events_cmp=('events_cmp', 'sum')).reset_index(); x = x[(x.events_flx + x.events_cmp) > 0]
        if len(x) < 2: continue
        m = meta(*zip(*[logrr(*z) for z in x[['events_flx', 'n_flx', 'events_cmp', 'n_cmp']].to_numpy()])); lo, hi = ('plo', 'phi') if m['k'] <= 3 else ('lo', 'hi'); s = x[['events_flx', 'n_flx', 'events_cmp', 'n_cmp']].sum()
        rows.append(dict(v=g, term=t, trials=len(x), n_flx=int(s.n_flx), n_cmp=int(s.n_cmp), pct_flx=100*s.events_flx/s.n_flx, pct_cmp=100*s.events_cmp/s.n_cmp, rr=np.exp(m['est']), lo=np.exp(m[lo]), hi=np.exp(m[hi]), i2=m['i2'], names='; '.join(x.trial)))
R = pd.DataFrame(rows).round(2); R.to_csv(H + '/harms_active.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 220, 'display.max_rows', 400, 'display.max_colwidth', 90); K = ['left for any reason', 'left because of side effects', 'left because of no effect', 'any side effect', 'nausea', 'insomnia', 'somnolence', 'dry mouth', 'constipation', 'weight gain', 'weight loss', 'sexual dysfunction', 'dizziness', 'sweating', 'headache', 'diarrhoea', 'agitation', 'nervousness', 'anxiety', 'tremor', 'suicide attempt', 'fatigue', 'orgasm delay', 'blurred vision']
    print(R[R.term.isin(K) & R.trials.ge(2)].drop(columns='names').to_string(index=False)); print(R[R.term.eq('left because of side effects')][['v', 'names']].to_string())
