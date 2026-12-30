"""final.py: joins the raters -> grade.csv. The lowest certainty is kept.
Round 1: raters 1 and 2, all outcomes. Round 2: raters 3 and 4, blind to round 1, only the results against placebo, with the fixed sample-size rule of GRADE.md.
Teenagers with schizophrenia (A02, 158 people) and young people with mania (A06, 131): the raters of round 2 took one step instead of two for size, because of other trials.
Those trials had no placebo group, so that exception is not accepted here and both results lose the second step.
Depression, added to an antidepressant (A17): lowered one step below all four raters, who took nothing off for risk of bias. Reasons in GRADE.md.
Bipolar disorder, relapse (A07): "helps at all" lowered one step below all four raters, because the range (0.42 to 1.08) includes no difference. The site calls nothing a benefit when its range includes none."""
import json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = {i: {x['id']: x for x in json.load(open(H/f'rater{i}.json'))} for i in (1, 2, 3, 4)}; O = pd.read_csv(H/'outcomes.csv'); L = ['very low', 'low', 'moderate', 'high']; rows = []; STRICT = {'A02', 'A06'}; LOWER = {'A17'}; LOWER_ANY = {'A07'}
def low(k, m):
    c = [R[i][k][m]['certainty'] for i in R if k in R[i]]; c += [L[max(0, L.index(R[i][k][m]['certainty']) - 1)] for i in (3, 4) if k in STRICT and R[i][k][m]['imprecision'] == -1]; c = min(c, key=L.index); return L[max(0, L.index(c) - 1)] if k in LOWER or (m == 'any' and k in LOWER_ANY) else c
for r in O.itertuples():
    k = r.id; d = dict(id=k, outcome=r.outcome, certainty_any=low(k, 'any'), certainty_matters=low(k, 'matters'))
    for f, g in (('any', lambda x: x['any']['certainty']), ('mat', lambda x: x['matters']['certainty']), ('yn', lambda x: x['matters']['yes_no']), ('verdict', lambda x: x['verdict']), ('why', lambda x: json.dumps(x['why'])), ('plain', lambda x: x['plain']), ('doubt', lambda x: x.get('doubt', ''))): d |= {f'{f}{i}': g(R[i][k]) if k in R[i] else '' for i in R}
    rows.append(d)
D = pd.DataFrame(rows); D.to_csv(H/'grade.csv', index=False)
for a, b in ((1, 2), (3, 4)):
    q = D[D[f'any{a}'].ne('') & D[f'any{b}'].ne('')]; d = [abs(L.index(x)-L.index(y)) for x, y in zip(q[f'any{a}'], q[f'any{b}'])]; print(f'raters {a} and {b}, any: same', d.count(0), 'one step', d.count(1), 'more', sum(z > 1 for z in d), 'of', len(q))
if __name__ == '__main__': pd.set_option('display.width', 250); print(D[['id', 'outcome', 'certainty_any', 'any1', 'any2', 'any3', 'any4', 'certainty_matters', 'mat1', 'mat2', 'mat3', 'mat4']].to_string(index=False, max_colwidth=46))
