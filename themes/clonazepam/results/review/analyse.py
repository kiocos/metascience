"""analyse.py: quick summaries from merged CSVs (papers.csv, efficacy.csv, harms.csv, life.csv, facts.csv)."""
import pathlib, sys, json, collections
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]/'fluoxetine/results/efficacy'))
from pool import smd, meta, logrr, egger
H = pathlib.Path(__file__).resolve().parent
rd = lambda f: pd.read_csv(H/f, dtype=str, keep_default_na=False)
P = rd('papers.csv'); E = rd('efficacy.csv'); Hm = rd('harms.csv'); L = rd('life.csv'); F = rd('facts.csv')
if __name__ == '__main__':
    print('papers', len(P), 'about', P.about_clonazepam.value_counts().to_dict(), 'source', P.source.value_counts().to_dict())
    print('designs', P.design.value_counts().head(20).to_dict())
    print('validity', P.validity.value_counts().to_dict(), 'supported', P.supported.value_counts().to_dict())
    print('tools', P.q_tool.value_counts().to_dict(), 'overall', P.q_overall.value_counts().to_dict())
    print('conditions\n', P.condition.value_counts().head(30).to_string())
    print('efficacy rows', len(E), 'harms rows', len(Hm), 'life', len(L), 'facts', len(F))
