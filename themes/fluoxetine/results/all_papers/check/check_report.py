"""check_report.py: compare the numbers in REPORT.md with the pooled files, and its DOIs with papers.csv."""
import re, os, pandas as pd
B = os.path.dirname(os.path.abspath(__file__)) + '/../'; s = open(B + '../../REPORT.md').read().replace('−', '-'); bad = 0
def need(txt, what):
    global bad; ok = txt in s; bad += not ok; print('ok ' if ok else 'BAD', what, '|', txt)
H = pd.read_csv(B + 'harms_pooled.csv'); h = lambda t, w='mental illness, all ages': H[H.term.eq(t) & H.who.eq(w)].iloc[0]; f2 = lambda r: f'{r.rr:.2f} ({r.lo:.2f} to {r.hi:.2f})'
for t, w in [('orgasm delay', 0), ('sexual dysfunction', 1), ('somnolence', 0), ('decreased appetite', 0), ('tremor', 0), ('nausea', 0), ('insomnia', 0), ('fatigue', 0), ('low libido', 0), ('sweating', 0), ('dyspepsia', 0), ('anxiety', 0), ('diarrhoea', 0), ('left because of side effects', 0), ('left for any reason', 0)]:
    r = h(t, 'mental illness, adults') if w else h(t); need(f'| {r.pct_flx:.0f} v {r.pct_pbo:.0f} | {f2(r)}{"*" if r.trials <= 3 else ""} | {r.trials:.0f} |', t)
for t, l in [('left because of no effect', 'Stop because the drug is not working'), ('left because of side effects', 'Stop because of side effects'), ('nausea', 'Nausea'), ('insomnia', 'Insomnia'), ('sexual dysfunction', 'Sexual problems, when people are asked')]:
    r = h(t, 'mental illness, adults'); need(f'| {l} | {r.pct_flx:.0f} | {r.pct_pbo:.0f} | {abs(r.pct_flx - r.pct_pbo):.0f} ', 'of 100: ' + t)
r = h('suicidal event'); need(f'{r.ev_flx:.0f} of {r.n_flx:.0f} v {r.ev_pbo:.0f} of {r.n_pbo:.0f} (risk ratio {r.rr:.2f}, {r.lo:.2f} to {r.hi:.2f})', 'suicidal event')
L = pd.read_csv(B + 'life_pooled.csv')
for i, r in L.iterrows():
    if r.who in ('all', 'schizophrenia') and 'clin' not in r.rated_by or r.who == 'schizophrenia' or (r.who != 'all' and 'clin' in r.rated_by): continue
    need(f'{r.g:.2f} ({r.lo:.2f} to {r.hi:.2f}) | {r.trials} |', f'life: {r.rated_by[:12]} {r.who}')
P = pd.read_csv(B + '../efficacy/pooled.csv').set_index('condition')
for c in ['Premenstrual dysphoria', 'OCD', 'Bulimia', 'Dysthymia, minor depression', 'Childhood anxiety', 'Panic disorder', 'Depression in physical illness', 'PTSD', 'Social anxiety, adults', 'Binge eating disorder', 'Autism, repetitive behaviour']:
    r = P.loc[c]; few = r.trials <= 3; need(f"{r.g:.2f} ({(r.plain_lo if few else r.lo):.2f} to {(r.plain_hi if few else r.hi):.2f}){'*' if few else ''}", c)
A = pd.read_csv(B + 'all_papers.csv', dtype=str, keep_default_na=False); v = A.validity.value_counts(); u = A.supported.value_counts()
need(f"reliable {v['reliable']}, usable with limits {v['usable with limits']}, not reliable {v['not reliable']}, not evidence on patients {v['not evidence on patients']}", 'validity'); need(f"yes {u['yes']}, partly {u['partly']}, no {u['no']}", 'supported')
M = A[A.batch.ne('efficacy')]; c = lambda x: M.problems.str.split(';').map(lambda z: x in [y.strip() for y in z]).sum()
for x in ['too small', 'numbers contradict', 'benefit overstated', 'multiple outcomes', 'completers only', 'harms not measured well', 'harms played down', 'maker funded', 'rival maker funded', 'funding not stated']: print('   count', x, c(x))
X = pd.read_csv(B + 'harms_active.csv')
for vs, t in [('tricyclics', 'left because of side effects'), ('tricyclics', 'dry mouth'), ('mirtazapine', 'weight gain'), ('venlafaxine', 'nausea'), ('venlafaxine', 'dizziness')]: r = X[X.v.eq(vs) & X.term.eq(t)].iloc[0]; print('  ', vs, t, f'{r.pct_flx:.0f} v {r.pct_cmp:.0f}', r.rr)
known = {d.lower() for d in A.doi if d}; links = {re.sub(r'\)$', '', d).lower() if d.count(')') > d.count('(') else d.lower() for d in re.findall(r'https://doi\.org/([^\s]+?)\)(?=[\s,.;:|*)]|$)', s)}
print(len(links), 'papers cited; not in papers.csv:', sorted(d for d in links if d not in known)); print('PROBLEMS:', bad)
