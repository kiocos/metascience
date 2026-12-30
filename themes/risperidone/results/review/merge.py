"""merge.py: data/*.json -> papers.csv, efficacy.csv, harms.csv, life.csv, facts.csv in this folder."""
import glob, json, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
P, R = [], dict(efficacy=[], harms=[], measures=[], life=[], facts=[])
I = pd.read_csv(H/'index.csv', dtype=str, keep_default_na=False).set_index('folder')
for f in sorted(glob.glob(str(H/'data/*.json'))):
    d = json.load(open(f)); c, t, q = d.get('core') or {}, d.get('trial') or {}, d.get('quality') or {}
    m = I.loc[d['paper']] if d['paper'] in I.index else {}
    r = dict(paper=d['paper'], job=d.get('job', ''), batch=d.get('batch', ''), title=m.get('title', ''), year=m.get('year', ''), group=m.get('group', ''), priority=m.get('priority', ''), relevance=m.get('relevance', ''), metric_type=m.get('type', ''), doi=m.get('doi', ''), pmid=m.get('pmid', ''), **{k: '; '.join(map(str, v)) if isinstance(v, list) else v for k, v in c.items()})
    r |= {'t_' + k: v for k, v in t.items()}
    r |= {'q_' + k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in q.items()}
    P.append(r)
    for k in R:
        for x in d.get(k) or []:
            R[k].append(dict(paper=d['paper'], trial=c.get('trial_name', ''), same_trial_as=c.get('same_trial_as', ''), design=c.get('design', ''), condition=c.get('condition', ''), about=c.get('about_risperidone', ''), job=d.get('job', ''), q_overall=q.get('overall', ''), validity=c.get('validity', ''), **{('row_' + a if a in ('condition', 'trial', 'design') else a): b for a, b in x.items()}))
pd.DataFrame(P).to_csv(H/'papers.csv', index=False)
for k, v in R.items(): pd.DataFrame(v).to_csv(H/f'{k}.csv', index=False)
if __name__ == '__main__': print(len(P), {k: len(v) for k, v in R.items()})
