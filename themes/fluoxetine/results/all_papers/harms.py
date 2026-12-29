"""harms.py: merge work/harms_*.csv into harms.csv, then pool side effects of fluoxetine v placebo -> harms_pooled.csv. Risk ratios, REML random effects,
Hartung-Knapp interval (plain interval for 2 or 3 trials). One trial counts once. Every manual choice is in the tables below.  Usage: harms.py [-v 'term']"""
import glob, os, re, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../efficacy'); from pool import *
F = sorted(glob.glob(H + '/work/harms_*.csv')); D = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False).assign(batch=os.path.basename(f)[6:-4]) for f in F], ignore_index=True)
# never pooled: why
OUT = {'relapse phase (everyone had taken fluoxetine first)': ['Amsterdam & Shults 2005', 'Amsterdam & Shults 2010', 'Emslie 2004 (relapse phase)', 'Emslie 2008', 'Gilaberte 2001', 'Kaye 2001', 'Martenyi 2002 relapse prevention',
          'Martenyi 2006 relapse phase (veterans in Martenyi 2002)', 'McGrath 2006', 'McGrath 2006, residual symptoms (2011)', 'Michelson 1998 continuation phase', 'Reimherr 1998', 'Reimherr 1998 continuation (Michelson 1999)',
          'Romano 2001', 'Romano 2002', 'Stewart 1998', 'Bloch 2001', 'Krupitsky 2006', 'Montgomery 1994'],
       'crossover, the same people in both arms': ['Christenson 1991', 'Goldenberg 1996', 'Hollander 2005', 'Kim & Seo 1998', 'Max 1992', 'Menkes 1992', 'Menkes 1992 (1993 report)', 'Ramaekers 1995', 'Riddle 1992', 'Scahill 1997', 'Streichenwein 1995', 'Su 1997', 'Lawton 1995'],
       'second report of a pooled trial': ['Choi-Kwon 2007 (part of Choi-Kwon 2006)', 'Cornelius 1997 (1-year follow-up)', 'Kranzler 1995 (type A/B reanalysis)', 'TADS RIAT reanalysis 2025', 'Tollefson & Holman 1993'],
       'company pool, overlaps the single trials': ['Beasley 1992, pooled fixed-dose trials', 'Goldstein 1995 (4 Lilly trials pooled)', 'Lilly obesity pool (Wise 1992)', 'Lilly trials, pregnancies during trials', 'all placebo-controlled US trials', 'double-blind phases only',
          'pooled comparative trials', 'pooled fixed-dose studies (Wernicke)', 'trials with placebo and tricyclic arms', 'Duloxetine studies 1 and 2, pooled (Mallinckrodt 2007)'],
       'arms not as randomised, or not randomised': ['Naranjo 1994', 'Robinson 2000', 'Gorelick 1992'],
       'other drug form, rare dosing or healthy volunteers': ['Steiner 1998 (S-fluoxetine)', 'Mattos 2008', 'Berlin 1998'],
       'both arms on atomoxetine': ['Kratochvil 2005']}
OUT = {t: why for why, ts in OUT.items() for t in ts}
# the paper prints single side effects only when they were more frequent on fluoxetine or significant: ratios too high. Dropouts and 'any side effect' are still used.
ONESIDED = ['FBNC 1992', 'Goldstein 1995', 'Niaura 2002', 'Judd 2004', 'McGrath 2000', 'Heiligenstein 1994', 'Davidson 2004 fluoxetine v placebo', 'Davidson 2004 fluoxetine added to group CBT', 'Rudolph & Feiger 1999', 'TADS 2004', 'Kobak 2002',
            'Marcus 1990', 'Geller 2001', 'Michelson 2001', 'Jarrett 2013', 'Martenyi 2006 (veterans in Martenyi 2002)', 'Fisch 2003 (Hoosier Oncology Group)', 'YoDA-C 2019', 'Vanelle 1997', 'Hellerstein 1993', 'Rabkin 1999', 'Birmaher 2003']
GENERAL = ['any side effect', 'serious side effect', 'left for any reason', 'left because of side effects', 'left because of no effect', 'death', 'suicide', 'suicide attempt', 'suicidal event', 'suicidal thoughts', 'self-harm', 'mania', 'seizure', 'fracture', 'fall', 'bleeding', 'hyponatraemia']
STROKE = ['AFFINITY 2020', 'EFFECTS 2020', 'FOCUS 2019']
MENTAL = ['depression', 'bipolar', 'anxiety', 'PTSD', 'panic', 'OCD', 'bulimia', 'binge', 'anorexia', 'premenstrual', 'autism', 'schizophrenia', 'dysthymia', 'body dysmorphic', 'depersonalisation', 'aggression', 'Tourette', 'hair pulling', 'cocaine', 'alcohol', 'smoking', 'opioid']
num = lambda s: pd.to_numeric(s, errors='coerce')
for c in ('n_flx', 'n_cmp', 'events_flx', 'events_cmp'): D[c + '_'] = num(D[c])
def use(r):
    if r.comparator != 'placebo': return 'comparator is not placebo'
    if r.trial in OUT: return OUT[r.trial]
    if r[['n_flx_', 'n_cmp_', 'events_flx_', 'events_cmp_']].isna().any(): return 'no counts for both arms'
    if re.search(r'part of .{0,40}(do not add|bleeding|stroke)|do not pool|ONLY REPORTED|Cohort', r.note): return 'part of another row, or only shown because significant'
    if r.trial in ONESIDED and r.term not in GENERAL: return 'one-sided table'
    return 'pooled'
D['use'] = D.apply(use, axis=1)
def group(r):
    if r.trial in STROKE: return 'stroke'
    if r.condition in ('depression medical illness',) or r.population == 'physical illness': return 'physical illness'
    return 'mental illness' if any(m.lower() in r.condition.lower() for m in MENTAL) and 'after stroke' not in r.condition else 'other'
D['group'] = D.apply(group, axis=1)
def dose(r):
    d = r.dose_mg.lower(); mean = re.search(r'mean[a-z ]*(\d+\.?\d*)', d); nums = [float(x) for x in re.findall(r'\d+\.?\d*', d.split('(')[0])]
    if not nums or 'kg' in d: return ''
    if max(nums) <= 20: return '20 mg or less'
    if min(nums) >= 60 or (mean and float(mean[1]) >= 48): return 'about 50 mg or more'
    return 'in between'
D['dose_group'] = D.apply(dose, axis=1)
D.drop(columns=[c for c in D if c.endswith('_')]).to_csv(H + '/harms.csv', index=False)
P = D[D.use.eq('pooled')].drop_duplicates(['trial', 'paper', 'term'])
def run(q, term, label):
    q = q[(q.events_flx_ + q.events_cmp_) > 0]          # trials without any event say nothing about a ratio
    if not len(q): return None
    m = meta(*zip(*[logrr(*x) for x in q[['events_flx_', 'n_flx_', 'events_cmp_', 'n_cmp_']].to_numpy()])); lo, hi = ('plo', 'phi') if m['k'] <= 3 else ('lo', 'hi')
    a, n, c, d = q[['events_flx_', 'n_flx_', 'events_cmp_', 'n_cmp_']].sum()
    # absolute difference: pooled ratio applied to the median placebo rate would hide small trials; use the crude placebo rate x (RR-1)
    pc = c/d; rr = np.exp(m['est']); return dict(term=term, who=label, trials=m['k'], n_flx=int(n), n_pbo=int(d), ev_flx=int(a), ev_pbo=int(c), pct_flx=100*a/n, pct_pbo=100*pc, rr=rr, lo=np.exp(m[lo]), hi=np.exp(m[hi]), i2=m['i2'], extra_per_100=100*pc*(rr-1), extra_lo=100*pc*(np.exp(m[lo])-1), extra_hi=100*pc*(np.exp(m[hi])-1))
rows = []
for term in sorted(P.term.unique()):
    t = P[P.term.eq(term)]; M = t[t.group.eq('mental illness')]
    for lab, q in {'mental illness, all ages': M, 'mental illness, adults': M[M.population.eq('adults')], 'mental illness, youth': M[M.population.eq('youth')], 'elderly': t[t.population.eq('elderly')], 'mental illness, 20 mg or less': M[M.dose_group.eq('20 mg or less')],
                   'mental illness, about 50 mg or more': M[M.dose_group.eq('about 50 mg or more')], 'all trials except the three large stroke trials': t[~t.group.eq('stroke')], 'without Niaura 2002 (mental illness)': M[M.trial.ne('Niaura 2002')], 'physical illness, not the large stroke trials': t[t.group.eq('physical illness')], 'three large stroke trials': t[t.group.eq('stroke')]}.items():
        r = run(q, term, lab)
        if r: rows.append(r)
    # sensitivity: put the one-sided tables back
    q = D[(D.use.isin(['pooled', 'one-sided table'])) & D.term.eq(term) & D.group.eq('mental illness')].drop_duplicates(['trial', 'paper', 'term'])
    r = run(q, term, 'mental illness, one-sided tables included'); rows += [r] if r else []
R = pd.DataFrame(rows).round(4); R.to_csv(H + '/harms_pooled.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 220, 'display.max_rows', 500)
    if '-v' in sys.argv:
        t = sys.argv[sys.argv.index('-v')+1]; print(D[D.term.eq(t) & D.comparator.eq('placebo')][['trial', 'group', 'population', 'dose_group', 'dose_mg', 'events_flx', 'n_flx', 'events_cmp', 'n_cmp', 'use']].sort_values(['use', 'trial']).to_string(index=False)); print(R[R.term.eq(t)].to_string(index=False))
    else:
        print(D.use.value_counts().to_string()); x = R[R.who.eq('mental illness, all ages') & R.trials.ge(3)].sort_values('rr', ascending=False); print(x.drop(columns=['who']).round(2).to_string(index=False))
