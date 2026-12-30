"""fill_report.py: replace placeholders in ../../REPORT.md with final counts from the saved records."""
import glob, json, pathlib, re, sys, collections, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]/'REPORT.md'
P = pd.read_csv(H/'papers.csv', dtype=str, keep_default_na=False)
core = P[P.about_clonazepam.eq('yes') & P.source.eq('full text') & P.validity.ne('')]
# exact problem counts from raw JSON
prob = collections.Counter(); cases = collections.Counter(); n = 0
for f in glob.glob(str(H/'data/*.json')):
    d = json.load(open(f)); c = d.get('core', {}); q = d.get('quality', {}); n += 1
    if c.get('about_clonazepam') == 'yes' and c.get('source') == 'full text' and c.get('validity', ''):
        for x in c.get('problems') or []: prob[x]+=1
        if q.get('tool') == 'case': cases[q.get('causality','')] += 1
# harms pools
D = pd.read_csv(H/'harms.csv', dtype=str, keep_default_na=False)
for c in ['events_clz','n_clz','events_cmp','n_cmp']: D[c] = pd.to_numeric(D[c].replace('', np.nan), errors='coerce')
D = D[D.comparator.eq('placebo') & D[['events_clz','n_clz','events_cmp','n_cmp']].notna().all(axis=1)].copy()
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import meta, logrr
rows=[]
for r in D.itertuples():
    if r.n_clz<=0 or r.n_cmp<=0: continue
    est,var=logrr(r.events_clz,r.n_clz,r.events_cmp,r.n_cmp); rows.append((r.term,est,var))
R2=pd.DataFrame(rows,columns=['term','est','var'])
pools={}
for term,z in R2.groupby('term'):
    if len(z)<2: continue
    m=meta(z['est'],z['var']); few=m['k']<=3
    pools[term]=(m['k'],np.exp(m['est']),np.exp(m['plo'] if few else m['lo']),np.exp(m['phi'] if few else m['hi']))
def fmt(term):
    if term not in pools: return ('0','— (not pooled)')
    k,rr,lo,hi=pools[term]; return (str(k), f'{rr:.2f} ({lo:.2f} to {hi:.2f})')
V = {
 'FULLTEXT': str((P.source=='full text').sum()), 'ABSTRACT': str((P.source=='abstract only').sum()), 'WRONG': str(P.source.isin(['wrong file','unreadable']).sum()),
 'CORE': str(len(core)), 'MINOR': str((P.about_clonazepam=='minor').sum()), 'NO': str((P.about_clonazepam=='no').sum()),
 'YES': str((core.supported=='yes').sum()), 'PARTLY': str((core.supported=='partly').sum()), 'NO2': str((core.supported=='no').sum()), 'NA': str((core.supported=='not applicable').sum()),
 'REL': str((core.validity=='reliable').sum()), 'USABLE': str((core.validity=='usable with limits').sum()), 'NOTREL': str((core.validity=='not reliable').sum()), 'NOTEVID': str((core.validity=='not evidence on patients').sum()),
 'ROBHIGH': str((core.q_tool.eq('RoB2') & core.q_overall.eq('high')).sum()), 'ROBSOME': str((core.q_tool.eq('RoB2') & core.q_overall.eq('some')).sum()), 'ROBLOW': str((core.q_tool.eq('RoB2') & core.q_overall.eq('low')).sum()),
 'AMCRIT': str((core.q_tool.eq('AMSTAR2') & core.q_overall.eq('critically low')).sum()), 'AMLOW': str((core.q_tool.eq('AMSTAR2') & core.q_overall.eq('low')).sum()), 'AMMOD': str((core.q_tool.eq('AMSTAR2') & core.q_overall.eq('moderate')).sum()), 'AMHIGH': str((core.q_tool.eq('AMSTAR2') & core.q_overall.eq('high')).sum()),
 'RICRIT': str((core.q_tool.eq('ROBINS-I') & core.q_overall.eq('critical')).sum()), 'RISER': str((core.q_tool.eq('ROBINS-I') & core.q_overall.eq('serious')).sum()), 'RIMOD': str((core.q_tool.eq('ROBINS-I') & core.q_overall.eq('moderate')).sum()), 'RILOW': str((core.q_tool.eq('ROBINS-I') & core.q_overall.eq('low')).sum()),
 'CASEPROB': str(cases['probable']), 'CASEPOSS': str(cases['possible']), 'CASEUNL': str(cases['unlikely']), 'CASEN': str(sum(cases.values())),
 'PROB_SMALL': str(prob['too small']), 'PROB_NOCTRL': str(prob['no control group']), 'PROB_BA': str(prob['before-after only']), 'PROB_HARMS': str(prob['harms not measured well']), 'PROB_BENEFIT': str(prob['benefit overstated']), 'PROB_MULTI': str(prob['multiple outcomes']), 'PROB_CONF': str(prob['confounding']), 'PROB_NUMBERS': str(prob['numbers contradict']), 'PROB_NOPRIMARY': str(prob['no primary named']), 'PROB_STATS': str(prob['wrong statistics']), 'PROB_COMPLETERS': str(prob['completers only']), 'PROB_GENERAL': str(prob['generalises too far']),
}
for key, term in [('SOM','somnolence'),('ANY','any side effect'),('DIZ','dizziness'),('SIDE','left because of side effects'),('ANY2','left for any reason')]:
    k,r = fmt(term); V[key+'K']=k; V[key+'RR']=r
V['SOMWORD'] = f'{pools["somnolence"][1]:.1f}' if 'somnolence' in pools else '?'
print(json.dumps(V, indent=1)); sys.exit(0)
s = R.read_text()
for k,v in V.items(): s = s.replace('@@'+k+'@@', v)
R.write_text(s)
print('filled', len(V), 'placeholders; core', len(core), 'saved', n, 'causality', dict(cases))
print('harms', {k:pools.get(k) for k in ['somnolence','any side effect','dizziness','left because of side effects','left for any reason']})
left = re.findall(r'@@[A-Z0-9_]+@@', s); print('unfilled', left)
