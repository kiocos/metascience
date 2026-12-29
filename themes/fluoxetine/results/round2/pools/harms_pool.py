"""harms_pool.py: side effects of fluoxetine v placebo, round 1 rows (../../all_papers/harms.csv, column use = pooled) plus the new parallel placebo trials of round 2 -> harms_pooled2.csv, harms_rows2.csv
Risk ratios, REML, Hartung-Knapp (plain interval for 2 or 3 trials). One trial counts once. Usage: harms_pool.py [-v term]"""
import re, sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = H.parent; sys.path.insert(0, str(R.parent/'efficacy')); from pool import *
rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)
O = rd(R.parent/'all_papers/harms.csv'); O = O[O.use.isin(['pooled', 'one-sided table'])].drop_duplicates(['trial', 'paper', 'term']).assign(src='round 1')
GENERAL = ['any side effect', 'serious side effect', 'left for any reason', 'left because of side effects', 'left because of no effect', 'death', 'suicide', 'suicide attempt', 'suicidal event', 'suicidal thoughts', 'self-harm', 'mania', 'seizure', 'fracture', 'fall', 'bleeding', 'hyponatraemia']
P = rd(R/'papers2.csv').set_index('paper'); N = rd(R/'harms2.csv'); N = N[N.comparator.eq('placebo') & N.design.eq('rct placebo') & N.job.eq('NEW') & ~N.condition.eq('healthy volunteers')].assign(src='round 2')
OUT = {'10.1055--s-0029-1202263': 'same patients as Song 2007', '10.1159--000177857': 'crossover', '10.1097--wnf.0b013e3181633482': 'crossover', '10.1590--s0004-282x2005000400001': 'crossover', '10.1097--01.yic.0000066456.73432.09': '', '10.1097--00005053-200205000-00005': 'arms not as randomised (Iowa)'}
crossover = lambda p: bool(re.search('crossover|cross-over', ' '.join(str(P.loc[p].get(c, '')) for c in ('t_missing_note', 't_note', 'design_note', 't_calc_note')).lower()))
N['why'] = [OUT.get(p, '') or ('crossover' if p not in OUT and crossover(p) else '') for p in N.paper]; print('left out:', N[N.why.ne('')].drop_duplicates('paper')[['trial', 'why']].to_string(index=False, header=False), sep='\n')
N = N[N.why.eq('')]; N['use'] = ['one-sided table' if P.loc[p].t_harms_threshold == 'yes' and t not in GENERAL else 'pooled' for p, t in zip(N.paper, N.term)]
Y = pd.read_csv(H/'serious_youth.csv'); LVM = '10.1089--cap.2023.0080'
MENTAL = ['depress', 'bipolar', 'anxiety', 'ptsd', 'panic', 'ocd', 'bulimia', 'binge', 'anorexia', 'premenstrual', 'autism', 'schizophrenia', 'dysthymia', 'body dysmorphic', 'aggression', 'tourette', 'hair pulling', 'cocaine', 'alcohol', 'smoking', 'opioid', 'hypochond', 'psychosis', 'seasonal']
N['group'] = ['physical illness' if c == 'depression medical illness' or pop == 'physical illness' else 'mental illness' if any(m in c.lower() for m in MENTAL) else 'other' for c, pop in zip(N.condition, N.population)]
N = N.drop_duplicates(['trial', 'row_trial', 'paper', 'term']); D = pd.concat([O, N], ignore_index=True); C = ['events_flx', 'n_flx', 'events_cmp', 'n_cmp']
D[C] = D[C].apply(pd.to_numeric, errors='coerce'); D = D.dropna(subset=C); D[['paper', 'trial', 'condition', 'population', 'group', 'term', *C, 'use', 'src', 'note']].to_csv(H/'harms_rows2.csv', index=False)
def run(q, term, who):
    q = q[(q.events_flx + q.events_cmp) > 0]
    if q.empty: return []
    m = meta(*zip(*[logrr(*x) for x in q[C].to_numpy(float)])); lo, hi = ('plo', 'phi') if m['k'] <= 3 else ('lo', 'hi'); a, n, c, d = q[C].sum(); rr = np.exp(m['est'])
    return [dict(term=term, who=who, trials=m['k'], n_flx=int(n), n_pbo=int(d), ev_flx=int(a), ev_pbo=int(c), pct_flx=100*a/n, pct_pbo=100*c/d, rr=rr, lo=np.exp(m[lo]), hi=np.exp(m[hi]), i2=m['i2'], pred_lo=np.exp(m['pl']), pred_hi=np.exp(m['ph']), extra_per_100=100*c/d*(rr-1))]
rows = []
for t in sorted(D.term.unique()):
    q = D[D.term.eq(t)]; p = q[q.use.eq('pooled')]; M = p[p.group.eq('mental illness')]
    rows += run(M, t, 'mental illness, all ages') + run(M[M.src.eq('round 1')], t, 'mental illness, round 1 only') + run(M[M.population.eq('adults')], t, 'mental illness, adults') + run(M[M.population.eq('youth')], t, 'mental illness, youth') + run(p[p.population.eq('elderly')], t, 'elderly') \
        + run(p[p.group.eq('physical illness')], t, 'physical illness, not the large stroke trials') + run(p[~p.group.eq('stroke')], t, 'all trials except the three large stroke trials') + run(q[q.group.eq('mental illness')], t, 'mental illness, tables with a threshold included') + run(q[q.group.eq('mental illness') & q.population.eq('youth')], t, 'youth, tables with a threshold included')
Q = pd.DataFrame(rows).round(3); Q.to_csv(H/'harms_pooled2.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 230, 'display.max_rows', 500, 'display.max_colwidth', 60)
    if '-v' in sys.argv: t = sys.argv[-1]; print(D[D.term.eq(t)][['trial', 'group', 'population', *C, 'use', 'src']].sort_values(['group', 'use']).to_string(index=False)); print(Q[Q.term.eq(t)].to_string(index=False))
    else:
        for w in ('mental illness, all ages', 'mental illness, adults', 'mental illness, youth'):
            x = Q[Q.who.eq(w) & Q.trials.ge(2)]; b = Q[Q.who.eq('mental illness, round 1 only')].set_index('term'); print('\n', w); print(x.assign(round1=[f"{b.rr.get(t, np.nan):.2f} k{b.trials.get(t, 0):.0f}" for t in x.term]).drop(columns=['who', 'pred_lo', 'pred_hi']).round(2).to_string(index=False))
