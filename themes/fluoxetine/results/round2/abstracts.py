"""abstracts.py: PubMed abstracts for trials with no file: new list (priority 1 to 4) and round 1 (papers.csv, 'abstract only') -> text/PMID<id>.txt, index_abs.csv"""
import csv, re, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; T = H.parents[1]; rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False, encoding='utf-8-sig')
F = rd(T/'missing/fetch_status.csv'); have = set(rd(H/'index.csv').pmid); N = F[F.priority.isin(list('1234')) & ~F.pmid.isin(have)].assign(job='NEW')
A = rd(T/'results/all_papers/all_papers.csv'); O = A[A.source.eq('abstract only')]; L = rd(T/'papers.csv').drop_duplicates('pmid').set_index('pmid')
O = pd.DataFrame(dict(pmid=O.pmid, title=O.title, year=O.year, DOI=O.doi, priority='', type=O.kind, citations='', job='OLD', paper=O.paper)); N = N.assign(paper='PMID' + N.pmid)
D = pd.concat([N, O])[['paper', 'pmid', 'DOI', 'title', 'year', 'priority', 'type', 'citations', 'job']]; D = D[D.pmid.ne('')].drop_duplicates('pmid'); ids = D.pmid.tolist(); got = {}
for i in range(0, len(ids), 150):
    u = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi'; b = urllib.parse.urlencode(dict(db='pubmed', retmode='xml', id=','.join(ids[i:i+150]))).encode()
    for k in range(4):
        try: r = ET.fromstring(urllib.request.urlopen(u, b, timeout=90).read()); break
        except Exception as e: print('retry', e); time.sleep(5)
    for a in r.iter('PubmedArticle'):
        p = a.findtext('.//PMID'); ab = '\n'.join((x.get('Label', '') + ': ' if x.get('Label') else '') + ''.join(x.itertext()) for x in a.iter('AbstractText')); ty = '; '.join(x.text for x in a.iter('PublicationType')); nct = '; '.join(x.text for x in a.iter('AccessionNumber'))
        got[p] = f"{a.findtext('.//Journal/Title')} {a.findtext('.//JournalIssue/PubDate/Year') or ''}\nType: {ty}\nRegistry: {nct}\n" + ab if ab else ''
    time.sleep(.5)
D['folder'] = 'PMID' + D.pmid; D['chars'] = [len(got.get(p, '')) for p in D.pmid]
for r in D.itertuples():
    if r.chars > 200: (H/'text'/f'{r.folder}.txt').write_text(f'[[how=abstract pages=]]\n{r.title}\n{got[r.pmid]}')
D.to_csv(H/'index_abs.csv', index=False); print(D.assign(ok=D.chars.gt(200)).groupby(['job', 'type']).ok.agg(['size', 'sum']).to_string())
