# Blind second extraction

A first reader already took the numbers below from each paper. You take them again without seeing the first result, so that errors show. **Do not open** `efficacy2.csv`, `papers2.csv`, `data/`, `outside/`, `../efficacy/`, `EFFICACY.md`, `REPORT.md`, and do not use `r2.py known` or `r2.py save`.

Read with `/Users/kio/metascience/.venv/bin/python -W ignore /Users/kio/metascience/themes/fluoxetine/results/round2/r2.py show <paper> [part]`, `find <paper> <regex>`, `page <paper> <n> <out.png>` (page image: use it for tables that came out scrambled, scans, and figures). `<paper>` is the `paper` field.

For each task (one comparison) give one object:
- `id`: copied exactly. `found`: `yes` / `partly` / `no`.
- `outcome_used`: the outcome you read, with time point. Take the one named in the task. If the paper prints no usable numbers for it, take the nearest one and say so.
- `same_as_task`: true / false.
- `n_flx`, `n_cmp`: people randomised to the arms compared. Several doses of fluoxetine: combine all arms at or above 20 mg unless the task names one, and say how in `note`.
- `better`: `lower` or `higher` = which direction of the outcome is good. `kind`: `endpoint` / `change`.
- `mean_flx`, `sd_flx`, `na_flx`, `mean_cmp`, `sd_cmp`, `na_cmp`: mean, STANDARD DEVIATION (convert a standard error: SD = SE x root n; from an interval or an exact t, F or p if nothing else, and say so), number analysed. Change scores with their sign as "after minus before". `sd_source`: printed / from SE / from CI / from t or p / baseline SD / none. Watch out: many papers print SE and call it SD or the reverse; test it against the printed p and say what you find.
- `resp_flx`, `resp_n_flx`, `resp_cmp`, `resp_n_cmp`: people who responded (or relapsed, in relapse trials; or stopped smoking; or had a new depression), counts, denominator everyone randomised if possible. `resp_def`.
- `p_printed`; `quote`: the exact words or table cells and the page; `note`: anything that would mislead someone pooling this (crossover, clusters, part of another trial, baseline imbalance, numbers that contradict each other).
Leave a number null if the paper does not give it. Never guess, never fill in from memory. Numbers measured from a graph are allowed only if nothing is printed, with "read from figure" in `note`.

**If the paper itself has no usable numbers** (often only an abstract is on file), look for the same trial in the reviews on file: `grep -il "<first author>" /Users/kio/metascience/themes/fluoxetine/results/round2/text/*.txt` and read the forest plot or table there. Then fill the numbers, set `found` to `partly`, and name the review and the page in `quote`.

Compute p from your own numbers with a quick script and compare it with the printed p. If they clash, look again and write what you conclude in `note`.
