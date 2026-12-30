"""final.py: joins the two raters -> grade.csv. Where they differ the lower certainty is kept."""
import json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; a, b = ({x['id']: x for x in json.load(open(H/f'rater{i}.json'))} for i in (1, 2)); O = pd.read_csv(H/'outcomes.csv'); L = ['very low', 'low', 'moderate', 'high']; rows = []
low = lambda k, m: min(a[k][m]['certainty'], b[k][m]['certainty'], key=L.index)
for r in O.itertuples():
    k = r.id; rows.append(dict(id=k, outcome=r.outcome, certainty_any=low(k, 'any'), certainty_matters=low(k, 'matters'), any1=a[k]['any']['certainty'], any2=b[k]['any']['certainty'], mat1=a[k]['matters']['certainty'], mat2=b[k]['matters']['certainty'], yn1=a[k]['matters']['yes_no'], yn2=b[k]['matters']['yes_no'], verdict1=a[k]['verdict'], verdict2=b[k]['verdict'], why1=json.dumps(a[k]['why']), why2=json.dumps(b[k]['why']), plain1=a[k]['plain'], plain2=b[k]['plain'], doubt1=a[k].get('doubt', ''), doubt2=b[k].get('doubt', '')))
D = pd.DataFrame(rows); D.to_csv(H/'grade.csv', index=False)
d = [abs(L.index(x)-L.index(y)) for x, y in zip(D.any1, D.any2)]; print('any: same', d.count(0), 'one step', d.count(1), 'more', sum(z > 1 for z in d), '| same verdict', (D.verdict1 == D.verdict2).sum(), 'of', len(D))
if __name__ == '__main__': pd.set_option('display.width', 250); print(D[['id', 'outcome', 'any1', 'any2', 'mat1', 'mat2', 'yn1', 'yn2', 'verdict1', 'verdict2']].to_string(index=False, max_colwidth=46))
