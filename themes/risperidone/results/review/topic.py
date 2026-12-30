"""topic.py: print facts by topic. Usage: topic.py N WIDTH 'topic[:regex[:design regex]]' ..."""
import sys, pandas as pd
F=pd.read_csv('facts.csv',dtype=str,keep_default_na=False); F=F[F.validity.ne('not reliable')]; n,w=int(sys.argv[1]),int(sys.argv[2])
for a in sys.argv[3:]:
    t,*x=a.split(':'); q=F[F.topic.eq(t)]
    if x and x[0]: q=q[(q.claim+q.numbers).str.contains(x[0],case=False)]
    if len(x)>1: q=q[q.design.str.contains(x[1])]
    q=q.assign(c=q.certainty.map({'high':0,'moderate':1,'low':2}).fillna(3)).sort_values('c',kind='stable').head(n)
    print(f'\n=== {a}'); [print(f'- [{r.paper}|{r.design[:12]}|{r.certainty}] {r.claim} || {r.numbers[:w]}') for r in q.itertuples()]
