"""make_blind.py: task files for the blind second extraction: every placebo comparison that can enter a pool, with the outcome to read but none of the numbers of the first reading
-> blind/tasks.json (all) and blind/task_<nn>.json (about 9 each)"""
import json, pathlib, re, sys, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = H.parent; E = R.parent/'efficacy'; sys.path.insert(0, str(E))
import io, contextlib
T = pd.read_csv(E/'trials.csv', dtype=str, keep_default_na=False); N = pd.read_csv(R/'efficacy2.csv', dtype=str, keep_default_na=False)
src = (E/'analyse.py').read_text(); POOLS = eval(re.search(r"POOLS = (\{.*?\]\})", src, re.S).group(1))
old = [(p, t) for p, L in POOLS.items() for t in L] + [('Relapse prevention, depression', t) for t in ('Emslie 2004 (relapse phase)', 'Emslie 2008', 'Reimherr 1998', 'Gilaberte 2001', 'McGrath 2006', 'Jarrett 2013')] + \
    [('Stroke, prevention of depression', t) for t in ('FOCUS 2019', 'EFFECTS 2020', 'AFFINITY 2020', 'FLAME 2011 (Chollet)')] + [('Relapse prevention, other', t) for t in ('Romano 2001', 'Romano 2002', 'Martenyi 2002 relapse prevention', 'Michelson 1998 continuation phase')] + \
    [('Aggression', 'Coccaro 1997'), ('Aggression', 'New 2004'), ('Smoking', 'Blondal 1999'), ('Smoking', 'Niaura 2002'), ('Adult depression, outside Cipriani', 'Appleby 1997'), ('Adult depression, outside Cipriani', 'Lam 2016'), ('Adult depression, outside Cipriani', 'Rothschild 2004 trial 1'),
     ('Adult depression, outside Cipriani', 'Rothschild 2004 trial 2'), ('Elderly depression', 'Tollefson 1995 (Fluoxetine Collaborative geriatric trial)'), ('Elderly depression', 'Schatzberg & Roose 2006'), ('Body dysmorphic disorder', 'Phillips 2002'), ('Anorexia', 'Attia 1998'), ('Anorexia', 'Kaye 2001'), ('Anorexia', 'Walsh 2006'), ('Bipolar depression', 'Amsterdam & Shults 2005')]
new = {'PTSD': ['PMID17284128', 'PMID7814344'], 'Relapse prevention, other': ['10.1097--01.jcp.0000155817'], 'Bulimia': ['10.1176--appi.ajp.161.3.556', '10.3109--00048679709065073', '10.1097--00004850-199300840-00017'],
 'Childhood anxiety': ['10.1007--s10578-016-0675-y', '10.1089--cap.2012.0110'], 'Aggression': ['10.4088--jcp.09m05256gry', 'PMID19389333', 'PMID7714224', '10.1016--j.psychres.2015.07.078', 'PMID15096078'],
 'Hypochondriasis': ['10.1097--jcp.0b013e31818d21cf', '10.1176--appi.ajp.2017.16020189'], 'Depression in physical illness': ['10.1007--s10549-007-9841-z', '10.1007--s11255-025-04719-4', '10.1089--acm.2008.0010', 'PMID9632030', 'PMID17274900', '10.1002--(sici)1099-1166(199708)12~8<817'],
 'Depression with addiction': ['10.1016--s0165-0327(01)00419-0'], 'Alcohol, drinking': ['10.1097--00004850-199611020-00005', '10.3109--15622970009150572', 'pmid-21584128'], 'Dysthymia, minor depression': ['PMID15653941'],
 'Adult depression, outside Cipriani': ['10.1016--0006-3223(91)90294-v', '10.1016--j.jad.2006.07.012', '10.1016--j.jpsychires.2003.11.006', '10.1016--s0165-1781(99)00057-8', '10.1016--s0165-1781(99)00010-4', '10.1097--00004850-198610000-00006', '10.1111--j.1600-0447.1988.tb06353.x', '10.1176--ajp.152.4.616', '10.1192--s0007125000297304', 'PMID2236453'],
 'Youth depression': ['10.4103--abr.abr_78_24', 'PMID34919834', 'PMID35033635', '10.1089--cap.2013.0096', '10.1089--cap.2013.0146', '10.1089--cap.2017.0100', '10.1089--cap.2019.0176', '10.1016--j.jaacop.2024.11.002', '10.1089--cap.2023.0080'],
 'Pain and fibromyalgia': ['10.1002--art.1780391111', '10.1016--j.pnpbp.2009.08.013', '10.1016--s0002-9343(01)01089-0', '10.1056--nejm199205073261904', '10.1097--00000539-199608000-00029', '10.1097--jcp.0b013e3180333ed5', '10.3109--03009749409103725'],
 'Premature ejaculation': ['10.1016--s0022-5347(01)62078-0', '10.1016--s0022-5347(01)63940-5', '10.1159--000112607', 'PMID8863556', 'PMID9472846', 'PMID9690692'],
 'Premenstrual dysphoria': ['10.1007--s43032-019-00080-x', '10.1016--s0020-7292(98)00035-6', '10.1016--s0301-2115(97)02741-3', '10.1097--jcp.0b013e31829c7697', '10.4103--abr.abr_49_20', 'PMID1495689', 'PMID2071558', 'PMID37572412', 'PMID9241004'],
 'Relapse prevention, depression': ['10.1192--s0007125000297328', 'PMID10917403', 'PMID11105738'], 'Smoking': ['10.1037--0022-006x.75.1.85', '10.1037--a0037156', '10.1080--10550490490512762', '10.1093--ajcn--62.6.1181', '10.1093--ntr--ntt134'],
 'Stroke, motor recovery': ['10.1016--j.clineuro.2019.105656', '10.1016--j.conctc.2021.100800', '10.1097--wnf.0b013e3181633482', '10.1177--0269215518777791', '10.1177--1545968319860483', 'PMID33373036', 'PMID42155799', 'PMID8685930', '10.1097--00005053-200205000-00005'],
 'Weight': ['10.1002--j.1550-8528.1995.tb00160.x', '10.1002--j.1550-8528.1995.tb00216.x', '10.1002--j.1550-8528.1996.tb00247.x', '10.1007--bf03343724', '10.1016--0026-0495(95)90077-2', '10.1038--ijo.2013.225', '10.1038--npp.1993.56', '10.1111--j.1464-5491.1994.tb00238.x',
   '10.1111--j.1464-5491.1995.tb00505.x', '10.1159--000177857', '10.1590--s0004-27302006000600007', 'PMID1317828', 'PMID1646182', 'PMID2583918', 'PMID3501994', 'PMID8389333', 'PMID8186809', 'PMID1319975', 'PMID1338388'],
 'Migraine and headache': ['10.1046--j.1468-2982.1998.1805283.x', '10.1046--j.1526-4610.1999.3910716.x', '10.1111--j.1526-4610.1992.hed3202101.x', '10.1111--j.1526-4610.1994.hed3409497.x', '10.1590--s0004-282x2005000400001'],
 'Hot flushes': ['10.1200--jco.2002.20.6.1578', '10.1097--00042192-200512010-00006'], 'Chronic fatigue': ['10.1016--s0140-6736(96)91345-8', '10.1192--bjp.172.6.485']}
O, seen = [], set()
for p, t in old:
    q = T[T.trial.eq(t)]; q = q[~q.condition.eq('alcohol')] if p == 'Depression with addiction' else (q[q.condition.eq('alcohol')] if p == 'Alcohol, drinking' else q)
    if q.empty: print('!! not found', p, t); continue
    r = q.iloc[0]; O.append(dict(id=f'{p} :: {t}', pool=p, paper=r.paper, trial=t, comparison=f'fluoxetine v placebo; {r.background or "nothing added"}', outcome=r.outcome, weeks=r.weeks))
for p, L in new.items():
    for k in L:
        q = N[N.paper.str.startswith(k) & N.comparator.str.contains('placebo|no added drug|calcium|menopa')]
        if q.empty: print('!! not found', p, k); continue
        if q.paper.nunique() > 1: print('!! several', k, q.paper.unique())
        for i, r in enumerate(q.itertuples()): O.append(dict(id=f'{p} :: {r.paper} :: {i}', pool=p, paper=r.paper, trial=(r.row_trial or r.trial), comparison=f'fluoxetine v {r.comparator}; {r.background or "nothing added"}', outcome=r.outcome, weeks=r.weeks))
json.dump(O, open(H/'blind/tasks.json', 'w'), indent=1, ensure_ascii=False)
papers = list(dict.fromkeys(o['paper'] for o in O)); print(len(O), 'comparisons,', len(papers), 'papers')
for n, i in enumerate(range(0, len(papers), 10)): json.dump([o for o in O if o['paper'] in papers[i:i+10]], open(H/f'blind/task_{n:02d}.json', 'w'), indent=1, ensure_ascii=False)
print(n + 1, 'task files')
