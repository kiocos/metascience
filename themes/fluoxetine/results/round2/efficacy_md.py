"""efficacy_md.py: write ../../EFFICACY.md from pools/pooled2.csv, pool_trials2.csv and grade/grade.csv; the table of unsupported conclusions is taken from the round 1 file."""
import pathlib, pandas as pd
R = pathlib.Path(__file__).resolve().parent; T = R.parents[1]; Z = pd.read_csv(R/'pools/pooled2.csv'); G = pd.read_csv(R/'grade/grade.csv').set_index('id'); D = pd.read_csv(R/'pools/pool_trials2.csv', dtype=str, keep_default_na=False); old = (T/'results/round1_reports/EFFICACY.md').read_text()
f = lambda v: f'{v:.2f}'.replace('-', '−'); est = lambda z: f'{f(z.est)} ({f(z.lo)} to {f(z.hi)})' + ('*' if 1 < z.k <= 3 else '')
def get(p, t): q = Z[Z.pool.eq(p) & Z.test.str.startswith(t)]; return q.iloc[0] if len(q) else None
L = [('A21', 'Premenstrual dysphoria'), ('A10', 'OCD'), ('A18', 'Bulimia'), ('A01', 'Depression, adults'), ('A02', 'Depression, young people'), ('A03', 'Depression over 60'), ('A04', 'Dysthymia, minor depression'), ('A05', 'Depression in physical illness'), ('A06', 'Depression with addiction'), ('A08', 'Bipolar depression, fluoxetine added to olanzapine'), ('A09', 'Bipolar depression, fluoxetine alone'), ('A11', 'Body dysmorphic disorder'), ('A12', 'Panic disorder'), ('A13', 'Social anxiety, adults'), ('A14', 'PTSD'), ('A16', 'Childhood anxiety'), ('A17', 'Hypochondriasis'), ('A19', 'Binge eating disorder'),
     ('A22', 'Autism, repetitive behaviour'), ('A23', 'Schizophrenia, negative symptoms (add-on)'), ('A24', 'Alcohol, drinking'), ('A25', 'Impulsive aggression'), ('B04', 'Fibromyalgia, pain or well-being'), ('B05', 'Premature ejaculation, time'), ('B06', 'Migraine, attacks or pain'), ('B07', 'Chronic fatigue')]
rows = []
for i, p in L:
    m = get(p, 'main'); n = get(p, 'without high overall risk'); b = get(p, 'without the most favourable'); s = get(p, 'missing trials'); b = get(p, 'without Cohn') if p == 'Depression, adults' else b
    rows.append(f'| {p} | {est(m)} | {m.k} ({m.n:,}) | {"" if pd.isna(m.pred_lo) or m.k <= 3 else f(m.pred_lo) + " to " + f(m.pred_hi)} | {est(n) + f", {n.k} trial" + "s"*(n.k > 1) if n is not None else ("ratings not linked to the data set" if p.startswith("Depression, ") else "no trial left or no change")} | {est(b) if b is not None else ""} | {G.certainty[i]} |')
cut = lambda a, b: old[old.index(a):old.index(b, old.index(a))]
bad = cut('| Paper | What it concludes', 'These verdicts are about').strip()
trials = '\n'.join(f'- **{p}** ({len(q)}): ' + '; '.join(f'{r.trial} {f(float(r.g))}' + {'main': '', 'extra': ' [left out: ' + r.note + ']', 'silent': ' [no numbers: ' + r.note + ']'}[r.status] for r in q.itertuples()) + '.' for p, q in D[~D.pool.isin(['Depression, adults']) & ~D.pool.str.startswith('Relapse')].groupby('pool', sort=False))
rel = '\n'.join(f'- **{p.replace("Relapse, ", "")}**: ' + '; '.join(f'{r.trial} {r.basis}' for r in q.itertuples()) + f'. Risk ratio {est(get(p, "main"))}.' for p, q in D[D.pool.str.startswith('Relapse')].groupby('pool', sort=False))
a = lambda t: est(get('Depression, adults', t)); y = lambda t: est(get('Depression, young people', t))
(T/'EFFICACY.md').write_text(f'''# Fluoxetine against placebo: the trials in detail

> 2026-12-29, second round. Extraction and ratings by Claude; no person has checked them. The full report, with side effects and quality of life, is `REPORT.md`. The first version of this file is in `results/round1_reports/`.
> This file is written by `results/round2/efficacy_md.py`. Every choice of trial is in `results/round2/pools/pool2.py`.

## Answer

Fluoxetine beats placebo with moderate certainty in depression, OCD, bulimia and premenstrual dysphoria, and in keeping people well after depression. In adult depression the gain is small. For PTSD, social anxiety, depression over 60, autism, binge eating and addiction it is not shown.
More trials, regulator files and unpublished results moved the numbers little.

## Pooled results and how firm they are

"Effect" is in standard deviations, positive = fluoxetine better, with the 95% interval. A star means 2 or 3 trials: the true range is wider. "A new trial" is where the result of the next trial could plausibly land. "Certainty" is the GRADE rating that fluoxetine helps at all (for chronic fatigue: that it does not).
"Best trial out" leaves out the most favourable trial; for adult depression it is Cohn 1985. No trial-size test for publication bias is given, because only four pools have 10 or more trials.

| Condition | Effect | Trials (people) | A new trial | Without trials at high risk of bias | Best trial out | Certainty |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

**Adult depression in other ways.** The open data of Cipriani 2018 alone: {a("Cipriani data only")}. With the unpublished NCT01808612: {a("Cipriani data and")}. Trials with 100 or more people: {a("trials with 100")}. In points: 1.4 (0.7 to 2.1) on the 17-item Hamilton scale, 2.1 (1.2 to 3.0) on the 21-item one, before the new trials.

**Children and teenagers in other ways.** Trials built to test fluoxetine: {y("trials built")}. Trials where it was the yardstick for another drug: {y("trials where")}. In points on the CDRS-R (17 to 113): {est(get("Depression, young people", "CDRS-R"))}; 5 is the usual bar.

**Panic and PTSD** each have known trials without printed numbers. Entered as "no effect", panic becomes {est(get("Panic disorder", "missing"))} and PTSD {est(get("PTSD", "missing"))}.

**Physical illness.** One trial (Li 2008, 1.40) is implausibly large. Without it the effect is {est(get("Depression in physical illness", "without the most"))}.

## Staying well: relapses, fluoxetine v placebo

Only people who had improved on fluoxetine were randomised, and placebo often meant stopping at once. That can make the gap look larger.

{rel}

## Every trial in the pools

Effect after each name. Risk of bias, standard error, source and paper are in `results/round2/pools/pool_trials2.csv`, which also has the {len(D[D.pool.eq("Depression, adults")])} adult depression trials.

{trials}

## What changed from the first version

- **Montgomery 1993 (OCD):** the count of responders was wrong; the averages used here were not affected.
- **Tollefson 1994 (OCD):** replaced by its two component studies as reported to the US regulator.
- **Emslie 2014 (teenagers):** the pooled data set had the two groups mixed up in size and mean, and used starting-point standard deviations. Corrected from the paper and the register.
- **Goldbloom 1997 (bulimia)** has no placebo and is out. **Robinson 2000 (stroke)** moved some placebo patients to fluoxetine and counted them again, so it is out of the main result.
- **Macias-Cortes 2015** is retracted and is not used.
- **Cohen 2002** and **YoDA-C 2019** were called reliable; on the second reading they are usable with limits.
- **Bipolar depression** is split: fluoxetine alone and fluoxetine added to olanzapine are different questions.

## Conclusions of placebo trials that their own data do not support (first round)

{bad}

These verdicts are about what each paper can claim. Montgomery and Liebowitz do lean towards fluoxetine, and pooled with the other OCD trials the benefit is real. In the second round 18 more reports of placebo trials were rated "no"; they are in `results/round2/papers2.csv`.

## Limits

- Few trials describe how people were assigned, about 3 in 10 people left early, and almost none tested whether people had guessed their treatment. This affects nearly every pool and is why no benefit is rated "high".
- Where a trial printed no average, the count of responders was converted to the same scale. The two do not always agree. In Kasper 2005 (over 65) the averages are level but clearly fewer people responded on fluoxetine; the over-60 pool uses the responders.
- Several trials have two readings of their result. The choice was made by rule and not by result: the declared main outcome, or else the doctor-rated scale of the disorder.
- The certainty ratings come from two separate raters, both the same AI model.
''')
