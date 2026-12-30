"""second blind rating of 42 random papers v the first -> ratings_compare.csv"""
import json,glob,pathlib,pandas as pd
H=pathlib.Path(__file__).resolve().parent
P=pd.read_csv(H.parent/'papers.csv',dtype=str,keep_default_na=False).set_index('paper')
R=[x for f in sorted(glob.glob(str(H/'ratings_out_*.json'))) for x in json.load(open(f))]
d=pd.DataFrame([dict(paper=x['paper'],design=P.design[x['paper']],s1=P.supported[x['paper']],s2=x['supported'],v1=P.validity[x['paper']],v2=x['validity'],q1=P.q_overall[x['paper']],q2=x.get('q_overall'),f1=P.funding[x['paper']],f2=x['funding'],mp=x.get('main_problem')) for x in R]); d.to_csv(H/'ratings_compare.csv',index=False)
print(len(d))
for a in 'svqf': print(a,(d[a+'1'].str.lower()==d[a+'2'].astype(str).str.lower()).sum())
print(pd.crosstab(d.s1,d.s2)); print(pd.crosstab(d.v1,d.v2)); print(pd.crosstab(d.q1,d.q2)); print(d[d.f1!=d.f2][['paper','f1','f2']].to_string(index=False)); print(d[(d.v1!=d.v2)|(d.s1!=d.s2)][['paper','s1','s2','v1','v2']].to_string(index=False))
