"""merge2.py: data/*.json -> papers2.csv (one row per paper: core, trial and quality fields), efficacy2.csv, harms2.csv, life2.csv, facts2.csv"""
import glob, json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; P, R = [], dict(efficacy=[], harms=[], life=[], facts=[])
I = pd.concat([pd.read_csv(H/f, dtype=str, keep_default_na=False).rename(columns={'DOI': 'doi'}) for f in ('index.csv', 'index_old.csv', 'index_abs.csv')]).drop_duplicates('folder').set_index('folder')
for f in sorted(glob.glob(str(H/'data/*.json'))):
    d = json.load(open(f)); c, t, q = d.get('core') or {}, d.get('trial') or {}, d.get('quality') or {}; m = I.loc[d['paper']] if d['paper'] in I.index else {}
    r = dict(paper=d['paper'], job=d.get('job', ''), batch=d.get('batch', ''), title=m.get('title', ''), year=m.get('year', ''), doi=m.get('doi', ''), pmid=m.get('pmid', ''), **{k: '; '.join(v) if isinstance(v, list) else v for k, v in c.items()})
    r |= {'t_' + k: v for k, v in t.items()}; r |= {'q_' + k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in q.items()}; P.append(r)
    for k in R:
        for x in d.get(k) or []: R[k].append(dict(paper=d['paper'], trial=c.get('trial_name', ''), same_trial_as=c.get('same_trial_as', ''), design=c.get('design', ''), condition=c.get('condition', ''), job=d.get('job', ''), q=q.get('overall', ''), validity=c.get('validity', ''), **{('row_' + a if a in ('condition', 'trial', 'design') else a): b for a, b in x.items()}))
pd.DataFrame(P).to_csv(H/'papers2.csv', index=False)
for k, v in R.items(): pd.DataFrame(v).to_csv(H/f'{k}2.csv', index=False)
if __name__ == '__main__': print(len(P), {k: len(v) for k, v in R.items()})
