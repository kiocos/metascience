# Metascience workspace

Critical analysis of scientific papers with the Metascience Observatory's tools.
Overview: https://metascienceobservatory.org/forensic-metascience-ai-toolkit

## Finished: what do studies show about Prozac?

What 2,352 papers on fluoxetine show, and how far to believe them. Another 1,067 (abstract only, or fluoxetine in passing) serve as support.

- **Website:** https://metascience.vercel.app/prozac/. Nine main pages, a page for each of 30 conditions and uses, and a searchable list of all the papers.
  See [Website](#website) (after changing ratings, first run `pools/pool2.py`, `core.py` and `funding.py` in `results/round2`).
- **Full report:** [REPORT.md](themes/fluoxetine/REPORT.md). Placebo trials in detail: [EFFICACY.md](themes/fluoxetine/EFFICACY.md).
- **Data and code:** [results/round2](themes/fluoxetine/results/round2), with the reading rules in
  [PROTOCOL.md](themes/fluoxetine/results/round2/PROTOCOL.md). First round: `results/all_papers/` and `results/efficacy/`.

An AI model (Claude) did the reading, ratings and calculations. **No person has checked the numbers against the papers yet.**
A low rating is a judgement about a paper, not a claim that anyone acted wrongly. This is not medical advice.

Not in this repository: the papers and their extracted text (copyright), the upstream clones in `repos/`, the other themes, and
the separate error audit (`SUMMARY.md` and `results/round1_reports/`), which is unfinished. Some scripts need those files to run.

Credits: The Metascience Observatory (2026), Forensic Metascience AI Toolkit, version 1.102.0, run with the local changes in
`bin/metascience_hotfix.py`, https://github.com/The-Metascience-Observatory/forensic-metascience-ai-toolkit. Most adult
depression trial figures come from the open data of [Cipriani et al. 2018](https://doi.org/10.17632/83rthbp8ys.2).

## Finished, second round: what do studies show about clonazepam?

What 792 papers on clonazepam (Klonopin, Rivotril) show, with 508 more as support (1,325 read; 25 left out). Second round completed 2026-12-30: 190 new papers read
(including Davidson 1993 social anxiety, Beauclair 1994 panic and the 66-person burning-mouth trial), a blind second reading of 161 papers
(76% agreement on overall risk of bias; 14 numeric clashes settled against the papers), curated pooled averages for five conditions and harms,
and single-analyst GRADE certainty ratings. DeepSeek read 892 of the papers and Claude 433. **No person has checked the numbers.** 773 candidates found were never obtained, including the
primary papers of the two largest panic trials (known through the Cochrane review and the US label) and four finished trials with no published
results. Not all papers were read twice and the pooled averages are exploratory, so do not compare its ratings directly with Prozac's.

- **Website:** https://metascience.vercel.app/clonazepam/
- **Full report:** [REPORT.md](themes/clonazepam/REPORT.md). **Data and code:** [results/review](themes/clonazepam/results/review).
  Pooled averages in `pooled.csv` (`pools.py`), harms in `harms_pooled.csv` (`harms_pool.py`), certainty in `grade/GRADE.md`, blind check in
  `blind/SUMMARY.md`.

## Finished: what do studies show about risperidone?

What 1,381 papers on risperidone (Risperdal) show, with 477 more as support. The numbers behind the averages were extracted twice by the same AI
model, and **no person has checked them**. 371 papers found were never obtained.

- **Website:** https://metascience.vercel.app/risperidone/
- **Full report:** [REPORT.md](themes/risperidone/REPORT.md). Trials in detail: [EFFICACY.md](themes/risperidone/EFFICACY.md).
  **Data and code:** [results/review](themes/risperidone/results/review).

## Website

One site, one folder per medicine. Edit it in `site/`, then run `.venv/bin/python site/build.py`, which fills in the numbers from the results
and rewrites all of `docs/`. Do not edit `docs/` by hand.

- `site/prozac/`, `site/clonazepam/`, `site/risperidone/`: the words (`pages/`, `conditions.py`) and the numbers (`build.py`) of each medicine.
- `site/home.html`: the front page, where people choose a medicine. `layout.html`, `common.py`, `site.css` and the scripts are shared.
- A use is labelled “Probably helps” or “May help” only if its likely range excludes no benefit; the Prozac and risperidone `build.py` stop if one does not.
- To add a medicine: copy the folder closest to it, point its `build.py` at the new results, add it to `MEDICINES` in `site/build.py`,
  and write its card in `home.html`. The menu in the top bar and the footer pick it up.
- Colours are at the top of `site.css`: dark by default, light under `data-theme="light"`, chosen with the switch in the top bar. The chart of papers by year on
  each first page is drawn by `years()` in `common.py`.
- Every link to a paper on the lists gets an “analysis” link after it, made by `linked()` in `common.py`. It opens `paper.html#<DOI>`, drawn by `paper.js` from the paper’s row in the results.
  In charts and tables of trials, the risk-of-bias label (“High”, “Some”, “Low”) links there too, as do the ratings in the paper list.
- `report.html` of each medicine is its `REPORT.md`, word for word: edit the report, then build.
- The old Prozac addresses at the top of the site lead to `prozac/`.
- Vercel (project `metascience`) publishes `docs/` after every push to `main`; its settings are in `site/vercel.json`. The old GitHub Pages address, https://kiocos.github.io/metascience/, shows the same files.

## Layout

- `repos/`: upstream clones. Keep them unmodified.
- `themes/<theme>/`: our work. `papers.csv` (DOI list), `papers/<doi>/` (files, with each review in
  `forensic_review*/`), `results/` (cross-paper output), `SUMMARY.md` (conclusions).
- `.venv/` (Python 3.12), `env.sh` (settings), `.env` (private keys), `data/rng-index/`, `requirements.lock`.

## Workflow

```bash
source ~/metascience/env.sh
new-theme my-theme && cd ~/metascience/themes/my-theme      # then fill in papers.csv

# 1. Download papers, supplements and linked data (free)
fetchpdf papers.csv -o papers --make-subfolder --get-xml-or-html-and-pdf --download-data-artifacts

# 2. Detectors that use no AI (free)
rngdetect screen papers --out results/rng --margin-bits auto && rngdetect summary results/rng
metascience-observatory-image-analysis sweep papers --include-supplements --no-fetch-pmc-figures --panel-detector gutter
metascience-observatory-image-analysis review-export papers results/images

# 3. AI review (uses the Claude or Codex subscription). Always dry-run first.
metascience batch papers --backend claude --dry-run
metascience batch papers --backend claude --model sonnet --workers 2 --max-budget-usd 5

# One paper, or one check
metascience analyze papers/<doi> --backend claude --model sonnet --max-budget-usd 5
metascience tool list
metascience tool run statcheck --json '{"pdf_path": "papers/<doi>/<doi>.pdf"}'
```

Per paper, read `forensic_review/report.md`; `findings.v2.json` has the structured evidence.

## Repositories

Installed: `forensic-metascience-ai-toolkit` (statistics checks, two AI reviewers, adjudicator),
`fetchpdf` (downloads), `metascience-observatory-image-analysis` (duplicated figures),
`metascience-observatory-rng-detector` (data matching seeded random numbers).

Cloned for reference, not installed: `pdf4llm` (PDF to markdown), `birds-eye-review-studio` (systematic
reviews), `mo_pipeline` (finding replications), `predicting_replication` (replication models).

## Rules for reading results

- A finding is a lead, not a verdict. `impossible` means the printed numbers cannot all be true, not that
  anyone cheated. Check the quote in the paper and consider innocent causes
  (`repos/forensic-metascience-ai-toolkit/docs/GRIM_CONTEXT_DEPENDENCY.md`).
- "Nothing found" is not "clean". Record missing supplements and skipped checks.
- Severity ladder: `repos/forensic-metascience-ai-toolkit/docs/errorlevels.md`.
- Nothing is posted to PubPeer or emailed to authors or editors without the owner's explicit decision.

## Known limits

- Keep `pandas<3`: with pandas 3, statcheck 0.0.7 crashes and `metascience preflight` still says READY.
  After any reinstall, run the statcheck example `F(2, 57) = 3.10, p = .01`; it must return `"success": true`.
- Keep `rapidocr==3.9.2`: with 3.10, docling 2.119 cannot read any PDF, `metascience preflight` still says READY, and
  batch reviews of PDF-only papers end as "OK" with nothing read. Check `metascience extract-tables papers/<doi>` first.
- `metascience preflight` lists the PDF renderer as absent even though WeasyPrint works through `env.sh`.
- `data/rng-index` is the small trial index (NumPy and Python, seeds 0-99 plus common ones). R, MATLAB, Stata,
  SPSS and Excel need the full one: `rngdetect build-index --jobs 8` (about 12 GB).
- The copy-paste detector for spreadsheets is not installed (no public repository found). R is not installed,
  so R cross-checks are skipped.
- No database or review web app is set up (`metascience db-setup` needs Postgres).
- Licences: the toolkit and image package are noncommercial only. The owner has
  permission to run the toolkit on more than 500 papers, so no cap applies. Published work using it must cite it.
