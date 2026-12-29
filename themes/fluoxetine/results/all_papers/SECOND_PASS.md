# Second pass on the placebo trials: side effects, quality of life, and who benefits

The trials in `results/efficacy/work/batch_<X>.txt` (X = A to I) were already read for efficacy and appraised (`results/efficacy/trials.csv`: use its `trial` and `condition` names, read its `bottom_line` and `rob_why`).
This pass takes what was left behind. Read `results/all_papers/READ.md` first: its rules on reading, its columns and its lists of terms apply here. Write, in `results/all_papers/work/`:

- `harms_T<X>.csv` (section 2): every side effect reported for both arms. **This is the main job.** Placebo comparisons first; an active arm in the same trial gets its own rows with `comparator` = the drug. Check the counts and the denominators on the page image: these numbers will be pooled.
  Secondary reports of the same trial: only what the main report does not give, and say so in `note`. Harms measured but reported only as "well tolerated" or "no difference": one row with term `any side effect`, empty counts and the wording in `note`.
- `life_T<X>.csv` (section 3): every quality of life, functioning, work, social or satisfaction result, including instruments measured and not reported.
- `facts_T<X>.csv` (section 4): only what the efficacy pass did not record and a decision depends on: dose response, severity, sex or age differences tested by interaction, time to effect, what happened after stopping, follow-up after the trial, blinding tests. None is fine.
- `memo_T<X>.md`, at most 40 lines: side effects and serious harms that stand out; whether life got better and not only symptoms; how well harms were measured (asked with a checklist, reported only above a threshold, missing per arm).

No `papers_` file. Papers that are ineligible for efficacy still count for harms if there is a comparison group.
Final message, at most 10 lines: papers done, rows written per file, the papers with no usable harm data, and anything that would mislead someone pooling.
