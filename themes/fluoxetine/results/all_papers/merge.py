"""merge.py: one row for each of the 756 papers -> all_papers.csv (604 read here, 152 placebo trials rated in ../efficacy), and work/facts_*.csv -> facts.csv."""
import glob, os, re, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False).assign(batch=os.path.basename(f)[len(p)+1:-4]) for f in sorted(glob.glob(f'{H}/work/{p}_*.csv'))], ignore_index=True)
A = rd('papers'); L = pd.read_csv(H + '/../../papers.csv', dtype=str, keep_default_na=False); L['folder'] = L.DOI.str.replace('/', '--', regex=False).str.lower()
KIND = {'narrative review (vote counting)': 'narrative review', "pooled analysis of the maker's own trials": 'meta-analysis', 'meta-analysis of regulatory data (FDA files, published and unpublished trials)': 'meta-analysis', 'meta-analysis with subgroups by trial length': 'meta-analysis',
        'systematic review and meta-analysis': 'meta-analysis', 'systematic review without meta-analysis (vote counting)': 'systematic review', 'cross-sectional': 'cohort or case-control', 'RCT add-on (all or none on fluoxetine)': 'RCT add-on'}
A['kind'] = A.kind.replace(KIND); A['source'] = A.source.where(A.source.eq('abstract only'), 'full text'); A['missed_rct'] = A.missed_rct.where(A.missed_rct.isin(['yes', 'no']), 'no')
A.loc[A.validity.eq(''), ['supported', 'validity']] = 'cannot be judged (no abstract, no file)'
T = pd.read_csv(H + '/../efficacy/trials.csv', dtype=str, keep_default_na=False).drop_duplicates('paper')
T = T[~T.paper.isin(A.paper)]
T = pd.DataFrame(dict(paper=T.paper, source='full text', kind='RCT placebo', topic=T.condition, people=T.population, question='', conclusion_quote=T.conclusion_quote, supported=T.supported.replace('', 'no conclusion'), why_supported=T.why_supported, problems=T.gap, validity=T.validity, why_validity=T.rob_why, bottom_line=T.bottom_line, missed_rct='no', batch='efficacy'))
Z = pd.concat([A, T], ignore_index=True)
k = lambda s: re.sub(r'[^a-z0-9]', '', s.lower()); L['k'] = L.folder.map(k); by = L.drop_duplicates('k').set_index('k'); pm = L[L.pmid.ne('')].drop_duplicates('pmid').set_index('pmid')
def meta_(p):
    r = pm.loc[p[4:]].to_dict() | {'pmid': p[4:]} if p.startswith('PMID') and p[4:] in pm.index else by.loc[k(p)].to_dict() if k(p) in by.index else None
    return ('', '', '', '') if r is None else (r['title'], r['year'], r['DOI'], r['pmid'])
Z[['title', 'year', 'doi', 'pmid']] = [meta_(p) for p in Z.paper]
Z = Z[['paper', 'title', 'year', 'doi', 'pmid', 'source', 'kind', 'topic', 'people', 'question', 'conclusion_quote', 'supported', 'why_supported', 'problems', 'validity', 'why_validity', 'bottom_line', 'missed_rct', 'batch']]
Z.to_csv(H + '/all_papers.csv', index=False); F = rd('facts'); F.to_csv(H + '/facts.csv', index=False)
if __name__ == '__main__':
    print(len(Z), 'papers', Z.paper.nunique(), 'without title', (Z.title == '').sum(), Z[Z.title == ''].paper.tolist()[:20]); print(pd.crosstab(Z.kind, Z.validity, margins=True).to_string()); print(pd.crosstab(Z.supported, Z.validity, margins=True).to_string()); print(len(F), 'facts')
    print(Z[Z.missed_rct.eq('yes')][['paper', 'year', 'source', 'title']].to_string())
# PAPERS.md: every paper in one line, for reading
V = ['reliable', 'usable with limits', 'not reliable', 'not evidence on patients', 'cannot be judged (no abstract, no file)']; X = pd.read_csv(H + '/all_papers.csv', dtype=str, keep_default_na=False)
t = f'# All {len(X)} papers, one line each\n\nWritten by `merge.py` from `all_papers.csv`, which also has the reasons, the problems found and the conclusion quoted. Ratings by Claude; no person has checked them.\n"Supported" asks whether the paper\'s conclusion follows from its own data. (a) means only the abstract was on file.\n'
for v in V:
    q = X[X.validity.eq(v)].sort_values(['kind', 'year']); t += f'\n## {v[0].upper() + v[1:]} ({len(q)})\n'
    for k, g in q.groupby('kind'):
        t += f'\n### {k} ({len(g)})\n\n| Paper | Supported | What it tells us |\n|---|---|---|\n'
        for r in g.itertuples():
            n = r.title.strip().rstrip('.')[:110].replace('|', '/'); n = f'[{n}](https://doi.org/{r.doi})' if r.doi else f'{n} (PMID {r.pmid})'
            t += f"| {n} {r.year}{' (a)' if r.source != 'full text' else ''} | {r.supported.split(' (')[0]} | {r.bottom_line.replace('|', '/')} |\n"
open(H + '/PAPERS.md', 'w').write(t)
