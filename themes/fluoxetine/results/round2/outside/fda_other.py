"""fda_other.py: writes fda_other.csv, regulator evidence for fluoxetine in bulimia, premenstrual dysphoria, bipolar depression, youth depression
and depression relapse prevention. Every number was read from the page named in `source`. Hedges g is computed here; positive favours fluoxetine."""
import csv, math, os
from statistics import NormalDist
J = lambda df: 1 - 3/(4*df - 1)
def ci(g, v): return f"{g:.2f} computed (95% CI {g-1.96*v**.5:.2f} to {g+1.96*v**.5:.2f})"
def means(m1, s1, n1, m2, s2, n2, better=-1):
    "better=-1: a lower value is better. 1 = fluoxetine, 2 = comparator"
    sp = math.sqrt(((n1-1)*s1**2 + (n2-1)*s2**2)/(n1+n2-2)); g = better*(m1-m2)/sp*J(n1+n2-2)
    return ci(g, 1/n1 + 1/n2 + g*g/(2*(n1+n2)))
def odds(a, n1, b, n2, good=True):
    "a of n1 on fluoxetine, b of n2 on comparator; good=False when the event is a relapse. ln(OR) x sqrt(3)/pi"
    l = math.log((a/(n1-a))/(b/(n2-b))); l = l if good else -l; k = math.sqrt(3)/math.pi
    return ci(l*k, (1/a + 1/(n1-a) + 1/b + 1/(n2-b))*k*k)
def fromp(p, n1, n2):
    t = NormalDist().inv_cdf(1-p/2); df = n1+n2-2; t *= 1 + (t*t+1)/(4*df); return t*math.sqrt(1/n1+1/n2)*J(df)   # Cornish-Fisher z to t
A = 'https://www.accessdata.fda.gov/drugsatfda_docs/'
S064 = lambda k: f'FDA review of NDA 18-936/S-064, {A}nda/2003/18936S064_Prozac%20Pulvules_{k}.pdf'
S065 = f'FDA approval package NDA 18-936/S-065 (2002), {A}nda/2026/018936Orig1s065.pdf'
SYM = f'FDA medical review, Symbyax NDA 21-520, {A}nda/2003/21520_SYMBYAX_medr.PDF'
WM, WS = [f'FDA {a} review, Prozac Weekly NDA 21-235, {A}nda/2001/21-235_Prozac_{b}.pdf' for a, b in (('medical', 'Medr'), ('statistical', 'Statr'))]
L58, L67, L108 = f'Sarafem label July 2000, {A}label/2000/18936S58LBL.PDF', f'Sarafem label 2002, {A}label/2002/18936s67lbl.pdf', f'Prozac label 2017, {A}label/2017/018936s108lbl.pdf'
PDAC = 'FDA advisory committee (PDAC) 3 Nov 1999 transcript, archived https://webarchive.library.unt.edu/web/20090118084129id_/http:/www.fda.gov/ohrms/dockets/ac/prozac/3543t1%s.pdf'
SLIDE = 'Lilly slides for the PDAC 3 Nov 1999, archived https://webarchive.library.unt.edu/web/20090118084129id_/http:/www.fda.gov/ohrms/dockets/ac/99/slides/3543s1b.pdf'
CPMP = 'CPMP Article 30 opinion EMEA/CPMP/3263/03, https://www.ema.europa.eu/en/documents/referral/summary-information-referral-opinion-following-arbitration-pursuant-article-30-council-directive-200183ec-prozac-and-associated-names-international-non-proprietary-name-inn-fluoxetine-background_en.pdf'
CHMP = 'CHMP Article 6(12) referral, EMEA/CHMP/46089/2006, https://www.ema.europa.eu/en/documents/referral/prozac-article-6-12-referral-annex-i-ii-iii_en.pdf'
CSM = 'UK CSM Expert Working Group on SSRIs, Dec 2004, https://data.parliament.uk/DepositedPapers/Files/DEP2009-0524/DEP2009-0524.pdf'
HDR = 'condition,study_id,design,dose_mg,weeks,n_flx,n_pbo,outcome,result,hedges_g,regulator_view,published_as,in_trials_csv,source,quote,note'.split(',')
YO, RE, BU, PM, BI = 'depression youth', 'relapse prevention depression', 'bulimia', 'premenstrual dysphoria', 'bipolar depression'
R = []; add = lambda *x: R.append(dict(zip(HDR, x, strict=True)))
RCT = 'Randomised, double-blind, placebo-controlled, parallel'

# ---------- youth depression
X = RCT + '; one US centre, ages 8-17, NIMH grant; data bought and reanalysed by Lilly'
add(YO, 'X065', X, '20', 8, 48, '48 (47 analysed)', 'Recovery: CDRS-R 28 or less AND CGI-I 1-2 (primary in the grant protocol)', '14/48 (29%) v 9/47 (19%), Fisher p=.339',
    odds(14, 48, 9, 47), 'positive for the trial; this outcome failed', 'Emslie 1997', 'Emslie 1997', S064('statr') + ', PDF p.9-10 (Table A.I.4); view: ' + S064('admindocs').split(', ')[1] + ', PDF p.22-23',
    "In the responder analysis based on Dr. Emslie's original primary efficacy variable (i.e. recovery rate, see Table A.I.4), the result was not significant (29% for Fluoxetine-treated group and 19% for placebo, p=0.339).",
    'The protocol primary failed; the FDA still judged the study positive ("Thus, I consider this a second positive study", admindocs p.23). Remission 15/48 v 9/47, p=.238. The 1997 paper led with CGI response (chi-square p=.02; Fisher .04 in the FDA review).')
add(YO, 'X065', X, '20', 8, 48, '48 (47 analysed)', 'CDRS-R fall of 30% or more (primary chosen by Lilly before it unblinded the data; the FDA statistician calls it post hoc)', '28/48 (58.3%) v 15/47 (31.9%), p=.013. A 50% fall: p=.467',
    odds(28, 48, 15, 47), 'positive', 'Emslie 1997 (this outcome is not in the paper)', 'Emslie 1997', S064('statr') + ', PDF p.10 (Table A.I.5)',
    'The largest treatment difference was found when 20% or 30% cut-off points was chosen (note: p =0.007 for 20% reduction).', 'The result depends on the cut-off: significant at 30%, not at 50%.')
add(YO, 'X065', X, '20', 8, 48, '48 (47 analysed)', 'CDRS-R total, mean change, last observation carried forward (the measure the FDA preferred)', '-20.2 v -10.5, p=.002. Observed cases -24.2 v -18.2, p=.106. Without anxiety disorder p=.11, with it p=.0016',
    f"{fromp(.002, 48, 47):.2f} computed from p=.002 (no SDs of change printed)", 'positive', 'Emslie 1997', 'Emslie 1997', S064('admindocs') + ', PDF p.23; blinding and subgroups p.13',
    'A more troubling problem relates to the maintenance of the blind in this trial.',
    'FDA concerns: more anxiety disorders on fluoxetine (26 v 13), a site nurse had the code, early placebo was made from emptied Prozac capsules (medr PDF p.27). An earlier application resting on this trial alone was refused (admindocs p.20).')
H = RCT + '; US multicentre (22 centres in the FDA memo, 15 sites in the paper), ages 8-17; Lilly'
add(YO, 'HCJE', H, '20 (10 in week 1)', 9, '109', '110 (101 analysed)', 'CDRS-R fall of 30% or more (protocol primary)', '71/109 (65%) v 54/101 (53%), Fisher p=.093', odds(71, 109, 54, 101), 'positive for the trial; this outcome failed', 'Emslie 2002', 'Emslie 2002',
    S064('medr') + ', PDF p.23; ' + S064('admindocs').split(', ')[1] + ', PDF p.21-22',
    'Thus, the protocol specified primary outcome measure failed to show superiority of fluoxetine at the usual level of statistical significance.',
    'The primary failed; the FDA called the acute phase positive on mean change, having told Lilly on 12 Apr 1999 that it did not think the 30% responder outcome optimal. Completed: 83% v 62%.')
add(YO, 'HCJE', H, '20 (10 in week 1)', 9, '109', '110 (105 analysed)', 'CDRS-R total, mean change, last observation carried forward', '-22.0 v -14.9, p<.001 (57.1 to 35.1 v 55.1 to 40.2). Beck, child depression inventory and HAM-A: not significant',
    f"at least {fromp(.001, 109, 105):.2f}, computed from p<.001 (no SDs printed)", 'positive', 'Emslie 2002', 'Emslie 2002', S064('admindocs') + ', PDF p.21-22; patient scales: ' + S064('medr').split(', ')[1] + ', PDF p.23',
    'While the acute phase of this study did not succeed on the protocol specified primary outcome, the results on other outcomes that we actually prefer are very strong.',
    'The clinician-rated scale separated from placebo; the scales the patients filled in themselves did not.')
add(YO, 'HCCJ (B1Y-MC-HCCJ)', RCT + '; adolescents, DSM-III major depression; stopped early for slow recruitment; Lilly', '20-60', 6, 21, 19, 'HAM-D total', 'means not found; only the effect size has been published. Lilly summary #236 is offline', '0.21 as printed (95% CI -0.40 to 0.82)',
    'not judged (FDA used it for safety only)', 'Simeon 1990 (identified as HCCJ by Tauscher-Wisniewski 2007)', 'Simeon 1990 (there without usable numbers)',
    'Bridge 2007 JAMA 297:1683, web-only eTable 1 (from Lilly clinical study summary #236), https://doi.org/10.1001/jama.297.15.1683; identity and arm sizes: https://doi.org/10.1089/cap.2006.0138; FDA: ' + S064('medr').split(', ')[1] + ', PDF p.35-36',
    'A total of 21 adolescent subjects were randomized to fluoxetine in this trial, which was terminated due to slow patient accrual.',
    'Fills a gap: trials.csv counts Simeon 1990 as a null trial with no numbers. The study number is blacked out in the FDA review; 21 on fluoxetine, 6 weeks and adolescents match HCCJ. The FDA efficacy review does not use this trial.')
add(YO, 'TADS', 'Randomised; fluoxetine and placebo arms double-blind; US multicentre, ages 12-17; NIMH', '10-40', 12, 109, 112, 'CDRS-R total', 'fluoxetine alone v placebo: "little evidence" of a difference (UK); counted as positive by the CHMP in 2006', 'not computed (no numbers in the regulator text)',
    'questionable (UK 2004); positive (CHMP 2006)', 'TADS 2004', 'TADS 2004', CSM + ', PDF p.54; ' + CHMP + ', PDF p.8 (dose and duration: published trial)',
    'There was little evidence that fluoxetine alone was different to placebo or that CBT alone was different to placebo.', 'Two regulators read the same trial differently.')
add(YO, 'HCJE + X065 (UK view)', 'Two placebo-controlled trials', '20', '8-9', 157, 158, 'Efficacy conclusion', '315 patients; effect "modest"', 'not given', 'positive', 'Emslie 1997; Emslie 2002', 'Emslie 1997; Emslie 2002', CSM + ', PDF p.53',
    'The size of the effect was modest but consistent with that seen in the adult population.', 'The fluoxetine section does not mention that both protocol primaries were missed.')
add(YO, 'HCJE + X065 + TADS (EU view)', 'Three placebo-controlled trials', '20-40', '8-12', 266, 270, 'Efficacy conclusion', 'approved for ages 8-17, only after psychological therapy failed and together with it', 'not given', 'positive', 'Emslie 1997; Emslie 2002; TADS 2004', 'Emslie 1997; Emslie 2002; TADS 2004', CHMP + ', PDF p.8',
    'The clinical studies in children and adolescents moderate to severe major depressive episodes showed a modest but positive effect, comparable to what has been seen in adults.',
    'In 2003 the CPMP had written that use under 18 was not recommended "as safety and efficacy have not been established" (EMEA/CPMP/3263/03, p.4). Numbers of patients are summed from the three trials.')
add(YO, 'HCJE + X065 (independent reanalysis)', 'Reanalysis of the clinical study reports held by the UK regulator', '20', '8-9', 157, 158, 'CDRS-R, clinician and patient scales', 'gain equal to 4% of the baseline score; patient ratings showed no effect; X065 minimal symptoms 15 v 11, p=.49; recovered 14 v 9, p=.34', 'not given',
    'not a regulator (authors: negative)', 'Gotzsche & Healy 2022 (Int J Risk Saf Med)', 'no (reanalysis of Emslie 1997 and 2002)',
    'https://psychrights.org/Research/Digest/AntiDepressants/220512RestoringTheTwoFluoxetineTrialsInChildrenG%C3%B8tzscheHealy.pdf, PDF p.1, 5, 18',
    'Patient ratings did not find fluoxetine effective, and the effects Lilly reported were not clinically relevant.',
    'The 4% leaves out the last-observation analysis, which gives 16% and 9% (p.18). The authors are long-standing critics of these drugs. Do not add to a pool: same patients.')

# ---------- relapse prevention
add(RE, 'HCJE relapse phase', 'Youth who remitted after 19 weeks were randomised again, double-blind; Lilly', '20-60', 32, 20, 20, 'Time to relapse, protocol-defined or clinician-judged (primary of this phase)', 'relapsed 6/20 (30%) v 12/20 (60%), log-rank p=.046; early leavers counted as relapsed p=.267; CDRS-R change p=.139',
    odds(6, 20, 12, 20, False), 'questionable', 'Emslie 2004', 'Emslie 2004 (relapse phase)', S064('statr') + ', PDF p.25, 27 (Table B.II.1); ' + S064('admindocs').split(', ')[1] + ', PDF p.13',
    'Therefore, the inclusion of the relapse prevention result as a claim is not recommended.',
    'The division director agreed: "these results will not be considered further". The CHMP cited it in 2006 but wrote that "data on maintenance of effect is limited". Placebo patients were younger (11.7 v 13.5 years, p=.025).')
Z = '13 weeks open 20 mg/day, then responders (n=501) randomised, double-blind, to weekly 90 mg, daily 20 mg or placebo; US; Lilly'
KM = lambda a, n, b, m: odds(a*n, n, b*m, m, False)
add(RE, 'HCIZ, weekly 90 mg, week 16', Z, '90 once a week', 16, 190, 122, 'Relapse rate at week 16, Kaplan-Meier (primary)', 'relapse 32% v 42%, p=.093; difference -11 points (95% CI -23 to +2)', KM(.32, 190, .42, 122) + ' from the Kaplan-Meier rates', 'questionable', 'Schmidt 2000 (J Clin Psychiatry 61:851)', 'no',
    WM + ', PDF p.30-31, 33; ' + WS + ', PDF p.5 (Table 1)', 'WEEKLY-90 failed to show efficacy based on the a priori primary outcome measure at week 16, chosen by Lilly (p=.09). Whereas, DAILY-20 did show efficacy compared with placebo.',
    'MISSING FROM trials.csv. The published abstract names relapse rate as primary but reports only the log-rank result, "significantly lower than for placebo" (PMID 11105738). Not shown to be as good as daily 20 mg. g treats Kaplan-Meier rates as counts, so the interval is approximate.')
add(RE, 'HCIZ, weekly 90 mg, 25 weeks', Z, '90 once a week', 25, 190, 122, 'Time to relapse over 25 weeks (log-rank)', 'log-rank p=.007; relapse rate at week 25 p=.038', 'not computed (event counts not readable)', 'positive', 'Schmidt 2000', 'no', WS + ', PDF p.5, 9; ' + L108 + ', PDF p.23',
    'After week 13, the relapse rate for WEEKLY-90 group was intermediate to the relapse rates for DAILY-20 and PLACEBO.', 'The label rests on this analysis, not on the missed primary, and says that equivalence with daily dosing "has not been established".')
add(RE, 'HCIZ, daily 20 mg, week 16', Z, '20 daily', 16, 189, 122, 'Relapse rate at week 16, Kaplan-Meier', 'relapse 24% v 42%, p=.003; log-rank over 25 weeks p<.001', KM(.24, 189, .42, 122) + ' from the Kaplan-Meier rates', 'positive', 'Schmidt 2000', 'no', WM + ', PDF p.30, 32; ' + WS + ', PDF p.5 (Table 1)',
    'The estimated relapse rate of DAILY-20 was significantly less than the estimated relapse rate for placebo at every time point except at visit12,', 'Same placebo group as the weekly arm. MISSING FROM trials.csv.')
add(RE, '50-week maintenance study (Prozac label)', '12 weeks open 20 mg/day, then remitters randomised, double-blind, to continue or to placebo; US; Lilly', '20', 38, 202, 96, 'Relapse over 38 weeks', 'label: "statistically significantly lower relapse rate", no numbers. FDA data ("Study E"): 39% v 59%', odds(.39*202, 202, .59*96, 96, False), 'positive',
    'Reimherr 1998 (matched by arm sizes: 100+102 on fluoxetine, 96 on placebo)', 'Reimherr 1998', L108 + ', PDF p.23; Borges 2014 J Clin Psychiatry 75:205, Tables 2-3 and Figure 1, https://psychiatrist.com/PublishingImages/v75n0305.pdf, PDF p.4-5',
    'At 38 weeks (50 weeks total), a statistically significantly lower relapse rate (defined as symptoms sufficient to meet a diagnosis of Major Depressive Disorder for 2 weeks or a modified HAMD-17 score of ≥14 for 3 weeks) was observed for patients taking PROZAC compared with those on placebo.',
    'Borges (FDA authors) hide drug names; Study E has the label design, criteria and 298 patients, so the match is an inference. The label leaves out the 97 patients who stopped fluoxetine after 14 weeks. Do not add to a pool: same patients as Reimherr 1998.')

# ---------- bulimia
AC = 'Randomised, double-blind, placebo-controlled, parallel, multicentre; adults with DSM-III-R bulimia; Lilly'
QB = 'In these 3 studies, PROZAC 60 mg, but not 20 mg, was statistically significantly superior to placebo in reducing the number of binge-eating and vomiting episodes per week.'
add(BU, 'Three acute trials together (S-004), 60 mg', AC, '60', '8, 8 and 16', 'not given', 'not given', 'Binge-eating and vomiting episodes per week, median reduction', '60 mg better than placebo by a median of 1 to 2 binges and 2 to 4 vomiting episodes a week, from 7-10 binges and 5-9 vomiting episodes', 'not computable (medians only)', 'positive',
    'FBNC 1992 (8 weeks); Goldstein 1995 (16 weeks); second 8-week trial not identified', 'FBNC 1992; Goldstein 1995', L108 + ', PDF p.24', 'Although some patients achieved freedom from binge-eating and purging as a result of treatment, for the majority, the benefit was a partial reduction in the frequency of binge-eating and purging.',
    'Label text only. The FDA review (A. Mosholder, 6 July 1994, supplement 4) is cited in the 2002 file but is not online.')
add(BU, 'Two 8-week trials, 20 mg arm', AC, '20', 8, 'not given', 'not given', 'Binge-eating and vomiting episodes per week', '20 mg not better than placebo', 'not computable', 'negative', 'FBNC 1992 and an unidentified trial', 'FBNC 1992 (20 mg arm in its notes)', L108 + ', PDF p.24', QB,
    'The FBNC 1992 paper reports a gain in vomiting at 20 mg (P=.040), which the label does not accept.')
add(BU, 'Second 8-week trial (unnamed)', AC, '20 or 60', 8, 'not given', 'not given', 'Binge-eating and vomiting episodes per week', 'label: 60 mg better than placebo, 20 mg not', 'not computable', 'positive', 'not found', 'no', L108 + ', PDF p.24',
    'The effectiveness of PROZAC for the treatment of bulimia was demonstrated in two 8-week and one 16-week, multicenter, parallel group studies of adult outpatients meeting DSM-III-R criteria for bulimia.',
    'No separate publication found. A pooled Lilly paper on the US trials has 785 patients (PMID 1639742), which equals FBNC 1992 (387) plus Goldstein 1995 (398), so this trial was probably run outside the US. POSSIBLY UNPUBLISHED.')
RW = '8 weeks single-blind 60 mg (n=232), then 150 responders randomised, double-blind; US; Lilly'
add(BU, 'HCIE', RW, '60', 52, 76, 74, 'Time to relapse (co-primary)', 'log-rank p=.016 (two-sided); relapse by 52 weeks, Kaplan-Meier, 33% (95% CI 19 to 48) v 51% (30 to 71)', 'not computed here; see the relapse counts in the next row', 'positive', 'Romano 2002', 'Romano 2002', S065 + ', PDF p.49, 103',
    'While this study was positive on only 1 of the 2 specified primary outcomes, it was positive on time to relapse, the outcome that we usually accept as a basis for declaring studies of this design positive.', '83% and 92% left before week 52, so the late part of the curve rests on few patients.')
add(BU, 'HCIE', RW, '60', 52, 76, 74, 'Relapse by 52 weeks (co-primary)', 'stopped for relapse 17/76 (22.4%) v 22/74 (29.7%), p=.304; 12-month rate, Cochran-Mantel-Haenszel p=.319', odds(17, 76, 22, 74, False), 'positive for the trial; this outcome failed', 'Romano 2002', 'Romano 2002', S065 + ', PDF p.97, 103',
    'The result shows no significant difference (p=0.319) between fluoxetine-treated and placebo-treated patients in the numbers of patients who relapsed in a 52-week period,', 'The published abstract does not say that this outcome was not significant.')
add(BU, 'HCIE', RW, '60', 52, '76 (74 analysed)', '74 (71 analysed)', 'Vomiting episodes per week, change after randomisation (secondary)', '+2.92 (SD 7.08) v +4.82 (8.43), p=.021; binges +2.47 (6.58) v +4.11 (6.70), p=.030; HAM-D p=.190',
    means(2.92, 7.08, 74, 4.82, 8.43, 71), 'positive', 'Romano 2002', 'Romano 2002', S065 + ', PDF p.103-104 (Table 7)', 'Both treatment groups demonstrated statistically significant increases in the mean number of vomiting episodes from randomization to last visit.',
    'Both groups got worse; fluoxetine patients less so. Agrees with the values in trials.csv.')
add(BU, 'CPMP opinion 2003', 'Regulator assessment of the Lilly file', '60', 'n/a', 'n/a', 'n/a', 'Indication', 'accepted, but only "as a complement of psychotherapy"; France had refused it nationally', 'n/a', 'positive', 'n/a', 'no', CPMP + ', PDF p.2, 4', 'Long-term efficacy (more than 3 months) has not been demonstrated in bulimia nervosa.',
    'The FDA approved maintenance use on HCIE in 2002; the CPMP wrote this a year later.')

# ---------- premenstrual dysphoria
C19 = RCT + ', continuous dosing; 7 Canadian clinics; Lilly'
add(PM, 'C019, 20 mg', C19, '20 daily', '26 (6 cycles)', '104 (95 analysed)', '108 (94 analysed)', 'VAS total score, more than 50% better', '37% of 95 v 11% of 94; mean fall 36% v 7%; more than 75% better: 6% v 4%', odds(35, 95, 10, 94), 'positive', 'Steiner 1995', 'Steiner 1995', L58 + ', PDF p.3',
    'The average total VAS score decreased 7% on placebo treatment, 36% on 20 mg and 39% on 60 mg fluoxetine.', 'Counts derived from printed percentages. Averaged over the whole treatment, so smaller than the cycle 1 value in trials.csv (g 0.87). The paper gives 313 randomised (102, 106, 105), the regulators 320.')
add(PM, 'C019, 60 mg', C19, '60 daily', '26 (6 cycles)', '108 (85 analysed)', '108 (94 analysed)', 'VAS total score, more than 50% better', '38% of 85 v 11% of 94; mean fall 39% v 7%; more than 75% better: 18% v 4%', odds(32, 85, 10, 94), 'positive', 'Steiner 1995', 'Steiner 1995', L58 + ', PDF p.3',
    'The difference between the 20 mg and 60 mg doses was not statistically significant.', 'Same placebo group as the 20 mg row. Counts derived from printed percentages.')
add(PM, 'C019 (EU view)', C19, '20 and 60', '26 (6 cycles)', 212, 108, 'VAS Mood-3 (primary)', '320 randomised, 172 completed; placebo effect 6%', 'n/a', 'questionable', 'Steiner 1995', 'Steiner 1995', CPMP + ', PDF p.2-3',
    'Hence, the validity of the primary efficacy measure is questionable and does not allow any generalisable conclusions to be drawn from the results of this trial.', 'The primary was narrowed to three mood items just after the study began, and analysed as absolute instead of percent change (PDAC transcript p.38, 41).')
X2 = 'Randomised, double-blind, crossover, 3 cycles each; one centre (NIMH)'
add(PM, 'X022, both periods', X2, '20-60 (mean 27)', '3 cycles per period', 19, 19, 'VAS Mood-4, rise from follicular to luteal phase (primary)', '25.1 (SD 35.0, n 19) v 81.8 (51.5, n 18), p=.002', means(25.1, 35.0, 19, 81.8, 51.5, 18) + ', treating the two columns as separate groups', 'positive', 'Su 1997', 'Su 1997', SLIDE + ', PDF p.39; ' + PDAC % 'a' + ', p.48; view: ' + (PDAC % 'b').split('/')[-1] + ' p.103',
    "I'm appalled at the idea that someone thought it was ethically imperative to stop the study because of this.",
    'Quote: Dr Temple, FDA. Planned for 30 women; the investigator stopped at 19 after an unplanned look at 10. Stopping on a good early result inflates the effect.')
add(PM, 'X022, first period only', X2, '20-60', '3 cycles', 9, 10, 'VAS Mood-4, rise from follicular to luteal phase', '28.5 (SD 29.2, n 9) v 84.9 (54.0, n 10), p=.013', means(28.5, 29.2, 9, 84.9, 54.0, 10), 'positive', 'Su 1997 (first period not printed there)', 'Su 1997', SLIDE + ', PDF p.40',
    'Mood Symptoms: First Period Analysis', 'The only parallel-group result of this trial. Same patients as the row above: use one of the two.')
add(PM, 'X037', RCT + ', three arms (also bupropion); two centres', '20', '2 cycles', 12, 17, 'CGI improvement 1 or 2 (primary)', 'p=.074 (slide), .07 (transcript); about 55% v 14%, read off the chart. CGI 1 to 3: p<.01', f"{fromp(.074, 12, 17):.2f} computed from p=.074", 'negative',
    'Pearlstein 1997 (J Clin Psychopharmacol 17:261)', 'no', L58 + ', PDF p.4; ' + SLIDE + ', PDF p.43; ' + PDAC % 'a' + ', p.58-60',
    'Neither fluoxetine nor bupropion was shown to be superior to placebo on the primary endpoint, i.e., response rate [defined as a rating of 1 (very much improved) or 2 (much improved) on the CGI], possibly due to sample size.',
    'MISSING FROM trials.csv. The published abstract covers the 34 completers (10 v 12), not the 42 randomised, and says "Fluoxetine was superior to both bupropion and placebo" (PMID 9241004).')
HN = RCT + ', treatment only in the luteal phase; 20 US sites; Lilly'
add(PM, 'HCJN, 20 mg', HN, '20 (luteal phase)', '3 cycles', 86, 88, 'DRSP total luteal score (primary)', 'fall of 38% v 30%; label: significant, no p printed', 'not computable from the label (0.47 from the paper, trials.csv)', 'positive', 'Cohen 2002', 'Cohen 2002', L67 + ', PDF p.3; arm sizes from the published trial',
    'The average DRSP total score decreased 38% on fluoxetine 20 mg/day, 35% on fluoxetine 10 mg/day, and 30% on placebo.', '260 randomised, 216 completed (CPMP). Placebo improved by 30% here and by 7% in C019.')
add(PM, 'HCJN, 10 mg', HN, '10 (luteal phase)', '3 cycles', 86, 88, 'DRSP total luteal score (primary)', 'fall of 35% v 30%, not significant', 'not computable from the label', 'negative', 'Cohen 2002', 'Cohen 2002 (10 mg arm in its notes)', L67 + ', PDF p.3; arm sizes from the published trial',
    'Fluoxetine 10 mg/day was not shown to be significantly more effective than placebo on this outcome.', 'Same placebo group as the 20 mg row.')
add(PM, 'CPMP opinion 2003 (C019 + HCJN)', 'Regulator assessment of the two pivotal trials', '10-60', '3 to 6 cycles', 'n/a', 'n/a', 'Indication', 'refused in the harmonised EU label; the FDA had approved Sarafem in July 2000', 'n/a', 'negative', 'n/a', 'Steiner 1995; Cohen 2002', CPMP + ', PDF p.2-3',
    'The CPMP concluded that, since the two studies provided by the MAH did not allow definitive conclusions to be drawn particularly concerning the optimum dosing schedule (continuous versus intermittent dosing), the duration of treatment or the long-term efficacy and safety, the PMDD indication could not be included in the Therapeutic indications section.',
    'The refusal rests on the diagnosis, missing long-term data and dosing; the CPMP accepts that 20 mg improved the primary outcome in both trials. All voting members of the 1999 FDA committee voted that efficacy was shown (transcript p.226-229).')

# ---------- bipolar depression
G = 'Randomised (4:4:1 olanzapine, placebo, combination), double-blind, parallel; adults, bipolar I; Lilly'
QG = 'Given this Divisional discretion, both HGGY 1 and 2 are positive studies and support the efficacy of OFC over olanzapine and placebo in the treatment of bipolar depression.'
OF = 'fluoxetine 25 or 50 + olanzapine 6 or 12'
for k, a, b, c, na, nb, nc, pb, pc in (('1', (-16.2, 11.2, 40), (-11.9, 11.8, 182), (-9.6, 12.0, 181), 43, 191, 193, '.023', '.002'), ('2', (-17.8, 9.2, 42), (-13.7, 11.3, 169), (-9.2, 11.4, 174), 43, 179, 184, '.039', '<.001')):
    s = lambda z: f'{z[0]} (SD {z[1]}, n {z[2]})'
    add(BI, f'HGGY-{k}, combination v olanzapine', G, OF, 8, f'{na} ({a[2]} analysed)', f'{nb} ({b[2]} analysed) on OLANZAPINE, not placebo', 'MADRS change, last observation', f'{s(a)} v olanzapine {s(b)}, p={pb}', means(*a, *b), 'positive', 'Tohen 2003 (both trials pooled)', 'Tohen 2003', SYM + ', PDF p.86, 103-104', QG,
        'The only comparison that isolates fluoxetine. The combination arm was "exploratory in nature" (PDF p.85). ' + ('The protocol required olanzapine alone to beat placebo first; it missed (p=.06) and the FDA waived the rule.' if k == '1' else 'Olanzapine alone beat placebo here (p<.001).'))
    add(BI, f'HGGY-{k}, combination v placebo', G, OF, 8, f'{na} ({a[2]} analysed)', f'{nc} ({c[2]} analysed)', 'MADRS change, last observation', f'{s(a)} v placebo {s(c)}, p{"=" if pc[0] == "." else ""}{pc}', means(*a, *c), 'positive', 'Tohen 2003 (both trials pooled)', 'Tohen 2003 (placebo arm in its notes)', SYM + ', PDF p.86, 103-104',
        'Studies 1 & 2 represent two well controlled adequately designed positive clinical trials that provide convincing evidence that OFC is effective in the acute treatment of Bipolar Depression.', 'Mixes both drugs: not evidence for fluoxetine by itself.')
add(BI, 'HGGY-1 + 2 pooled, combination v olanzapine', G, OF, 8, '86 (82 analysed)', '370 (351 analysed) on OLANZAPINE, not placebo', 'MADRS change, last observation', '-17.0 (SD 10.2, n 82) v olanzapine -12.7 (11.6, n 351), p=.002; placebo -9.4 (11.7, n 355)', means(-17.0, 10.2, 82, -12.7, 11.6, 351), 'positive', 'Tohen 2003', 'Tohen 2003',
    SYM + ', PDF p.86, 103', 'The OFC treatment arm was exploratory in nature and the original plan was to combine the OFC arms for HGGY 1 and 2 for the purposes of analysis.',
    'The FDA table (raw means) gives 4.3 points. trials.csv has g 0.27, from the model-based means in the paper. Do not add to a pool: same patients.')
add(BI, 'Fluoxetine alone', 'No placebo-controlled trial submitted', 'n/a', 'n/a', 0, 0, 'n/a', 'no data', 'n/a', 'not tested: the FDA accepted leaving the arm out', 'n/a', 'no (Cohn 1989 and the Amsterdam trials are not mentioned in this review)', SYM + ', PDF p.16, 19, 86',
    'It is strong enough that it is thought to be unethical to treat these patients in a control group with antidepressants alone. This is the reason that no fluoxetine alone treatment arm was included in this study.',
    'The approval memo of the division director says the missing arm "complicated the ability of the trial to document the contribution of each component" (PDF p.16).')
add(BI, 'HDAX (youth)', RCT + ' (2:1); ages 10-17, bipolar I; Lilly', 'fluoxetine 25-50 + olanzapine 6-12', 8, 170, 85, 'CDRS-R change, mixed model (primary)', '-28.4 (SE 1.1) v -23.4 (SE 1.5), p=.003; response 78% v 59%, p=.003; remission 59% v 43%, p=.035', '0.46 as printed', 'positive', 'Detke 2015', 'Detke 2015 (not eligible there: no olanzapine arm)',
    'FDA clinical review, Symbyax NDA 21-520 paediatric supplement (2013), https://www.fda.gov/media/86956/download, PDF p.8, 10, 18, 23-24',
    'The study met the primary endpoint. At Week 8, the OFC group had a least squares mean decrease of 28.4 points (standard error [SE] 1.1) on the CDRS-R, while the placebo group had a mean decrease of 23.4 points (SE 1.5), indicating significant improvement in both groups, but superior improvement in the OFC group (p=.003), with an effect size of .46.',
    'Mixes both drugs. Two sites were left out for data problems (PDF p.10, 23); with them p is still .003. Target was 340 patients; 255 analysed. 14% v 6% stopped for side effects.')

if __name__ == '__main__':
    o = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fda_other.csv')
    with open(o, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, HDR); w.writeheader(); w.writerows(R)
    print(len(R), 'rows')
