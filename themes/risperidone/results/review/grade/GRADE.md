# How to rate certainty (GRADE), one outcome at a time

You rate from the packet, and may look at `../papers.csv` (ratings and reasons per paper) and `../pool_trials.csv`. Do not look for or open another rater's file in this folder. Do not use what you remember about risperidone.

Rate two claims for each outcome:
1. **any**: the true average effect lies on the side the estimate points to (or, when the estimate is about nil, that there is no important effect).
2. **matters**: the true average effect is large enough to matter to patients, by the bar printed with the outcome. If no bar is given, use 0.4 SD or 10 more people in 100, and for harms 1 in 100 for a serious harm and 5 in 100 for a mild one; say so.

Start at high for randomised trials, at low for observational evidence. Take down 0, 1 or 2 levels for each reason, and write the reason in a few words:
- **risk_of_bias**: -1 if most weight comes from trials at high risk or the result changes without them; `some` everywhere is usually 0 or -1 (old trials that do not describe concealment, blinding never tested, subjective outcome); -2 only if nearly all weight is high risk and the direction is in doubt.
- **inconsistency**: trials disagree beyond chance (I2, prediction interval, direction). With 2 or 3 trials the prediction interval says little; look at the trials.
- **indirectness**: other people, dose, comparator, outcome or time than the question. Withdrawal designs, indirect comparisons.
- **imprecision**: rate against the claim. For `any`: does the 95% interval cross no effect? For `matters`: does it cross the bar? Fewer than about 300 to 400 people or 100 events is -1 even if significant. Very few people and a wide interval: -2.
- **publication_bias**: known trials without results, unpublished trials that point the other way, only small positive trials.
- **up**: only observational evidence: large effect, dose response, or bias that would work against the effect.

For 2 or 3 trials the plain interval is in the estimate column and the Hartung-Knapp one beside it; treat the plain one as too narrow.
Certainty: high, moderate, low, very low. Never count the same doubt twice. Do not aim at a particular answer: be as ready to call a null result certain as a positive one.

`verdict`, by what the evidence shows about risperidone: `works` / `probably works` / `may work` / `unclear` / `probably little or no benefit` / `no benefit`; for harms and comparisons: `more` / `probably more` / `may be more` / `unclear` / `probably no important difference` / `no important difference` / `less` / `probably less`, about risperidone against the comparator.
`plain`: one sentence a non-specialist understands, with the numbers per 100 people if they can be had from the packet.

Output: JSON list, one object per outcome: {"id": "A01", "any": {"start": "high", "risk_of_bias": -1, "inconsistency": 0, "indirectness": 0, "imprecision": 0, "publication_bias": 0, "up": 0, "certainty": "moderate"}, "matters": {same keys, "yes_no": "yes" | "no" | "cannot tell"}, "why": {"risk_of_bias": "...", ...}, "bar": "...", "verdict": "...", "plain": "...", "doubt": "anything in the packet that looks wrong or that a reader must know"}
The certainty must equal start plus the steps (never below very low). Check this with a script before you finish.

## Sample size: a fixed rule (added in the second round, 2026-12-30)

The first round judged sample size loosely. In the second round, `imprecision` for both claims starts from this rule, using `size.md`:
- Average scores: fewer than 400 people in all, -1. Fewer than 200 people, or a single trial with fewer than 400, -2.
- Yes/no outcomes such as relapse: fewer than 300 events in all, -1. Fewer than 100 events, -2.
- One step less only if other randomised evidence on risperidone in the same condition, named in the packet, clearly points the same way. Name it.
- At least -1 as well if the interval crosses the line of the claim, and -2 if it holds both harm and a clear gain. This and the size count once together, never more than -2.
- With 2 or 3 trials, look at the Hartung-Knapp interval too, but with 2 trials it is nearly always useless; do not take down for that alone.

Being above the limit does not make a result certain: the other reasons are judged as before, on their own merits. A small sample is no reason to lower a result twice, and no reason to call a drug useless.

## One result lowered by hand: depression, added to an antidepressant (A17, 2026-12-30)

All four raters gave moderate certainty that it helps at all, with one step off for the 313 people. On a second look at the two papers, one more step is taken for risk of bias, so it is low:
- Mahmoud 2007 (by the maker): the week 6 scores cover 218 of the 274 people randomised, and more were missing on risperidone (35 of 141 v 21 of 133).
- Keitner 2009: the paper says that the effect on scores "lost significance by week 4". The 0.49 in the pool is worked out from responders on the MADRS (34 of 62 v 11 of 33, p = .049). Response on the HAM-D (p = .151) and among completers (p = .201) showed no clear difference. Remission on the MADRS, its main outcome, did favour risperidone (32 of 62 v 8 of 33, p = .011).
So the second trial does not firmly confirm the first, although the two averages look the same.

## A second result lowered by hand: relapse in bipolar disorder (A07, 2026-12-30)

All four raters gave moderate certainty that it helps at all. The range of the average (risk ratio 0.42 to 1.08) includes no difference, and the owner's rule for the site is that nothing is called a benefit when its range includes none. So this rating is one step lower, low, and the site says "Not shown to help". The rating of whether the gain matters stays as the raters gave it, low. In dementia (A13) the certainty was low already, so only the label changed.
