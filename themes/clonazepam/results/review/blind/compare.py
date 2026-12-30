"""compare.py: first reading against the blind second one -> compare_ratings.csv, compare.csv and a summary."""
import csv, glob, json, math, os, time, collections
R = {}
for f in glob.glob('data/*.json'):
    d = json.load(open(f)); m = time.localtime(os.path.getmtime(f)); d['_src'] = 'other model' if m.tm_mday == 29 and (22, 42) <= m[3:5] <= (22, 51) else 'Claude'; R[d['paper']] = d
num = lambda v: float(str(v).replace(',', '.')) if v not in (None, '') and str(v).replace('.', '', 1).replace(',', '', 1).lstrip('-').isdigit() else None
A = []; B = []; C = collections.defaultdict(collections.Counter)
for f in sorted(glob.glob('blind/out_*.json')):
    for o in json.load(open(f)):
        d = R[o['paper']]; r = o['rating']; c = d['core']; q = d.get('quality') or {}
        ov = r.get('overall') or r.get('q_overall') or ''; row = dict(paper=o['paper'], src=d['_src'], design=c['design'], sup1=c.get('supported'), sup2=r.get('supported'), val1=c.get('validity'), val2=r.get('validity'), q1=q.get('overall', ''), q2=ov, fund1=c.get('funding'), fund2=r.get('funding'), why1=c.get('why_validity'), why2=r.get('why_validity'), whys1=c.get('why_supported'), whys2=r.get('why_supported')); A.append(row)
        for k in ('sup', 'val', 'q', 'fund'):
            if row[k+'2']: C[(d['_src'], k)]['same' if str(row[k+'1']) == str(row[k+'2']) else 'differs'] += 1
        for i, x in enumerate(o.get('comparisons') or []):
            e = (d.get('efficacy') or [])[i] if i < len(d.get('efficacy') or []) and not x.get('added') else {}
            diff = []
            for k in ('mean_clz', 'sd_clz', 'n_clz', 'mean_cmp', 'sd_cmp', 'n_cmp', 'resp_clz', 'resp_n_clz', 'resp_cmp', 'resp_n_cmp'):
                a, b = num(e.get(k)), num(x.get(k))
                if a is None and b is None: continue
                if a is None or b is None: diff.append(f'{k}:{a}>{b}')
                elif abs(a-b) > .03*max(abs(a), abs(b), .01): diff.append(f'{k}:{a}!={b}')
            B.append(dict(paper=o['paper'], src=d['_src'], i=i, added=x.get('added', ''), comparator=x.get('comparator') or e.get('comparator'), outcome1=e.get('outcome'), outcome2=x.get('outcome_used'), same=x.get('same_as_task'), clash='; '.join(z for z in diff if '!=' in z), onesided='; '.join(z for z in diff if '>' in z), note1=e.get('note'), note2=x.get('note'), quote2=x.get('quote')))
for n, L in (('compare_ratings', A), ('compare', B)):
    with open(f'blind/{n}.csv', 'w', newline='') as h: w = csv.DictWriter(h, L[0].keys()); w.writeheader(); w.writerows(L)
for k, v in sorted(C.items()): print(k, dict(v))
print(len(A), 'papers;', len(B), 'comparisons; with a clash', sum(bool(b['clash']) for b in B), '; only one side has a number', sum(bool(b['onesided']) for b in B))
