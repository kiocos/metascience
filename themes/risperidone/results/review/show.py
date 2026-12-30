import sys, eff, pandas as pd, re
D=eff.load(); q=sys.argv[1]; z=D.query(q,engine='python')
y=eff.pd.read_csv('papers.csv',dtype=str,keep_default_na=False).set_index('paper').year
for r in z.sort_values(['condition','comparator','trial']).itertuples():
    print(f"{r.paper}#{r.row}|{r.trial[:38]}|{y[r.paper]}|{r.condition[:22]}|{r.comparator[:14]}|{r.use},{r.design.replace('rct ','')[:11]}|{r.dose_mg[:12]}|{r.weeks}w|{r.outcome[:26]}|{r.kind}|{r.mean_ris}({r.sd_ris}){r.n_ris} v {r.mean_cmp}({r.sd_cmp}){r.n_cmp}|g {r.g:.2f}|resp {r.resp_ris}/{r.resp_n_ris} v {r.resp_cmp}/{r.resp_n_cmp} {r.resp_def[:22]}|{r.q_overall},{r.sd_source[:12]}|{r.note[:int(sys.argv[2]) if len(sys.argv)>2 else 90]}")
