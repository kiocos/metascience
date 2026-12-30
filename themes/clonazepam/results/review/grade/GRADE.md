# How certain is the evidence (GRADE)

The first round gave no formal certainty rating. This second round rates the main outcomes that could be pooled, following the same rules used for risperidone's second round (`themes/risperidone/results/review/grade/GRADE.md`).

**Who rated.** One AI model (the analyst), from the pooled results in `../pooled.csv`, `../pool_trials.csv` and `../harms_pooled.csv`, using the fixed rule below. No person and no independent second rater checked the grades yet. Every rating is a judgement on published evidence; it is not certainty about an individual person.

**Starting point.** High for randomised trials; low for observational evidence. Steps down are taken for risk of bias, inconsistency, indirectness, imprecision and publication bias. Only observational evidence can be stepped up.

**The fixed rule for small samples (added for risperidone's second round, used here).**
- Average scores: fewer than 400 people in all, -1. Fewer than 200 people, or a single trial with fewer than 400, -2.
- Yes/no outcomes such as response or a side effect: fewer than 300 events in all, -1. Fewer than 100 events, -2.
- One step less only if other randomised evidence on clonazepam in the same condition, named in the results, clearly points the same way.
- At least -1 as well if the interval crosses the line of the claim, and -2 if it holds both harm and a clear gain. This and the size count once together, never more than -2.
- With 2 or 3 trials the plain interval is used (marked in `pooled.csv`); Hartung-Knapp is reported but is nearly useless with 2 trials and is not a reason to step down on its own.

**Two claims per outcome.** `any` asks whether the true effect lies on the side the estimate points to (or, when the estimate is near nil, that there is no important effect). `matters` asks whether the true average effect is large enough for a person to notice: 0.4 SD for scores, 10 more or fewer people in 100 for benefit, 5 in 100 for a mild harm (1 in 100 for a serious harm), unless a trial's own bar is printed.

**Ratings.** Certainty is the starting level plus all steps, never below very low. Verdict words for benefits: works / probably helps / may help / unclear / probably little or no benefit / no benefit. For harms: more / probably more / may be more / unclear / probably no important difference / no important difference / less / probably less.

| ID | Outcome | Certainty that it helps / harms at all | Certainty that it matters | Verdict |
|---|---|---|---|---|
| A01 | Panic disorder: response to clonazepam v placebo, short term | Low | Low | may help |
| A02 | Panic disorder: symptom scores v placebo | Very low | Very low | unclear |
| A03 | Social anxiety: symptom scores v placebo | Low | Very low | may help |
| A04 | Burning mouth: pain on clonazepam v placebo | Very low | Very low | may help |
| A05 | Depression, added to fluoxetine: symptom scores | Very low | Very low | may help |
| A06 | Restless legs: patient-rated symptoms v placebo | Very low | Very low | unclear |
| B01 | Sleepiness v placebo | Low | Low | probably more |
| B02 | Any side effect v placebo | Low | Very low | probably more |
| B03 | Dizziness v placebo | Very low | Very low | unclear |
| B04 | Unsteadiness or ataxia v placebo | Very low | Very low | may be more |
| B05 | Memory or concentration problems v placebo | Very low | Very low | may be more |
| B06 | Leaving treatment because of side effects v placebo | Very low | Very low | unclear |
| B07 | Leaving treatment for any reason v placebo | Very low | Very low | unclear |
| B08 | Leaving treatment because it was not working v placebo | Very low | Very low | may be fewer |

## The ratings in words

**A01 — Panic disorder: response to clonazepam v placebo, short term** (low that it does anything; low that it matters). In short-term trials, about 64 in 100 people responded on clonazepam and 36 in 100 on placebo (risk ratio 1.69, 1.33 to 2.16). *Why:* Two large old trials (Rosenbaum 1997, Moroz 1999) dominate and agree; the small trials point the same way. Most weight comes from two trials that the Cochrane review rated at high risk of bias (selective reporting; missing data in Moroz), and concealment is not described; without trials at high risk only 61 people are left and the result is unclear, and the funnel plot in the Cochrane review was asymmetric. *Doubt:* Numbers for the two largest trials come from the Cochrane review and the FDA label, not from the papers. Cipla/Ipca and other unpublished trials may be missing. Short-term only (3 to 9 weeks).

**A02 — Panic disorder: symptom scores v placebo** (very low that it does anything; very low that it matters). Panic symptom scores fell more on clonazepam in these four small comparisons, but the trials disagree so much (I2 86%) that no average can be trusted. *Why:* The four comparisons mix clinician global severity with panic scales and add-on with monotherapy; one trial gives a very large effect (Beauclair 1994) and one gives almost none (Pollack 2003). *Doubt:* The pooled average is 1.31 SD with a range from -0.44 to 3.05; it is reported only to show why it should not be used.

**A03 — Social anxiety: symptom scores v placebo** (low that it does anything; very low that it matters). Clonazepam lowered social anxiety scores by about 0.66 SD more than placebo in three trials (247 people); about 63 in 100 responded against 30 in 100. *Why:* The two older trials of clonazepam alone agree (0.86 SD together); the modern trial added clonazepam to sertraline and missed its primary outcome (remission 17 of 63 v 10 of 59). Only 247 people, and two of the trials are old and at some risk of bias. *Doubt:* The responder count (RR 2.23, 1.33 to 3.73) comes from the same three trials. The main modern trial, Pollack 2014, had a null primary remission outcome.

**A04 — Burning mouth: pain on clonazepam v placebo** (very low that it does anything; very low that it matters). Clonazepam (sucked in two trials, swallowed in one) lowered burning-mouth pain by about 0.63 SD more than placebo in three trials (134 people); about 60 in 100 improved against 12 in 100 in the two trials that counted responders. *Why:* The two positive trials agree (Gremeau-Richard 2004; Rodríguez de Rivera-Campillo 2010), and the responder counts point the same way. One small trial of swallowed clonazepam (Heckmann 2012) found no difference; all three are short (the pooled results are from 2 to 9 weeks) and one has a high risk of bias. With fewer than 200 people the fixed rule takes two steps off for size. *Doubt:* Heckmann 2012 is often called positive but ended 4.5 v 4.5. Castillo-Felipe 2022 was left out because its printed p and means clash. Oral rinse and sucked tablet are different doses; no trial lasted more than about two months.

**A05 — Depression, added to fluoxetine: symptom scores** (very low that it does anything; very low that it matters). Added to fluoxetine, clonazepam lowered depression scores by about 0.54 SD more than placebo in two small trials (130 people). *Why:* Both trials favour clonazepam but only 130 people took part and one had high risk of bias (13 of 25 on clonazepam left early). The first trial measured 3 weeks and the second 12 weeks; in the first the gain was gone after clonazepam was stopped. *Doubt:* Smith 1998 means and SDs come from a second report of the same 80 people. No trial of clonazepam alone for depression.

**A06 — Restless legs: patient-rated symptoms v placebo** (very low that it does anything; very low that it matters). In three very small studies clonazepam eased restless-leg symptoms by about 0.81 SD, but they used single nights or a few weeks, and two were crossover designs analysed here as if the groups were separate. *Why:* All three studies are tiny (41 people together), two are paired crossovers analysed as separate groups, so their intervals are not exact (usually too wide), and one gave a single night with worse baseline scores on clonazepam. The objective leg-movement study found no clear change. *Doubt:* Cochrane found no trial it could use. Peled 1987 measured leg movements, not symptoms, and was not pooled. Other treatments and time effects cannot be separated.

**B01 — Sleepiness v placebo** (low that it does anything; low that it matters). About 34 in 100 people were sleepy on clonazepam against 16 in 100 on placebo, across 13 trials (675 people). *Why:* The 13 trials agree closely (I2 0%). Side effects were usually reported without a checklist, many trials were small or at high risk of bias, and 171 events is fewer than the 300 the rule asks for. *Doubt:* Trials are mixed in condition, dose and length; a few include healthy volunteers or add-on designs. Crossover trials were left out.

**B02 — Any side effect v placebo** (low that it does anything; very low that it matters). About 61 in 100 people reported any side effect on clonazepam against 38 in 100 on placebo, in six trials (268 people). *Why:* The trials agree (I2 0%), but only 134 events were counted and the lower end of the range allows as little as 3 extra people in 100 with a side effect, below the 5 in 100 bar. *Doubt:* How side effects were asked about varied; most trials did not use a checklist.

**B03 — Dizziness v placebo** (very low that it does anything; very low that it matters). About 20 in 100 people on clonazepam reported dizziness against 6 in 100 on placebo, but the range (0.81 to 5.26 times) includes no difference. *Why:* Only 40 events in six trials; the point estimate is twice as common on clonazepam but uncertainty is wide. *Doubt:* Few events; not enough to tell whether dizziness is more common.

**B04 — Unsteadiness or ataxia v placebo** (very low that it does anything; very low that it matters). About 49 in 100 people on clonazepam were unsteady against 14 in 100 on placebo, in two small trials (97 people). *Why:* Two panic/social-anxiety trials agree; only 30 events and both are old; the size of the excess is uncertain. *Doubt:* Only two trials; one is small and has a high risk of bias.

**B05 — Memory or concentration problems v placebo** (very low that it does anything; very low that it matters). About 38 in 100 people on clonazepam reported memory or concentration problems against 10 in 100 on placebo, in three trials (150 people). *Why:* The three trials point the same way, but there were only 36 events and the trials are small and open to reporting bias; the lower end of the range allows only 2 extra people in 100. *Doubt:* Patients noticing their own memory may be more likely to report it if they know they took a sedative; not measured by testing in most trials.

**B06 — Leaving treatment because of side effects v placebo** (very low that it does anything; very low that it matters). About 7 in 100 people stopped clonazepam because of side effects against 5 in 100 on placebo; the range (0.50 to 3.83 times) is wide. *Why:* Only 24 events in nine trials; trials were short, so long-term intolerance is not captured. *Doubt:* Few events and wide interval; neither an important excess nor no difference is ruled out.

**B07 — Leaving treatment for any reason v placebo** (very low that it does anything; very low that it matters). About 25 in 100 people left treatment for any reason on clonazepam against 29 in 100 on placebo, in 11 trials (630 people). *Why:* The 11 trials disagree a little (I2 27%) and only 168 events were counted; the range includes both fewer and more people leaving. *Doubt:* Reasons for leaving were often not separated; the people who left because the drug was not working were much fewer on clonazepam (B08).

**B08 — Leaving treatment because it was not working v placebo** (very low that it does anything; very low that it matters). About 13 in 100 people stopped clonazepam because it was not working against 47 in 100 on placebo, in three trials (109 people). *Why:* The three trials agree strongly (I2 0%), but there were only 32 events and the trials are small. *Doubt:* A stopping difference can reflect efficacy or side effects; here it is consistent with the symptom results.

## What was not rated

- **Epilepsy, status epilepticus, mania, RBD, tardive dyskinesia, OCD, PTSD, akathisia, hemifacial spasm, startle disease and the rest.** These have no parallel placebo comparison that could be pooled (or only one tiny trial). Their pages keep the group judgement from the first round, now checked against the new papers; they are not GRADE-rated.
- **Dependence, withdrawal, falls, pregnancy, overdose and interactions.** These rest on cohort, case and pharmacovigilance data, not randomised trials; the report describes them without a GRADE label.
