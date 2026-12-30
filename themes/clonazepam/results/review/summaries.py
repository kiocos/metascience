"""summaries.py: counts and cross-tabs for the clonazepam review."""
import pathlib, json, pandas as pd, numpy as np
H = pathlib.Path(__file__).resolve().parent
rd = lambda f: pd.read_csv(H/f, dtype=str, keep_default_na=False)
P, F, E, Hm, L = [rd(x) for x in ('papers.csv','facts.csv','efficacy.csv','harms.csv','life.csv')]
def split(x): return [z for z in str(x).split('; ') if z]
if __name__ == '__main__':
    core = P[P.about_clonazepam.eq('yes') & P.source.eq('full text')]
    print('all', len(P), 'core', len(core), 'minor', P.about_clonazepam.eq('minor').sum(), 'no', P.about_clonazepam.eq('no').sum())
    print('\nSource:\n', P.source.value_counts().to_string())
    print('\nAbout:\n', P.about_clonazepam.value_counts().to_string())
    print('\nCore design:\n', core.design.value_counts().to_string())
    print('\nCore validity:\n', core.validity.value_counts().to_string())
    print('\nCore supported:\n', core.supported.value_counts().to_string())
    print('\nCore quality overall:\n', core.q_overall.value_counts().to_string())
    print('\nFunding x validity core:\n', pd.crosstab(core.funding, core.validity).to_string())
    print('\nDesign x validity core:\n', pd.crosstab(core.design, core.validity).to_string())
    pr = pd.Series([x for s in core.problems for x in split(s)]).value_counts()
    print('\nProblems (core):\n', pr.to_string())
    print('\nConditions core:\n', core.condition.value_counts().head(35).to_string())
    print('\nFacts topics:\n', F.topic.value_counts().to_string())
    print('\nFacts certainty:\n', F.certainty.value_counts().to_string())
    print('\nFacts direction x certainty:\n', pd.crosstab(F.direction, F.certainty).to_string())
    print('\nCase tool ratings:', P[P.q_tool.eq('case')].q_causality.value_counts().to_dict() if 'q_causality' in P else '')
