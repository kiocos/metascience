"""life.py: merge work/life_*.csv into life.csv; pool daily functioning and quality of life, fluoxetine v placebo -> life_pooled.csv. Positive = better on fluoxetine.
One measure per trial, chosen by rule, not by result: patients' ratings = SF-36 mental health if printed, else the broadest scale, else the mean of the printed parts; clinicians' ratings = GAF, CGAS, GAS or SOFAS.
Relapse phases and crossovers are left out. The rows by group leave out selectively printed results. Values are those in life.csv (page numbers there); where a paper prints only a difference and its interval, the SD is worked back from it."""
import glob, os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../efficacy'); from pool import *
D = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False).assign(batch=os.path.basename(f)[5:-4]) for f in sorted(glob.glob(H + '/work/life_*.csv'))], ignore_index=True); D.to_csv(H + '/life.csv', index=False)
def ms(m1, s1, n1, m2, s2, n2, lower=False): g, v = smd(m1, s1, n1, m2, s2, n2); return (-g if lower else g), v
def ci(d, lo, hi, n1, n2, sd=None): sd = sd or (hi-lo)/3.92/np.sqrt(1/n1+1/n2); g = d/sd*(1-3/(4*(n1+n2-2)-1)); return g, 1/n1+1/n2+g*g/(2*(n1+n2))
def avg(*gs): return np.mean([g for g, v in gs]), gs[0][1]                       # parts of one scale: mean effect, variance of one part (cautious)
# trial: (effect, who, note)
SELF = {'McGrath 2000': (ci(3.4*1, 0, 0, 49, 52, sd=1/np.sqrt(1/49+1/52)), 'depression', 'SF-36 mental health, from t = 3.4; the other 7 parts did not differ', 1), 'Nemeroff & Thase 2007': (ms(52.8, 9.8, 87, 50.9, 11.5, 81), 'depression', 'General Life Functioning Scale', 0),
 'Tollefson 1995 (SF-36: Heiligenstein 1995)': (ci(4.7, 1.7, 7.7, 261, 271), 'depression', 'SF-36 mental health, aged 60 and over', 0), 'TADS 2004 (reanalysis 2025)': (ci(.22, -2.75, 3.18, 76, 73, sd=10.55), 'depression', 'PQ-LES-Q, adjusted; aged 12-17', 0),
 'YoDA-C 2019': (ci(4.4, -1.1, 9.8, 76, 77), 'depression', 'Q-LES-Q; both arms had CBT; aged 15-25', 0), 'Judd 2004': (avg(ms(76.6, 22.9, 77, 74.5, 22.9, 76), ms(71, 37, 77, 69.3, 37, 76)), 'depression', 'SF-36 social and emotional role; minor depression', 0),
 'Rabkin 1999': (ms(51, 12.2, 28, 49.5, 8.7, 17), 'physical illness', 'Q-LES-Q; HIV', 0), 'Fisch 2003': (ms(7.2, 14, 64, 5.2, 13, 64), 'physical illness', 'FACT-G, best change; advanced cancer', 0), 'Razavi 1996': (ms(8.4, 2, 30, 8.2, 1.9, 39), 'physical illness', 'Spitzer index; cancer', 0),
 'Kobak 2002': (ms(13.47, 16.72, 30, 10, 12.24, 30), 'anxiety, OCD, PTSD', 'SF-36 mental health; social anxiety', 0), 'Connor 1999': (ms(7.8, 7.4, 25, 14, 9.2, 24, True), 'anxiety, OCD, PTSD', 'Sheehan Disability Scale; PTSD', 0), 'Hertzberg 2000': (ms(24, 6, 6, 25, 5, 6, True), 'anxiety, OCD, PTSD', 'Sheehan Disability Scale; PTSD', 0),
 'Martenyi 2002, veterans only': (ci(15.2, 15.2-1.96*3.37, 15.2+1.96*3.37, 110, 34), 'anxiety, OCD, PTSD', 'SF-36 mental health; six of eight scales not printed; PTSD', 1), 'Michelson 1998': (ms(-5.3, 7.3, 60, -4.6, 6, 57, True), 'anxiety, OCD, PTSD', 'Sheehan Disability Scale; panic', 0),
 'Michelson 2001': (avg(ms(-4.1, 3, 90, -2.5, 3.4, 90, True), ms(-4.2, 2.9, 90, -2.8, 3.5, 90, True), ms(-3.6, 2.7, 90, -2.6, 3.4, 90, True)), 'anxiety, OCD, PTSD', 'Sheehan Disability Scale, three parts; panic', 0),
 'Geller 2001': (ms(-16.4, 19.2, 55, -7.1, 15.4, 28, True), 'anxiety, OCD, PTSD', 'Child OCD Impact Scale', 0), 'Liebowitz 2002': (ms(38.44, 30.43, 18, 53.95, 41.97, 21, True), 'anxiety, OCD, PTSD', 'Child OCD Impact Scale, parent', 0), 'Phillips 2002': (ms(56.6, 21.1, 34, 47.5, 21.3, 33), 'anxiety, OCD, PTSD', 'SF-36 mental health; body dysmorphic disorder', 0),
 'Miner 2002': (avg(ms(-2.74, 3.69, 167, -1.5, 3.4, 80, True), ms(-2.86, 3.5, 167, -2.17, 3.58, 80, True), ms(-3.21, 3.71, 167, -2.21, 3.4, 80, True)), 'premenstrual dysphoria', 'Sheehan Disability Scale, three parts', 0), 'Cohen 2002': (ms(-5.1, 3.2, 83, -3.9, 2.9, 86, True), 'premenstrual dysphoria', 'daily record, social functioning', 0),
 'Walsh 2006': (ms(51.7, 12.33, 43, 52.15, 13.62, 40), 'eating disorders', 'Q-LES-Q; anorexia', 0), 'Devlin 2005': (ms(7.79, 5.06, 60, 7.27, 5.04, 56, True), 'eating disorders', 'Inventory of Interpersonal Problems; binge eating', 0)}
CLIN = {'Emslie 1997': (ms(63.9, 12.9, 48, 60.1, 14.8, 48), 'depression', 'CGAS', 0), 'Emslie 2002': (ci(2.2, -1, 5.4, 104, 86), 'depression', 'GAF', 0), 'TADS 2004 (reanalysis 2025)': (ci(3.72, -.2, 7.65, 78, 70, sd=12.34), 'depression', 'CGAS', 0), 'YoDA-C 2019': (ci(1.5, -2.5, 5.6, 76, 77), 'depression', 'SOFAS; both arms had CBT', 0),
 'Judd 2004': (ms(74.7, 8, 78, 73, 8, 79), 'depression', 'GAF; minor depression', 0), 'Vanelle 1997': (ms(14.6, 11.7, 60, 10.4, 14.9, 30), 'depression', 'GAF; dysthymia', 0), 'Cornelius 1997': (ms(16.8, 14.5, 25, 5.2, 17, 26), 'depression', 'GAS; with alcohol dependence', 0), 'Findling 2009': (ms(16.56, 14, 16, 14.71, 14.03, 14), 'depression', 'CGAS; with substance use', 0),
 'Phillips 2002': (ms(68.9, 15.7, 34, 57, 12.3, 33), 'anxiety, OCD, PTSD', 'GAF; body dysmorphic disorder', 0), 'Kobak 2002': (ms(4.8, 6.96, 30, 5.33, 8.01, 30), 'anxiety, OCD, PTSD', 'GAF; social anxiety', 0), 'Birmaher 2003': (ms(70.3, 15, 28, 61.2, 10.9, 31), 'anxiety, OCD, PTSD', 'CGAS; childhood anxiety', 0), 'Beidel 2007': (ms(6.8, .8, 33, 6.2, .7, 32), 'anxiety, OCD, PTSD', 'CGAS; childhood social anxiety', 0),
 'Goff 1995': (ms(44.8, 7, 20, 44.6, 7.3, 21), 'schizophrenia', 'GAS', 0)}
# patients' own rating 'much or very much better': counts
PGI = {'Byerley 1988': (13, 32, 4, 31), 'Heiligenstein 1994': (25, 41, 18, 42), 'Nemeroff & Thase 2007': (51, 98, 37, 98), 'Tollefson 1995': (134, 328, 103, 330), 'Kobak 2002': (13, 30, 9, 30), 'Phillips 2002': (14, 34, 6, 33), 'Geller 2001': (42, 71, 7, 32)}
out = []
def add(lab, who, items):
    m = meta([x[0][0] for x in items.values()], [x[0][1] for x in items.values()]); lo, hi = ('plo', 'phi') if m['k'] <= 3 else ('lo', 'hi'); out.append(dict(rated_by=lab, who=who, trials=m['k'], g=m['est'], lo=m[lo], hi=m[hi], i2=m['i2'], names='; '.join(items)))
for lab, T in (('patients or parents', SELF), ('clinicians (GAF, CGAS and similar)', CLIN)):
    add(lab, 'all', T); add(lab, 'all, without selectively printed results', {k: v for k, v in T.items() if not v[3]})
    for c in dict.fromkeys(v[1] for v in T.values()): add(lab, c, {k: v for k, v in T.items() if v[1] == c and not v[3]})
m = meta(*zip(*[logrr(*x) for x in PGI.values()])); a = np.array(list(PGI.values())).sum(0)
out.append(dict(rated_by="patients: 'much or very much better' (risk ratio)", who='all', trials=m['k'], g=np.exp(m['est']), lo=np.exp(m['lo']), hi=np.exp(m['hi']), i2=m['i2'], names='; '.join(PGI) + f' | {a[0]}/{a[1]} v {a[2]}/{a[3]}'))
R = pd.DataFrame(out).round(4); R.to_csv(H + '/life_pooled.csv', index=False)
pd.DataFrame([dict(rated_by=l, trial=k, group=v[1], measure=v[2], selective=v[3], g=v[0][0], se=np.sqrt(v[0][1])) for l, T in (('self', SELF), ('clinician', CLIN)) for k, v in T.items()]).round(3).to_csv(H + '/life_trials.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 220, 'display.max_colwidth', 60); print(R.to_string(index=False)); print(pd.read_csv(H + '/life_trials.csv').to_string(index=False))
