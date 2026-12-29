"""fetch_abstracts.py: PubMed abstract, publication types and correction notices for every paper in papers.csv that has a PMID
-> results/efficacy/work/abstracts.json"""
import csv, json, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
ids = [r['pmid'].strip() for r in csv.DictReader(open('papers.csv', newline='')) if r['pmid'].strip()]
out = {}
for i in range(0, len(ids), 150):
    data = urllib.parse.urlencode(dict(db='pubmed', id=','.join(ids[i:i+150]), retmode='xml')).encode()
    root = ET.fromstring(urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi', data, timeout=90).read())
    for a in root.iter('PubmedArticle'):
        pmid = a.findtext('MedlineCitation/PMID')
        out[pmid] = dict(title=''.join(a.find('.//ArticleTitle').itertext()), journal=a.findtext('.//Journal/ISOAbbreviation'),
            year=a.findtext('.//JournalIssue/PubDate/Year') or a.findtext('.//JournalIssue/PubDate/MedlineDate'),
            abstract='\n'.join((t.get('Label', '') + ': ' if t.get('Label') else '') + ''.join(t.itertext()) for t in a.findall('.//Abstract/AbstractText')),
            types=[t.text for t in a.findall('.//PublicationType')], grants=[g.text for g in a.findall('.//Grant/Agency')],
            notices=[(c.get('RefType'), c.findtext('RefSource'), c.findtext('PMID')) for c in a.findall('.//CommentsCorrections') if c.get('RefType') not in ('Cites',)])
    time.sleep(1)
json.dump(out, open('results/efficacy/work/abstracts.json', 'w'), indent=1)
print(len(ids), 'PMIDs,', len(out), 'fetched,', sum(not v['abstract'] for v in out.values()), 'without an abstract')
