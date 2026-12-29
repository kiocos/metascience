"""compare.py: first reading v blind second reading, number by number -> compare.csv (one row per task, both readings side by side, effect sizes from each) ; prints the disagreements"""
import json, sys, pathlib, glob, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = H.parent; E = R.parent/'efficacy'; sys.path.insert(0, str(E)); from pool import *
T = pd.read_csv(E/'trials.csv', dtype=str, keep_default_na=False); N = pd.read_csv(R/'efficacy2.csv', dtype=str, keep_default_na=False)
tasks = json.load(open(H/'blind/tasks.json')); B = {}
for f in sorted(glob.glob(str(H/'blind/out_*.json'))):
    for x in json.load(open(f)): B[x['id']] = x
K = 'n_flx n_cmp mean_flx sd_flx na_flx mean_cmp sd_cmp na_cmp resp_flx resp_n_flx resp_cmp resp_n_cmp'.split(); fl = lambda v: float(v) if str(v).strip() not in ('', 'None', 'nan') and str(v).replace('.', '', 1).replace('-', '', 1).strip().isdigit() else np.nan
def eff(r):
    v = {k: fl(r.get(k)) for k in K}; out = {}
    if not any(np.isnan(v[k]) for k in ('mean_flx', 'sd_flx', 'na_flx', 'mean_cmp', 'sd_cmp', 'na_cmp')) and v['sd_flx'] > 0 and v['sd_cmp'] > 0:
        g, var = smd(v['mean_flx'], v['sd_flx'], v['na_flx'], v['mean_cmp'], v['sd_cmp'], v['na_cmp']); out['g'] = g if r.get('better') == 'higher' else -g; out['v'] = var
    if not any(np.isnan(v[k]) for k in ('resp_flx', 'resp_n_flx', 'resp_cmp', 'resp_n_cmp')): o, var = logor(v['resp_flx'], v['resp_n_flx'], v['resp_cmp'], v['resp_n_cmp']); out['lor'] = o; out['vlor'] = var
    return out
def first(t):
    if t['id'].count(' :: ') == 1:
        q = T[T.trial.eq(t['trial']) & T.paper.eq(t['paper'])]; q = q[~q.condition.eq('alcohol')] if t['pool'] == 'Depression with addiction' else q[q.condition.eq('alcohol')] if t['pool'] == 'Alcohol, drinking' else q
        r = q.iloc[0].to_dict(); return {**{k: r.get(k.replace('_cmp', '_pbo')) for k in K}, 'better': r['better'], 'outcome': r['outcome']}
    q = N[N.paper.eq(t['paper']) & N.comparator.str.contains('placebo|no added drug|calcium|menopa')]; r = q.iloc[int(t['id'].split(' :: ')[-1])].to_dict(); return {**{k: r.get(k) for k in K}, 'na_flx': r['n_flx'], 'na_cmp': r['n_cmp'], 'n_flx': '', 'n_cmp': '', 'better': r['better'], 'outcome': r['outcome']}
rows = []
for t in tasks:
    a = first(t); b = B.get(t['id'], {}); ea, eb = eff(a), eff(b)
    rows.append(dict(id=t['id'], pool=t['pool'], paper=t['paper'], trial=t['trial'], found=b.get('found', 'missing'), same=b.get('same_as_task'), g1=ea.get('g'), g2=eb.get('g'), v1=ea.get('v'), v2=eb.get('v'), lor1=ea.get('lor'), lor2=eb.get('lor'), vlor2=eb.get('vlor'), **{k+'_1': a.get(k) for k in K}, **{k+'_2': b.get(k) for k in K}, better1=a['better'], better2=b.get('better'), outcome1=a['outcome'], outcome2=b.get('outcome_used'), sd_source2=b.get('sd_source'), resp_def2=b.get('resp_def'), p2=b.get('p_printed'), quote2=b.get('quote'), note2=b.get('note')))
D = pd.DataFrame(rows); D.to_csv(H/'compare.csv', index=False)
if __name__ == '__main__':
    print(D.found.value_counts().to_string()); d = D[D.found.ne('missing')]; bad = []
    for r in d.itertuples():
        gd = abs((r.g1 or 0)-(r.g2 or 0)) if pd.notna(r.g1) and pd.notna(r.g2) else None; ld = abs(r.lor1-r.lor2) if pd.notna(r.lor1) and pd.notna(r.lor2) else None
        tag = [] + ([f'g {r.g1:.2f} v {r.g2:.2f}'] if gd is not None and gd > .05 else []) + ([f'lnOR {r.lor1:.2f} v {r.lor2:.2f}'] if ld is not None and ld > .1 else []) + (['only first has means'] if pd.notna(r.g1) and pd.isna(r.g2) else []) + (['only second has means'] if pd.isna(r.g1) and pd.notna(r.g2) else []) + (['only first has counts'] if pd.notna(r.lor1) and pd.isna(r.lor2) else []) + (['only second has counts'] if pd.isna(r.lor1) and pd.notna(r.lor2) else [])
        if tag: bad.append((r, tag))
    both = d[d.g1.notna() & d.g2.notna()]; b2 = d[d.lor1.notna() & d.lor2.notna()]; print(f'means in both {len(both)}, within 0.05 SD {(abs(both.g1-both.g2) <= .05).sum()} | counts in both {len(b2)}, within 0.1 ln OR {(abs(b2.lor1-b2.lor2) <= .1).sum()}')
    w = lambda r, s: f"{getattr(r, 'mean_flx_'+s)}/{getattr(r, 'sd_flx_'+s)}/{getattr(r, 'na_flx_'+s)} v {getattr(r, 'mean_cmp_'+s)}/{getattr(r, 'sd_cmp_'+s)}/{getattr(r, 'na_cmp_'+s)}; R {getattr(r, 'resp_flx_'+s)}/{getattr(r, 'resp_n_flx_'+s)} v {getattr(r, 'resp_cmp_'+s)}/{getattr(r, 'resp_n_cmp_'+s)}"
    for r, tag in bad: print(f"\n* {r.pool} | {r.trial[:60]} | {'; '.join(tag)}\n   1: {w(r, '1')} | {str(r.outcome1)[:90]}\n   2: {w(r, '2')} | {str(r.outcome2)[:120]}\n   note: {str(r.note2)[:420]}")
