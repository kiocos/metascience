# Risperidone: the trials in detail

> 2026-12-30. Extraction, ratings and sums by Claude; no person has checked them. The full report, with side effects and quality of life, is `REPORT.md`.
> This file is written by `results/review/efficacy_md.py`. Every choice of trial is in `results/review/pools.py`.

"Effect" is in standard deviations, positive = risperidone better, with the 95% interval. 0.2 is small, 0.5 medium, 0.8 large. A star means 2 or 3 trials: the true range is wider than shown.
"A new trial" is where the result of the next trial could plausibly land. Certainty ratings are in `REPORT.md` and `results/review/grade/grade.csv`.

## Against placebo: symptoms

| Condition | Effect | Trials (people) | A new trial | Without trials at high risk of bias | Not paid by the maker | Best trial out |
|---|---|---|---|---|---|---|
| Schizophrenia, acute, adults | 0.53 (0.42 to 0.65) | 19 (3,582) | 0.22 to 0.85 | 0.41 (0.22 to 0.60)*, 3 trials | 0.47 (0.34 to 0.60), 13 trials | 0.51 (0.40 to 0.63), 18 trials |
| Schizophrenia, youth | 0.68 (0.35 to 1.02) | 1 (158) |  |  |  |  |
| Schizophrenia, added to clozapine or for resistant illness | 0.21 (−0.27 to 0.68) | 4 (182) | −0.44 to 0.85 |  | 0.42 (−0.03 to 0.87)*, 2 trials | 0.13 (−0.22 to 0.47)*, 3 trials |
| Mania, adults | 0.55 (0.28 to 0.83) | 6 (1,163) | −0.09 to 1.19 | 0.56 (0.13 to 0.98)*, 3 trials | 0.14 (−0.28 to 0.56), 1 trial | 0.49 (0.28 to 0.70), 5 trials |
| Mania, youth | 1.28 (0.33 to 2.23)* | 2 (131) |  |  | 1.89 (0.87 to 2.91), 1 trial |  |
| Autism, irritability and behaviour | 0.96 (0.53 to 1.39) | 4 (271) | 0.29 to 1.63 |  | 1.03 (0.49 to 1.56)*, 2 trials | 0.82 (0.51 to 1.14)*, 3 trials |
| Disruptive behaviour, children | 0.69 (0.42 to 0.95) | 5 (466) | 0.38 to 0.99 | 0.68 (0.37 to 0.99), 4 trials | 0.62 (0.35 to 0.90)*, 2 trials | 0.65 (0.30 to 1.00), 4 trials |
| Intellectual disability, aggression | 0.27 (−0.36 to 0.90)* | 2 (132) |  |  | −0.10 (−0.75 to 0.55), 1 trial |  |
| Dementia, agitation and psychosis | 0.21 (−0.02 to 0.44)* | 3 (1,757) |  | 0.18 (−0.22 to 0.58)*, 2 trials | 0.40 (0.12 to 0.68), 1 trial | 0.15 (−0.14 to 0.43)*, 2 trials |
| OCD, added to an antidepressant | 0.43 (−0.30 to 1.15) | 4 (118) | −0.96 to 1.82 |  | 0.45 (−0.37 to 1.28)*, 2 trials | 0.22 (−0.22 to 0.66)*, 3 trials |
| PTSD | 0.23 (0.01 to 0.45)* | 3 (331) |  | 0.21 (−0.04 to 0.46), 1 trial |  | 0.17 (−0.07 to 0.40)*, 2 trials |
| Depression, added to an antidepressant | 0.50 (0.26 to 0.73)* | 2 (313) |  |  | 0.49 (0.00 to 0.97), 1 trial |  |
| Anxiety | 0.10 (−0.29 to 0.48)* | 3 (510) |  |  |  | −0.02 (−0.20 to 0.17)*, 2 trials |
| Tourette and tics | 0.80 (0.34 to 1.26)* | 2 (80) |  | 1.06 (0.34 to 1.78), 1 trial |  |  |

The dementia line has 3 rows but 5 trials: one row is the maker's own pool of three. In scale points: acute schizophrenia 9.4 on the PANSS, mania 6.2 on the YMRS, autism 8.3 on the ABC irritability scale.

## Against placebo: people who responded

"Responded" is each trial's own definition.

| Responders | Risk ratio | Trials (people) | Risperidone v placebo, % |
|---|---|---|---|
| Schizophrenia, acute, adults | 2.06 (1.59 to 2.68) | 9 (1,891) | 47 v 22 |
| Schizophrenia, youth | 1.90 (1.29 to 2.80) | 1 (160) | 67 v 35 |
| Schizophrenia, added to clozapine or for resistant illness | 1.28 (0.34 to 4.89) | 4 (201) | 19 v 16 |
| Mania, adults | 1.68 (1.30 to 2.17) | 5 (1,098) | 53 v 32 |
| Mania, youth | 3.05 (0.85 to 10.99)* | 2 (133) | 63 v 23 |
| Autism, irritability and behaviour | 2.90 (0.81 to 10.34) | 4 (275) | 69 v 25 |
| Disruptive behaviour, children | 2.65 (0.94 to 7.47)* | 3 (391) | 58 v 34 |
| Intellectual disability, aggression | 0.88 (0.37 to 2.10) | 1 (58) | 24 v 28 |
| Dementia, agitation and psychosis | 1.40 (0.94 to 2.07)* | 3 (946) | 55 v 42 |
| OCD, added to an antidepressant | 2.48 (0.65 to 9.38) | 4 (132) | 34 v 10 |
| PTSD | 8.73 (1.17 to 65.00) | 1 (65) | 27 v 3 |
| Depression, added to an antidepressant | 1.48 (1.09 to 2.00)* | 2 (369) | 41 v 27 |
| Tourette and tics | 3.94 (0.92 to 16.84)* | 2 (82) | 60 v 17 |
| Anxiety | 1.00 (0.81 to 1.22)* | 3 (559) | 40 v 40 |

## Staying on it against stopping: relapses

Below 1 favours staying on risperidone. Only people who had improved on it, or were stable on it, took part, and placebo often meant stopping quickly. That can make the gap look larger.

| Relapse | Risk ratio | Trials (people) | Risperidone v placebo, % |
|---|---|---|---|
| Schizophrenia, relapse | 0.34 (0.23 to 0.50) | 1 (543) | 10 v 29 |
| Bipolar disorder, relapse | 0.67 (0.42 to 1.08) | 4 (726) | 36 v 56 |
| Autism, relapse after stopping | 0.30 (0.13 to 0.68)* | 2 (56) | 18 v 64 |
| Disruptive behaviour, relapse after stopping | 0.65 (0.48 to 0.87) | 1 (335) | 27 v 42 |
| Dementia, relapse after stopping | 0.55 (0.36 to 0.83) | 1 (110) | 33 v 60 |
| Depression, relapse after stopping | 0.98 (0.77 to 1.23) | 1 (243) | 53 v 54 |

## Against other drugs and treatments: symptoms

| Risperidone against | Effect | Trials (people) | A new trial | Without trials at high risk of bias | Not paid by the maker | Best trial out |
|---|---|---|---|---|---|---|
| Haloperidol, 12 mg a day or less | 0.11 (−0.01 to 0.24) | 14 (2,716) | −0.17 to 0.40 | 0.03 (−0.39 to 0.44)*, 3 trials | 0.07 (−0.24 to 0.37), 4 trials | 0.07 (−0.02 to 0.16), 13 trials |
| Haloperidol, more than 12 mg a day | 0.44 (0.17 to 0.70) | 7 (438) | 0.03 to 0.85 | 0.45 (−0.05 to 0.94), 4 trials | 0.71 (0.15 to 1.27)*, 2 trials | 0.37 (0.06 to 0.68), 6 trials |
| Olanzapine | −0.08 (−0.17 to 0.00) | 20 (2,655) | −0.21 to 0.05 | −0.09 (−0.33 to 0.15), 6 trials | −0.09 (−0.23 to 0.05), 12 trials | −0.11 (−0.20 to −0.03), 19 trials |
| Quetiapine | 0.02 (−0.18 to 0.22) | 11 (1,689) | −0.48 to 0.51 | 0.18 (−0.09 to 0.45), 5 trials | −0.05 (−0.29 to 0.18), 7 trials | −0.05 (−0.23 to 0.13), 10 trials |
| Aripiprazole | 0.18 (0.03 to 0.33) | 7 (1,660) | −0.07 to 0.43 | 0.13 (−0.08 to 0.35)*, 2 trials | 0.18 (−0.08 to 0.44), 5 trials | 0.14 (−0.01 to 0.29), 6 trials |
| Clozapine | −0.29 (−0.64 to 0.06) | 8 (590) | −1.02 to 0.44 | −0.24 (−0.79 to 0.31)*, 3 trials | −0.42 (−1.00 to 0.16), 5 trials | −0.36 (−0.63 to −0.09), 7 trials |
| Amisulpride | −0.07 (−0.28 to 0.14) | 4 (945) | −0.35 to 0.21 | −0.17 (−0.43 to 0.09), 1 trial |  | −0.10 (−0.28 to 0.08)*, 3 trials |
| Paliperidone | 0.08 (−0.06 to 0.22) | 7 (2,110) | −0.16 to 0.32 | −0.02 (−0.15 to 0.11)*, 2 trials | 0.05 (−0.45 to 0.55)*, 2 trials | 0.04 (−0.11 to 0.19), 6 trials |
| Lurasidone | 0.17 (0.05 to 0.29)* | 3 (1,185) |  | 0.27 (0.07 to 0.47), 1 trial |  | 0.11 (−0.03 to 0.26)*, 2 trials |
| Blonanserin | 0.09 (−0.05 to 0.24)* | 3 (744) |  | 0.09 (−0.07 to 0.26)*, 2 trials |  | 0.05 (−0.12 to 0.23)*, 2 trials |
| Cariprazine (negative symptoms) | −0.29 (−0.47 to −0.10) | 1 (456) |  |  |  |  |
| Risperidone tablets (injection v tablets) | −0.09 (−0.25 to 0.07)* | 2 (591) |  | −0.23 (−0.78 to 0.33), 1 trial |  |  |
| Mania: haloperidol | 0.14 (−0.05 to 0.32)* | 3 (439) |  | 0.12 (−0.11 to 0.34), 1 trial |  | 0.11 (−0.09 to 0.31)*, 2 trials |
| Mania, youth: divalproex | 0.98 (0.71 to 1.24)* | 3 (293) |  | 1.03 (0.72 to 1.34)*, 2 trials |  | 0.86 (0.46 to 1.26)*, 2 trials |
| Mania, youth: lithium | 0.76 (0.41 to 1.10) | 1 (179) |  |  |  |  |
| Autism, dementia, tics: haloperidol (dementia) | −0.26 (−0.49 to −0.02)* | 2 (285) |  | −0.32 (−0.85 to 0.21), 1 trial |  |  |
| Autism: aripiprazole | 0.26 (−0.13 to 0.66)* | 2 (101) |  |  |  |  |
| OCD: therapy (exposure and response prevention) | −1.27 (−1.79 to −0.75) | 1 (69) |  |  |  |  |
| OCD: aripiprazole | −0.09 (−1.97 to 1.80)* | 2 (95) |  | −1.03 (−1.57 to −0.50), 1 trial | −1.03 (−1.57 to −0.50), 1 trial |  |
| Delirium: haloperidol | −0.36 (−0.85 to 0.13)* | 2 (65) |  | −0.53 (−1.34 to 0.29), 1 trial |  |  |
| Haloperidol, any dose | 0.19 (0.07 to 0.31) | 21 (3,154) | −0.16 to 0.54 |  |  |  |

## Every trial: against placebo

**Schizophrenia, acute, adults**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Marder 1994](https://doi.org/10.1176/ajp.151.6.825) | 0.93 | 127 | 36/64 v 14/66 | high | maker | 6 mg arm |
| [Chouinard 1993](https://doi.org/10.1097/00004714-199302000-00004) | 1.22 | 44 | 16/22 v 3/22 | high | maker | 6 mg arm |
| [Casey 2008 bifeprunox dose-finding](https://doi.org/10.1007/s00213-008-1207-7) | 0.66 | 230 | 46/120 v 25/119 | high | rival |  |
| [Correll 2020 PRISMA-3 (NCT03160521)](https://doi.org/10.1038/s41537-020-00127-y) | 0.78 | 390 | 147/258 v 27/132 | high | maker | monthly injection |
| [Higuchi 2019 (NCT02002832)](https://doi.org/10.1111/appy.12354) | 0.24 | 193 | 23/64 v 37/129 | high | rival |  |
| [Kane 2003 RIS-USA-121](https://doi.org/10.1176/appi.ajp.160.6.1125) | 0.59 | 283 | 91/202 v 16/98 | high | maker | injection; the placebo group had just stopped risperidone tablets |
| [Lieberman 2016 ITI-007-005](https://doi.org/10.1016/j.biopsych.2015.08.026) | 0.40 | 155 | 30/82 v 18/85 | some | rival |  |
| [Litman 2016](https://doi.org/10.1016/j.schres.2016.02.001) | 0.42 | 83 |  | some | rival | printed SDs too small, 23 PANSS points used instead |
| [Mukai 2026 MK-8189 phase 2b (NCT04624243, P008MK8189)](https://doi.org/10.1097/jcp.0000000000002152) | 0.32 | 186 |  | high | rival |  |
| [Nasser 2016 RBP-7000 (NCT02109562)](https://doi.org/10.1097/jcp.0000000000000479) | 0.52 | 337 |  | high | maker | monthly injection |
| [Potkin 2003](https://doi.org/10.1001/archpsyc.60.7.681) | 0.52 | 198 | 38/99 v 24/103 | high | rival | SD derived |
| [Potkin 2006 RIS-SCP-402](https://doi.org/10.1016/j.schres.2006.03.027) | 0.42 | 223 | 68/153 v 17/73 | some | maker | 2 weeks, before other medicines were allowed |
| [Walling 2019 PF-02545920 (NCT01175135)](https://doi.org/10.1097/jcp.0000000000001128) | 0.55 | 89 |  | high | rival |  |
| Durgam 2014, cariprazine (NCT00694707) | 0.80 | 286 |  | not rated | rival | numbers from ClinicalTrials.gov |
| Lumateperone trial 302 (NCT02469155) | 0.33 | 326 |  | not rated | rival | numbers from ClinicalTrials.gov |
| Ralmitaront (NCT04512066) | 0.58 | 143 |  | not rated | rival | numbers from ClinicalTrials.gov; end scores, equal at the start |
| Elpipodect phase 2a (NCT03055338) | 0.40 | 129 |  | not rated | rival | numbers from ClinicalTrials.gov; SD from the interval |
| Cariprazine, Japan (NCT01625000) | 0.60 | 107 |  | not rated | rival | numbers from ClinicalTrials.gov |
| Vabicaserin (NCT00563706) | −0.08 | 53 |  | not rated | rival | numbers from ClinicalTrials.gov; four in ten left |

**Schizophrenia, youth**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Haas 2009 RIS-SCH-302](https://doi.org/10.1089/cap.2008.0144) | 0.68 | 158 | 71/106 v 19/54 | some | maker |  |

**Schizophrenia, added to clozapine or for resistant illness**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Freudenreich 2007](https://doi.org/10.1016/j.schres.2006.12.030) | 0.47 | 24 | 2/11 v 1/13 | some | public |  |
| [Honer 2006 CARE](https://doi.org/10.1056/nejmoa053222) | −0.02 | 65 | 6/34 v 9/34 | some | mixed |  |
| [Josiassen 2005](https://doi.org/10.1176/appi.ajp.162.1.130) | 0.17 | 40 | 7/20 v 2/20 | some | maker |  |
| [Weiner 2010 NCT00056498](https://doi.org/10.1038/npp.2010.101) | 0.40 | 53 | 4/33 v 4/36 | some | public |  |

**Mania, adults**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Hirschfeld 2004 RIS-USA-239](https://doi.org/10.1176/appi.ajp.161.6.1057) | 0.61 | 246 | 55/134 v 29/125 | high | maker |  |
| [Khanna 2005](https://doi.org/10.1192/bjp.187.3.229) | 0.92 | 286 | 105/146 v 51/145 | some | maker |  |
| [Smulevich 2005](https://doi.org/10.1016/j.euroneuro.2004.06.003) | 0.53 | 291 | 73/154 v 46/140 | some | maker |  |
| [Weiser 2017](https://doi.org/10.1111/bdi.12506) | 0.14 | 102 |  | some | public |  |
| [Sachs 2002](https://doi.org/10.1176/appi.ajp.159.7.1146) | 0.60 | 98 | 27/52 v 14/51 | high | maker | added to lithium or divalproex |
| [Yatham 2003](https://doi.org/10.1192/bjp.182.2.141) | 0.34 | 140 | 40/75 v 30/76 | high | maker | added to a mood stabiliser |

**Mania, youth**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Haas 2009 (mania in youth)](https://doi.org/10.1111/j.1399-5618.2009.00750.x) | 0.90 | 106 | 29/50 v 15/58 | some | maker | low-dose arm |
| [Kowatch 2015](https://doi.org/10.1089/cap.2014.0166) | 1.89 | 25 | 14/18 v 0/7 | some | public | ages 3 to 7; 7 children on placebo |

**Autism, irritability and behaviour**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [RUPP Autism Network 2002](https://doi.org/10.1056/nejmoa013171) | 1.23 | 101 |  | some | public |  |
| [Shea 2004 RIS-CAN-23](https://doi.org/10.1542/peds.2003-0264-f) | 0.77 | 77 | 27/39 v 15/38 | some | maker |  |
| [Kent 2013](https://doi.org/10.1007/s10803-012-1723-5) | 0.98 | 63 | 24/31 v 14/35 | some | maker | dose used in practice |
| [McDougle 1998](https://doi.org/10.1001/archpsyc.55.7.633) | 0.66 | 30 |  | some | public | adults |
| [Luby 2006](https://doi.org/10.1089/cap.2006.16.575) | 0.67 | 23 |  | high | maker | not in the average. measures autism itself, not irritability |
| [Nagaraj 2006](https://doi.org/10.1177/08830738060210060801) | 2.36 | 40 | 12/19 v 0/21 | some | public | not in the average. measures autism itself (CARS) |

**Disruptive behaviour, children**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Aman 2002 RIS-USA-93](https://doi.org/10.1176/appi.ajp.159.8.1337) | 0.82 | 115 | 28/55 v 5/63 | some | maker |  |
| [Snyder 2002 RIS-CAN-19](https://doi.org/10.1097/00004583-200209000-00002) | 0.64 | 110 | 18/53 v 6/57 | some | maker |  |
| [Findling 2000](https://doi.org/10.1097/00004583-200004000-00021) | 0.95 | 20 |  | high | mixed |  |
| [Aman 2014 TOSCA (NCT00796302)](https://doi.org/10.1016/j.jaac.2013.09.022) | 0.55 | 137 |  | some | public | added to a stimulant and parent training |
| [Jahangard 2017](https://doi.org/10.1016/j.psychres.2016.12.010) | 0.74 | 84 |  | some | none | added to methylphenidate |
| [Dinnissen 2024 (NTR5595)](https://doi.org/10.1089/cap.2023.0065) | 0.66 | 29 |  | high | public | not in the average. stopping trial; 0.35 if change scores are used |
| [Abbasi 2026 Urmia (IRCT20241228064189N1)](https://doi.org/10.1186/s12888-026-08433-y) | 4.44 | 94 | 34/48 v 10/46 | high | none | not in the average. effect of 4.4 SD is not believable |

**Intellectual disability, aggression**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Gagiano 2005](https://doi.org/10.1007/s00213-004-2093-2) | 0.55 | 74 |  | some | maker | adults, maker trial |
| [Tyrer 2008 NACHBID](https://doi.org/10.1016/s0140-6736(08)60072-0) | −0.10 | 58 | 7/29 v 8/29 | some | public | much improved |
| [Ramerman 2019 (NTR5509)](https://doi.org/10.1111/jir.12584) | 0.41 | 25 |  | some | public | not in the average. stopping trial |

**Dementia, agitation and psychosis**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Katz 1999, De Deyn 1999, Brodaty 2003 (pooled by the maker)](https://doi.org/10.1016/j.clineuro.2005.03.013) | 0.28 | 1137 |  | high | maker | BEHAVE-AD total |
| [Mintzer 2006](https://doi.org/10.1097/01.jgp.0000194643.63245.8c) | −0.01 | 413 |  | some | maker |  |
| [Schneider 2006 CATIE-AD (NCT00015548)](https://doi.org/10.1176/appi.ajp.2008.07111779) | 0.40 | 207 |  | some | public | CATIE-AD, last score before stopping; from its symptom report |

**OCD, added to an antidepressant**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [McDougle 2000](https://doi.org/10.1001/archpsyc.57.8.794) | 0.90 | 33 | 9/20 v 0/16 | some | public |  |
| [Hollander 2003](https://doi.org/10.1017/s1461145703003730) | 0.66 | 16 | 4/10 v 0/6 | some | maker |  |
| [Erzegovesi 2005](https://doi.org/10.1016/j.euroneuro.2004.04.004) | 0.27 | 20 | 5/10 v 2/10 | some | not stated |  |
| [Simpson 2013 (NCT00389493)](https://doi.org/10.1001/jamapsychiatry.2013.1932) | 0.06 | 49 | 9/40 v 3/20 | some | public |  |
| [Cavedini 2004](https://doi.org/10.1097/01.jcp.0000144889.51072.03) | 0.96 | 20 | 8/10 v 1/10 | some | not stated | not in the average. given from the start, not after a drug had failed |

**PTSD**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Krystal 2011 VA CSP 504](https://doi.org/10.1001/jama.2011.1080) | 0.21 | 247 |  | some | mixed |  |
| [Bartzokis 2005](https://doi.org/10.1016/j.biopsych.2004.11.039) | 0.64 | 47 | 9/33 v 1/32 | high | mixed |  |
| [Hamner 2003](https://doi.org/10.1097/00004850-200301000-00001) | −0.10 | 37 |  | high | maker | PTSD scale, end scores |
| [Monnelly 2003](https://doi.org/10.1097/00004714-200304000-00012) |  | 15 |  | high | mixed | no usable numbers. only medians |
| [Padala 2006](https://doi.org/10.1097/00004850-200609000-00005) |  | 20 |  | high | maker | no usable numbers. no means; arm sizes assumed |

**Depression, added to an antidepressant**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Mahmoud 2007 (NCT00095134)](https://doi.org/10.7326/0003-4819-147-9-200711060-00003) | 0.50 | 218 | 49/141 v 33/133 | some | maker |  |
| [Keitner 2009](https://doi.org/10.1016/j.jpsychires.2008.05.003) | 0.49 | 95 | 34/62 v 11/33 | some | public |  |

**Anxiety**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Pandina 2007](https://doi.org/10.1002/14651858.cd008120.pub2) | 0.02 | 369 | 79/211 v 77/206 | not rated | maker | generalised anxiety, added to the usual medicine; paper not obtained, numbers from the Cochrane review |
| [Brawman-Mintzer 2005](https://doi.org/10.1002/14651858.cd008120.pub2) | 0.68 | 39 | 11/20 v 7/20 | not rated | maker | generalised anxiety, added to the usual medicine; paper not obtained, numbers from the Cochrane review |
| [Sheehan 2009](https://doi.org/10.1016/j.jad.2008.10.005) | −0.18 | 102 | 21/49 v 27/53 | high | maker | bipolar disorder with panic or generalised anxiety; risperidone alone |

**Tourette and tics**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Dion 2002](https://doi.org/10.1097/00004714-200202000-00006) | 0.62 | 46 | 14/24 v 6/24 | high | maker |  |
| [Scahill 2003](https://doi.org/10.1212/01.wnl.0000055434.39968.67) | 1.06 | 34 | 10/16 v 1/18 | some | mixed |  |

## Every trial: relapses

For relapses the effect column is the logarithm of the risk ratio, so below 0 favours risperidone.

**Schizophrenia, relapse**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [RISE 2023 (monthly or two-monthly injection)](https://doi.org/10.2147/ndt.s534730) | −1.08 | 543 | 36/362 v 53/181 | high | maker | counts from a secondary report by the maker |

**Bipolar disorder, relapse**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Macfadden 2009 (NCT00094926)](https://doi.org/10.1111/j.1399-5618.2009.00761.x) | −0.68 | 124 | 15/65 v 27/59 | some | maker | injection added to usual treatment |
| [Quiroz 2010 (NCT00132678)](https://doi.org/10.1016/j.biopsych.2010.01.015) | −0.63 | 275 | 42/140 v 76/135 | some | maker | injection |
| [Vieta 2012 (EudraCT 2006-001490-15)](https://doi.org/10.1016/j.euroneuro.2012.03.004) | −0.36 | 267 | 51/132 v 75/135 | some | maker | injection |
| [Yatham 2016 CANMAT](https://doi.org/10.1038/mp.2015.158) | −0.04 | 60 | 23/30 v 24/30 | some | mixed | risperidone tablets with a mood stabiliser, stopped at 0 v 52 weeks |

**Autism, relapse after stopping**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [RUPP Autism Network 2005 (extension of McCracken/RUPP 2002)](https://doi.org/10.1176/appi.ajp.162.7.1361) | −1.61 | 32 | 2/16 v 10/16 | some | public |  |
| [Troost 2005 (Groningen/Utrecht)](https://doi.org/10.1097/01.chi.0000177055.11229.76) | −0.98 | 24 | 3/12 v 8/12 | some | mixed |  |

**Disruptive behaviour, relapse after stopping**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Reyes 2006](https://doi.org/10.1176/appi.ajp.163.3.402) | −0.44 | 335 | 47/172 v 69/163 | some | maker |  |

**Dementia, relapse after stopping**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Devanand 2012 ADAD](https://doi.org/10.1056/nejmoa1114058) | −0.60 | 110 | 23/70 v 24/40 | some | public |  |

**Depression, relapse after stopping**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Rapaport 2006 ARISe-RD](https://doi.org/10.1038/sj.npp.1301113) | −0.02 | 243 | 65/123 v 65/120 | some | maker |  |

## Every trial: against other drugs and treatments

**Haloperidol, 12 mg a day or less**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Ceskova 1993](https://doi.org/10.1055/s-2007-1014355) | −0.45 | 62 | 14/31 v 14/31 | some | not stated |  |
| [Claus 1992](https://doi.org/10.1111/j.1600-0447.1992.tb01473.x) | 0.38 | 42 | 7/21 v 5/21 | some | maker |  |
| [Csernansky 2002 RIS-USA-79](https://doi.org/10.1056/nejmoa002028) | 0.44 | 360 |  | high | maker | one year; SD read from a chart |
| [Emsley 1999 (Risperidone Working Group)](https://doi.org/10.1093/oxfordjournals.schbul.a033413) | 0.06 | 182 | 62/99 v 47/84 | high | not stated | first episode |
| [Fakra 2008 (Marseille)](https://doi.org/10.1007/s00213-008-1203-y) | 0.21 | 25 |  | high | mixed |  |
| [Janicak 2001 RIS-USA-59](https://doi.org/10.1097/00004714-200108000-00002) | 0.09 | 60 |  | high | maker | schizoaffective |
| [Keefe 2006 HGGN (F1D-MC-HGGN)](https://doi.org/10.1016/j.schres.2005.07.038) | 0.12 | 242 |  | high | rival | one year |
| [Lee 2007 Taipei](https://doi.org/10.1016/j.pnpbp.2007.03.016) | 0.32 | 20 |  | high | public |  |
| [Meltzer 2012 (ACADIA pimavanserin, NCT00361166)](https://doi.org/10.1016/j.schres.2012.07.029) | −0.11 | 153 |  | high | rival | haloperidol 2 mg |
| [Moller 2008 (German Research Network on Schizophrenia, first-episode acute study)](https://doi.org/10.1017/s1461145708008791) | 0.04 | 289 |  | high | mixed | first episode |
| [Peuskens 1995 international trial (code not printed)](https://doi.org/10.1192/bjp.166.6.712) | 0.14 | 678 | 294/457 v 131/226 | some | not stated |  |
| [Schooler 2005 (Early Psychosis Global Working Group)](https://doi.org/10.1176/appi.ajp.162.5.947) | 0.02 | 528 | 197/278 v 203/277 | high | maker | first episode |
| [Yen 2004, Military Kaohsiung General Hospital](https://doi.org/10.1016/j.pnpbp.2003.10.006) | 0.29 | 41 | 18/21 v 12/20 | high | public |  |
| [Sikich 2004](https://doi.org/10.1038/sj.npp.1300327) | 0.30 | 34 | 14/19 v 8/15 | high | mixed | youth |

**Haloperidol, more than 12 mg a day**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Chouinard 1993](https://doi.org/10.1097/00004714-199302000-00004) | 0.56 | 43 | 16/22 v 10/21 | high | maker |  |
| [Marder 1994](https://doi.org/10.1176/ajp.151.6.825) | 0.62 | 127 | 36/64 v 19/66 | high | maker |  |
| [Ghaleiha 2011](https://doi.org/10.1002/hup.1176) | 0.72 | 32 | 4/17 v 1/17 | some | public |  |
| [See 1999](https://doi.org/10.1016/s0006-3223(98)00199-1) | 0.69 | 20 |  | some | public |  |
| [Volavka 2002](https://doi.org/10.1176/appi.ajp.159.2.255) | 0.08 | 78 |  | high | mixed |  |
| [Wirshing 1999 UCLA/Camarillo](https://doi.org/10.1176/ajp.156.9.1374) | 0.56 | 65 |  | some | mixed |  |
| [Zhang 2001 Beijing Huilongguan](https://doi.org/10.1097/00004850-200111000-00002) | 0.15 | 73 | 31/41 v 20/37 | some | not stated |  |

**Olanzapine**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Chan 2010](https://doi.org/10.1177/0269881108096070) | 0.03 | 70 |  | some | public |  |
| [Chen 2012 Taoyuan](https://doi.org/10.1055/s-0031-1291293) | −0.15 | 32 | 4/16 v 5/16 | some | public |  |
| [Cheng 2019 CNFEST](https://doi.org/10.1177/0269881119872193) | 0.16 | 331 |  | high | public | first episode |
| [Conley 2001 risperidone v olanzapine](https://doi.org/10.1176/appi.ajp.158.5.765) | −0.04 | 356 | 79/188 v 81/189 | high | maker |  |
| [Gureje 2003](https://doi.org/10.1016/s0920-9964(02)00226-8) | −0.63 | 62 | 14/33 v 24/32 | high | rival |  |
| [Keks 2007 NCT00236457](https://doi.org/10.1192/bjp.bp.105.017020) | −0.06 | 377 |  | high | maker | injection v tablets |
| [Kumari 2015](https://doi.org/10.1007/s00213-015-3959-1) | 0.27 | 15 |  | high | public |  |
| [Long 2023 (NCT03451734)](https://doi.org/10.1186/s12916-023-02968-7) | −0.05 | 448 | 153/241 v 147/241 | high | public |  |
| [McEvoy 2006 CATIE phase 2E](https://doi.org/10.1176/ajp.2006.163.4.600) | −0.84 | 31 |  | high | public | CATIE phase 2 |
| [McEvoy 2007 CAFE](https://doi.org/10.1176/ajp.2007.164.7.1050) | −0.06 | 171 | 86/133 v 85/133 | some | rival | first episode |
| [Mozes 2006](https://doi.org/10.1089/cap.2006.16.393) | −0.69 | 25 | 6/13 v 8/12 | high | not stated | youth |
| [Ritchie 2003](https://doi.org/10.1002/gps.862) | −0.06 | 61 |  | high | rival | elderly |
| [Sacchetti 2008 QUERISOLA (AstraZeneca 5077IT/SACC)](https://doi.org/10.1016/j.schres.2007.09.011) | −0.12 | 40 | 8/25 v 8/25 | high | rival |  |
| [Sikich 2004](https://doi.org/10.1038/sj.npp.1300327) | −0.29 | 35 | 14/19 v 14/16 | high | mixed | youth |
| [Sikich 2008 TEOSS](https://doi.org/10.1176/appi.ajp.2008.08050756) | −0.13 | 76 | 19/41 v 12/35 | some | public | youth |
| [Stroup 2007 CATIE phase 1B](https://doi.org/10.1176/ajp.2007.164.3.415) | −0.27 | 66 |  | some | mixed | CATIE phase 1B |
| [Volavka 2002](https://doi.org/10.1176/appi.ajp.159.2.255) | −0.34 | 80 |  | high | mixed |  |
| [Wang 2006](https://doi.org/10.1016/j.jpsychires.2006.03.008) | 0.22 | 36 |  | high | maker |  |
| [van Bruggen 2003](https://doi.org/10.1097/00004850-200311000-00005) | −0.01 | 42 | 4/26 v 5/18 | some | mixed | first episode |
| [Keefe 2006 HGGN (F1D-MC-HGGN)](https://doi.org/10.1016/j.schres.2005.07.038) | −0.18 | 301 |  | high | rival | one year |
| [Ciudad 2006](https://doi.org/10.1016/j.pnpbp.2006.05.010) | −0.32 | 235 | 56/115 v 83/120 | high | rival | not in the average. negative symptoms only |
| [Lestari 2018 olanzapine v risperidone](https://doi.org/10.3889/oamjms.2018.153) | −4.44 | 68 |  | high | not stated | not in the average. effect of 4.4 SD is not believable |

**Quetiapine**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Byerly 2008 quetiapine switch](https://doi.org/10.1016/j.psychres.2007.02.014) | −0.09 | 36 |  | some | mixed |  |
| [Conley 2005 (risperidone, quetiapine, fluphenazine)](https://doi.org/10.1097/01.wnf.0000172993.89879.0f) | 0.13 | 25 | 3/13 v 3/12 | high | mixed |  |
| [Di Fiorino 2014 D1443L00031](https://doi.org/10.1097/yic.0000000000000017) | −0.38 | 210 |  | high | rival |  |
| [Knegtering 2004 (quetiapine v risperidone, sexual function)](https://doi.org/10.1097/01.jcp.0000106220.36344.04) | 0.25 | 33 |  | high | rival |  |
| [Li 2012 (NCT00817648, D1443L00071)](https://doi.org/10.1185/03007995.2012.728524) | 0.08 | 119 | 44/59 v 41/60 | some | rival |  |
| [McEvoy 2006 CATIE phase 2E](https://doi.org/10.1176/ajp.2006.163.4.600) | −0.12 | 27 |  | high | public | CATIE phase 2 |
| [McEvoy 2007 CAFE](https://doi.org/10.1176/ajp.2007.164.7.1050) | 0.20 | 182 | 86/133 v 78/134 | some | rival | first episode |
| [Mullen 2001 QUEST](https://doi.org/10.1016/s0149-2918(00)89080-3) | −0.06 | 637 |  | high | rival |  |
| [Potkin 2006 RIS-SCP-402](https://doi.org/10.1016/j.schres.2006.03.027) | 0.39 | 308 | 68/153 v 43/156 | some | maker | 2 weeks |
| [Sacchetti 2008 QUERISOLA (AstraZeneca 5077IT/SACC)](https://doi.org/10.1016/j.schres.2007.09.011) | −0.23 | 41 | 8/25 v 10/25 | high | rival |  |
| [Stroup 2007 CATIE phase 1B](https://doi.org/10.1176/ajp.2007.164.3.415) | −0.08 | 71 |  | some | mixed | CATIE phase 1B |
| [Moosavi 2015](https://doi.org/10.5539/gjhs.v7n5p359) | 0.44 | 90 |  | high | not stated | not in the average. SDs too small to believe |

**Aripiprazole**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Cheng 2019 CNFEST](https://doi.org/10.1177/0269881119872193) | 0.30 | 326 |  | high | public | first episode |
| [Garrido-Sanchez 2022 PAFIP-3 (NCT02532491)](https://doi.org/10.1093/ijnp--pyac047) | 0.08 | 249 |  | high | mixed | first episode |
| [Li 2014](https://doi.org/10.1016/j.schres.2014.05.040) | 0.18 | 279 | 107/140 v 99/139 | some | mixed |  |
| [Long 2023 (NCT03451734)](https://doi.org/10.1186/s12916-023-02968-7) | 0.35 | 413 | 153/241 v 103/241 | high | public |  |
| [Maat 2014 (EudraCT 2008-003345-86)](https://doi.org/10.1016/j.euroneuro.2013.12.009) | −0.25 | 44 |  | high | rival | youth |
| [Potkin 2003](https://doi.org/10.1001/archpsyc.60.7.681) | 0.07 | 289 | 38/99 v 74/202 | high | rival |  |
| [Rahimi Darehbagh 2025 (IRCT201305233930N26)](https://doi.org/10.1186/s12888-025-07496-7) | −0.08 | 60 |  | some | public |  |

**Clozapine**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Azorin 2001 clozapine v risperidone](https://doi.org/10.1176/appi.ajp.158.8.1305) | −0.33 | 256 |  | high | rival |  |
| [Bondolfi 1998](https://doi.org/10.1176/ajp.155.4.499) | 0.18 | 86 | 29/43 v 28/43 | some | maker |  |
| [Breier 1999 NIMH](https://doi.org/10.1176/ajp.156.2.294) | −0.44 | 29 | 3/15 v 5/14 | some | mixed |  |
| [Ghaleiha 2011](https://doi.org/10.1002/hup.1176) | −0.67 | 32 | 4/17 v 7/17 | some | public |  |
| [Sanz-Fuentenebro 2013 EUDRACT 2006-002000-34](https://doi.org/10.1016/j.schres.2013.07.003) | −0.66 | 30 |  | high | public | first episode |
| [Volavka 2002](https://doi.org/10.1176/appi.ajp.159.2.255) | −0.19 | 81 |  | high | mixed |  |
| [Wahlbeck 2000 Helsinki pilot](https://doi.org/10.1016/s0278-5846(00)00118-4) | 0.63 | 19 | 6/9 v 5/10 | high | public |  |
| [McEvoy 2006 CATIE phase 2E](https://doi.org/10.1176/ajp.2006.163.4.600) | −0.83 | 57 |  | high | public | CATIE phase 2; raters not blinded |

**Amisulpride**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Long 2023 (NCT03451734)](https://doi.org/10.1186/s12916-023-02968-7) | −0.04 | 448 | 153/241 v 147/241 | high | public |  |
| [Peuskens 1999 (amisulpride v risperidone)](https://doi.org/10.1016/s0165-1781(99)00075-x) | −0.17 | 228 | 65/113 v 77/115 | some | rival |  |
| [Riedel 2009 (Amielderly Study Group)](https://doi.org/10.1016/j.eurpsy.2008.10.005) | −0.03 | 25 | 5/13 v 10/25 | high | rival |  |
| [Sechter 2002 amisulpride v risperidone](https://doi.org/10.1016/s0893-133x(02)00375-5) | −0.04 | 244 | 64/158 v 79/152 | high | rival |  |
| [Kim 2007 amisulpride switch v risperidone](https://doi.org/10.1016/j.pnpbp.2007.07.005) | −0.46 | 87 |  | high | mixed | not in the average. stable people already on risperidone |

**Paliperidone**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Canuso 2010 CR014347](https://doi.org/10.1097/yic.0b013e3283372977) | 0.09 | 191 |  | some | maker | tablets |
| [Kim 2012 (NCT00827840)](https://doi.org/10.1097/yic.0b013e328356acad) | 0.07 | 56 |  | high | maker | tablets |
| [Li 2011 NCT00604279](https://doi.org/10.1016/j.pnpbp.2011.02.001) | 0.21 | 413 | 163/208 v 145/205 | high | maker | injections |
| [Wu 2018](https://doi.org/10.4103/0366-6999.241802) | −0.10 | 94 |  | high | public |  |
| [Fleischhacker 2012 NCT00210717](https://doi.org/10.1017/s1461145711001076) | 0.14 | 570 | 179/329 v 152/343 | high | maker | injections |
| [Pandina 2011 R092670-PSY-3006](https://doi.org/10.1016/j.pnpbp.2010.11.008) | −0.05 | 765 | 223/460 v 240/453 | some | maker | injections |
| [Takekita 2016 (Kansai Medical University, UMIN000014470)](https://doi.org/10.1186/s12888-016-0883-9) | 0.47 | 21 |  | high | none | injections |

**Lurasidone**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Citrome 2012 (NCT00641745)](https://doi.org/10.1097/yic.0b013e32835281ef) | 0.10 | 608 |  | high | rival | one year |
| [Feng 2020 (NCT02002832)](https://doi.org/10.1111/pcn.12965) | 0.27 | 384 |  | some | rival |  |
| [Higuchi 2019 (NCT02002832)](https://doi.org/10.1111/appy.12354) | 0.14 | 193 | 23/64 v 41/129 | high | rival | 80 mg |

**Blonanserin**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Li 2015 (NCT01516424)](https://doi.org/10.1016/j.jpsychires.2015.07.015) | 0.17 | 261 |  | some | rival |  |
| [Miura 2008 (blonanserin v risperidone, Japan)](https://doi.org/10.1002/npr2.12089) | 0.03 | 300 | 46/146 v 52/156 | some | rival |  |
| [Yang 2010 Korea, blonanserin v risperidone](https://doi.org/10.1097/wnf.0b013e3181dcda50) | 0.10 | 183 | 49/75 v 34/66 | high | rival |  |

**Cariprazine (negative symptoms)**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Nemeth 2017 RGH-188-005](https://doi.org/10.1016/s0140-6736(17)30060-0) | −0.29 | 456 | 133/229 v 157/227 | some | rival |  |

**Risperidone tablets (injection v tablets)**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Bai 2006 (Janssen-Cilag Taiwan)](https://doi.org/10.1055/s-2006-946703) | −0.23 | 50 |  | some | maker |  |
| [Chue 2005 (Janssen RIS-INT study, 95 sites)](https://doi.org/10.1016/j.euroneuro.2004.07.003) | −0.08 | 541 |  | high | maker |  |

**Mania: haloperidol**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Ouyang 2012](https://doi.org/10.3109/13651501.2011.644564) | 0.41 | 41 |  | high | not stated |  |
| [Sachs 2002](https://doi.org/10.1176/appi.ajp.159.7.1146) | 0.09 | 101 | 27/52 v 25/53 | high | maker |  |
| [Smulevich 2005](https://doi.org/10.1016/j.euroneuro.2004.06.003) | 0.12 | 297 | 73/154 v 68/144 | some | maker |  |

**Mania, youth: divalproex**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Geller 2012 TEAM](https://doi.org/10.1001/archgenpsychiatry.2011.1508) | 1.06 | 189 | 61/89 v 24/100 | some | public |  |
| [Pavuluri 2010](https://doi.org/10.1111/j.1399-5618.2010.00850.x) | 0.83 | 65 | 25/32 v 15/33 | high | public |  |
| [Kowatch 2015](https://doi.org/10.1089/cap.2014.0166) | 0.92 | 39 | 14/18 v 8/21 | some | public |  |

**Mania, youth: lithium**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Geller 2012 TEAM](https://doi.org/10.1001/archgenpsychiatry.2011.1508) | 0.76 | 179 | 61/89 v 32/90 | some | public |  |

**Autism, dementia, tics: haloperidol (dementia)**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Chan 2001](https://doi.org/10.1002/gps.504) | −0.32 | 55 |  | some | maker |  |
| [De Deyn 1999](https://doi.org/10.1212/wnl.53.5.946) | −0.24 | 230 | 62/115 v 72/115 | high | maker |  |

**Autism: aripiprazole**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [DeVane 2019 BAART](https://doi.org/10.1002/phar.2271) | 0.15 | 51 |  | some | public |  |
| [Ghanizadeh 2014 aripiprazole v risperidone, autism (IRCT201110233930N15)](https://doi.org/10.1007/s10578-013-0390-x) | 0.38 | 50 |  | some | public |  |

**OCD: therapy (exposure and response prevention)**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Simpson 2013 (NCT00389493)](https://doi.org/10.1001/jamapsychiatry.2013.1932) | −1.27 | 69 | 9/40 v 32/40 | some | public |  |

**OCD: aripiprazole**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Selvi 2011](https://doi.org/10.1002/hup.1169) | 0.89 | 34 | 13/20 v 8/21 | high | not stated |  |
| [Khorshidian 2023 (IRCT20200614047761N1)](https://doi.org/10.1002/hsr2.1531) | −1.03 | 61 |  | some | public |  |

**Delirium: haloperidol**

| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |
|---|---|---|---|---|---|---|
| [Grover 2011](https://doi.org/10.1016/j.jpsychores.2011.01.019) | −0.26 | 41 | 14/20 v 17/21 | high | public |  |
| [Han 2004](https://doi.org/10.1016/s0033-3182(04)70170-x) | −0.53 | 24 | 5/14 v 9/14 | some | public |  |
