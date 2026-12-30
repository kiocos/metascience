"""ctgov_results.py: posted results of registered trials with a risperidone arm and a placebo arm -> ctgov_results.csv (symptom scales and deaths / serious events)"""
import json, urllib.request, pathlib, re, pandas as pd
H = pathlib.Path(__file__).resolve().parent; D = pd.read_csv(H/'ctgov.csv', dtype=str, keep_default_na=False)
C = D[D.alloc.eq('RANDOMIZED') & D.results.eq('True') & (D.arms + D.drugs).str.contains('placebo|vehicle', case=False)]; out = []
for n in C.nct:
    d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://clinicaltrials.gov/api/v2/studies/{n}', headers={'User-Agent': 'python'}), timeout=60)); r = d.get('resultsSection', {})
    for o in r.get('outcomeMeasuresModule', {}).get('outcomeMeasures', []):
        g = {x['id']: x['title'] for x in o.get('groups', [])}
        if not (any(re.search('risper|RBP|perseris', t, re.I) for t in g.values()) and any(re.search('placebo|vehicle', t, re.I) for t in g.values())): continue
        if not re.search('PANSS|Positive and Negative|BPRS|YMRS|MADRS|CAPS|respon|relapse|ABC|Aberrant|BARS|NPI|aggress|YBOCS|Y-BOCS|CGI', o['title'], re.I): continue
        N = {}
        for dn in o.get('denoms', []):
            for c in dn['counts']: N[c['groupId']] = c['value']
        for cl in o.get('classes', []):
            for ca in cl.get('categories', []):
                for m in ca.get('measurements', []): out.append(dict(nct=n, type=o['type'], outcome=o['title'][:110], time=o.get('timeFrame', '')[:50], cls=cl.get('title', '')[:50], cat=ca.get('title', '')[:30], arm=g.get(m['groupId'], '')[:60], n=N.get(m['groupId']), param=o.get('paramType'), disp=o.get('dispersionType'), value=m.get('value'), spread=m.get('spread'), lo=m.get('lowerLimit'), hi=m.get('upperLimit')))
R = pd.DataFrame(out); R.to_csv(H/'ctgov_results.csv', index=False); print(len(C), 'trials asked', R.nct.nunique(), 'with a symptom result')
T = D.set_index('nct').title
for n, q in R.groupby('nct', sort=False):
    print(f'\n## {n} {T[n][:100]}'); z = q[q.type.eq('PRIMARY') | q.outcome.str.contains('PANSS.*total|total.*PANSS|respon|YMRS|MADRS', case=False)]
    for (o, t, c, k), a in list(z.groupby(['outcome', 'time', 'cls', 'cat'], sort=False))[:5]: print(' -', o, '|', t, '|', c, k); [print(f'     {r.arm[:44]}: {r.value} ({r.disp} {r.spread}) n{r.n}') for r in a.itertuples() if re.search('risper|RBP|placebo|vehicle', r.arm, re.I)]
