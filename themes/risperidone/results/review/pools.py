"""pools.py: pooled effects, from efficacy.csv -> pooled.csv (results and tests) and pool_trials.csv (every trial, with why it is in or out).
Positive g = risperidone better. For relapse and stopping, ratios below 1 favour risperidone. Every choice made by hand is in the lists below: 'paper#row'
(row = position of the row within that paper in efficacy.csv). Status: main | extra = only in the test 'with doubtful trials' | silent = trial without usable numbers, entered as no effect in one test."""
import sys, numpy as np, pandas as pd, eff
from eff import smd, meta, logrr, logor
E = eff.load(); E['key'] = E.paper + '#' + E.row.astype(str); E = E.set_index('key', drop=False); K = np.sqrt(3)/np.pi
I = pd.read_csv(eff.H/'papers.csv', dtype=str, keep_default_na=False).set_index('paper')
def fund(p): return I.funding.get(p, '')
def t(key, basis='m', status='main', note='', name=None):
    r = E.loc[key]
    if basis == 'm': g, v, n = r.g, r.v, r.n_ris + r.n_cmp
    elif basis == 'r': a, v = logor(r.resp_ris, r.resp_n_ris, r.resp_cmp, r.resp_n_cmp); g, v, n = a*K, v*K*K, r.resp_n_ris + r.resp_n_cmp
    else: g, v, n = r.lrr, r.lv, r.resp_n_ris + r.resp_n_cmp
    assert np.isfinite(g), key
    return dict(trial=name or r.trial, paper=r.paper, key=key, g=g, v=v, n=n, md=r.md, vmd=(r.sd_ris**2/r.n_ris + r.sd_cmp**2/r.n_cmp) if basis == 'm' else np.nan, outcome=r.outcome, basis={'m': 'means', 'r': 'responders', 'e': 'events'}[basis], counts=f'{r.resp_ris:.0f}/{r.resp_n_ris:.0f} v {r.resp_cmp:.0f}/{r.resp_n_cmp:.0f}' if pd.notna(r.resp_ris) else '', status=status, note=note, rob=r.q_overall, funding=fund(r.paper), weeks=r.weeks)
def x(trial, gv, n, paper, note, status='main', basis='means', funding='', rob='', counts='', md=np.nan, vmd=np.nan, outcome=''): return dict(trial=trial, paper=paper, key='', g=gv[0], v=gv[1], n=n, md=md, vmd=vmd, outcome=outcome, basis=basis, counts=counts, status=status, note=note, rob=rob or (I.q_overall.get(paper, '')), funding=funding or fund(paper), weeks='')
null = lambda a, b: (0., 1/a + 1/b)
P = '10.'; J = '10.1016--j.'
litman = smd(0.99, 23, 53, -8.78, 23, 30); reg = lambda nct, name, mr, sr, nr, mp, sp, np_, note='': x(f'{name} ({nct})', smd(mp, sp, np_, mr, sr, nr), nr+np_, '', 'numbers from ClinicalTrials.gov' + ('; ' + note if note else ''), funding='rival maker', rob='not rated', md=mp-mr, vmd=sr**2/nr+sp**2/np_, outcome='PANSS total')
se = lambda e, n: e*np.sqrt(n)
gad = lambda name, mr, sr, nr, mp, sp, np_, counts: x(name, smd(mp, sp, np_, mr, sr, nr), nr+np_, '10.1002--14651858.cd008120.pub2', 'generalised anxiety, added to the usual medicine; paper not obtained, numbers from the Cochrane review', funding='maker', rob='not rated', counts=counts, md=mp-mr, vmd=sr**2/nr+sp**2/np_, outcome='HAM-A change')
PBO = {
 'Schizophrenia, acute, adults': [t('10.1176--ajp.151.6.825#2', note='6 mg arm'), t('10.1097--00004714-199302000-00004#2', note='6 mg arm'), t('10.1007--s00213-008-1207-7#0'), t('10.1038--s41537-020-00127-y#0', note='monthly injection'), t('10.1111--appy.12354#0'), t('10.1176--appi.ajp.160.6.1125#0', note='injection; the placebo group had just stopped risperidone tablets'), t('10.1016--j.biopsych.2015.08.026#0'),
     x('Litman 2016', litman, 83, J+'schres.2016.02.001', 'printed SDs too small, 23 PANSS points used instead', md=9.77, vmd=23**2*(1/53+1/30), outcome='PANSS total'), t('10.1097--jcp.0000000000002152#0'), t('10.1097--jcp.0000000000000479#0', note='monthly injection'), t('10.1001--archpsyc.60.7.681#0', note='SD derived'), t(J+'schres.2006.03.027#0', note='2 weeks, before other medicines were allowed'), t('10.1097--jcp.0000000000001128#0'),
     reg('NCT00694707', 'Durgam 2014, cariprazine', -25.3, se(1.7, 138), 138, -9.5, se(1.6, 148), 148), reg('NCT02469155', 'Lumateperone trial 302', -20.5, se(1.33, 157), 157, -15.1, se(1.21, 169), 169), reg('NCT04512066', 'Ralmitaront', 78.04, 15.78, 71, 88.69, 20.18, 72, 'end scores, equal at the start'),
     reg('NCT03055338', 'Elpipodect phase 2a', -17.2, se(11.2/3.92, 40), 40, -10.0, se(7.5/3.92, 89), 89, 'SD from the interval'), reg('NCT01625000', 'Cariprazine, Japan', -20.2, se(3.0, 36), 36, -9.5, se(2.1, 71), 71), reg('NCT00563706', 'Vabicaserin', -15.59, se(3.20, 32), 32, -17.03, se(3.59, 21), 21, 'four in ten left')],
 'Schizophrenia, youth': [t('10.1089--cap.2008.0144#0')],
 'Schizophrenia, added to clozapine or for resistant illness': [t(J+'schres.2006.12.030#0'), t('10.1056--nejmoa053222#0'), t('10.1176--appi.ajp.162.1.130#0'), t('10.1038--npp.2010.101#0')],
 'Mania, adults': [t('10.1176--appi.ajp.161.6.1057#0'), t('10.1192--bjp.187.3.229#0'), t(J+'euroneuro.2004.06.003#0'), t('10.1111--bdi.12506#0'), t('10.1176--appi.ajp.159.7.1146#0', note='added to lithium or divalproex'), t('10.1192--bjp.182.2.141#0', note='added to a mood stabiliser')],
 'Mania, youth': [t('10.1111--j.1399-5618.2009.00750.x#0', note='low-dose arm'), t('10.1089--cap.2014.0166#0', note='ages 3 to 7; 7 children on placebo')],
 'Autism, irritability and behaviour': [t('10.1056--nejmoa013171#0'), t('10.1542--peds.2003-0264-f#0'), t('10.1007--s10803-012-1723-5#0', note='dose used in practice'), t('10.1001--archpsyc.55.7.633#0', note='adults'), t('10.1089--cap.2006.16.575#0', status='extra', note='measures autism itself, not irritability'), t('10.1177--08830738060210060801#0', 'r', 'extra', 'measures autism itself (CARS)')],
 'Disruptive behaviour, children': [t('10.1176--appi.ajp.159.8.1337#0'), t('10.1097--00004583-200209000-00002#0'), t('10.1097--00004583-200004000-00021#0'), t(J+'jaac.2013.09.022#0', note='added to a stimulant and parent training'), t(J+'psychres.2016.12.010#0', note='added to methylphenidate'), t('10.1089--cap.2023.0065#0', status='extra', note='stopping trial; 0.35 if change scores are used'), t('10.1186--s12888-026-08433-y#0', status='extra', note='effect of 4.4 SD is not believable')],
 'Intellectual disability, aggression': [t('10.1007--s00213-004-2093-2#0', note='adults, maker trial'), t('10.1016--s0140-6736(08)60072-0#0', 'r', note='much improved'), t('10.1111--jir.12584#0', status='extra', note='stopping trial')],
 'Dementia, agitation and psychosis': [x('Katz 1999, De Deyn 1999, Brodaty 2003 (pooled by the maker)', smd(-3.6, 8.9, 425, -6.1, 8.8, 712), 1137, J+'clineuro.2005.03.013', 'BEHAVE-AD total', funding='maker', rob='high', md=2.5, vmd=8.8**2/712+8.9**2/425, outcome='BEHAVE-AD total'), t('10.1097--01.jgp.0000194643.63245.8c#1'), t('10.1176--appi.ajp.2008.07111779#0', note='CATIE-AD, last score before stopping; from its symptom report')],
 'OCD, added to an antidepressant': [t('10.1001--archpsyc.57.8.794#0'), t('10.1017--s1461145703003730#0'), t(J+'euroneuro.2004.04.004#0'), t('10.1001--jamapsychiatry.2013.1932#0'), t('10.1097--01.jcp.0000144889.51072.03#0', status='extra', note='given from the start, not after a drug had failed')],
 'PTSD': [t('10.1001--jama.2011.1080#0'), t(J+'biopsych.2004.11.039#0'), t('10.1097--00004850-200301000-00001#1', note='PTSD scale, end scores'), x('Monnelly 2003', null(7, 8), 15, '10.1097--00004714-200304000-00012', 'only medians', 'silent'), x('Padala 2006', null(11, 9), 20, '10.1097--00004850-200609000-00005', 'no means; arm sizes assumed', 'silent')],
 'Depression, added to an antidepressant': [t('10.7326--0003-4819-147-9-200711060-00003#0'), t(J+'jpsychires.2008.05.003#1', 'r')],
 # the two trials in generalised anxiety were never obtained: numbers from analyses 7.1 and 7.4 of the Cochrane review (change on the HAM-A)
 'Anxiety': [gad('Pandina 2007', -9.26, 7.82, 188, -9.12, 7.8, 181, '79/211 v 77/206'), gad('Brawman-Mintzer 2005', -9.8, 5.5, 19, -6.2, 4.9, 20, '11/20 v 7/20'), t(J+'jad.2008.10.005#0', 'r', note='bipolar disorder with panic or generalised anxiety; risperidone alone')],
 'Tourette and tics': [t('10.1097--00004714-200202000-00006#0'), t('10.1212--01.wnl.0000055434.39968.67#0')]}
REL = {
 'Schizophrenia, relapse': [x('RISE 2023 (monthly or two-monthly injection)', logrr(36, 362, 53, 181), 543, '10.2147--ndt.s534730', 'counts from a secondary report by the maker', basis='events', funding='maker', rob='high', counts='36/362 v 53/181')],
 'Bipolar disorder, relapse': [t('10.1111--j.1399-5618.2009.00761.x#0', 'e', note='injection added to usual treatment'), t(J+'biopsych.2010.01.015#0', 'e', note='injection'), t(J+'euroneuro.2012.03.004#0', 'e', note='injection'), t('10.1038--mp.2015.158#0', 'e', note='risperidone tablets with a mood stabiliser, stopped at 0 v 52 weeks')],
 'Autism, relapse after stopping': [t('10.1176--appi.ajp.162.7.1361#0', 'e'), t('10.1097--01.chi.0000177055.11229.76#0', 'e')],
 'Disruptive behaviour, relapse after stopping': [t('10.1176--appi.ajp.163.3.402#0', 'e')],
 'Dementia, relapse after stopping': [t('10.1056--nejmoa1114058#0', 'e')],
 'Depression, relapse after stopping': [t('10.1038--sj.npp.1301113#0', 'e')]}
R = '10.1176--ajp.'; A = '10.1176--appi.ajp.'
ACT = {
 'Haloperidol, 12 mg a day or less': [t('10.1055--s-2007-1014355#0'), t('10.1111--j.1600-0447.1992.tb01473.x#0'), t('10.1056--nejmoa002028#1', note='one year; SD read from a chart'), t('10.1093--oxfordjournals.schbul.a033413#0', note='first episode'), t('10.1007--s00213-008-1203-y#0'), t('10.1097--00004714-200108000-00002#0', note='schizoaffective'), t(J+'schres.2005.07.038#3', note='one year'), t(J+'pnpbp.2007.03.016#0'), t(J+'schres.2012.07.029#0', note='haloperidol 2 mg'), t('10.1017--s1461145708008791#1', note='first episode'), t('10.1192--bjp.166.6.712#0'), t(A+'162.5.947#0', note='first episode'), t(J+'pnpbp.2003.10.006#0'), t('10.1038--sj.npp.1300327#0', note='youth')],
 'Haloperidol, more than 12 mg a day': [t('10.1097--00004714-199302000-00004#6'), t(R+'151.6.825#6'), t('10.1002--hup.1176#0'), t('10.1016--s0006-3223(98)00199-1#0'), t(A+'159.2.255#0'), t(R+'156.9.1374#0'), t('10.1097--00004850-200111000-00002#0')],
 'Olanzapine': [t('10.1177--0269881108096070#0'), t('10.1055--s-0031-1291293#1'), t('10.1177--0269881119872193#0', note='first episode'), t(A+'158.5.765#0'), t('10.1016--s0920-9964(02)00226-8#0'), t('10.1192--bjp.bp.105.017020#0', note='injection v tablets'), t('10.1007--s00213-015-3959-1#0'), t('10.1186--s12916-023-02968-7#0'), t(R+'2006.163.4.600#4', note='CATIE phase 2'), t(R+'2007.164.7.1050#1', note='first episode'), t('10.1089--cap.2006.16.393#0', note='youth'), t('10.1002--gps.862#0', note='elderly'), t(J+'schres.2007.09.011#0'), t('10.1038--sj.npp.1300327#1', note='youth'), t(A+'2008.08050756#1', note='youth'), t(R+'2007.164.3.415#1', note='CATIE phase 1B'), t(A+'159.2.255#1'), t(J+'jpsychires.2006.03.008#0'), t('10.1097--00004850-200311000-00005#0', note='first episode'), t(J+'schres.2005.07.038#1', note='one year'), t(J+'pnpbp.2006.05.010#0', status='extra', note='negative symptoms only'), t('10.3889--oamjms.2018.153#0', status='extra', note='effect of 4.4 SD is not believable')],
 'Quetiapine': [t(J+'psychres.2007.02.014#0'), t('10.1097--01.wnf.0000172993.89879.0f#1'), t('10.1097--yic.0000000000000017#1'), t('10.1097--01.jcp.0000106220.36344.04#0'), t('10.1185--03007995.2012.728524#0'), t(R+'2006.163.4.600#5', note='CATIE phase 2'), t(R+'2007.164.7.1050#3', note='first episode'), t('10.1016--s0149-2918(00)89080-3#0'), t(J+'schres.2006.03.027#2', note='2 weeks'), t(J+'schres.2007.09.011#1'), t(R+'2007.164.3.415#3', note='CATIE phase 1B'), t('10.5539--gjhs.v7n5p359#0', status='extra', note='SDs too small to believe')],
 'Aripiprazole': [t('10.1177--0269881119872193#1', note='first episode'), t('10.1093--ijnp--pyac047#0', note='first episode'), t(J+'schres.2014.05.040#0'), t('10.1186--s12916-023-02968-7#2'), t(J+'euroneuro.2013.12.009#0', note='youth'), t('10.1001--archpsyc.60.7.681#1'), t('10.1186--s12888-025-07496-7#0')],
 'Clozapine': [t(A+'158.8.1305#1'), t(R+'155.4.499#0'), t(R+'156.2.294#0'), t('10.1002--hup.1176#1'), t(J+'schres.2013.07.003#0', note='first episode'), t(A+'159.2.255#2'), t('10.1016--s0278-5846(00)00118-4#0'), t(R+'2006.163.4.600#3', note='CATIE phase 2; raters not blinded')],
 'Amisulpride': [t('10.1186--s12916-023-02968-7#1'), t('10.1016--s0165-1781(99)00075-x#0'), t(J+'eurpsy.2008.10.005#0'), t('10.1016--s0893-133x(02)00375-5#0'), t(J+'pnpbp.2007.07.005#2', status='extra', note='stable people already on risperidone')],
 'Paliperidone': [t('10.1097--yic.0b013e3283372977#0', note='tablets'), t('10.1097--yic.0b013e328356acad#0', note='tablets'), t(J+'pnpbp.2011.02.001#0', note='injections'), t('10.4103--0366-6999.241802#0'), t('10.1017--s1461145711001076#0', note='injections'), t(J+'pnpbp.2010.11.008#0', note='injections'), t('10.1186--s12888-016-0883-9#0', note='injections')],
 'Lurasidone': [t('10.1097--yic.0b013e32835281ef#0', note='one year'), t('10.1111--pcn.12965#0'), t('10.1111--appy.12354#1', note='80 mg')],
 'Blonanserin': [t(J+'jpsychires.2015.07.015#0'), t('10.1002--npr2.12089#0'), t('10.1097--wnf.0b013e3181dcda50#0')],
 'Cariprazine (negative symptoms)': [t('10.1016--s0140-6736(17)30060-0#0')],
 'Risperidone tablets (injection v tablets)': [t('10.1055--s-2006-946703#0'), t(J+'euroneuro.2004.07.003#0')]}
MANIA = {'Mania: haloperidol': [t('10.3109--13651501.2011.644564#0'), t(A+'159.7.1146#1'), t(J+'euroneuro.2004.06.003#1')], 'Mania, youth: divalproex': [t('10.1001--archgenpsychiatry.2011.1508#1', 'r'), t('10.1111--j.1399-5618.2010.00850.x#0'), t('10.1089--cap.2014.0166#1')], 'Mania, youth: lithium': [t('10.1001--archgenpsychiatry.2011.1508#0', 'r')],
 'Autism, dementia, tics: haloperidol (dementia)': [t('10.1002--gps.504#0'), t('10.1212--wnl.53.5.946#1')], 'Autism: aripiprazole': [t('10.1002--phar.2271#0'), t('10.1007--s10578-013-0390-x#0')], 'OCD: therapy (exposure and response prevention)': [t('10.1001--jamapsychiatry.2013.1932#1')], 'OCD: aripiprazole': [t('10.1002--hup.1169#0'), t('10.1002--hsr2.1531#0')], 'Delirium: haloperidol': [t(J+'jpsychores.2011.01.019#0'), t('10.1016--s0033-3182(04)70170-x#0')]}
rows, D = [], []
def add(kind, pool, test, q, scale='g', c=('g', 'v')):
    if len(q) == 0: return
    m = meta(q[c[0]], q[c[1]]); few = m['k'] <= 3; f = np.exp if scale == 'RR' else (lambda z: z)
    rows.append(dict(kind=kind, pool=pool, test=test, k=m['k'], n=int(q.n.sum()), est=f(m['est']), lo=f(m['plo'] if few else m['lo']), hi=f(m['phi'] if few else m['hi']), i2=m['i2'], pred_lo=f(m['pl']), pred_hi=f(m['ph']), p=m['p'], scale=scale))
for kind, S, sc in (('placebo', PBO, 'g'), ('relapse', REL, 'RR'), ('other drug', ACT, 'g'), ('other drug', MANIA, 'g')):
    for k, L in S.items():
        q = pd.DataFrame(L); q.insert(0, 'pool', k); q.insert(0, 'kind', kind); D.append(q); m = q[q.status.eq('main')]; add(kind, k, 'main', m, sc)
        if q.status.eq('extra').any(): add(kind, k, 'with doubtful trials', q[q.status.ne('silent')], sc)
        if q.status.eq('silent').any(): add(kind, k, 'trials without numbers entered as no effect', q[q.status.ne('extra')], sc)
        for lab, f in (('without high risk of bias', ~m.rob.isin(['high', 'not rated'])), ('not paid by the maker of risperidone', ~m.funding.isin(['maker', 'mixed', 'not stated']))):
            if 0 < f.sum() < len(m): add(kind, k, lab, m[f], sc)
        if len(m) > 2 and sc == 'g':
            i = m.index[np.argmin([meta(m.g.drop(i), m.v.drop(i))['est'] for i in m.index])]; add(kind, k, f'without the most favourable trial ({m.trial[i][:30]})', m.drop(i), sc)
D = pd.concat(D, ignore_index=True); s = D[D.pool.eq('Schizophrenia, acute, adults')]; k = 'Schizophrenia, acute, adults'
add('placebo', k, 'PANSS points', s[s.outcome.str.contains('PANSS')], 'points', ('md', 'vmd')); add('placebo', k, 'tablets only', s[~s.note.str.contains('injection')]); add('placebo', k, 'risperidone was the reference drug of a rival', s[s.funding.eq('rival maker')]); add('placebo', k, 'trials by the maker of risperidone', s[s.funding.eq('maker')])
comb = pd.DataFrame([t('10.1176--ajp.151.6.825#0'), t('10.1097--00004714-199302000-00004#0')]); add('placebo', k, '2 and 6 mg arms joined in the two first trials', pd.concat([s[~s.note.eq('6 mg arm')], comb]))
add('placebo', k, 'only trials with a paper on our list', s[s.paper.ne('')]); add('placebo', k, 'only trials whose numbers come from the registry', s[s.paper.eq('')])
a = D[D.pool.str.startswith('Haloperidol')]; add('other drug', 'Haloperidol, any dose', 'main', a); h = D[D.pool.eq('Autism, irritability and behaviour') & D.outcome.str.contains('ABC irrit')]; add('placebo', 'Autism, irritability and behaviour', 'ABC irritability points', h, 'points', ('md', 'vmd'))
h = D[D.pool.eq('Mania, adults')]; add('placebo', 'Mania, adults', 'YMRS points', h, 'points', ('md', 'vmd')); add('placebo', 'Mania, adults', 'risperidone alone', h[~h.note.str.contains('added')])
# responders v placebo (share with the response each trial named)
RESP = {k: [z['key'] for z in L if z['key'] and z['status'] == 'main' and pd.notna(E.loc[z['key']].resp_ris)] for k, L in PBO.items() if k != 'Anxiety'}   # anxiety: further down, two of its trials have no row in efficacy.csv
RESP['Schizophrenia, acute, adults'] += []; RESP['Autism, irritability and behaviour'] = ['10.1056--nejmoa013171#1', '10.1542--peds.2003-0264-f#0', '10.1007--s10803-012-1723-5#0', '10.1001--archpsyc.55.7.633#1']; RESP['Dementia, agitation and psychosis'] = ['10.4088--jcp.v64n0205#0', '10.1212--wnl.53.5.946#0', '10.1097--01.jgp.0000194643.63245.8c#0']
RESP['Disruptive behaviour, children'] += [J+'jaac.2013.09.022#1']
for k, L in RESP.items():
    if L: q = pd.DataFrame([t(z, 'e') for z in dict.fromkeys(L)]); e = E.loc[list(dict.fromkeys(L))]; add('responders', k, 'main', q, 'RR'); rows[-1].update(pct_ris=100*e.resp_ris.sum()/e.resp_n_ris.sum(), pct_pbo=100*e.resp_cmp.sum()/e.resp_n_cmp.sum()); q.insert(0, 'pool', k); q.insert(0, 'kind', 'responders'); D = pd.concat([D, q], ignore_index=True)
q = D[D.kind.eq('placebo') & D.pool.eq('Anxiety')].copy(); c = q.counts.str.extract(r'(\d+)/(\d+) v (\d+)/(\d+)').astype(float); lr = [logrr(*z) for z in c.values]
q = q.assign(kind='responders', basis='events', g=[z[0] for z in lr], v=[z[1] for z in lr], n=c[1] + c[3]); add('responders', 'Anxiety', 'main', q, 'RR'); s = c.sum(); rows[-1].update(pct_ris=100*s[0]/s[1], pct_pbo=100*s[2]/s[3]); D = pd.concat([D, q], ignore_index=True)
Z = pd.DataFrame(rows); Z.round(4).to_csv(eff.H/'pooled.csv', index=False); D.round(4).to_csv(eff.H/'pool_trials.csv', index=False)
if __name__ == '__main__': pd.set_option('display.width', 220, 'display.max_rows', 400, 'display.max_colwidth', 60); print(Z.drop(columns=['pred_lo', 'pred_hi']).round(2).fillna('').to_string(index=False))
