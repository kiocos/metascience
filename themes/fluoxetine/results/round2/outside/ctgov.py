"""ctgov.py: full ClinicalTrials.gov records of the registered fluoxetine trials (missing/registered_trials.csv plus every NCT number printed in our papers) -> ctgov/<nct>.json, ctgov.csv"""
import csv, json, pathlib, re, time, urllib.request
H = pathlib.Path(__file__).resolve().parent; T = H.parents[2]
ids = {r['nct'] for r in csv.DictReader(open(T/'missing/registered_trials.csv', encoding='utf-8-sig'))}; reg = set(ids); cite = {}
for f in (H.parent/'text').glob('*.txt'):
    t = f.read_text(errors='ignore')
    if len(t) > 300000: continue
    n = set(re.findall(r'NCT\s?0\d{7}', t)); n = {x.replace(' ', '') for x in n}
    if 0 < len(n) <= 3 and len(re.findall('fluoxetine', t, re.I)) >= 5:
        for x in n: cite.setdefault(x, []).append(f.stem)
ids |= set(cite); rows = []
for i, n in enumerate(sorted(ids)):
    p = H/'ctgov'/f'{n}.json'
    if not p.exists():
        try: p.write_bytes(urllib.request.urlopen(f'https://clinicaltrials.gov/api/v2/studies/{n}', timeout=60).read())
        except Exception as e: print(n, e); continue
        time.sleep(.15)
    d = json.loads(p.read_text()); s = d['protocolSection']; st = s['statusModule']; o = s.get('outcomesModule', {}); a = s.get('armsInterventionsModule', {})
    names = '; '.join(x.get('name', '') for x in a.get('interventions', [])); g = lambda k: (st.get(k) or {}).get('date', '')
    rows.append(dict(nct=n, title=s['identificationModule'].get('briefTitle', ''), status=st.get('overallStatus', ''), first_submitted=st.get('studyFirstSubmitDate', ''), start=g('startDateStruct'), completion=g('primaryCompletionDateStruct') or g('completionDateStruct'), enrolled=(s.get('designModule', {}).get('enrollmentInfo') or {}).get('count', ''),
        conditions='; '.join(s.get('conditionsModule', {}).get('conditions', [])), interventions=names, allocation=(s.get('designModule', {}).get('designInfo') or {}).get('allocation', ''), primary=' || '.join(f"{x.get('measure')} [{x.get('timeFrame', '')}]" for x in o.get('primaryOutcomes', [])), has_results=d.get('hasResults', False),
        fluoxetine_arm='fluoxetine' in json.dumps(a).lower() or 'prozac' in json.dumps(a).lower(), placebo='placebo' in json.dumps(a).lower(), in_list=n in reg, cited_by=' | '.join(cite.get(n, []))))
with open(H/'ctgov.csv', 'w', newline='') as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
import collections; R = [r for r in rows if r['fluoxetine_arm']]; print(len(rows), 'records;', len(R), 'with a fluoxetine arm;', sum(r['has_results'] for r in R), 'with results;', sum(r['placebo'] and r['allocation'] == 'RANDOMIZED' for r in R), 'randomised with placebo;', sum(r['placebo'] and r['allocation'] == 'RANDOMIZED' and r['has_results'] for r in R), 'of them with results;', sum(bool(r['cited_by']) for r in R), 'cited by a paper on file')
print('randomised + placebo + completed, no paper on file, no results:', sum(r['placebo'] and r['allocation'] == 'RANDOMIZED' and r['status'] in ('COMPLETED', 'TERMINATED', 'UNKNOWN') and not r['has_results'] and not r['cited_by'] for r in R))
