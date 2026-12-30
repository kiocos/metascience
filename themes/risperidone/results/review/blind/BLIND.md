# Blind second extraction

A first reader already took the numbers below from each paper. You take them again without seeing the first result, so that errors show. **Do not open** `efficacy.csv`, `papers.csv`, `harms*.csv`, `measures*.csv`, `pool*`, `data/`, `REPORT.md`, other files in `blind/` than this one and your task file, and do not use `ris.py known` or `ris.py save`. Do not use what you remember about these trials.

Read with `cd /Users/kio/metascience/themes/risperidone/results/review` and `/Users/kio/metascience/.venv/bin/python -W ignore ris.py show <paper> [part]`, `find <paper> <regex>`, `page <paper> <n> <out.png>` (page image: use it for scrambled tables, scans and figures; write the image to your scratch folder). `<paper>` is the `paper` field. Do not read whole papers: find the tables you need.

For each task (one comparison in one paper) give one object:
- `id`: copied exactly. `found`: `yes` / `partly` / `no`. `outcome_used`: the outcome and time you read. Take the one named in the task; if no usable numbers are printed for it, take the nearest and say so. `same_as_task`: true / false.
- `better`: `lower` or `higher` = which direction is good. `kind`: `endpoint` / `change`.
- `mean_ris`, `sd_ris`, `n_ris`, `mean_cmp`, `sd_cmp`, `n_cmp`: mean, STANDARD DEVIATION (SD = SE x root n; from an interval or an exact t, F or p if nothing else, and say so), number analysed. Changes with their sign as "after minus before". `sd_source`: printed / from SE / from CI / from t or p / baseline SD / none. Many papers print SE and call it SD or the reverse: test it against the printed p. When the task names several arms, combine them (weighted mean) and say how.
- `resp_ris`, `resp_n_ris`, `resp_cmp`, `resp_n_cmp`: people who responded (or relapsed, in relapse trials), counts, denominator everyone randomised if possible. `resp_def`.
- `harms`: only if the task lists `harm_terms`: for each term an object {"term", "ev_ris", "n_ris", "ev_cmp", "n_cmp"}; for `weight, kg` or `prolactin, ng/mL` {"term", "mean_ris", "sd_ris", "n_ris", "mean_cmp", "sd_cmp", "n_cmp", "kind"}. Same arms as the task.
- `p_printed`; `quote`: the exact table cells or words and the page; `note`: anything that would mislead someone pooling this.
Leave a number null if the paper does not give it. Never guess. Numbers measured from a graph only if nothing is printed, with "read from figure" in `note`.

Compute p from your own numbers with a quick script and compare with the printed p. If they clash, look again and write what you conclude in `note`.
Write a JSON list to the output file named in your instructions. Reply with one line only: how many done, how many not found.
