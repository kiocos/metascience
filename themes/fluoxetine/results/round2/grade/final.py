"""final.py: join the two GRADE raters -> grade.csv. Where they differ the lower certainty is kept (the packets hold the numbers; DECIDE lists the outcomes I settled by hand, with the reason)."""
import json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; o = pd.read_csv(H/'outcomes.csv').set_index('id').outcome; L = ['very low', 'low', 'moderate', 'high']; A = {(r, z['id']): z for r in (1, 2) for k in 'AB' for z in json.load(open(H/f'rater{r}_{k}.json'))}
DECIDE = {'B20': ('low', 'one rater lacked the 53-trial pool in adults without major depression: 41 of 7,066 v 26 of 4,382, risk ratio 0.82 (0.52 to 1.30)')}
rows = []
for i in o.index:
    a, b = A[1, i], A[2, i]; m = min(a['any']['certainty'], b['any']['certainty'], key=L.index); n = min(a['matters']['certainty'], b['matters']['certainty'], key=L.index); ya, yb = a['matters'].get('yes_no'), b['matters'].get('yes_no')
    why = lambda z: '; '.join(f'{k}: {v}' for k, v in z['why'].items() if v and str(z['any'].get(k, 0)) != '0' or str(z['matters'].get(k, 0)) != '0')
    rows.append(dict(id=i, outcome=o[i], certainty=DECIDE.get(i, (m,))[0], rater1=a['any']['certainty'], rater2=b['any']['certainty'], matters=ya if ya == yb else 'cannot tell', certainty_matters=n, matters1=f"{ya}, {a['matters']['certainty']}", matters2=f"{yb}, {b['matters']['certainty']}", verdict1=a['verdict'], verdict2=b['verdict'], plain=a['plain'], why1=why(a), why2=why(b), doubt1=a.get('doubt'), doubt2=b.get('doubt'), decided=DECIDE.get(i, ('', ''))[1]))
D = pd.DataFrame(rows); D.to_csv(H/'grade.csv', index=False)
d = [abs(L.index(r.rater1)-L.index(r.rater2)) for r in D.itertuples()]; print('any: same', d.count(0), 'one step', d.count(1), 'more', sum(x > 1 for x in d), '| matters yes/no same', (D.matters1.str.split(',').str[0] == D.matters2.str.split(',').str[0]).sum(), '| verdict same', (D.verdict1 == D.verdict2).sum()); print(D.certainty.value_counts().to_dict()); print(D[['id', 'certainty', 'matters', 'certainty_matters']].to_string())
