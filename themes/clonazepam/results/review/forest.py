"""forest.py: one gain per trial for the forest plots of the website, from efficacy.csv. Writes forest.csv. No averages are made.
Gain = standard deviations in favour of clonazepam (above 0 = clonazepam did better), with its 95% range.
  score   printed means and SDs of two groups: Hedges g
  people  counts of people who got better: log odds ratio x sqrt(3)/pi (the usual conversion to standard deviations)
  paired  everyone took both and a paired t or p is known: g standardised by the SD between people, with the matching narrower range
  votes   everyone took both and the paper counts who did better on which: log(better/worse) x sqrt(3)/pi
  given   printed by the paper or by a second report of the same patients (numbers and source written out below)
Where everyone took both but no paired test is printed, the two periods are treated as separate groups, which makes the range too wide, not too narrow.
One line per trial: the first result in the table of the condition page, or daily scores where those counts cannot be drawn (Montagna, Boghen). `also` marks a second line on the same people."""
import pathlib, sys, numpy as np, pandas as pd
from scipy import stats
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[2]/'fluoxetine/results/efficacy')); from pool import smd, logor
E = pd.read_csv(H/'efficacy.csv', dtype=str, keep_default_na=False); K = np.sqrt(3)/np.pi; BOTH = 'everyone took both, in turn'; PL = ('placebo', 'sham laser')
# condition page, trial, comparator, words in the outcome, method, label on the chart, note, numbers used by the method
D = [
('panic-disorder', 'Valenca 2003', 'placebo', 'free of panic', 'people', 'free of attacks after 6 weeks', ''),
('panic-disorder', 'Beauclair 1994', 'placebo', 'Responder', 'people', 'responded after 4 weeks', ''),
('panic-disorder', 'Dyukova 1991', 'placebo', 'judged effective', 'people', 'judged effective after 3 weeks', 'the paper prints two different group sizes'),
('panic-disorder', 'Wulsin 1999', 'placebo', 'panic attack frequency', 'people', 'attacks halved after 4 weeks', ''),
('panic-disorder', 'Baker 2003', 'placebo', 'HAM-A', 'people', 'anxiety halved after 4 weeks', ''),
('panic-disorder', 'Goddard 2001', 'placebo', 'end of week 1', 'people', 'score halved after 1 week, added to sertraline', 'no clear difference at weeks 4 and 12'),
('panic-disorder', 'Pollack 2003', 'placebo', 'Panic Disorder Severity', 'score', 'panic score after 12 weeks, added to paroxetine', ''),
('panic-disorder', 'Simon 2009', 'cognitive', 'Panic Disorder', 'people', 'in remission after 12 weeks', ''),
('epilepsy', 'Bensch 1977', 'placebo', 'seizure frequency', 'votes', 'fewer seizures, 2 months on each', BOTH, 14, 4),
('epilepsy', 'Dahlin 2000', 'placebo', 'epileptiform', 'paired', 'epileptic discharges after one injection', BOTH, stats.t.isf(.0015/2, 9)),
('epilepsy', 'Yamatogi 1997', 'clobazam', 'at least 50%', 'people', 'seizures halved after 12 weeks', ''),
('epilepsy', 'Shakir 1979', 'valproate', 'minor seizures', 'people', 'minor seizures halved after 12 weeks', 'some people took both, in turn', 32),
('status-epilepticus', 'Kumar 2016', 'midazolam', 'cessation', 'people', 'seizure stopped within 5 minutes', 'counts are 200 seizures in 74 children, so the true range is wider', 74),
('burning-mouth', 'Gremeau-Richard 2004', 'placebo', 'at least 50%', 'people', 'pain halved after 2 weeks', ''),
('burning-mouth', 'Rodríguez de Rivera-Campillo 2010', 'placebo', 'burning pain', 'score', 'pain after 1 month', ''),
('burning-mouth', 'Heckmann 2012', 'placebo', 'burning pain', 'score', 'pain at the end of treatment', ''),
('burning-mouth', 'Garcia Martinez 2024', 'sham laser', 'VAS', 'score', 'pain after 4 weeks, against a sham laser', ''),
('burning-mouth', 'Zborowski 2022', 'tongue protector', 'VAS', 'score', 'pain 12 weeks after treatment', ''),
('burning-mouth', 'Cinar 2018', 'pregabalin', 'VAS', 'score', 'pain at the end', ''),
('burning-mouth', 'Jurisic Kvesic 2015', 'acupuncture', 'burning', 'score', 'pain a month after treatment', ''),
('social-anxiety', 'Davidson 1993', 'placebo', 'response (CGI-I)', 'people', 'clearly improved after 10 weeks', ''),
('social-anxiety', 'Pollack 2014', 'placebo', 'Liebowitz', 'change', 'anxiety score after 12 weeks, added to sertraline', '', *smd(26.5, 24.4, 63, 16.5, 23.0, 59)),
('social-anxiety', 'Ontiveros 2008', 'placebo', 'CGI severity', 'people', 'much improved after 16 weeks', ''),
('social-anxiety', 'Otto 2000', 'cognitive', 'CGI', 'people', 'in remission after 12 weeks', ''),
# Papakostas 2010 (10.1097/YIC.0b013e32833205a4), same 80 people: fall in score 10.5 (SD 5.33) v 7.0 (SD 5.44); Smith 1998 prints no SDs
('depression', 'Smith 1998', 'placebo', 'day 21', 'given', 'depression score after 3 weeks, added to fluoxetine', 'spread of the scores taken from a second report on the same people', *smd(10.5, 5.33, 40, 7.0, 5.44, 40)),
('depression', 'Smith 1998', 'placebo', 'day 56', 'people', 'the same 80 people after 8 weeks, clonazepam already stopped', 'also'),
('depression', 'Smith 2002', 'placebo', 'day 84', 'score', 'depression score after 12 weeks, added to fluoxetine', ''),
# Boghen: t from the six pairs of scores in Table 1. Montagna: t as printed
('restless-legs', 'Montagna 1984', 'placebo', 'dysaesthesia', 'paired', 'leg discomfort, a week on each', BOTH + '; the chart uses the daily scores, not the counts in the table', 2.91),
('restless-legs', 'Boghen 1986', 'placebo', 'discomfort', 'paired', 'leg discomfort, 4 weeks on each', BOTH + '; the chart uses the daily scores, not the counts in the table', stats.ttest_rel([.73, 1.82, .04, 3.77, 1.24, 3.71], [.55, 2.11, .23, 3.42, 1.57, .86]).statistic),
('restless-legs', 'Peled 1987', 'placebo', 'movement index', 'people', 'marked improvement after 4 weeks', 'the people had leg movements in sleep, and only 3 of the 20 also had restless legs'),
('restless-legs', 'Manconi 2012', 'placebo', 'visual analogue', 'score', 'symptoms after one dose', 'the clonazepam group started out better'),
('restless-legs', 'Roshi 2019', 'nortriptyline', 'IRLSS', 'score', 'restless legs score after 8 weeks', ''),
# Thaker prints means only for two kinds of patients (Table 2), not for all 19
('tardive-dyskinesia', 'Thaker 1990', 'placebo', 'dyskinesia', 'given', 'movement score, 6 people with mainly dystonic movements', BOTH + "; the paper’s own test, on all 19, found a clear difference", *smd(25.7, 9.6, 6, 15.5, 7.4, 6), 6),
('tardive-dyskinesia', 'Thaker 1990', 'placebo', 'dyskinesia', 'given', 'movement score, the 13 other people in this trial', BOTH + "; the paper’s own test, on all 19, found a clear difference", *smd(9.9, 4.9, 13, 7.1, 2.8, 13), 13),
('tinnitus', 'Han 2012', 'ginkgo', 'loudness', 'people', 'loudness down by a third after 3 weeks', BOTH, 38),
('rem-sleep-behaviour-disorder', 'Shin 2019', 'placebo', 'CGI', 'people', 'improved after 4 weeks', ''),
('rem-sleep-behaviour-disorder', 'Byun 2023', 'melatonin', 'Much', 'people', 'much improved after 4 weeks', ''),
('insomnia', 'Mowla 2015', 'gabapentin', 'Pittsburgh', 'score', 'sleep problems after 4 weeks', ''),
('insomnia', 'Huang 2009', 'needle', 'responder', 'people', 'improved after 4 weeks', ''),
('insomnia', 'Ezzati 2023', 'acupressure', 'PSQI', 'score', 'sleep problems after 2 weeks', ''),
('insomnia', 'Azad Farzin 2024', 'noma', 'Insomnia', 'score', 'insomnia after 2 weeks', ''),
# Vicente prints the standardised difference: 0.404 (0.077 to 0.731) in favour of etifoxine
('generalised-anxiety', 'Vicente 2020', 'etifoxine', 'HAM-A', 'given', 'anxiety score after 12 weeks', '', -.404, ((.731 - .077)/3.92)**2),
('generalised-anxiety', 'Tubaki 2012', 'manasamitra vataka (', 'Hamilton', 'people', 'improved after a month', ''),
('generalised-anxiety', 'Graae 1994', 'placebo', 'Brief', 'score', 'symptom score in children after 4 weeks', BOTH, 12),
('ptsd', 'Cates 2004', 'placebo', 'intensity', 'score', 'difficulty sleeping, 2 weeks on each', BOTH, 6),
('ocd', 'Hollander 2003', 'placebo', 'Yale', 'people', 'clearly improved after 10 weeks', ''),
('teeth-grinding', 'Sakai 2016', 'placebo', 'RMMA', 'score', 'jaw activity after one dose', BOTH, 19),
('facial-spasm', 'Baek 2022', 'placebo', 'CGI', 'people', 'improved after 4 weeks', ''),
('akathisia', 'Pujalte 1994', 'placebo', 'Barnes', 'score', 'akathisia change after 2 weeks', ''),
('akathisia', 'Horiguchi 1992', 'antiparkinsonian', 'akathisia', 'people', 'restlessness halved within 2 weeks', ''),
('tremor', 'Thompson 1984', 'placebo', 'Physician tremor', 'score', 'essential tremor after 1 week', BOTH + '; 9 of 15 people had left before this test, and tremor on placebo was worse than before the trial', 6),
]
# trials that cannot be drawn, or should not be
OUT = [('panic-disorder', 'Nardi 2000', 'It tested attacks provoked in a laboratory after one dose, not treatment'), ('burning-mouth', 'Castillo-Felipe 2022', 'Its printed numbers contradict each other'),
 ('ocd', 'Hewlett 1992', 'Everyone took several drugs in turn, and the paper does not print how much the scores differed between people'), ('mania', 'Edwards 1991', 'It prints only middle values. Two later reviews estimated the gain at 0.64 and 1.23, which is too far apart to draw'), ('mania', 'Chouinard 1983', 'It does not print how much the scores varied'),
 ('restless-legs', 'Saletu 2001', 'Everyone had the placebo night first, so the order could explain the result'), ('teeth-grinding', 'Saletu A 2010', 'Everyone had the placebo night first, so the order could explain the result'),
 ('tardive-dyskinesia', 'Bobruff 1981', 'It does not print how much the scores varied'), ('tremor', 'Koller 1987', 'It shows its results only as a drawing'), ('tremor', 'Loeb 1977', 'It prints only how many people did better, not by how much'),
 ('startle-disease', 'Tijssen 1997', 'It prints a percentage fall in four people, without how much they varied'), ('akathisia', 'Kutcher 1989', 'It does not print means or SDs'), ('psychosis', 'Altamura 1987', 'It shows its scores only as a drawing'), ('chronic-pain', 'Stensrud 1979', 'It shows its averages only as a drawing')]
def main():
    rows = []; f = float
    for slug, trial, versus, words, how, label, note, *x in D:
        m = E[E.trial.str.startswith(trial) & E.comparator.str.startswith(versus) & E.outcome.str.contains(words, regex=False) & E.design.ne('secondary report')]
        if m.outcome.nunique() > 1: m = m[m.outcome.str.startswith(words)]
        assert m[['paper', 'comparator', 'outcome']].drop_duplicates().shape[0] == 1, (trial, len(m)); r = m.iloc[0]; n = 0
        if how in ('score', 'paired'):
            a = [f(r[c]) for c in ('mean_clz', 'sd_clz', 'n_clz', 'mean_cmp', 'sd_cmp', 'n_cmp')]; s = {'lower': -1, 'higher': 1}[r.better]; n = a[2] + a[5]
            if how == 'score': g, v = smd(*a); n = x[0] if x else n
            else:
                k = a[2]; sd = np.sqrt((a[1]**2 + a[4]**2)/2); d = (a[0]-a[3])/sd; ch = abs(a[0]-a[3])*np.sqrt(k)/abs(x[0])   # ch: SD of the differences, from the paired t
                corr = 1 - ch**2/(2*sd**2); assert -1 < corr < 1, (trial, corr); j = 1 - 3/(4*(k-1)-1); g, v, n = d*j, (1/k + d**2/(2*k))*2*(1-corr)*j**2, k
            g *= s
        elif how == 'people':
            c = [f(r[c]) for c in ('resp_clz', 'resp_n_clz', 'resp_cmp', 'resp_n_cmp')]; g, v = logor(*c); g, v = g*K, v*K**2; n = x[0] if x else c[1] + c[3]
        elif how == 'votes': g, v, n = np.log(x[0]/x[1])*K, (1/x[0] + 1/x[1])*K**2, f(r.n_clz)
        else: g, v, n = x[0], x[1], x[2] if len(x) > 2 else f(r.n_clz) + f(r.n_cmp)
        z = 1.96*np.sqrt(v); also = note == 'also'
        assert not (r.verdict == 'clonazepam better' and g < 0 or r.verdict == 'comparator better' and g > 0), (trial, g, r.verdict)
        if not also and (g - z > 0) != (r.verdict == 'clonazepam better'): print('check', trial, versus, f'{g:.2f} ({g-z:.2f} to {g+z:.2f})', r.verdict, r.p_printed)
        rows.append(dict(slug=slug, trial=trial, paper=r.paper, versus=r.comparator, against='placebo' if r.comparator in PL else 'other', drawn='yes', label=label, method=how, est=round(g, 4), lo=round(g-z, 4), hi=round(g+z, 4), var=round(v, 5), n=int(n), bias=r.q_overall, also='yes' if also else '', note='' if also else note))
    for slug, trial, why in OUT:
        r = E[E.trial.str.startswith(trial)].iloc[0]; rows.append(dict(slug=slug, trial=trial, paper=r.paper, versus=r.comparator, against='placebo' if r.comparator in PL else 'other', drawn='no', bias=r.q_overall, note=why))
    R = pd.DataFrame(rows); R['n'] = R.n.astype('Int64'); R.to_csv(H/'forest.csv', index=False); return R
if __name__ == '__main__': print(main()[['slug', 'trial', 'against', 'method', 'est', 'lo', 'hi', 'n', 'bias', 'also']].to_string())
