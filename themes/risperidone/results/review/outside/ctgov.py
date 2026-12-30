"""ctgov.py: registered randomised trials of risperidone (ClinicalTrials.gov, free API, asked only for 'risperidone') -> ctgov.csv, with whether the number appears in any text we hold"""
import json, urllib.request, urllib.parse, pathlib, re, pandas as pd
H = pathlib.Path(__file__).resolve().parent; R = H.parent; S, tok = [], None
while True:
    q = {'query.intr': 'risperidone', 'pageSize': 1000, 'fields': 'NCTId,BriefTitle,OverallStatus,StartDate,CompletionDate,EnrollmentCount,DesignAllocation,DesignMasking,LeadSponsorName,LeadSponsorClass,Condition,ArmGroupLabel,ArmGroupType,InterventionName,HasResults,ReferencePMID,ReferenceType,Phase,WhyStopped'}
    if tok: q['pageToken'] = tok
    d = json.load(urllib.request.urlopen(urllib.request.Request('https://clinicaltrials.gov/api/v2/studies?' + urllib.parse.urlencode(q), headers={'User-Agent': 'python'}), timeout=60)); S += d['studies']; tok = d.get('nextPageToken')
    if not tok: break
T = ' '.join(p.read_text(errors='ignore') for p in (R/'text').glob('*.txt')); known = set(re.findall(r'NCT\d{8}', T)); own = set(re.findall(r'NCT\d{8}', (R/'papers.csv').read_text()))
rows = []
for s in S:
    p = s['protocolSection']; i = p['identificationModule']; st = p['statusModule']; de = p.get('designModule', {}); a = p.get('armsInterventionsModule', {}); rf = p.get('referencesModule', {}).get('references', [])
    arms = a.get('armGroups', []); n = i['nctId']
    rows.append(dict(nct=n, title=i.get('briefTitle'), status=st.get('overallStatus'), start=st.get('startDateStruct', {}).get('date', ''), end=st.get('completionDateStruct', {}).get('date', ''), n=de.get('enrollmentInfo', {}).get('count'), alloc=de.get('designInfo', {}).get('allocation', ''), mask=de.get('designInfo', {}).get('maskingInfo', {}).get('masking', ''), sponsor=p.get('sponsorCollaboratorsModule', {}).get('leadSponsor', {}).get('name'), cls=p.get('sponsorCollaboratorsModule', {}).get('leadSponsor', {}).get('class'), condition='; '.join(p.get('conditionsModule', {}).get('conditions', []))[:80], arms=' / '.join(f"{x.get('type', '')[:6]}:{x.get('label', '')}" for x in arms)[:200], drugs='; '.join(x.get('name', '') for x in a.get('interventions', []))[:160], results=s.get('hasResults'), result_pmid=' '.join(x.get('pmid', '') for x in rf if x.get('type') in ('RESULT', 'DERIVED')), why=st.get('whyStopped', ''), in_texts=n in known, own_record=n in own))
D = pd.DataFrame(rows); D.to_csv(H/'ctgov.csv', index=False); C = D[D.alloc.eq('RANDOMIZED')]; pb = C[(C.arms + C.drugs).str.contains('placebo', case=False)]
print(len(D), 'registered', len(C), 'randomised', len(pb), 'with placebo'); print(pb.status.value_counts().to_dict())
z = pb[pb.status.isin(['COMPLETED', 'TERMINATED', 'UNKNOWN']) & ~pb.in_texts & ~pb.own_record]; pd.set_option('display.width', 250); print(len(z)); print(z[['nct', 'title', 'status', 'end', 'n', 'cls', 'results', 'result_pmid', 'drugs']].to_string(index=False, max_colwidth=62))
