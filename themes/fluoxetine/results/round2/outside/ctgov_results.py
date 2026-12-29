"""ctgov_results.py: results posted on ClinicalTrials.gov for randomised trials with a fluoxetine arm -> ctgov_results.csv
Every number is read from ctgov/<nct>.json by outcome index, class index and group id; nothing is typed in except labels and notes."""
import csv, json, math, os
from scipy.stats import t as T
H = os.path.dirname(os.path.abspath(__file__))
COLS = 'nct title condition population comparator background n_flx n_cmp outcome primary timeframe better kind mean_flx sd_flx na_flx mean_cmp sd_cmp na_cmp sd_source resp_flx resp_n_flx resp_cmp resp_n_cmp done_flx done_cmp serious_flx serious_n_flx serious_cmp serious_n_cmp published note'.split()
rows, cache = [], {}
num = lambda s: float(str(s).replace(',', ''))
fmt = lambda x: '' if x is None else (str(int(x)) if float(x).is_integer() else f'{x:.4g}' if abs(x) < 1000 else f'{x:.1f}')

class Trial:
    def __init__(s, nct, cond, pop, pub, period=0, bg='', note=''):
        if nct not in cache: cache[nct] = json.load(open(f'{H}/ctgov/{nct}.json', encoding='utf-8'))
        d = cache[nct]; s.nct, s.cond, s.pop, s.pub, s.bg, s.note = nct, cond, pop, pub, bg, note
        s.p, s.r = d['protocolSection'], d['resultsSection']; i = s.p['identificationModule']; s.title = (i.get('officialTitle') or i['briefTitle']).strip()
        s.O = s.r.get('outcomeMeasuresModule', {}).get('outcomeMeasures', []); s.per = s.r['participantFlowModule']['periods'][period]
        s.ae = {g['id']: g for g in s.r['adverseEventsModule']['eventGroups']}
    def flow(s, kind, fg):
        ms = [m for m in s.per['milestones'] if m['type'] == kind][0]; v = {a['groupId']: int(a['numSubjects']) for a in ms['achievements']}
        return sum(v[g] for g in fg.split('+'))
    def serious(s, eg):
        g = [s.ae[x] for x in eg.split('+')]; return sum(int(x['seriousNumAffected']) for x in g), sum(int(x['seriousNumAtRisk']) for x in g)
    def base(s, cmp, fg, eg, done=True, **k):
        r = dict.fromkeys(COLS, ''); r.update(nct=s.nct, title=s.title, condition=s.cond, population=s.pop, comparator=cmp, background=s.bg, published=s.pub)
        if fg:
            r['n_flx'], r['n_cmp'] = s.flow('STARTED', fg[0]), s.flow('STARTED', fg[1])
            if done: r['done_flx'], r['done_cmp'] = s.flow('COMPLETED', fg[0]), s.flow('COMPLETED', fg[1])
        if eg: (r['serious_flx'], r['serious_n_flx']), (r['serious_cmp'], r['serious_n_cmp']) = s.serious(eg[0]), s.serious(eg[1])
        return r
    def cell(s, om, c, gid, n=None, hi=None):
        """mean, sd, n and the printed text of one group in one class"""
        o = s.O[om]; cl = o['classes'][c]; m = [x for x in cl['categories'][0]['measurements'] if x['groupId'] == gid][0]
        den = cl.get('denoms') or o['denoms']; N = n or [int(x['value']) for z in den for x in z['counts'] if x['groupId'] == gid][0]
        mean = num(m['value']); disp = o.get('dispersionType') or ''
        if 'Error' in disp: return mean, num(m['spread'])*math.sqrt(N), N, f"{m['value']} (SE {m['spread']})", 'from SE'
        if 'Deviation' in disp: return mean, num(m['spread']), N, f"{m['value']} (SD {m['spread']})", 'SD'
        if 'Confidence' in disp:
            lo, up = num(m['lowerLimit']), hi if hi is not None else num(m['upperLimit'])
            return mean, (up-lo)/2/T.ppf(.975, N-1)*math.sqrt(N), N, f"{m['value']} (95% CI {m['lowerLimit']} to {m['upperLimit']})", 'from CI'
        return mean, None, N, m['value'], ''
    def mean(s, cmp, fg, eg, om, og, better, kind, name, c=0, note='', nn=(None, None), hi=(None, None), om2=None, done=True, combine=None):
        r = s.base(cmp, fg, eg, done); o = s.O[om]
        if combine:                                    # several fluoxetine arms into one (Cochrane formula)
            A = [s.cell(om, c, g) for g in combine]; N = sum(a[2] for a in A); M = sum(a[0]*a[2] for a in A)/N
            V = (sum((a[2]-1)*a[1]**2 for a in A) + sum(a[2]*(a[0]-M)**2 for a in A))/(N-1); a = (M, V**.5, N, ' and '.join(x[3] for x in A), A[0][4])
        else: a = s.cell(om, c, og[0], nn[0], hi[0])
        b = s.cell(om if om2 is None else om2, c, og[1], nn[1], hi[1])
        r.update(outcome=name, primary=s.prim(om, om2), timeframe=s.time(om, c), better=better, kind=kind, mean_flx=fmt(a[0]), sd_flx=fmt(a[1]), na_flx=a[2], mean_cmp=fmt(b[0]), sd_cmp=fmt(b[1]), na_cmp=b[2], sd_source=a[4])
        s.add(r, f'Printed: {a[3]} v {b[3]}.' if a[4] != 'SD' else '', note, om, og if not combine else ('+'.join(combine), og[1]), om2)
    def count(s, cmp, fg, eg, om, og, better, name, c=0, note='', done=True, pct=False, n=(None, None), combine=False):
        """participants with the event named in `name`; pct: counts worked out from a printed percentage or proportion"""
        r = s.base(cmp, fg, eg, done); out, pr = [], []
        for k, g in enumerate(og):
            tot = [0, 0]
            for q in g.split('+'):
                v, _, N, txt, _ = s.cell(om, c, q, n[k]); x = v if not pct else round(v*N/(100 if pct == '%' else 1)); tot[0] += x; tot[1] += N; pr.append(f"{txt}{'%' if pct == '%' else ''} of {N}")
            out += tot
        r.update(outcome=name, primary=s.prim(om), timeframe=s.time(om, c), better=better, resp_flx=fmt(out[0]), resp_n_flx=out[1], resp_cmp=fmt(out[2]), resp_n_cmp=out[3])
        s.add(r, 'Counts worked out from printed ' + ' v '.join(pr) + '.' if pct else '', note, om, og)
    def text(s, cmp, fg, eg, om, better, name, note, done=True, kind=''):
        r = s.base(cmp, fg, eg, done); r.update(outcome=name, better=better, kind=kind)
        if om is not None: r.update(primary=s.prim(om), timeframe=s.time(om, None))
        s.add(r, '', note, om, None)
    def prim(s, om, om2=None): return 'yes' if s.O[om]['type'] == 'PRIMARY' and (om2 is None or s.O[om2]['type'] == 'PRIMARY') else 'no'
    def time(s, om, c):
        t = ' '.join(s.O[om].get('timeFrame', '').split()); k = (s.O[om]['classes'][c].get('title') or '') if c is not None and len(s.O[om]['classes']) > 1 else ''
        return (k + ' | ' if k else '') + t
    def add(s, r, printed, note, om, og, om2=None):
        src = f'Source: ctgov/{s.nct}.json' + (f', outcomeMeasures[{om}]' if om is not None else '') + (f' and [{om2}]' if om2 is not None else '') + (f', groups {og[0]} v {og[1]}' if og else '') + '.'
        r['note'] = ' '.join(x for x in (printed, note, s.note, src) if x); rows.append(r)

NF = 'not found'
LS = 'SD is SE x root n from a model, so approximate.'
# ---------------------------------------------------------------- A. fluoxetine v placebo
t = Trial('NCT00027378', 'depression youth with alcohol use disorder', 'age 15-20, major depression and alcohol use disorder', 'Cornelius 2009, 10.1016/j.addbeh.2009.03.008', bg='CBT/MET and treatment as usual for all')
a = ('placebo', ('FG000', 'FG001'), ('EG000', 'EG001')); g = ('OG000', 'OG001')
t.mean(*a, 0, g, 'lower', 'endpoint', 'average number of drinks'); t.mean(*a, 1, g, 'lower', 'endpoint', 'BDI, average over the 12 weeks', note='Not a fair comparison on its own: trials.csv records that the fluoxetine group already started lower on HAM-D (16.88 v 22.88, p=.011) and that its fall was no larger.')

t = Trial('NCT00078754', 'intermittent explosive disorder', 'adults with intermittent explosive disorder', 'main efficacy result not found; 30-person biomarker substudy: Coccaro 2015, 10.1016/j.psychres.2015.07.078 ("neither fluoxetine nor divalproex reduced any of the measures of aggression")', note='90 randomised, only 41 completed.')
a = ('placebo', ('FG000', 'FG002'), ('EG000', 'EG002')); SEq = 'The record calls the spread a standard error; if it is really an SD, the SDs here are too large.'
t.mean(*a, 0, ('OG000', 'OG002'), 'lower', 'endpoint', 'OAS-M aggression, week 12, completers', note=SEq+' Three-group p=.622.')
t.mean(*a, 1, ('OG000', 'OG002'), 'lower', 'endpoint', 'OAS-M aggression, week 12, high-aggression subgroup', note=SEq); t.mean(*a, 1, ('OG000', 'OG002'), 'lower', 'endpoint', 'OAS-M aggression, week 12, medium-aggression subgroup', c=1, note=SEq)
t.mean('divalproex', ('FG000', 'FG001'), ('EG000', 'EG001'), 0, ('OG000', 'OG001'), 'lower', 'endpoint', 'OAS-M aggression, week 12, completers', note=SEq)

for n in ('NCT00118404', 'NCT00183664', 'NCT00218764'):
    t = Trial(n, 'depression adults, relapse prevention', 'responders to acute cognitive therapy, at higher risk of relapse', 'Jarrett 2013, 10.1001/jamapsychiatry.2013.1969', note='SAME TRIAL registered three times (NCT00118404, NCT00183664, NCT00218764; the four results modules are identical): count it once.')
    if n != 'NCT00118404':
        t.text('placebo', ('FG000', 'FG002'), ('EG000', 'EG002'), 0, 'lower', 'relapse or recurrence of depression', 'Duplicate registration, outcomes are given under NCT00118404.'); continue
    for om, mo in ((0, 8), (1, 20), (2, 32)):
        v = [t.cell(om, 0, x)[3] for x in ('OG000', 'OG002', 'OG001')]; x = (' Hazard ratio .481 (.23 to 1.01), log-rank p=.02 as posted; that p is one-sided (paper, see trials.csv, which has the counts 12/86 v 17/69).', ' Hazard ratio .717 (.39 to 1.31), p=.14 as posted (one-sided).', ' Hazard ratio .649 (.37 to 1.13), p=.61 as posted; it does not fit the posted chi-square of 2.407, which gives .06 one-sided.')[om]
        t.text('placebo', ('FG000', 'FG002'), ('EG000', 'EG002'), om, 'lower', f'relapse or recurrence of depression by month {mo}', f'Estimated relapse {v[0]}% v {v[1]}% (percentages do not match whole numbers of people, so no counts are given).{x} In the participant flow the descriptions of the fluoxetine and placebo groups are swapped.')
        t.text('continuation cognitive therapy', ('FG000', 'FG001'), ('EG000', 'EG001'), om, 'lower', f'relapse or recurrence of depression by month {mo}', f'Estimated relapse {v[0]}% v {v[2]}% (no counts posted).')

t = Trial('NCT00149643', 'depression youth with cannabis use disorder', 'age 14-25, major depression and cannabis use disorder', 'Cornelius 2010, 10.1016/j.drugalcdep.2010.05.010', bg='CBT and motivational therapy for both (from the paper; not in the record)', note='The record gives 0 completers in both groups, which cannot be right, so completion is left blank.')
a = ('placebo', ('FG000', 'FG001'), ('EG000', 'EG001')); t.mean(*a, 0, g, 'lower', 'endpoint', 'days per week of cannabis use', done=False); t.mean(*a, 1, g, 'lower', 'endpoint', 'BDI', done=False)

t = Trial('NCT00183339', 'autism', 'children 30-58 months with autism', NF, note='Pilot for feasibility. N printed as 8 v 10 although only 4 v 4 completed 12 months.')
a = ('placebo', ('FG001', 'FG000'), ('EG001', 'EG000')); gg = ('OG001', 'OG000')
t.text(*a, 0, '', 'recruitment rate', 'Declared primary outcome is feasibility: 2.1 months per participant in both groups.')
t.count(*a, 1, gg, 'lower', 'left the study early', pct='%'); t.mean(*a, 3, gg, 'lower', 'change', 'ABC irritability', note='The SDs differ more than threefold.'); t.mean(*a, 2, gg, 'lower', 'change', 'Caregiver Strain Questionnaire')

t = Trial('NCT00245635', 'body dysmorphic disorder', 'children and adolescents up to 16 with body dysmorphic disorder', NF)
t.mean('placebo', ('FG000', 'FG001'), ('EG000', 'EG001'), 0, g, 'lower', 'change', 'BDD-YBOCS total', note='No test posted. The serious event on fluoxetine was suicidal behaviour.')

t = Trial('NCT00288574', 'anorexia nervosa, relapse prevention', 'women with anorexia after weight restoration', 'Walsh 2006, 10.1001/jama.295.22.2605', bg='CBT for both', note='The participant flow says everybody completed (49 v 44), which conflicts with the primary outcome, so completion is left blank (paper: 21 v 19 finished the year). The serious event was a suicide attempt. The record keeps the figures from before two published corrections; trials.csv has the corrected ones (weight -2.11 v -2.31, p=.73; anxiety p=.003; eating-disorder obsessions p=.05).')
a = ('placebo', ('FG000', 'FG001'), ('EG000', 'EG001')); mo = 'Rate of change per month from a mixed model; SD is SE x root n, so approximate.'
t.count(*a, 0, g, 'higher', 'completed 1 year with weight above 85% of ideal', pct='prop', done=False, note='p=.57 as posted. 0.315 is not a whole number of 44 (14/44 = .318), so the placebo count is rounded.')
for om, nm, b, p in ((1, 'weight, kg per month', 'higher', '.75'), (10, 'YBC-EDS eating symptoms, change per month', 'lower', '.26'), (3, 'BDI, change per month', 'lower', '.79'), (2, 'BAI anxiety, change per month', 'lower', '.007, not corrected for the many secondary outcomes')): t.mean(*a, om, g, b, 'change', nm, note=f'p={p} as posted. {mo}', done=False)

t = Trial('NCT00339079', 'hypochondriasis', 'adults with DSM-IV hypochondriasis', 'Fallon 2017, 10.1176/appi.ajp.2017.16020189')
nm = 'responder: 25% better on both Whiteley Index and H-YBOCS-M, week 24'
t.count('placebo', ('FG002', 'FG001'), ('EG002', 'EG001'), 0, ('OG002', 'OG001'), 'higher', nm, note='Paper: "Responder rates for each active treatment were not significantly different from the rate for placebo" (abstract).')
t.count('cognitive behavioural therapy', ('FG002', 'FG000'), ('EG002', 'EG000'), 0, ('OG002', 'OG000'), 'higher', nm)
t.bg = 'cognitive behavioural therapy for both'; t.count('cognitive behavioural therapy alone', ('FG003', 'FG000'), ('EG003', 'EG000'), 0, ('OG003', 'OG000'), 'higher', nm)

for lab, f, e, o in (('dialectical behaviour therapy for both', ('FG000', 'FG001'), ('EG000', 'EG002'), ('OG000', 'OG001')), ('supportive therapy for both', ('FG002', 'FG003'), ('EG001', 'EG003'), ('OG002', 'OG003'))):
    t = Trial('NCT00533117', 'borderline personality disorder', 'adults with borderline personality disorder and a suicide attempt or self-injury in the past year', NF, bg=lab, note='91 enrolled, 75 in the participant flow.')
    v = [t.cell(0, 0, x)[3] for x in o]; t.text('placebo', f, e, 0, 'lower', 'number of suicide attempts in 12 months', f'{v[0]} v {v[1]} attempts (attempts, not people, so not entered as counts). Adverse event groups are listed in a different order from the outcome groups. Groups {o[0]} v {o[1]}.')

t = Trial('NCT00578669', 'smoking cessation, raised depressive symptoms', 'adult smokers with raised depressive symptoms', 'main result not found; secondary analysis of the same 206 people: Minami 2014, 10.1037/a0037156', bg='nicotine patch and brief counselling for all', note='Fluoxetine started 8 weeks before the quit date. The flow lists everybody as completed.')
a = ('placebo', ('FG000', 'FG001'), ('EG000', 'EG001')); t.count(*a, 0, g, 'higher', 'not smoking at 1 year'); t.mean(*a, 1, g, 'lower', 'endpoint', 'CES-D depression, 1 year')

t = Trial('NCT00844857', 'bipolar depression youth (olanzapine + fluoxetine)', 'age 10-17, bipolar I depression', 'Detke 2015, 10.1016/j.jaac.2014.12.012', bg='fluoxetine only as olanzapine + fluoxetine combination', note='NOT fluoxetine alone: the active arm is olanzapine + fluoxetine, so nothing here can be credited to fluoxetine.')
t.mean(*a, 0, g, 'lower', 'change', 'CDRS-R, week 8', note='p=.003 as posted. '+LS); t.count(*a, 2, g, 'higher', 'response', pct='%'); t.count(*a, 1, g, 'higher', 'remission', pct='%')

Y = 'depression youth'
t = Trial('NCT00849693', Y, 'age 7-17, major depression', 'Emslie 2014, 10.1089/cap.2013.0096', note='Fluoxetine was the reference arm; the trial was built to test duloxetine. Completion and serious events are for the 10-week double-blind phase.')
a = ('placebo', ('FG002', 'FG003'), ('EG002', 'EG003'))
t.mean(*a, 2, ('OG001', 'OG002'), 'lower', 'change', 'CDRS-R, week 10', note='Treatment-emergent suicidal ideation 9/112 v 11/117 (outcomeMeasures[7]). '+LS)
t.mean(*a, 5, ('OG002', 'OG003'), 'lower', 'change', 'CGI-S, week 10', note=LS)
t.mean('duloxetine 30 mg', ('FG002', 'FG001'), ('EG002', 'EG001'), 2, ('OG001', 'OG000'), 'lower', 'change', 'CDRS-R, week 10', note=LS)
t.mean('duloxetine 60 mg', ('FG002', 'FG000'), ('EG002', 'EG000'), 2, ('OG001', 'OG000'), 'lower', 'change', 'CDRS-R, week 10', om2=0, note='The duloxetine 60 mg value comes from the separate primary outcome. '+LS)

t = Trial('NCT00849901', Y, 'age 7-17, major depression', 'Atkinson 2014, 10.1089/cap.2013.0146', note='Fluoxetine was the reference arm; the trial was built to test duloxetine. Completion and serious events are for the 10-week double-blind phase.')
a = ('placebo', ('FG001', 'FG002'), ('EG001', 'EG002'))
t.mean(*a, 0, ('OG001', 'OG002'), 'lower', 'change', 'CDRS-R, week 10', note='Placebo did slightly better. Treatment-emergent suicidal ideation 9/113 v 7/103 (outcomeMeasures[6]). '+LS)
t.mean(*a, 4, ('OG001', 'OG002'), 'lower', 'change', 'CGI-S, week 10', note='The record prints N=110 for placebo here although only 103 were randomised to it; 103 used.', nn=(None, 103))
t.mean('duloxetine', ('FG001', 'FG000'), ('EG001', 'EG000'), 0, ('OG001', 'OG000'), 'lower', 'change', 'CDRS-R, week 10', note=LS)

t = Trial('NCT00961961', 'bipolar I, relapse prevention', 'adults with bipolar I depression who responded to lithium + fluoxetine', NF, period=1, bg='lithium for both', note='51 of 177 people from the open phase were randomised; in that open phase 20/177 had a serious event.')
a = ('placebo', ('FG002', 'FG003'), ('EG002', 'EG003')); gg = ('OG002', 'OG003')
t.count(*a, 0, gg, 'lower', 'depressive relapse within 1 year'); t.count(*a, 1, gg, 'lower', 'manic episode within 1 year'); t.count(*a, 2, gg, 'lower', 'hypomanic episode within 1 year')

t = Trial('NCT00965562', 'premenstrual syndrome', 'women with premenstrual syndrome', 'Yonkers 2013, 10.1097/jcp.0b013e31829c7697', note='Pilot. The record prints N=13 per group, but says 8 fluoxetine, 11 calcium and 12 placebo women remained at visit 5; those are used as n and as completers. Groups differed at baseline (IDS 31.85 v 28.85, DRSP 2.16 v 1.29, fluoxetine worse).')
def pms(cmp, f, e, o, k, x, oms):
    for om, nm, p in oms:
        ds = om == 9; n0, n1 = (5, x-1) if ds else (8, x)
        t.mean(cmp, f, e, om, o, 'lower', 'endpoint', nm+', visit 5', c=4, nn=(n0, n1), done=False, note=(p + (' Daily calendars were missing for 3 more fluoxetine women and 1 in each other group, so n is 5 v %d.' % (x-1) if ds else '')).strip()); rows[-1].update(done_flx=8, done_cmp=x)
N5 = ((9, 'DRSP daily symptoms', 'p=.02 as posted.'), (6, 'IDS', 'p=.07 as posted.'), (7, 'PMTS', 'p=.10 as posted.'), (8, 'CGI-S', 'p=.07 as posted.'), (10, 'CGI-I', 'p=.04 as posted.'))
pms('placebo', ('FG000', 'FG002'), ('EG000', 'EG002'), ('OG000', 'OG002'), 0, 12, N5); pms('calcium', ('FG000', 'FG001'), ('EG000', 'EG001'), ('OG000', 'OG001'), 0, 11, [(a_, b_, '') for a_, b_, _ in N5[:2]])
for om, nm in ((0, 'DRSP'), (1, 'IDS'), (2, 'PMTS')):
    t.count('placebo', ('FG000', 'FG002'), ('EG000', 'EG002'), om, ('OG000', 'OG002'), 'higher', f'response: 50% better on {nm}, last value carried forward', pct='prop', done=False); rows[-1].update(done_flx=8, done_cmp=12)

t = Trial('NCT00986310', 'epilepsy (depression/anxiety)', 'adults with epilepsy', NF, note='2 people enrolled, no results posted ("PI has left the institution").')
t.text('placebo', None, None, None, '', 'no data', 'The record holds an empty results section.')

t = Trial('NCT01372150', Y, 'age 7-17, major depression', 'Weihs 2018, 10.1089/cap.2017.0100', note='Fluoxetine was the reference arm; the trial was built to test desvenlafaxine.')
a = ('placebo', ('FG001', 'FG000'), ('EG001', 'EG000')); gg = ('OG001', 'OG000')
t.mean(*a, 0, gg, 'lower', 'change', 'CDRS-R, week 8', note='Difference 1.71 (-1.06 to 4.48), p=.226 as posted. '+LS); t.mean(*a, 1, gg, 'lower', 'change', 'CGI-S, week 8', note=LS)
t.count(*a, 3, gg, 'higher', 'response: CGI-I much or very much improved, week 8', c=5, pct='%', n=(101, 99), note='p=.017 as posted; n at week 8 from the class title.')
t.mean('desvenlafaxine', ('FG001', 'FG002'), ('EG001', 'EG002'), 0, ('OG001', 'OG002'), 'lower', 'change', 'CDRS-R, week 8', note=LS)

t = Trial('NCT01569126', 'healthy volunteers', 'healthy Japanese men, 28 daily doses', NF, note='Phase 1 blood-level and safety study, no illness treated; multiple-dose part only (20 and 40 mg combined).')
t.count('placebo', ('FG004+FG005', 'FG003'), ('EG004+EG005', 'EG003'), 1, ('OG001+OG002', 'OG000'), 'lower', 'any drug-related adverse event', note='0/12 on 20 mg, 2/12 on 40 mg.')

t = Trial('NCT01635218', 'depression in peri- and postmenopause', 'women with moderate to severe depression around the menopause, homeopathy clinic', 'Macias-Cortes 2015, 10.1371/journal.pone.0118440 (correction 10.1371/journal.pone.0127719)', note='The record calls the scale outcome a change, but the values are final scores. Homeopathy came out ahead of fluoxetine in the same trial, which is a warning about how far its ratings can be trusted.')
a = ('placebo', ('FG001', 'FG002'), ('EG001', 'EG002')); gg = ('OG001', 'OG002')
t.mean(*a, 0, gg, 'lower', 'endpoint', 'HAM-D17, week 6'); t.mean(*a, 1, gg, 'lower', 'endpoint', 'BDI, week 6'); t.count(*a, 2, gg, 'higher', 'response: more than 50% fall in HAM-D17'); t.count(*a, 4, gg, 'higher', 'remission: HAM-D17 below 7')
t.mean('individualised homeopathy', ('FG001', 'FG000'), ('EG001', 'EG000'), 0, ('OG001', 'OG000'), 'lower', 'endpoint', 'HAM-D17, week 6')

t = Trial('NCT01714310', 'severe mood dysregulation', 'age 7-17, severe mood dysregulation', NF, period=1, bg='open lisdexamfetamine for both', note='34 started, 26 randomised. The depression and anxiety scales named in the protocol have no posted results.')
a = ('placebo', ('FG000', 'FG001'), ('EG000', 'EG001'))
t.mean(*a, 0, g, 'lower', 'endpoint', 'CGI-S for severe mood dysregulation, week 12', c=7, note='p=.58 as posted. '+LS); t.mean(*a, 6, g, 'lower', 'endpoint', 'Affective Reactivity Index, parent, week 12', c=7, note='p=.44 as posted. '+LS)
t.mean(*a, 7, g, 'lower', 'endpoint', 'Overt Aggression Scale, week 12', c=7, note='p=.05 as posted, but the groups differed at baseline (22.23 v 33.68). '+LS); t.count(*a, 8, g, 'higher', 'CGI-I improved')

t = Trial('NCT01808612', 'depression adults', 'Japanese adults with major depression, 6 weeks, 20 or 40 mg, Eli Lilly', 'not found (no hit for the NCT number in Europe PMC, none by web search; listed only as a reference in the dose meta-analysis 10.1111/acps.13235)', note='Results posted 2015-05-12. Absent from trials.csv and from the Cipriani 2018 set.')
nt = '20 mg v placebo p=.264 as posted, in favour of placebo. '+LS; both = 'Both dose arms combined by me; use this row OR the two dose rows, not all three. '
a = ('placebo', ('FG000+FG001', 'FG002'), ('EG001+EG002', 'EG000')); D = (('20 mg', 'FG000', 'EG001', 'OG000'), ('40 mg', 'FG001', 'EG002', 'OG001'))
def jp(om, nm, kind, **k):
    if kind == 'change': t.mean(*a, om, (None, 'OG002'), 'lower', kind, nm+', 20 and 40 mg combined', combine=['OG000', 'OG001'], note=both+nt if om == 0 else both+LS)
    else: t.count(*a, om, ('OG000+OG001', 'OG002'), k['b'], nm+', 20 and 40 mg combined', pct='%', note=both)
    for l, f, e, o in D:
        x = ('placebo', (f, 'FG002'), (e, 'EG000'), om, (o, 'OG002')); sh = 'The placebo group is shared with the other dose.'
        t.mean(*x, 'lower', kind, f'{nm}, {l}', note=sh) if kind == 'change' else t.count(*x, k['b'], f'{nm}, {l}', pct='%', note=sh)
jp(0, 'HAM-D21, week 6', 'change'); jp(4, 'CGI-S, week 6', 'change'); jp(2, 'response, week 6', 'count', b='higher'); jp(3, 'remission, week 6', 'count', b='higher')
t.count(*a, 6, ('OG000+OG001', 'OG002'), 'lower', 'suicidal ideation during treatment (C-SSRS), 20 and 40 mg combined', c=1, note='5/168 on 20 mg, 6/83 on 40 mg.')

t = Trial('NCT02208466', 'stroke recovery', 'arm weakness within 2 years of ischaemic stroke', 'Bonin Pinto 2019, 10.1177/1545968319860483', bg='sham magnetic stimulation for both', note='The third arm (active stimulation + fluoxetine, n=9) has no placebo-pill counterpart, so it says nothing about fluoxetine. 44 enrolled, 27 in the flow.')
a = ('placebo', ('FG001', 'FG002'), ('EG001', 'EG002')); gg = ('OG001', 'OG002')
t.mean(*a, 0, gg, 'lower', 'change', 'Jebsen-Taylor hand function, seconds', hi=(10.24, None), note='The printed upper limit -10.24 for fluoxetine must be +10.24: only then is the mean the middle of the interval; +10.24 used. Placebo did better (paper: p=.038).')
t.mean(*a, 1, gg, 'higher', 'change', 'Fugl-Meyer motor score', note='Placebo did better (paper: p=.039).')

t = Trial('NCT02372799', Y, 'age 7-17, major depression', 'Findling 2020, 10.1089/cap.2019.0176', note='Fluoxetine was the reference arm; the trial was built to test vilazodone. Serious events are for the 8-week treatment period.')
a = ('placebo', ('FG002', 'FG000'), ('EG002', 'EG000')); gg = ('OG002', 'OG000')
t.mean(*a, 0, gg, 'lower', 'change', 'CDRS-R, week 8', note='Difference -2.39 (-5.60 to .81), p=.1433 as posted. '+LS); t.mean(*a, 1, gg, 'lower', 'change', 'CGI-S, week 8', note='p=.2158 as posted. '+LS)
t.mean('vilazodone', ('FG002', 'FG001'), ('EG002', 'EG001'), 0, ('OG002', 'OG001'), 'lower', 'change', 'CDRS-R, week 8', note=LS)

t = Trial('NCT02431806', Y, 'age 12-17, major depression', 'Radecki 2024, 10.1089/cap.2023.0080 (study LVM-MD-11)', note='Fluoxetine was the reference arm; the trial was built to test levomilnacipran.')
a = ('placebo', ('FG003', 'FG000'), ('EG003', 'EG000')); gg = ('OG003', 'OG000')
t.mean(*a, 0, gg, 'lower', 'change', 'CDRS-R, week 8', note='Difference -1.47 (-4.52 to 1.58), p=.3439 as posted. '+LS); t.mean(*a, 1, gg, 'lower', 'change', 'CGI-S, week 8', note='p=.2895 as posted. '+LS)
t.mean('levomilnacipran 40 mg', ('FG003', 'FG001'), ('EG003', 'EG001'), 0, ('OG003', 'OG001'), 'lower', 'change', 'CDRS-R, week 8', note=LS); t.mean('levomilnacipran 80 mg', ('FG003', 'FG002'), ('EG003', 'EG002'), 0, ('OG003', 'OG002'), 'lower', 'change', 'CDRS-R, week 8', note=LS)

t = Trial('NCT03569475', Y, 'age 7-17, major depression', 'Radecki 2024, 10.1089/cap.2023.0080 (study LVM-MD-14)', note='Fluoxetine was the reference arm; the trial was built to test levomilnacipran. Serious events are for the double-blind treatment period.')
a = ('placebo', ('FG002', 'FG000'), ('EG002', 'EG000')); gg = ('OG002', 'OG000')
t.mean(*a, 0, gg, 'lower', 'change', 'CDRS-R, week 8', note='Difference -1.8 (-4.59 to .95), p=.1964 as posted. '+LS); t.mean(*a, 1, gg, 'lower', 'change', 'CGI-S, week 8', note='p=.1126 as posted. '+LS)
t.mean('levomilnacipran 40-80 mg', ('FG002', 'FG001'), ('EG002', 'EG001'), 0, ('OG002', 'OG001'), 'lower', 'change', 'CDRS-R, week 8', note=LS)

t = Trial('NCT02709655', Y, 'age 7-11, major depression, not improved after 4 weeks of placebo and brief support', 'Huss 2025, 10.1016/j.jaacop.2024.11.002', period=1, bg='brief psychosocial intervention for all', note='Fluoxetine was the reference arm of a vortioxetine trial; recruitment to it was stopped after a planned interim analysis, so later placebo patients had no fluoxetine counterpart.')
a = ('placebo', ('FG004', 'FG001'), ('EG004', 'EG001')); gg = ('OG003', 'OG000')
t.mean(*a, 0, gg, 'lower', 'change', 'CDRS-R, week 8 after randomisation', note='Difference -3.30 (-6.65 to .04), p=.0531 as posted. '+LS); t.mean(*a, 7, gg, 'lower', 'change', 'CGI-S, week 8 after randomisation', c=5, note=LS)
t.count(*a, 3, gg, 'higher', 'CDRS-R response, week 8', c=3, pct='%'); t.count(*a, 4, gg, 'higher', 'CDRS-R remission, week 8', c=3, pct='%')
for l, f, e, o in (('10 mg', 'FG002', 'EG002', 'OG001'), ('20 mg', 'FG003', 'EG003', 'OG002')): t.mean('vortioxetine '+l, ('FG004', f), ('EG004', e), 0, ('OG003', o), 'lower', 'change', 'CDRS-R, week 8 after randomisation', note=LS)

t = Trial('NCT02709746', Y, 'age 12-17, major depression, not improved after 4 weeks of placebo and brief support', 'Findling 2022, 10.1016/j.jaac.2022.01.004', period=1, bg='brief psychosocial intervention for all', note='Fluoxetine was the reference arm of a vortioxetine trial.')
a = ('placebo', ('FG003', 'FG004'), ('EG003', 'EG004')); gg = ('OG002', 'OG003')
t.mean(*a, 0, gg, 'lower', 'change', 'CDRS-R, week 8 after randomisation', note='Difference -3.73 (-6.74 to -.72), p=.0152 as posted. '+LS); t.mean(*a, 14, gg, 'lower', 'change', 'CGI-S, week 8 after randomisation', note=LS)
t.count(*a, 8, gg, 'higher', 'CDRS-R response, week 8'); t.count(*a, 9, gg, 'higher', 'CDRS-R remission, week 8')
for l, f, e, o in (('10 mg', 'FG001', 'EG001', 'OG000'), ('20 mg', 'FG002', 'EG002', 'OG001')): t.mean('vortioxetine '+l, ('FG003', f), ('EG003', e), 0, ('OG002', o), 'lower', 'change', 'CDRS-R, week 8 after randomisation', note=LS)

t = Trial('NCT02737930', 'visual loss after stroke', 'adults with visual field loss after occipital stroke', 'Schneider 2023, 10.1097/WNO.0000000000001654', note='12 people. SD from a 95% CI with the t distribution.')
a = ('placebo', ('FG000', 'FG001'), ('EG000', 'EG001')); t.mean(*a, 0, g, 'higher', 'change', 'visual field (perimetric mean deviation), % change at 6 months')
t.text(*a, 5, 'lower', 'PHQ-9 at 6 months', 'Medians only: -1 (IQR -1 to -0.8) v 0 (-1.5 to 1.5).')

t = Trial('NCT02929667', 'epilepsy, breathing response', 'adults with epilepsy', 'Sainju 2022, 10.4103/0028-3886.359160', note='Pilot, 4 weeks; not chosen for depression. SD from a 95% CI with the t distribution.')
t.text(*a, 1, '', 'recruitment and retention', 'Declared primary outcomes are feasibility only: 11 of 11 completed in both groups.')
t.mean(*a, 2, g, 'higher', 'change', 'minute ventilation during raised CO2, L/min'); t.mean(*a, 3, g, 'lower', 'change', 'PHQ-9')

t = Trial('NCT03826875', 'after subarachnoid haemorrhage', 'adults after aneurysmal subarachnoid haemorrhage, preventive fluoxetine', NF, note='8 randomised, 5 measured: far too few to say anything.')
a = ('placebo', ('FG001', 'FG000'), ('EG001', 'EG000')); gg = ('OG001', 'OG000')
t.mean(*a, 0, gg, 'lower', 'endpoint', 'HAM-D'); t.mean(*a, 1, gg, 'lower', 'endpoint', 'PHQ-9')

# ---------------------------------------------------------------- B. fluoxetine v another treatment
t = Trial('NCT00449007', 'depression adults with alcohol use and suicidality', 'adults with depression, alcohol use disorder and suicidality', NF, note='Stopped early, 5 people.')
a = ('bupropion', ('FG000', 'FG001'), ('EG000', 'EG001')); t.text(*a, 0, 'lower', 'suicide events in 6 months', '2 v 3 events (events, not people).'); t.mean(*a, 1, g, 'lower', 'endpoint', 'suicidal ideation, 6 months')

t = Trial('NCT00611975', 'healthy volunteers', 'healthy women, hormone study', NF, note='No illness treated.')
t.mean(*a, 0, g, '', 'endpoint', '17-OH pregnenolone, ng/dl, month 2 luteal', c=8); t.mean(*a, 1, g, 'lower', 'endpoint', 'ASEX sexual problems, month 2 luteal', c=8)

t = Trial('NCT00666757', 'depression adults', 'adults with severe major depression', 'Martinez 2012, 10.1097/yic.0b013e32834ce11b', note='Fluoxetine was one of four generic SSRIs and its efficacy is not posted separately. Only serious events are split by drug; n_flx is the fluoxetine number in that table.')
t.text('duloxetine', None, ('EG002', 'EG000'), 0, 'higher', 'remission on QIDS', 'All SSRIs together v duloxetine: remission .32 (n 284) v .36 (n 273), p=.26; HAM-D17 change -15.3 (SE .42) v -17.03 (.43), p=.002 (outcomeMeasures[5]).'); rows[-1].update(n_flx=57, n_cmp=372)

t = Trial('NCT00834834', 'borderline personality disorder', 'adults with borderline personality disorder and recent suicidal or self-harming behaviour', 'Brodsky 2025, 10.1176/appi.ajp.20240298', note='Open comparison; a switch from fluoxetine to citalopram was allowed, so the arm is "SSRI with clinical management".')
a = ('dialectical behaviour therapy', ('FG000', 'FG001'), ('EG000', 'EG001')); t.count(*a, 1, g, 'lower', 'people with a suicide event in 6 months', note='Total events, the declared primary outcome: 12 v 4 (outcomeMeasures[0]).')

t = Trial('NCT00909155', 'depression adults', 'adults with major depression, brain imaging study', 'clinical result not found; imaging papers Heller 2013 (PMID 24173657, 23223803)', note='The record prints N as randomised (14 v 15), not as measured; completers were 9 v 12.')
a = ('venlafaxine', ('FG001', 'FG000'), ('EG001', 'EG000')); gg = ('OG001', 'OG000')
for c, nm in ((2, 'HAM-D, 2 months'), (4, 'HAM-D, 6 months'), (5, 'HAM-A, 6 months')): t.mean(*a, 0, gg, 'lower', 'endpoint', nm, c=c)

t = Trial('NCT00958568', 'treatment-resistant depression, relapse prevention', 'adults with treatment-resistant depression, stable on olanzapine + fluoxetine', 'Brunner 2014, 10.1038/npp.2014.101', period=2, note='Tests olanzapine added to fluoxetine. The fluoxetine arm is the control: taking olanzapine away.')
a = ('olanzapine + fluoxetine', ('FG003', 'FG002'), ('EG003', 'EG002')); gg = ('OG001', 'OG000')
t.count(*a, 1, gg, 'lower', 'relapse by week 47', pct='%', note='Declared primary outcome is time to relapse: p<.001 for the combination, medians not reached.'); t.mean(*a, 12, gg, 'lower', 'change', 'MADRS, week 20 to 47', note=LS)

t = Trial('NCT01254305', 'depression adults with fatigue', 'adults with major depression and fatigue', NF, note='Fluoxetine was one of four SSRIs in one arm; it is never shown separately, so no fluoxetine numbers can be entered.')
t.text('placebo and levomilnacipran', None, None, 0, 'lower', 'CGI-S for fatigue, week 8', 'All SSRIs together -1.9 (SD 1.4, n 75) v placebo -1.5 (1.3, n 88) v levomilnacipran -1.8 (1.4, n 85). 79, 93 and 90 randomised.')

t = Trial('NCT01247272', 'healthy volunteers', 'healthy adults, 90 mg capsule, fasting, crossover', NF, note='Bioequivalence of a generic weekly capsule, same people in both columns. Ratio 113.36% (90% CI 108.03 to 118.96).')
a = ('Prozac Weekly (brand)', None, ('EG000', 'EG001')); t.mean(*a, 0, g, '', 'endpoint', 'peak blood level, ng/mL'); rows[-1].update(n_flx=26, n_cmp=26)
t = Trial('NCT01247285', 'healthy volunteers', 'healthy adults, 90 mg capsule, after food, crossover', NF, note='Bioequivalence of a generic weekly capsule, same people in both columns. Ratio 107.81% (90% CI 97.37 to 119.38).')
t.mean(*a, 0, g, '', 'endpoint', 'peak blood level, ng/mL'); rows[-1].update(n_flx=26, n_cmp=26)

for n, c, f, x in (('NCT01740726', 'behavioural activation', ('FG001', 'FG000'), '1 person on fluoxetine, nobody in the other arm: no comparison.'), ('NCT02238977', 'bupropion', ('FG000', 'FG001'), 'Nobody on fluoxetine, 1 person on bupropion: no comparison.'),
                   ('NCT02357849', 'aripiprazole', ('FG001', 'FG000'), 'Outcome data were not collected.'), ('NCT02389712', 'lamotrigine', ('FG001', 'FG000'), '1 person per arm, no outcome data.')):
    p = json.load(open(f'{H}/ctgov/{n}.json', encoding='utf-8'))['protocolSection']; t = Trial(n, '; '.join(p['conditionsModule']['conditions'][:2]).lower(), 'see title', NF); t.text(c, f, None, None, '', 'no usable data', x)

t = Trial('NCT03466346', 'depression and PTSD, primary care', 'adults with depression or PTSD in Kenya', 'main result not found; remission counts appear in the cost-benefit paper Olwanda 2026, 10.1186/s12888-026-08239-y', note='SMART-DAPPER. Non-specialists gave both treatments. Counts are among those who completed the first stage (878 of 1080 v 986 of 1082), so more people on fluoxetine are missing. Deaths 14 v 7.')
a = ('interpersonal therapy', ('FG001', 'FG000'), ('EG001', 'EG000')); gg = ('OG001', 'OG000')
pp = 'The cost-benefit paper has 932 on fluoxetine with 798 remitted and 986 on therapy with 782 remitted; the 932 does not match the 878 here.'
t.count(*a, 0, gg, 'lower', 'still depressed at end of first treatment', note=pp); t.count(*a, 1, gg, 'lower', 'still PTSD at end of first treatment', note=pp)

t = Trial('NCT04760275', 'anxiety youth', 'age 8-17 with an anxiety disorder', 'Peterson 2026, 10.1176/appi.ajp.20251037', note='Results by first treatment at week 24; people not in remission at week 12 were randomised again to stay on it or to add the other one, so this compares starting points, not pure treatments. SD from a 95% CI with the t distribution.')
a = ('cognitive behavioural therapy', ('FG000', 'FG001'), ('EG000', 'EG001'))
for om, nm in ((0, 'SCARED, youth'), (2, 'SCARED, parent'), (3, 'Child Anxiety Impact Scale, youth')): t.mean(*a, om, g, 'lower', 'change', nm+', week 24', note='Serious events and completion are for stage 1.' + (' Paper: difference 1.45 (-2.25 to 5.16).' if om == 0 else ''))

t = Trial('NCT04850222', 'after injury (depression, anxiety, PTSD symptoms)', 'adults admitted with musculoskeletal trauma', 'Pazik 2027 (ahead of print), 10.1097/bot.0000000000003243; protocol 10.1186/s40814-022-01119-8', note='Nobody was blinded; the paper calls the calcium group placebo. The record has 22 v 33 people, the paper 33 v 35. Only 13 v 17 were measured at 1 year. Several time points posted without naming the main one.')
a = ('calcium', ('FG000', 'FG001'), ('EG000', 'EG001'))
for om, c, nm in ((0, 3, 'BDI-II, 3 months'), (0, 4, 'BDI-II, 6 months'), (0, 5, 'BDI-II, 1 year'), (1, 5, 'BAI, 1 year'), (3, 4, 'PTSD Symptom Scale, 1 year'), (2, 2, 'PSQI sleep, 3 months'), (4, 3, 'PROMIS social isolation, 1 year')):
    t.mean(*a, om, g, 'lower', 'endpoint', nm, c=c, note='Baseline 21.9 v 15.1.' if om == 3 else '')

t = Trial('NCT04876521', 'post-schizophrenic depression', 'adults with depression after schizophrenia', 'Biswas 2024, 10.1016/j.jpsychires.2024.03.048', bg='fluoxetine only as olanzapine + fluoxetine combination', note='NOT fluoxetine alone: the arm is olanzapine + fluoxetine.')
a = ('amisulpride', ('FG001', 'FG000'), ('EG001', 'EG000')); gg = ('OG001', 'OG000'); t.mean(*a, 0, gg, 'lower', 'endpoint', 'Calgary Depression Scale, week 8', note=LS); t.mean(*a, 1, gg, 'lower', 'endpoint', 'CGI-S, week 8', note=LS)

# ---------------------------------------------------------------- C. fluoxetine only as background or as one permitted drug
def back(n, cond, pop, cmp, pub, x, om=0):
    t = Trial(n, cond, pop, pub); t.text(cmp, None, None, om, '', ' '.join(t.O[om]['title'].split()), 'FLUOXETINE IS NOT TESTED. ' + x)
back('NCT00074815', 'OCD youth', 'children with OCD already on an SRI', 'none: therapy added to an SRI, fluoxetine one of them', 'Franklin 2011, 10.1001/jama.2011.1344', 'All stayed on their SRI; responders .69 with CBT (n 42), .34 with brief CBT instructions (n 40), .30 on medicine alone (n 42).')
back('NCT00247624', 'depression adults with insomnia', 'adults with depression and insomnia', 'none: eszopiclone v placebo, all on fluoxetine', 'McCall 2010, 10.5664/jcsm.27872', 'Everybody took fluoxetine (30 v 30).')
back('NCT00612313', 'depression youth, relapse prevention', 'youth who responded to fluoxetine', 'none: CBT added v not added, all on fluoxetine', 'Kennard 2014, PMID 24935082; Emslie 2015, 10.1016/j.jaac.2015.09.014', 'Everybody continued fluoxetine (75 with CBT, 69 without).')
back('NCT00797966', 'depression adults, add-on', 'adults not improved on an antidepressant', 'none: brexpiprazole v placebo added to an assigned antidepressant', 'pooled analysis Hobart 2019, 10.1093/ijnp/pyy095', 'Fluoxetine was one of the background antidepressants.')
back('NCT00806234', 'weight gain on antipsychotics, youth', 'youth who gained weight on an antipsychotic', 'none: metformin, switch or advice', 'design paper only: 10.1186/1753-2000-7-31', 'Olanzapine + fluoxetine was one of the permitted medicines.')
back('NCT01545843', 'depression adults, add-on', 'adults with major depression', 'none: restricted time in bed v usual, all on fluoxetine', 'Arnedt 2016, 10.4088/jcp.15m09879', 'Everybody took fluoxetine (19, 24 and 25 people).')
back('NCT01687478', 'treatment-resistant depression', 'Chinese adults with treatment-resistant depression', 'none: olanzapine v placebo, all on fluoxetine', NF, 'Everybody took fluoxetine (88 v 88). Tests olanzapine: MADRS -15.92 (SE 1.20, n 87) with it v -14.30 (1.28, n 86) without. Stopped for lack of efficacy.')
back('NCT01802437', 'depression youth, stepped care', 'adolescents with depression in interpersonal therapy', 'none: timing of the decision to add treatment', 'Gunlicks-Stoessel 2019, 10.1016/j.jaac.2018.06.032', 'Fluoxetine was one way to step up after therapy (20 v 20 people).')
back('NCT02017535', 'depression youth, stepped care', 'continuation of NCT01802437', 'none: timing of the decision to add treatment', 'Gunlicks-Stoessel 2019, 10.1016/j.jaac.2018.06.032', 'Arms of 9, 3, 2 and 1 people.')
back('NCT02655354', 'PTSD after injury', 'injured adults with PTSD symptoms in trauma centres', 'none: stepped collaborative care v usual care', 'Zatzick 2021, 10.1001/jamasurg.2021.0131', 'Medicine, including fluoxetine, was one permitted part of the care package (265 v 370).')
back('NCT04597190', 'PTSD', 'adults with PTSD in primary care', 'none: SSRI of choice v written exposure therapy', 'Fortney 2025, 10.1001/jamapsychiatry.2025.2962', 'The SSRI was sertraline, fluoxetine or paroxetine and is not split. PCL-5 at 4 months 39.3 (SD 17.8, n 145) and 38.6 (17.0, n 150) in the two SSRI arms v 40.5 (18.4, n 295) with therapy first.')
back('NCT04777006', 'depression adults, health system study', 'adults with depression at chronic-disease clinics in Malawi', 'none: stepped-wedge roll-out by clinic', 'McBain 2024, 10.1016/s0140-6736(24)01809-9', 'Clinics, not people, were randomised; group therapy plus fluoxetine for severe cases was one package (487 people).')

with open(H + '/ctgov_results.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
if __name__ == '__main__': print(len(rows), 'rows,', len({r['nct'] for r in rows}), 'records,', sum(r['comparator'] == 'placebo' for r in rows), 'v placebo')
