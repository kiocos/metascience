"""extract_old.py: the same plain text for the papers of round 1 (papers.csv, folder on disk) -> text/, index_old.csv"""
import csv, extract_text as X
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    R = []; low = {p.name.lower(): p.name for p in (X.T/'papers').iterdir()}
    for r in csv.DictReader(open(X.T/'papers.csv', encoding='utf-8-sig')):
        d = low.get(r['DOI'].lower().replace('/', '--').replace(':', '~'), '') if r['DOI'] else ''
        if d and any(f.suffix in ('.pdf', '.xml') for f in (X.T/'papers'/d).iterdir()): R.append(dict(folder=d, pmid=r['pmid'], DOI=r['DOI'], title=r['title'], year=r['year'], journal='', priority=r['priority'], type=r['type'], citations=r['citations'], result='old', file=''))
    with ProcessPoolExecutor(4) as ex: out = list(ex.map(X.one, R, chunksize=4))
    with open(X.H/'index_old.csv', 'w', newline='') as f: w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
    print(len(out))
