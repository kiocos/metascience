import sys, eff, re, pandas as pd
D=eff.load(); z=D.query(sys.argv[1],engine='python'); N=int(sys.argv[2])
f=lambda x:'' if pd.isna(x) else f'{x:g}'
for r in z.sort_values(['comparator','trial','use'],ascending=[True,True,False]).itertuples():
    m=f"{f(r.mean_ris)}({f(r.sd_ris)}){f(r.n_ris)}v{f(r.mean_cmp)}({f(r.sd_cmp)}){f(r.n_cmp)}" if pd.notna(r.mean_ris) else '-'; p=f"{f(r.resp_ris)}/{f(r.resp_n_ris)}v{f(r.resp_cmp)}/{f(r.resp_n_cmp)} {r.resp_def[:16]}" if pd.notna(r.resp_ris) else '-'
    print(f"{r.paper}#{r.row}|{re.sub(r'[(].*','',r.trial)[:24]}|{r.condition[:12]}|{r.comparator[:12]}|{r.use[0]}{'S' if r.design=='secondary report' else ''}|{r.dose_mg[:8]}v{r.cmp_dose[:10]}|{r.weeks}|{r.outcome[:18]} {r.kind[:1]}|{m}|g{r.g:.2f}|{p}|{r.q_overall}|{r.note[:N]}")
