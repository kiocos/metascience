"""make_md_tables.py: print markdown count tables for the report from papers.csv/facts.csv."""
import pathlib, pandas as pd, numpy as np, collections
H = pathlib.Path(__file__).resolve().parent
rd = lambda f: pd.read_csv(H/f, dtype=str, keep_default_na=False)
P, F = rd('papers.csv'), rd('facts.csv')
core = P[P.about_clonazepam.eq('yes') & P.source.eq('full text') & P.validity.ne('')]
def tab(d):
    return '| ' + ' | '.join(map(str, d.keys())) + ' |\n|' + '|'.join(['---']*len(d)) + '|\n' + '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in zip(*d.values()))
if __name__ == '__main__':
    print('## flow\n', tab({'Papers marked ✓': [len(P)], 'Full text': [(P.source=='full text').sum()], 'Abstract only': [(P.source=='abstract only').sum()], 'Wrong/unreadable': [P.source.isin(['wrong file','unreadable']).sum()], 'Mainly about clonazepam (core)': [len(core)], 'Clonazepam in passing (minor)': [(P.about_clonazepam=='minor').sum()], 'Not about clonazepam': [(P.about_clonazepam=='no').sum()]}))
    print('\n## validity\n', tab({'Validity': list(core.validity.value_counts().index), 'n': list(core.validity.value_counts().values)}))
    print('\n## supported\n', tab({'Conclusion supported': list(core.supported.value_counts().index), 'n': list(core.supported.value_counts().values)}))
    print('\n## design\n', tab({'Design': list(core.design.value_counts().index[:20]), 'n': list(core.design.value_counts().values[:20])}))
    print('\n## conditions\n', tab({'Condition': list(core.condition.value_counts().index[:30]), 'n': list(core.condition.value_counts().values[:30])}))
    print('\n## tools\n', tab({'Tool': list(core.q_tool.value_counts().index), 'n': list(core.q_tool.value_counts().values)}))
    print('\n## overall\n', tab({'Overall': list(core.q_overall.value_counts().index), 'n': list(core.q_overall.value_counts().values)}))
    print('\n## funding\n', pd.crosstab(core.funding, core.validity).to_markdown())
    print('\n## case\n', core[core.q_tool.eq('case')].q_causality.value_counts().to_markdown())
