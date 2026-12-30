# Blind second reading: what the re-check found

A second reader read 161 papers again without seeing the first record: Claude Opus 5.6 for 82 papers, and DeepSeek V4.1 Flash 1214 for the other 79, after a safety filter stopped Claude. They are 99 reports of trials and 62 other papers (all pooled reviews then on record, and a sample of cohorts, open trials and cases). Each got ratings and, where the task named a comparison, its numbers and harm counts. In 71 of the 161 both readings came from the same model family (42 Claude, 29 DeepSeek), which makes them less independent.

## Agreement with the first reading

| Field | Same | Agree |
|---|---|---|
| Overall risk-of-bias rating | 122 / 161 | 76% |
| Validity rating | 119 / 161 | 74% |
| Conclusion supported | 107 / 161 | 66% |
| Funding | 140 / 161 | 87% |

Agreement was similar for the records from the two first-pass models (Claude: 68 of 92 same overall rating; the other model: 54 of 69). Judgement fields (supported, validity) differed more often than the risk-of-bias domain ratings; the first rating was kept unless the paper clearly showed an error.

## Numbers

- 120 comparisons checked. **14** had a numeric clash (one reading differed by more than 3% or had the other denominator), and **48** had a number on one side only (usually because one reader left blank what the other read from a figure or printed table).
- The 14 clashes were settled against the paper:
  - **Changed in the data:** Heckmann 2012 (endpoint is session 5: 4.5 v 4.5, not session 4); Dahlin 1993 (change in Nm, -7.8 v -2.0, not percentages paired with SDs in Nm); Ali 2018 (change sign made negative); Goddard 2001 (responder denominators over the 24 and 26 randomised); Valenca 2003 CO2 report (denominators 20 and 14 assigned).
  - **First reading kept:** Hadi 2022 (SDs from 95% CI with z=1.96; the other reader used a wider multiplier); Baek 2022 (7 of 14 analysed placebo responders as printed, though 16 were randomised); Hollander 2003 (1/16 and 2/9 analysed, as printed); Chouinard 1983 (11 analysed of 12 exposed in a crossover); Gremeau-Richard 2004 (primary ITT change -2.2 v -0.6 kept; the alternative endpoint 3.5 v 5.5 also printed); Smith 1998 secondary report (the paper contradicts itself on subgroup sizes; stored as printed); Dyukova 1991 (placebo n 17 from the table totals 6+11 and percentages, though the column prints 16).
- After these changes the stored record agrees with the second reading on the compared values, except where the first reading was deliberately kept (the list above: denominators as printed, or a different time point such as the change score in Gremeau-Richard 2004). `blind/compare.csv` still shows the 14 original clashes and the 48 one-sided numbers; this note is the reconciliation.

The script that produced the comparison is `blind/compare.py`; the tables are `blind/compare.csv` and `blind/compare_ratings.csv`.
