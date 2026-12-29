"""serious_youth.py: serious adverse events, double-blind phase, fluoxetine v placebo, in the eight trials in depressed young people that posted results on ClinicalTrials.gov (files in outside/ctgov) -> serious_youth.csv
Suicidal = suicidal ideation, suicide attempt, self-injury, (intentional) overdose, coded serious. The registry gives people per term, not people with any of them, so one person may count twice: the count is capped at the arm's people with any serious event."""
import json, sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1]/'efficacy')); from pool import *
ARM = {'NCT00849693': ('EG002', 'EG003'), 'NCT00849901': ('EG001', 'EG002'), 'NCT01372150': ('EG001', 'EG000'), 'NCT02372799': ('EG002', 'EG000'), 'NCT02431806': ('EG003', 'EG000'), 'NCT03569475': ('EG002', 'EG000'), 'NCT02709655': ('EG004', 'EG001'), 'NCT02709746': ('EG003', 'EG004')}
NAME = dict(zip(ARM, ['Emslie 2014', 'Atkinson 2014', 'Weihs 2018', 'Findling 2020', 'Radecki 2024, MD-11', 'Radecki 2024, MD-14', 'Huss 2025', 'Findling 2022'])); S = ('suicid', 'self-injur', 'self injur', 'overdose'); rows = []
for n, arms in ARM.items():
    a = json.load(open(H.parent/f'outside/ctgov/{n}.json'))['resultsSection']['adverseEventsModule']; G = {g['id']: g for g in a['eventGroups']}; r = dict(nct=n, trial=NAME[n])
    for t, g in zip('fp', arms):
        r[t+'_arm'] = G[g]['title']; r[t+'_serious'], r[t+'_n'] = G[g]['seriousNumAffected'], G[g]['seriousNumAtRisk']; terms = {e['term']: s.get('numAffected', 0) for e in a.get('seriousEvents', []) for s in e['stats'] if s['groupId'] == g and s.get('numAffected', 0)}
        r[t+'_suicidal'] = min(sum(v for k, v in terms.items() if any(x in k.lower() for x in S)), r[t+'_serious']); r[t+'_terms'] = '; '.join(f'{k} {v}' for k, v in terms.items())
    rows.append(r)
D = pd.DataFrame(rows); D.to_csv(H/'serious_youth.csv', index=False); f = lambda m, a='lo', b='hi': f"{np.exp(m['est']):.2f} ({np.exp(m[a]):.2f} to {np.exp(m[b]):.2f}), k={m['k']}, I2={m['i2']:.0f}%"
def mh(q, c):   # Mantel-Haenszel risk ratio without continuity correction, for rare events
    a, n, b, m = (q[x].to_numpy(float) for x in (f'f_{c}', 'f_n', f'p_{c}', 'p_n')); N = n+m; R, S_ = (a*m/N).sum(), (b*n/N).sum(); se = np.sqrt((((a+b)*n*m - a*b*N)/N**2).sum()/(R*S_)); l = np.log(R/S_); return f'{np.exp(l):.2f} ({np.exp(l-1.96*se):.2f} to {np.exp(l+1.96*se):.2f})'
if __name__ == '__main__':
    pd.set_option('display.width', 250, 'display.max_colwidth', 90); print(D[['trial', 'f_arm', 'p_arm', 'f_n', 'f_serious', 'f_suicidal', 'f_terms', 'p_n', 'p_serious', 'p_suicidal', 'p_terms']].to_string())
    for c in ('serious', 'suicidal'):
        q = D[D['f_'+c] + D['p_'+c] > 0]; m = meta(*zip(*[logrr(*x) for x in q[['f_'+c, 'f_n', 'p_'+c, 'p_n']].to_numpy(float)]))
        print(c, f"{D['f_'+c].sum()}/{D.f_n.sum()} v {D['p_'+c].sum()}/{D.p_n.sum()}", '| Mantel-Haenszel RR', mh(D, c), '| random effects RR', f(m))
