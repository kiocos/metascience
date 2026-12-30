# Blind second rating

Rate each paper in your list again, without seeing the first rating. **Do not open** `papers.csv`, `data/`, `pool*`, `REPORT.md`, other files in `check/`, and do not use `ris.py known` or `ris.py save`.
Rules: `../PROTOCOL.md`, the sections on the paper (supported, problems, funding, validity) and on quality (RoB 2, ROBINS-I, AMSTAR-2, items as given there). Read the paper with `cd /Users/kio/metascience/themes/risperidone/results/review; /Users/kio/metascience/.venv/bin/python -W ignore ris.py show <paper> [part]` (`find <paper> <regex>`). Read methods, results, conclusion and funding; you may skip the discussion.
Output, a JSON list, per paper: {"paper", "supported", "why_supported", "validity", "why_validity", "funding", "q_tool", "q_overall", "main_problem"} with exactly the allowed words of PROTOCOL.md. Be as ready to praise as to criticise.
Reply with one line only: how many done.
