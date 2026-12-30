# How large must a difference be to matter to patients?

> 2026-12-29. Made by Claude and checked by a second Claude reader; no person has checked it. Sources, quotes and corrections are in `mcid.csv` (85 rows). Every quote was matched by script to the text opened.

## Answer

In adult depression the average gain over placebo, about 1.8 Hamilton points, is below the 3 points most often asked for and just under the lowest bar in use, 2 points. It gives about 9 extra responders per 100 (6 to 13), so it sits on the usual convention of 10 and does not clearly pass it.
Relapse prevention, bulimia and premenstrual dysphoria clear a bar of 10 more responders per 100. OCD clears it too, but on average not the 5 points asked for on its own scale. Teenage depression falls short. In PTSD, social anxiety, binge eating and autism a useful effect is not shown, and most ranges are too wide to rule one out.
**No threshold here is solid.** I found none for the gap between groups that was derived from how patients fared. They are mostly conventions, company planning figures, one patient panel and one patient survey.

## Two different questions

- **Within one person:** how far must a score fall before that person counts as a little better? For depression, about 7 Hamilton points when a clinician judges, 4 to 6 when patients' own reports of daily life are the yardstick (Rush 2021), and 11 in one older study. All of these include the placebo response and the passing of time.
- **Between groups:** how much better must the drug group do than the placebo group? This is the right yardstick for a pooled effect. It should be smaller, because an average mixes people who gain a lot with people who gain nothing.
- Laying the first over the second (7 points, or 0.875 SD, in Moncrieff & Kirsch 2015) makes almost any drug fail. Hieronymus 2020 says that use "has no scientific basis". Where only a within-person value exists, I mark it (W), and missing it proves little.

## By condition

Gaps are fluoxetine minus placebo, measured on the scale named. **(c)** means converted: pooled effect in `pooled.csv` x the SD shown, partly from trials that used other scales. Ranges are 95% intervals; a star means 2 or 3 trials, so the true range is wider.

| Condition | Bar I would use | Why, and how disputed | Fluoxetine v placebo | Reaches it? |
|---|---|---|---|---|
| Depression, adults | 3 HAM-D points; 10 more responders per 100 | NICE's 2004 rule, given without evidence and dropped in 2009. Very disputed: 2 to 7 in print | 1.4 (0.7-2.1) on HAM-D17, SD 7.5; 2.1 (1.2-3.0) on HAM-D21, SD 8.8; responders +9.4 (5.6-13.2) | Points: no. Responders: borderline |
| Depression, young | 5 CDRS-R points | Cochrane's choice, by reasoning. Critics call it low; one person needs 14 (W) | 2.5 (1.2-3.9), SD 13.3 | No, even at the top of the range |
| Depression after 60 | As adults | As adults | Not pooled: 1.7 better in one trial, 1.5 worse in the other; responders 37 v 27 and 38 v 42 | Responders: just, in one trial of two |
| Staying well after depression | 10 fewer relapses per 100 | Borrowed from response; no bar for relapse found | 18 fewer (9-28) | Yes on average, though stopping suddenly may inflate it |
| Dysthymia, minor depression | 3 HAM-D points | As adults. A review of minor depression used the same 3 and called it "rather arbitrary" | 3.4 (1.6-5.2)* (c), SD 7.4; the larger trial on the Hamilton scale 2.5 (-0.4 to 5.4) | Borderline |
| Depression with physical illness | 3 HAM-D points | As adults | 3.0 (1.5-4.6) (c), SD 7.2 | Just on the bar |
| Depression with addiction | 3 HAM-D points | As adults | 0.8 (-2.3 to 3.8) (c), SD 8.4 | Not shown |
| Bipolar depression | 3 MADRS points | 2 is industry's figure, 3-6 a review's | 3.5 (0.6-6.4), SD 12.9, in the one trial on the MADRS, with olanzapine in both groups; a small, weak trial found 10 HAM-D points | Just, in one trial |
| OCD | 5 Y-BOCS points | Set with a patient panel, for talking therapy. One person needs 4.9-6 (W); the authors of 4.9 say a smaller gap between groups can still mean that patients gain enough | Adults 3.1 (1.0-5.3)*, SD 6.7; children 4.4 (1.6-7.1)*, SD 9.0; all six trials 3.5 (1.4-5.5), or 2.6 (0.4-4.9) without Tollefson 1994 | Points: on average no. Responders: yes, 29 v 8 (Tollefson), 49 v 25 (children) |
| Bulimia | 10 more responders per 100; 3 fewer vomiting episodes a week | The first is borrowed; the second is what a trial was built to detect. No measured bar exists | Vomiting halved in 52 v 34 per 100, binges in 62 v 43; median gap 2 episodes a week. Vomiting fell 21 percentage points more (10-31) (c), SD 50 | Responders: yes. Episodes: no |
| Premenstrual dysphoria | 10 more responders per 100; 7.5 DRSP points | Response = symptoms halved, the EU guideline's suggestion. The 7.5 is what a contraceptive pill gained: a comparison, not a patient's bar | Halved in 46 v 20 per 100 (largest trial, first cycle). DRSP: 8.1 and 2.0 in the two trials that used it, average 5.0 (-1.0 to 11.0)*, SD 17.9 | Responders: yes. Points: not shown |
| Panic disorder | 14 more people free of attacks per 100 | Chosen for a trial of two active drugs. PDSS: 3 points (W) | 42 v 28 in one trial, 16 v 14 in the other; PDSS 3.9 (2.0-5.8), SD 6.4, in the first | In one trial of two |
| Childhood anxiety | 10 more responders per 100; 3 points on the 5-item PARS (W) | Borrowed; the 3 points rest on clinicians' ratings of 904 young people | Responders 59 v 35 and 36 v 6 in the two larger trials; PARS 2.2 (-0.6 to 5.0), SD 5.4, in one | Responders: yes, small trials. Points: not shown |
| PTSD | 0.4 SD | ISTSS committee, "informed by" NICE's PTSD guideline; no derivation shown. CAPS-IV: 10-15 points (W) | 0.32 SD (-0.71 to 1.36) = 8 CAPS-IV points (c), SD 25; the largest trial -0.02 SD | Not shown |
| Social anxiety, adults | 10 LSAS points | A company's planning figure | 4.3 (-4.6 to 13.3) (c), SD 23.8; the one trial that used the LSAS: 0.8 worse (-12.8 to 11.3) | Not shown |
| Binge eating disorder | 1 binge day a week | A company's planning figure | 0.3 (-0.3 to 0.9), SD 1.6, in one trial; more binges on fluoxetine in another | Not shown |
| Autism, repetitive behaviour | 2 CYBOCS-PDD points | "Investigator experience" in a fluoxetine trial | 1.9 better in one trial, 1.1 worse in the larger, reliable one; average 0.3 (-2.6 to 3.2)*, SD 4.1 | Not shown |
| Schizophrenia, negative symptoms | None between groups; 13-21% fall (W) | Clinicians' ratings | SANS: 17.3 better in one trial, 3.0 worse in the other; SD 13.4 | Cannot tell |
| Alcohol | None found | The EU guideline asks for a "relevant" difference and gives no size | The one trial that counted days: 3.2 MORE drinking days in 60 (1.6 fewer to 8.0 more), SD 11.8 | Benefit not shown |
| After a stroke | None found | Weigh against harm: 1 to 2 more fractures per 100 | 4 fewer new depressions per 100 | A value judgement |
| Anorexia | None found | - | Not pooled | - |
| Quality of life, all conditions | 9 points on the SF-36 mental health part (W) | US veterans with chronic pain and depression or anxiety | 0.23 SD on mixed scales = 4.2 (2.5-5.6) (c), SD 18.2; 4.7 (1.7-7.7) in the one trial that used the SF-36 | No |

Converted figures from the first version, now replaced by gaps measured on the scale, because trials on other scales drove them: DRSP 11.4, PDSS 1.8, PARS 3.4, MADRS 8.0, SANS 5.6, CYBOCS-PDD 0.5, binge days 0.4, drinking days 1.3 fewer.

## Rules of thumb

- **0.2 and 0.5 SD.** Cohen said of his cut-offs that they had "no more reliable a basis than my own intuition". Half an SD is the average of 38 studies, mostly of change within people; critics say 0.3. A rough estimate for depression is 0.24, but critics note that the study behind it had no depressed patients. Adult depression is 0.22.
- **0.5 SD is not dead.** NICE dropped it as a rule in 2009, yet the team behind its 2022 analysis still used 0.5 SD (about 4 points) and a log odds ratio of 0.25 (about 6 more responders per 100) to compare kinds of evidence. Fluoxetine misses the first and on average passes the second.
- **10 more responders per 100** is a regulatory habit. In the one patient survey found, the median wanted was 20 (middle half 10 to 30), against no treatment, not placebo. That rests on 104 of the 935 people asked; a second paper may only be repeating it.
- **Averages can hide winners.** An FDA analysis of 232 trials found 1.75 points on average, yet about 15% of people gained a lot. In 2008 EU regulators rejected average points as a measure of relevance; their 2025 text asks for both points and responders.

## Limits

- NICE 2004, 2009 and 2022 could not be opened (blocked), so the 3-point rule is quoted from other papers. 26 sources were read as abstracts only and at least 6 rows are second hand; `mcid.csv` says which.
- No published threshold in points was found for the LSAS as a gap between groups, the DRSP, repetitive behaviour in autism, or the number of binges, vomiting episodes or panic attacks. That is a search result, not proof that none exists.
- **SDs behind the (c) rows:** dysthymia, Vanelle 1997; physical illness, six trials; addiction, four; vomiting, Mitchell 2001; CAPS-IV, protocol NCT03077919; LSAS, Kobak 2002; SF-36, Heiligenstein 1995.
