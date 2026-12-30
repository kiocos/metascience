"""pool2.py: round 2 pooled results, fluoxetine v placebo, by condition -> pooled2.csv (main result and sensitivity tests) and pool_trials2.csv (every trial with its effect, source, risk of bias and why it is in or out).
Positive g = fluoxetine better; for relapse the ratio is given and below 1 favours fluoxetine. Every manual choice is in the table POOLS below.
Sources of numbers: old() = round 1 value, confirmed by the blind second reading; new() = the blind second reading (compare.csv); x() = typed here, with the source in the note."""
import sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = H.parent; E = R.parent/'efficacy'; sys.path.insert(0, str(E)); from pool import *
T = pd.read_csv(E/'trials.csv', dtype=str, keep_default_na=False); C = pd.read_csv(H/'compare.csv'); Q = pd.read_csv(R/'papers2.csv', dtype=str, keep_default_na=False).set_index('paper'); K = np.sqrt(3)/np.pi
def old(name, status='main', note='', cond=None):
    q = T[T.trial.eq(name) & T.g.ne('')]; q = q[q.condition.eq(cond)] if cond else q; r = q.iloc[0]; f = lambda c: float(r[c]) if r[c] else np.nan
    return dict(trial=name, paper=r.paper, g=float(r.g), v=float(r.v), n=np.nansum([f('na_flx') if r.basis == 'means' else f('resp_n_flx'), f('na_pbo') if r.basis == 'means' else f('resp_n_pbo')]), basis=r.basis, status=status, note=note, src='round 1, confirmed blind')
def new(key, basis, status='main', note='', name=None):
    q = C[C.id.str.contains(key, regex=False)]; assert len(q) == 1, (key, len(q)); r = q.iloc[0]
    if basis == 'm': g, v, n = r.g2, r.v2, r.na_flx_2 + r.na_cmp_2
    else: g, v, n = r.lor2*K, r.vlor2*K*K, r.resp_n_flx_2 + r.resp_n_cmp_2
    assert np.isfinite(g), key; return dict(trial=name or r.trial, paper=r.paper, g=g, v=v, n=n, basis={'m': 'means', 'r': 'responders'}[basis], status=status, note=note, src='round 2, two readings')
def x(trial, gv, n, paper, note, status='main', basis='means'): return dict(trial=trial, paper=paper, g=gv[0], v=gv[1], n=n, basis=basis, status=status, note=note, src='see note')
ci = lambda g, lo, hi: (g, ((hi-lo)/3.92)**2); r_ = lambda a, n, b, m: tuple(z*c for z, c in zip(logor(a, n, b, m), (K, K*K))); null = lambda a, b: (0., 1/a+1/b)
# status: main | extra = not a clean test of fluoxetine v placebo in this condition, only in the test 'with doubtful trials' | silent = known trial without numbers, entered as no effect in the test 'missing trials null'
POOLS = {
 'OCD': [x('HCEP study 1 (Tollefson 1994)', ci(.57, .24, .91), 186, '10.1001--archpsyc.1994.03950070051010', 'FDA review, all doses'), x('HCEP study 2 (Tollefson 1994)', ci(.80, .44, 1.17), 163, '10.1001--archpsyc.1994.03950070051010', 'FDA review, all doses'), old('Montgomery 1993'), old('Jenike 1997'), dict(old('Riddle 1992'), n=14), old('Geller 2001'), old('Liebowitz 2002')],
 'Body dysmorphic disorder': [old('Phillips 2002'), x('NCT00245635 (children, unpublished)', smd(9.53, 12.07, 18, 12.27, 11.78, 25)[0:1] and (-smd(9.53, 12.07, 18, 12.27, 11.78, 25)[0], smd(9.53, 12.07, 18, 12.27, 11.78, 25)[1]), 43, '', 'ClinicalTrials.gov results')],
 'Panic disorder': [old('Michelson 1998 acute phase'), old('Michelson 2001'), x('HCJB (unpublished)', ci(.39, .09, .69), 211, '', 'FDA review, free of attacks 62% v 44%', basis='responders'), x('HCHQ (unpublished)', null(62, 68), 130, '', 'FDA review: no significant difference, no numbers', 'silent')],
 'Social anxiety, adults': [old('Kobak 2002'), old('Clark 2003'), old('Davidson 2004 fluoxetine v placebo'), old('Davidson 2004 fluoxetine added to group CBT')],
 'PTSD': [old('Connor 1999'), old('Hertzberg 2000'), old('Martenyi 2007'), old('Martenyi 2002 acute phase'), new('PTSD :: PMID17284128', 'm', note='numbers from two reviews'), x('van der Kolk 1994', null(33, 31), 64, 'PMID7814344', 'no numbers in the abstract', 'silent'), x('NCT00633685', r_(0, 8, 2, 10), 18, '', 'ClinicalTrials.gov results: responders 0 of 8 v 2 of 10', basis='responders')],
 'Childhood anxiety': [old('Birmaher 2003'), old('Beidel 2007'), old('Black 1994'), new('Childhood anxiety :: 10.1089--cap.2012.0110', 'm'), x('Melvin 2017', smd(43.9, 14.2, 17, 46.5, 16.4, 20), 37, '10.1007--s10578-016-0675-y', 'child-rated anxiety (RCMAS); both arms had CBT')],
 'Bulimia': [old('FBNC 1992'), old('Goldstein 1995'), old('Fichter 1991'), old('Mitchell 2001'), old('Walsh 2000'), new('Bulimia :: 10.1176--appi.ajp.161.3.556 :: 0', 'm'), new('Bulimia :: 10.3109--00048679709065073', 'r', note='baseline unequal, so responders, not end scores'), new('Bulimia :: 10.1097--00004850-199300840-00017', 'r', 'extra', 'only women with a blood sample'), old('Goldbloom 1997', 'extra', 'no placebo: fluoxetine + CBT v CBT')],
 'Binge eating disorder': [old('Arnold 2002'), old('Devlin 2005'), old('Grilo 2005')],
 'Premenstrual dysphoria': [old('Cohen 2002'), old('Miner 2002'), old('Steiner 1995'), old('Menkes 1992', note='crossover'), old('Su 1997', note='crossover'), new('Premenstrual dysphoria :: PMID9241004', 'r', note='counts from reviews; FDA: primary p=.074'), new('Premenstrual dysphoria :: PMID2071558', 'r'), new('Premenstrual dysphoria :: 10.1016--s0301-2115(97)02741-3 :: 0', 'm'),
     x('Yonkers 2013', smd(14.6, 7.3, 12, 10.2, 7.3, 8), 20, '10.1097--jcp.0b013e31829c7697', 'means from a figure, SD implied by the printed effect size'), new('Premenstrual dysphoria :: 10.4103--abr.abr_49_20', 'm', note='change score; end score shows no difference'),
     new('Premenstrual dysphoria :: 10.1007--s43032-019-00080-x', 'm', 'extra', 'added to a contraceptive pill'), new('Premenstrual dysphoria :: 10.1016--s0020-7292(98)00035-6', 'm', 'extra', 'crossover, assigned by date'), x('Maranho 2023', null(20, 20), 40, 'PMID37572412', 'no numbers; arm sizes assumed', 'silent')],
 'Depression in physical illness': [old(t) for t in ('Lustman 2000', 'Strik 2000', 'Wiart 2000', 'Rabkin 1999', 'Rabkin 2004', 'Razavi 1996', 'Targ 1994', 'Fisch 2003 (Hoosier Oncology Group)', 'Choi-Kwon 2006', 'Fruehwald 2003', 'Petracca 2001')] +
     [new('Depression in physical illness :: 10.1002--(sici)1099-1166', 'r'), new('Depression in physical illness :: PMID9632030', 'm'), new('Depression in physical illness :: 10.1007--s11255-025-04719-4', 'm'), new('Depression in physical illness :: 10.1089--acm.2008.0010', 'm'), old('Robinson 2000', 'extra', 'some placebo patients were moved to fluoxetine and counted again'),
      new('Depression in physical illness :: 10.1007--s10549-007-9841-z', 'r', 'extra', 'people with clinical depression were left out'), x('PMID17274900', null(41, 40), 81, 'PMID17274900', 'chest pain; only the order of the arms is given', 'silent')],
 'Depression with addiction': [old('Cornelius 1997', cond='depression with substance use')] + [old(t, cond='depression with substance use') for t in ('Cornelius 2009', 'Cornelius 2010', 'Findling 2009', 'Petrakis 1998', 'Riggs 2007')] + [new('Depression with addiction :: 10.1016--s0165-0327(01)00419-0', 'm')],
 'Dysthymia, minor depression': [old('Hellerstein 1993'), old('Judd 2004'), old('Vanelle 1997'), new('Dysthymia, minor depression :: PMID15653941', 'r', name='Devanand 2005 (elderly)')],
 'Depression over 60': [old('Tollefson 1995 (Fluoxetine Collaborative geriatric trial)'), old('Schatzberg & Roose 2006'), x('Kasper 2005', r_(61, 164, 85, 180), 344, 'PMID16223967', 'counts in the Cipriani data; published as an abstract on file', basis='responders'), new('Depression in physical illness :: 10.1002--(sici)1099-1166', 'r', name='Evans 1997 (ill)'), new('Dysthymia, minor depression :: PMID15653941', 'r', name='Devanand 2005 (dysthymia)')],
 'Bipolar depression, fluoxetine added to olanzapine': [x('HGGY-1', ci(.37, .02, .71), 222, '10.1001--archpsyc.60.11.1079', 'FDA review, combination v olanzapine'), x('HGGY-2', ci(.37, .03, .71), 211, '10.1001--archpsyc.60.11.1079', 'FDA review, combination v olanzapine')],
 'Bipolar depression, fluoxetine alone': [old('Cohn 1989')],
 'Schizophrenia, negative symptoms (add-on)': [old('Buchanan 1996'), dict(old('Goff 1995'), n=41), old('Spina 1994')],
 'Autism, repetitive behaviour': [old('Hollander 2005'), old('Hollander 2012'), old('Reddihough 2019 (FAB)'), old('SOFIA (Herscu 2020)')],
 'Alcohol, drinking': [old(t, cond='alcohol') for t in ('Cornelius 1997', 'Cornelius 2009', 'Kranzler 1995', 'Naranjo 1990')] + [old('Gorelick 1992', 'extra', 'printed SD impossible', cond='alcohol'), new('Alcohol, drinking :: 10.1097--00004850-199611020-00005', 'r')],
 'Impulsive aggression': [old('Coccaro 1997'), new('Aggression :: PMID19389333', 'm', note='57 of 100 people'), new('Aggression :: PMID7714224', 'm', name='Salzman 1995'), x('Simpson 2004', smd(7.45, 10.05, 11, 2.56, 3.81, 9), 20, 'PMID15096078', 'OAS-M from a Cochrane review; both arms had DBT'), x('NCT00078754 (main result unpublished)', smd(8.88, 14.04, 16, 7.86, 15.38, 14), 30, '10.1016--j.psychres.2015.07.078', 'ClinicalTrials.gov, completers'), x('Lee 2008', smd(1.04, .86, 13, .84, .86, 13), 26, '10.1097--yic.0b013e32830fbdd2', 'OAS-M aggression, log scale; means from a figure'), x('George 2011', null(30, 30), 60, '10.4088--jcp.09m05256gry', 'better self-rated irritability, no difference in partners\' ratings; numbers not in the file; arm sizes assumed', 'silent')],
 'Hypochondriasis': [new('Hypochondriasis :: 10.1097--jcp.0b013e31818d21cf', 'r'), new('Hypochondriasis :: 10.1176--appi.ajp.2017.16020189', 'r')],
 'Fibromyalgia, pain or well-being': [new('Pain and fibromyalgia :: 10.1016--s0002-9343(01)01089-0 :: 1', 'm'), new('Pain and fibromyalgia :: 10.1002--art.1780391111 :: 0', 'm', note='crossover'), new('Pain and fibromyalgia :: 10.3109--03009749409103725', 'm')],
 'Premature ejaculation, time': [new('Premature ejaculation :: 10.1016--s0022-5347(01)62078-0', 'm'), new('Premature ejaculation :: 10.1016--s0022-5347(01)63940-5', 'm', note='crossover'), new('Premature ejaculation :: 10.1159--000112607', 'm'), new('Premature ejaculation :: PMID8863556', 'm', note='numbers from a review'), new('Premature ejaculation :: PMID9690692', 'm', note='numbers from a review')],
 'Migraine, attacks or pain': [new('Migraine and headache :: 10.1046--j.1468-2982', 'm', note='S-fluoxetine'), new('Migraine and headache :: 10.1046--j.1526-4610.1999', 'm'), new('Migraine and headache :: 10.1111--j.1526-4610.1992', 'm'), new('Migraine and headache :: 10.1111--j.1526-4610.1994.hed3409497.x :: 2', 'r')],
 'Chronic fatigue': [new('Chronic fatigue :: 10.1016--s0140', 'm'), new('Chronic fatigue :: 10.1192', 'm')]}
_y = smd(-9.53, 12.07, 18, -12.27, 11.78, 25); POOLS['Body dysmorphic disorder'][1].update(g=_y[0], v=_y[1])
def rob(p): r = Q.loc[p] if p in Q.index else None; return ('', '') if r is None else (r.q_overall, r.q_missing)
D = pd.DataFrame([dict(pool=k, **t) for k, L in POOLS.items() for t in L]); D.loc[D.note.str.startswith('crossover'), 'n'] = np.ceil(D.n/2)  # everyone took both: count each person once (sizes only, the averages do not use n)
D[['rob', 'rob_missing']] = [rob(p) for p in D.paper]; D['se'] = np.sqrt(D.v)
rows = []
def add(pool, test, q, scale='g'):
    if len(q) == 0: return
    m = meta(q.g, q.v); few = m['k'] <= 3
    rows.append(dict(pool=pool, test=test, k=m['k'], n=int(q.n.sum()), est=m['est'], lo=m['plo'] if few else m['lo'], hi=m['phi'] if few else m['hi'], hk_lo=m['lo'], hk_hi=m['hi'], i2=m['i2'], pred_lo=m['pl'], pred_hi=m['ph'], p=m['p'], scale=scale))
for k in POOLS:
    q = D[D.pool.eq(k)]; m = q[q.status.eq('main')]; add(k, 'main', m)
    if len(m) < 2: continue
    if len(q[q.status.ne('silent')]) > len(m): add(k, 'with doubtful trials', q[q.status.ne('silent')])
    if q.status.eq('silent').any(): add(k, 'missing trials entered as no effect', q[q.status.ne('extra')])
    for lab, f in (('without high risk from missing data', m.rob_missing.ne('high')), ('without high overall risk of bias', m.rob.ne('high'))):
        if 0 < f.sum() < len(m): add(k, lab, m[f])
    if len(m) > 2:
        L = [(meta(m.g.drop(i), m.v.drop(i))['est'], m.trial[i]) for i in m.index]; add(k, 'without the most favourable trial (%s)' % min(L)[1], m.drop(m[m.trial.eq(min(L)[1])].index))
# adult depression: Cipriani data + trials outside it
A = pd.read_csv(E/'cipriani_fluoxetine.csv'); a = A.dropna(subset=['f_mean', 'p_mean']).copy(); a[['g', 'v']] = [smd(r.p_mean, r.p_sd, r.p_neff, r.f_mean, r.f_sd, r.f_neff) for r in a.itertuples()]; a['n'] = a.f_neff + a.p_neff
ac = pd.DataFrame([dict(trial=r.study, g=r.g, v=r.v, n=r.n, basis='means', src='Cipriani 2018 data', status='main') for r in a.itertuples()])
un = pd.DataFrame([x('NCT01808612 (unpublished)', smd(-6.91, 7.886, 260, -6.203, 7.253, 253), 513, '', 'ClinicalTrials.gov results')])
O = 'Adult depression, outside Cipriani :: '; out = pd.DataFrame([new(O+'10.1192--s0007125000297304 :: 1', 'm', name='Wernicke 1987 (20-60 mg)'), new(O+'10.1192--s0007125000297304 :: 2', 'r', name='Wernicke 1988 (5-40 mg)'), new(O+'10.1111--j.1600-0447.1988', 'm'), new(O+'10.1016--j.jad.2006.07.012', 'm', note='sham needles in both arms'), new(O+'10.1016--0006-3223(91)90294-v', 'm'),
    new(O+'10.1016--j.jpsychires.2003.11.006 :: 0', 'm', name='Evans 2004 study C'), new(O+'10.1016--j.jpsychires.2003.11.006 :: 1', 'm', name='Evans 2004 study D'), new(O+'10.1016--s0165-1781(99)00057-8', 'r'), new(O+'10.1016--s0165-1781(99)00010-4', 'r'), new(O+'10.1176--ajp.152.4.616', 'm'), old('Lam 2016'), old('Appleby 1997'), old('Rothschild 2004 trial 1'), old('Rothschild 2004 trial 2')])
out['status'] = ['extra' if 'Rothschild' in t or 'Appleby' in t else 'main' for t in out.trial]; out.loc[out.status.eq('extra'), 'note'] = 'psychotic depression with olanzapine, or after childbirth with counselling'
# our own reports of the trials in the open data sets (main report, matched by hand on authors, year, drugs and numbers of people); trials without a report we could rate keep an empty rating
REPORT = {'Bjerkenstedt2005': '10.1007--s00406-004-0532-z', 'Bosc1997a (Study 014 - Andreoli2002)': '10.1097--00004714-200208000-00010', 'Clayton2003 (Study 050)': '10.1097--01.yic.0000066456.73432.09', 'Cohn1985a': 'PMID3882677', 'Coleman2001 (AK1A4007)': '10.1016--s0149-2918(01)80090-4',
 'Fava1998': '10.1023--a~1022337927842', 'Fava2005': '10.1097--01.jcp.0000178416.60426.29', 'Feighner1989a': '10.1097--00004850-198904000-00004', 'Goldstein2002 (HMAQ - Study Group A)': 'PMID11926722', 'Study F1J-MC-HMAQ - Study Group B (starting page in the pdf document: 147)': '10.1002--da.10122',
 'Heiligenstein1994': '10.1016--0165-0327(94)90077-9', 'Kasper2005a (Study 99024)': 'PMID16223967', 'Lam1995': '10.1176--ajp.152.12.1765', 'McGrath2000': '10.1176--appi.ajp.157.3.344', 'Moreno2005': '10.1590--s1516-44462006000100007', 'Nemeroff2007': '10.1016--j.jpsychires.2005.07.009',
 'Rudolph1999': '10.1016--s0165-0327(99)00067-1', 'Schatzberg2006a': '10.1097--01.jgp.0000194645.70869.3b', 'Sheehan2009a': '10.1097--yic.0b013e32831980f2', 'Silverstone1999': 'PMID10074873', 'Tollefson1995': '10.1017--s1041610295001888',
 'Emslie 1997': '10.1001--archpsyc.1997.01830230069010', 'Emslie 2002': '10.1097--00004583-200210000-00010', 'March_2004': '10.1001--jama.292.7.807', 'Atkinson 2014': '10.1089--cap.2013.0146', 'Emslie 2014': '10.1089--cap.2013.0096', 'Weihs 2018': '10.1089--cap.2017.0100', 'Findling 2020': '10.1089--cap.2019.0176',
 'Findling 2022': 'PMID35033635', 'Arango 2022': 'PMID34919834', 'NCT02709655': '10.1016--j.jaacop.2024.11.002', 'Radecki 2024a': '10.1089--cap.2023.0080', 'Radecki 2024b': '10.1089--cap.2023.0080', 'YoDA-C 2019 (15-25, with CBT)': '10.1016--s2215-0366(19)30215-9', 'Simeon 1990': '10.1016--0278-5846(90)90050-q'}
assert set(REPORT.values()) <= set(Q.index), set(REPORT.values()) - set(Q.index)
def linkrob(D):
    D['paper'] = [p if isinstance(p, str) and p else REPORT.get(t, '') for p, t in zip(D.paper, D.trial)]; D[['rob', 'rob_missing']] = [rob(p) if p else ('', '') for p in D.paper]
AD = pd.concat([ac, un, out], ignore_index=True); AD.insert(0, 'pool', 'Depression, adults'); linkrob(AD)
k = 'Depression, adults'; mm = AD[AD.status.eq('main')]; add(k, 'main', mm); add(k, 'without high overall risk of bias', mm[mm.rob.ne('high')]); add(k, 'Cipriani data only (round 1)', AD[AD.src.eq('Cipriani 2018 data')]); add(k, 'Cipriani data and NCT01808612', AD[AD.src.eq('Cipriani 2018 data') | AD.trial.str.startswith('NCT018')]); add(k, 'without Cohn 1985', mm[~mm.trial.str.startswith('Cohn1985')]); add(k, 'trials with 100 or more people', mm[mm.n >= 100]); add(k, 'with special groups', AD)
r = A.dropna(subset=['f_resp', 'p_resp']); cnt = [(z.f_resp, z.f_n, z.p_resp, z.p_n) for z in r.itertuples()]; extra = [(89, 183, 18, 77), (12, 26, 6, 28)]
res = [z for z in pd.read_csv(R/'outside/ctgov_results.csv', dtype=str, keep_default_na=False).itertuples() if z.nct == 'NCT01808612' and z.resp_flx and 'espon' in z.outcome]; print('NCT01808612 response rows:', [(z.outcome[:60], z.resp_flx, z.resp_n_flx, z.resp_cmp, z.resp_n_cmp) for z in res])
# young people: corrected Plöderl data set
import youth_fluoxetine as Y
o = pd.read_csv(E/'work/out_D.csv', dtype=str, keep_default_na=False); z = o[o.paper.eq('10.1177--09246479251337879')].iloc[0]; y = Y.rep(Y.d, [float(z[c]) for c in 'mean_flx sd_flx na_flx mean_pbo sd_pbo na_pbo'.split()]); i = y.study.eq('Emslie 2014'); s1, s2 = 1.27*np.sqrt(112), 1.27*np.sqrt(117)
g, v = smd(-21.6, s2, 117, -22.6, s1, 112); y.loc[i, ['md', 'v', 'g', 'vg']] = [1.0, s1**2/112+s2**2/117, g, v]; yo = smd(-13.7, 10.3, 77, -15.1, 10.0, 76)
YD = pd.concat([pd.DataFrame(dict(trial=y.study, g=y.g, v=y.vg, md=y.md, vmd=y.v, n=y.n_d+y.n_c, status='main', src='Plöderl 2026 data, corrected', built_for=np.where(y.base.eq('experimental'), 'fluoxetine', 'another drug'))), pd.DataFrame([dict(trial='YoDA-C 2019 (15-25, with CBT)', g=yo[0], v=yo[1], n=153, status='main', src='round 1'), dict(trial='Simeon 1990', g=.21, v=((.82+.40)/3.92)**2, n=40, status='main', src='FDA/Bridge 2007, as printed'),
     {**new('Youth depression :: 10.4103--abr.abr_78_24', 'm', 'extra', 'aged 4-6; whole blocks given to one arm'), 'trial': 'Shakibaei 2026'}])], ignore_index=True); YD.insert(0, 'pool', 'Depression, young people'); k = 'Depression, young people'; m = YD[YD.status.eq('main')]
linkrob(YD); m = YD[YD.status.eq('main')]; add(k, 'main', m); add(k, 'without high overall risk of bias', m[m.rob.ne('high')]); add(k, 'with doubtful trials', YD); add(k, 'trials built to test fluoxetine', m[m.built_for.ne('another drug')]); add(k, 'trials where fluoxetine was the comparator', m[m.built_for.eq('another drug')]); q = m.dropna(subset=['md']); add(k, 'CDRS-R points', q.assign(g=q.md, v=q.vmd), 'points')
# relapse: ratios on the log scale
REL = [('Depression', 'Reimherr 1998', 77, 299, 42, 96), ('Depression', 'Gilaberte 2001', None, None, None, None), ('Depression', 'Emslie 2004 (relapse phase)', None, None, None, None), ('Depression', 'Emslie 2008', None, None, None, None), ('Depression', 'Jarrett 2013', None, None, None, None), ('Depression', 'Montgomery 1988', 23, 108, 54, 112), ('Depression', 'Schmidt 2000 (20 mg a day)', 57, 189, 57, 122),
       ('OCD', 'Romano 2001', 6, 36, 11, 35), ('Bulimia', 'Romano 2002', 17, 76, 22, 74), ('PTSD', 'Martenyi 2002', 4, 69, 10, 62), ('PTSD', 'Davidson 2005', 6, 30, 15, 32), ('Panic', 'Michelson 1999', 1, 38, 4, 50)]; L = []
for c, t, *n in REL:
    if n[0] is None: z = T[T.trial.eq(t)].iloc[0]; n = [float(z[c_]) for c_ in ('resp_flx', 'resp_n_flx', 'resp_pbo', 'resp_n_pbo')]
    g, v = logrr(*n); L.append(dict(pool='Relapse, ' + c, trial=t, g=g, v=v, n=n[1]+n[3], basis=f'{n[0]:.0f}/{n[1]:.0f} v {n[2]:.0f}/{n[3]:.0f}', status='main', src='two readings', a=n[0], b=n[1], c=n[2], d=n[3]))
RL = pd.DataFrame(L)
for c, q in RL.groupby('pool', sort=False): add(c, 'main', q, 'log RR')
q = RL[RL.pool.eq('Relapse, Depression')]; mg = (np.log(.58), ((np.log(.83)-np.log(.40))/3.92)**2); add('Relapse, Depression', 'with McGrath 2006 (hazard ratio 0.58)', pd.concat([q, pd.DataFrame([dict(g=mg[0], v=mg[1], n=262)])]), 'log RR'); add('Relapse, Depression', 'relapse prevented in young people', q[q.trial.str.contains('Emslie')], 'log RR'); print('relapse crude', q[list('abcd')].sum().tolist())
Z = pd.DataFrame(rows); e = Z.scale.eq('log RR')
for c in ('est', 'lo', 'hi', 'hk_lo', 'hk_hi', 'pred_lo', 'pred_hi'): Z.loc[e, c] = np.exp(Z.loc[e, c])
Z.loc[e, 'scale'] = 'RR'; Z.round(4).to_csv(H/'pooled2.csv', index=False); pd.concat([D, AD, YD, RL], ignore_index=True)[['pool', 'trial', 'paper', 'g', 'v', 'n', 'basis', 'status', 'rob', 'rob_missing', 'src', 'note']].round(4).to_csv(H/'pool_trials2.csv', index=False)
if __name__ == '__main__':
    pd.set_option('display.width', 220, 'display.max_rows', 300, 'display.max_colwidth', 75); print(Z.drop(columns=['scale']).round(2).to_string(index=False))
    if '-v' in sys.argv: print(D[['pool', 'trial', 'g', 'se', 'n', 'basis', 'status', 'rob', 'rob_missing']].round(2).to_string(index=False)); print(AD[['trial', 'g', 'v', 'n', 'src']].round(2).tail(18).to_string()); print(YD[['trial', 'g', 'md', 'n']].round(2).to_string())
