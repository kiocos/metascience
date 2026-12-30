import json, pathlib, pandas as pd, numpy as np
H = pathlib.Path(__file__).resolve().parent; R = H.parent; D = pd.read_csv(R/'pool_trials.csv', dtype=str, keep_default_na=False); E = pd.read_csv(R/'efficacy.csv', dtype=str, keep_default_na=False); E['key'] = E.paper + '#' + E.groupby('paper').cumcount().astype(str); E = E.set_index('key')
HR = pd.read_csv(R/'harms_rows.csv', dtype=str, keep_default_na=False); MR = pd.read_csv(R/'measures_rows.csv', dtype=str, keep_default_na=False)
KEY = ['left for any reason', 'left because of side effects', 'left because of no effect', 'somnolence', 'extrapyramidal symptoms', 'akathisia', 'antiparkinson medicine used', 'weight gain of 7% or more', 'raised prolactin', 'increased appetite', 'stroke', 'death', 'serious side effect']
L = {}
for r in D[D.key.ne('')].itertuples():
    e = E.loc[r.key]; k = (r.paper, e.comparator); t = L.setdefault(r.key, dict(id=r.key, paper=r.paper, trial=r.trial, comparison=f'risperidone ({e.dose_mg}) v {e.comparator}' + (f' ({e.cmp_dose})' if e.cmp_dose else ''), outcome=e.outcome, scale_or_response=e.resp_def, weeks=e.weeks, design=e.design, arms_note=r.note if 'arm' in r.note else ''))
    if (r.paper, e.comparator) not in [(x['paper'], x.get('_c')) for x in L.values() if 'harm_terms' in x]:
        h = [z for z in KEY if ((HR.paper == r.paper) & (HR.comparator == e.comparator) & (HR.term == z)).any()] + [z for z in ('weight, kg', 'prolactin, ng/mL') if ((MR.paper == r.paper) & (MR.comparator == e.comparator) & (MR.measure == z)).any()]
        if h: t['harm_terms'] = h; t['_c'] = e.comparator
ps = sorted({t['paper'] for t in L.values()}, key=lambda p: (min(D.index[D.paper == p]), p)); N = 11; b = [[] for _ in range(N)]; load = np.zeros(N)
for p in sorted(ps, key=lambda p: -sum(3 + len(t.get('harm_terms', []))/2 for t in L.values() if t['paper'] == p)):
    i = int(load.argmin()); T = [t for t in L.values() if t['paper'] == p]; b[i] += T; load[i] += sum(3 + len(t.get('harm_terms', []))/2 for t in T) + 3
for i, T in enumerate(b): [t.pop('_c', 0) for t in T]; (H/f'task_{i:02d}.json').write_text(json.dumps(T, indent=1, ensure_ascii=False))
print(len(L), 'tasks', len(ps), 'papers', [len(T) for T in b], load.round())
