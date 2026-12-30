"""ris.py: helper for the readers of the risperidone review. See PROTOCOL.md.   next <batch> | save <batch> <file.json or -> | todo <batch> | show <folder> [part] | find <folder> <regex> [before after max] | page <folder> <n> <out.png> | known <regex>
Every paper is stored as data/<folder>.json; `save` checks vocabulary, arithmetic and completeness, computes the overall quality rating and hands out the next papers."""
import glob, html, json, os, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; T = H.parents[1]; PART = 45000
DRUG = r'(?i:risperid|risperdal|rispolept|rispolin|belivon|perseris|uzedy|rykindo|RBP-7000|R ?64[ ,]?766|risp[ée]ridon)|\b(RIS|RSP|RISP|RLAI|RIS-LAI)\b'
key = lambda d: d[:180]
def text(d):
    f = H / 'text' / (key(d) + '.txt')
    if f.exists(): t = f.read_text(errors='ignore')
    elif (T / 'papers' / d / 'markdown/body.md').exists(): t = '[[how=markdown pages=]]\n' + (T / 'papers' / d / 'markdown/body.md').read_text(errors='ignore')
    else: sys.exit('no text for ' + d + ' : save it with source "unreadable" (or use page to look at the PDF)')
    m = [x.start() for x in re.finditer(r'(?im)^\W{0,4}(references|literature cited|bibliography|literatur|bibliograf[ií]a|références)\W{0,3}$', t)]   # drop the reference list, keep what follows it when that is long
    if m and m[-1] > .35*len(t):
        rest = t[m[-1]:]; tail = re.search(r'(?im)^\W{0,4}(appendix|supplement|table \d+|figure \d+|data and analyses|characteristics of studies)\b', rest); t = t[:m[-1]] + '\n[reference list left out]\n' + (rest[tail.start():] if tail and len(rest) - tail.start() > 400 else '')
    return t
def batch(b): return [dict(zip(('folder', 'job', 'year', 'type', 'chars', 'title'), l.rstrip('\n').split('\t'))) for l in open(H / 'work' / f'batch_{b}.txt') if l.strip()]
S = lambda s: set(x.strip() for x in s.split(';'))
COND = S('schizophrenia; first-episode psychosis; treatment-resistant schizophrenia; schizophrenia, youth; schizophrenia, relapse prevention; schizophrenia, elderly; prodrome or high risk; schizoaffective disorder; psychosis, mixed or unspecified; mania; mania, youth; bipolar maintenance; bipolar depression; depression; psychotic depression; autism; disruptive behaviour; ADHD; Tourette and tics; dementia; delirium; OCD; PTSD; anxiety; personality disorder; anorexia; stuttering; acute agitation; intellectual disability; Parkinson disease; other movement disorder; tardive dyskinesia; alcohol; stimulant use; other substance use; schizophrenia with substance use; pregnancy; overdose; healthy volunteers; several')
DES = S('rct placebo; rct active; rct add-on; rct discontinuation; rct other; secondary report; open trial; cohort; case-control; cross-sectional; case report; case series; meta-analysis; network meta-analysis; systematic review; narrative review; pharmacology; laboratory; letter or comment; other')
PROB = S('too small; no control group; before-after only; completers only; multiple outcomes; subgroup or secondary; no primary named; primary failed; wrong statistics; numbers contradict; baseline imbalance; confounding; null read as equal; null read as no effect; harms not measured well; harms played down; benefit overstated; clinical size not discussed; enriched sample; generalises too far; duplicate data; comparator dose unfair; search not systematic; bias not assessed; publication bias ignored; poor trials pooled; double counting; outdated; withdrawal in comparison arm; enriched or run-in selection')
TERM = S('any side effect; serious side effect; left for any reason; left because of side effects; left because of no effect; extrapyramidal symptoms; parkinsonism; akathisia; dystonia; tremor; tardive dyskinesia; antiparkinson medicine used; neuroleptic malignant syndrome; somnolence; fatigue; dizziness; insomnia; agitation; anxiety; depression; headache; memory or concentration problems; confusion; weight gain; weight gain of 7% or more; increased appetite; diabetes or high glucose; high lipids; metabolic syndrome; raised prolactin; galactorrhoea; menstrual problems; gynaecomastia; prolactin-related, any; sexual dysfunction; low blood pressure; syncope; tachycardia; QT prolongation; sudden cardiac death; stroke; heart attack; blood clot; pneumonia; respiratory infection; rhinitis; fever; fall; fracture; urinary incontinence; urinary infection; hypersalivation; dry mouth; blurred vision; constipation; nausea; vomiting; indigestion; diarrhoea; rash; blood disorder; liver injury; seizure; injection site reaction; worse psychosis or relapse; admission to hospital; withdrawal symptoms; suicidal thoughts; suicide attempt; suicide; aggression or behaviour problems; overdose; breast or pituitary tumour; malformation; miscarriage; preterm birth; newborn adaptation; death')
TOPIC = S("efficacy v placebo; efficacy v other drug; efficacy v non-drug; combination; injection v tablets; who responds; dose; time to effect; duration of treatment; relapse; negative symptoms; cognition; side effect; serious harm; movement disorders; weight and metabolism; prolactin and sexual; heart and stroke; mortality; sedation; stopping; suicidality; overdose; pregnancy; breastfeeding; children; elderly; interaction; pharmacology; genes; prescribing; physical condition; quality of life; adherence or cost; trial quality or bias; other")
MEAS = S('weight, kg; weight, %; BMI; BMI z-score; waist, cm; prolactin, ng/mL; prolactin, mIU/L; QTc, ms; glucose, mg/dL; glucose, mmol/L; HbA1c, %; insulin; HOMA-IR; total cholesterol, mg/dL; total cholesterol, mmol/L; LDL, mg/dL; LDL, mmol/L; triglycerides, mg/dL; triglycerides, mmol/L; parkinsonism scale; akathisia scale; dyskinesia scale; movement disorder scale, total')
YN = {'yes', 'no'}; YNN = YN | {'not stated'}
CORE = dict(source=S('full text; abstract only; wrong file; unreadable'), about_risperidone=S('yes; background; minor; no'), design=DES, funding=S('maker; rival maker; mixed; public or charity; none; not stated'))
CORENEW = dict(supported=S('yes; partly; no; not applicable'), validity=S('reliable; usable with limits; not reliable; not evidence on patients'))
TRIAL = dict(registered=S('before start; after start; yes, timing unclear; not stated'), primary_named=YN, primary_result=S('significant for risperidone; not significant; significant against risperidone; mixed; not reported; none named'), primary_switched=S('yes; no; cannot tell'),
             sequence=S('adequate; inadequate; not described'), concealment=S('adequate; inadequate; not described'), sample_calc=YN, missing_handling=S('LOCF; MMRM or mixed model; multiple imputation; completers; dropouts counted as failures; other; not stated'), missing_reasons_differ=S('yes; no; not reported'),
             blinding=S('double-blind; single-blind; open; not stated'), blinding_tested=YN, crossover=YN, prior_antipsychotic=S('none before; washed out; short or no washout; all on risperidone; continued; not stated'), comparator_dose_fair=S('yes; too high; too low; unclear; not applicable'), formulation=S('oral; long-acting injection; both; other'), excluded_substance=YNN, excluded_comorbid_psychiatric=YNN, setting=S('outpatients; inpatients; primary care; community; mixed; not stated'),
             harms_method=S('checklist; spontaneous; both; not stated'), harms_threshold=YN | {'not stated', 'not applicable'})
TFREE = ['registry_id', 'primary', 'planned_n', 'randomised_n', 'calc_note', 'rand_ris', 'rand_cmp', 'done_ris', 'done_cmp', 'missing_note', 'blinding_result', 'age_range', 'min_severity', 'baseline_severity', 'percent_women', 'country', 'dose', 'comparator_dose', 'weeks', 'response_definition', 'clinical_importance']
R2 = ['randomisation', 'deviations', 'missing', 'measurement', 'selection']; RI = ['confounding', 'selection', 'classification', 'deviations', 'missing', 'measurement', 'reporting']
EFF = dict(better=S('lower; higher') | {''}, kind=S('endpoint; change') | {''}, analysis=S('ITT-LOCF; ITT-other; completers; unclear'), use=S('main; dose; extra'), verdict=S('risperidone better; leans to risperidone; no clear difference; leans to comparator; comparator better; no usable numbers'))
RCT = {'rct placebo', 'rct active', 'rct add-on', 'rct discontinuation', 'rct other'}; REV = {'meta-analysis', 'network meta-analysis', 'systematic review'}; OBS = {'cohort', 'case-control', 'cross-sectional', 'open trial', 'case series'}
num = lambda x: float(x) if str(x).strip() not in ('', 'None', 'not stated') and re.fullmatch(r'\s*-?\d+(\.\d+)?\s*', str(x)) else None
def overall(q):
    t = q.get('tool')
    if t == 'RoB2': v = [q[d] for d in R2]; q['n_some'] = v.count('some'); return 'high' if 'high' in v else 'some' if 'some' in v else 'low'
    if t == 'ROBINS-I':
        v = [q[d] for d in RI]; return next((x for x in ('critical', 'serious', 'moderate', 'no information') if x in v), 'low')
    if t == 'AMSTAR2':
        i = q['items']; bad = [k for k in ('2', '4', '7', '9', '11', '13', '15') if i[k] == 'N']; weak = [k for k in i if i[k] == 'N' and k not in bad]
        return 'critically low' if len(bad) > 1 else 'low' if bad else 'moderate' if len(weak) > 1 else 'high'
    return ''
def check(p, known):
    e = []; w = []; c = p.get('core') or {}; d = p.get('paper', '')
    if d not in known: return [f'{d!r} is not in this batch'], w
    job = known[d]['job']; p['job'] = job; new = True
    def en(o, spec, where):
        for k, v in spec.items():
            if o.get(k) not in v: e.append(f'{where}.{k} = {o.get(k)!r}, allowed: ' + (' / '.join(sorted(v)) if len(v) < 25 else 'see PROTOCOL.md'))
    if c.get('source') not in CORE['source']: return [f'core.source = {c.get("source")!r}'], w
    if c['source'] in ('wrong file', 'unreadable'): return ([] if c.get('bottom_line') else ['say in core.bottom_line what the file is']), w
    if c.get('about_risperidone') == 'no': return ([] if c.get('design') in DES and c.get('bottom_line') else ['core.design and core.bottom_line are needed']), w
    en(c, CORE, 'core'); cond = c.get('condition', '')
    if cond not in COND and not str(cond).startswith('other:'): e.append(f'core.condition = {cond!r}, allowed: ' + ' / '.join(sorted(COND)))
    if c.get('about_risperidone') in ('minor', 'background'):
        if not c.get('bottom_line'): e.append('core.bottom_line is empty')
        for j, x in enumerate(p.get('facts') or []): en(x, dict(direction=S('for risperidone; against risperidone; neutral'), certainty=S('high; moderate; low; very low'), topic=TOPIC), f'facts[{j}]')
        if c['about_risperidone'] == 'background' and not c.get('tested'): e.append('core.tested: what was added to risperidone')
        if c['about_risperidone'] == 'minor' and c.get('design') in RCT and not c.get('why_minor'): e.append('randomised trial marked minor: say in core.why_minor what risperidone was in it. If people were randomised to risperidone v something else, it is "yes"')
        return e, w
    if new:
        en(c, CORENEW, 'core')
        for k in ('population', 'trial_name', 'conclusion_quote', 'why_supported', 'why_validity', 'bottom_line'):
            if not c.get(k) and not (k in ('conclusion_quote', 'trial_name')): e.append(f'core.{k} is empty')
        if not isinstance(c.get('problems'), list): e.append('core.problems must be a list')
        else: e += [f'core.problems: unknown code {x!r}' for x in c['problems'] if x not in PROB and not x.startswith('other:')]
    q = p.get('quality') or {}; t = p.get('trial') or {}; des = c.get('design')
    if des in RCT:
        if not t: e.append('trial section is missing')
        if q.get('tool') != 'RoB2': e.append('a randomised trial needs quality.tool RoB2')
    if des in REV and q.get('tool') != 'AMSTAR2': e.append('a review needs AMSTAR2')
    if des in OBS and q.get('tool') != 'ROBINS-I' and not (des == 'case series' and q.get('tool') == 'case'): e.append('this design needs ROBINS-I')
    if des == 'case report' and q.get('tool') != 'case': e.append('a case report needs quality.tool case')
    if q.get('tool') not in ('RoB2', 'AMSTAR2', 'ROBINS-I', 'case', 'none'): e.append(f'quality.tool = {q.get("tool")!r}')
    if t:
        if des in RCT: en(t, TRIAL, 'trial')
        for k in TFREE: t.setdefault(k, '')
        for a in ('ris', 'cmp'):
            r, o = num(t.get('rand_' + a)), num(t.get('done_' + a))
            if r is not None and o is not None and o > r: e.append(f'trial: more completed than randomised ({a})')
    if q.get('tool') == 'RoB2':
        en(q, {k: S('low; some; high') for k in R2}, 'quality'); y = q.get('why') or {}
        for k in R2:
            if q.get(k) in ('some', 'high') and not y.get(k): e.append(f'quality.why.{k} is missing')
        if q.get('randomisation') == 'low' and t and not (t.get('sequence') == t.get('concealment') == 'adequate'): e.append('randomisation "low" needs sequence and concealment both adequate')
        if q.get('selection') == 'low' and t.get('registered') not in ('before start',) and 'protocol' not in json.dumps(y).lower(): e.append('selection "low" needs registration before the start, or quality.why.selection naming the dated protocol')
        r = [num(t.get(k)) for k in ('rand_ris', 'rand_cmp', 'done_ris', 'done_cmp')]
        if None not in r and r[0] + r[1] and q.get('missing') == 'low' and 1 - (r[2] + r[3])/(r[0] + r[1]) > .2 and not y.get('missing'): e.append('over 20% lost and missing = "low": give the reason in quality.why.missing')
    if q.get('tool') == 'ROBINS-I':
        en(q, {k: S('low; moderate; serious; critical; no information') for k in RI} | dict(adjusted_for_illness=S('yes; no; partly; not applicable')), 'quality')
    if q.get('tool') == 'AMSTAR2':
        i = q.get('items') or {}
        if set(i) != {str(k) for k in range(1, 17)} or not set(i.values()) <= {'Y', 'PY', 'N', 'NA'}: e.append('quality.items needs "1" to "16" with Y / PY / N / NA')
    if q.get('tool') == 'case': en(q, dict(dechallenge=S('positive; negative; not done or not stated'), rechallenge=S('positive; negative; not done or not stated'), causality=S('probable; possible; unlikely')), 'quality')
    need = True
    if des in RCT - {'rct other'} and need and c['source'] == 'full text' and not p.get('efficacy') and not c.get('no_efficacy'): e.append('no efficacy rows: add them, or say why in core.no_efficacy')
    for j, x in enumerate(p.get('efficacy') or []):
        en(x, EFF, f'efficacy[{j}]')
        if not x.get('comparator'): e.append(f'efficacy[{j}].comparator is empty')
        for a in ('ris', 'cmp'):
            o, n = num(x.get('resp_' + a)), num(x.get('resp_n_' + a))
            if o is not None and n is not None and (o > n or o != int(o)): e.append(f'efficacy[{j}]: responders {a} {o:g}/{n:g}')
            s = num(x.get('sd_' + a))
            if s is not None and s <= 0: e.append(f'efficacy[{j}]: sd_{a} <= 0')
        a, b, s, u = num(x.get('mean_ris')), num(x.get('mean_cmp')), num(x.get('sd_ris')), num(x.get('sd_cmp'))
        if None not in (a, b, s, u) and abs(a - b)/((s*s + u*u)/2)**.5 > 1.5: w.append(f'efficacy[{j}]: effect above 1.5 SD. Is the printed SD a standard error?')
        if x.get('better') == '' and a is not None: e.append(f'efficacy[{j}].better is empty')
    for j, x in enumerate(p.get('harms') or []):
        if x.get('term') not in TERM and not str(x.get('term')).startswith('other:'): e.append(f'harms[{j}].term = {x.get("term")!r}')
        if x.get('population') not in S('adults; youth; elderly; pregnancy; all ages; healthy volunteers'): e.append(f'harms[{j}].population = {x.get("population")!r}')
        v = [num(x.get(k)) for k in ('events_ris', 'n_ris', 'events_cmp', 'n_cmp')]
        if None in v: e.append(f'harms[{j}] ({x.get("term")}): all four counts are needed')
        elif v[0] > v[1] or v[2] > v[3]: e.append(f'harms[{j}] ({x.get("term")}): more events than people')
    for j, x in enumerate(p.get('measures') or []):
        en(x, dict(measure=MEAS, kind=S('endpoint; change'), population=S('adults; youth; elderly; pregnancy; all ages; healthy volunteers')), f'measures[{j}]')
        if None in [num(x.get(k)) for k in ('mean_ris', 'n_ris', 'mean_cmp', 'n_cmp')]: e.append(f'measures[{j}]: both means and both n are needed; else put it in facts')
        if not x.get('comparator'): e.append(f'measures[{j}].comparator is empty')
    for j, x in enumerate(p.get('facts') or []):
        en(x, dict(direction=S('for risperidone; against risperidone; neutral'), certainty=S('high; moderate; low; very low'), topic=TOPIC), f'facts[{j}]')
    for j, x in enumerate(p.get('life') or []):
        en(x, dict(result=S('risperidone better; no significant difference; comparator better; measured, not reported')), f'life[{j}]')
    if q.get('tool') in ('RoB2', 'ROBINS-I', 'AMSTAR2') and not e: q['overall'] = overall(q)
    if new and (q.get('tool'), q.get('overall')) != ('AMSTAR2', 'high') and q.get('overall') in ('high', 'critical', 'critically low') and c.get('validity') == 'reliable': e.append(f'validity "reliable" does not fit quality {q["overall"]}')
    return e, w
if __name__ == '__main__':
    cmd, *a = sys.argv[1:]
    def brake():      # weekly usage brake, see usage.py
        try: import usage; u = usage.latest()
        except Exception: u = None
        if u and u[1] >= usage.READ and u[3] > __import__('time').time(): sys.exit(f'STOP: the weekly usage limit set by the owner is reached ({u[1]:.0%}). Read no more papers. Save any you have already read, then return your summary with the true number saved.')
    left = lambda b: [r for r in batch(b) if not (H / 'data' / (key(r['folder']) + '.json')).exists()]
    def flow(t):      # fewer, longer lines: prose is joined, table cells are separated by " / "
        out = []; cur = ''
        for l in t.split('\n'):
            l = re.sub(r'[ \t]+', ' ', l).strip()
            if not l: continue
            if l.startswith('[[p') or len(cur) > 1300:
                if cur: out.append(cur)
                cur = l
            elif cur: prose = len(prev) > 28; cur = cur[:-1] + l if prose and cur.endswith('-') and l[:1].islower() else cur + (' ' if prose else ' / ') + l
            else: cur = l
            prev = l
        out.append(cur); return '\n'.join(x[i:i+1800] for x in out for i in range(0, len(x), 1800))
    def brief(d):     # beginning, every passage that names the drug, end
        t = flow(text(d)); u = t[4500:]; spans = []
        for x in re.finditer(DRUG, u):
            i, j = max(0, x.start() - 300), x.end() + 400
            if spans and i <= spans[-1][1]: spans[-1][1] = j
            else: spans.append([i, j])
        o = '\n   ...\n'.join(u[i:j] for i, j in spans); return f'(brief, {len(t)} characters in all)\n[BEGINNING]\n' + t[:4500] + '\n[PASSAGES ON RISPERIDONE]\n' + o[:15000] + ('\n[cut: use find]' if len(o) > 15000 else '') + '\n[END]\n' + u[-1000:]
    def nxt(b):
        brake(); L = left(b); print(len(L), 'of', len(batch(b)), 'left in', b)
        if not L: return print('Batch finished: write your final message.')
        o = H / 'work' / f'tmp_{b}'; o.mkdir(exist_ok=True, parents=True); n = 0
        print('Read these files next, all in ONE step, each with the Read tool:')
        for r in L:
            d = r['folder']; t = brief(d) if r['job'] == 'BRIEF' else flow(text(d)); full = len(t); cut = ''
            if r['job'] == 'FULL' and full > 62000: t = t[:50000] + '\n[... middle left out: use find ...]\n' + t[-9000:]; cut = f' (long: {full} characters, first 50,000 and last 9,000 given; use find for the rest)'
            if n and n + len(t) > 105000: break
            f = o / (re.sub(r'[^\w.-]', '_', d)[:80] + '.txt'); f.write_text(t); n += len(t)
            print(f"\n- file: {f}\n  paper: {d}\n  {r['job']} | {r['year']} | listed as {r['type']} | {r['title']}{cut}")
    if cmd == 'next': nxt(a[0])
    elif cmd == 'todo':
        L = left(a[0]); print(len(L), 'of', len(batch(a[0])), 'left')
        for r in L: print(r['folder'], '|', r['job'], '|', r['year'], '|', r['title'])
    elif cmd == 'show':
        brake(); t = flow(text(a[0])); k = int(a[1]) if len(a) > 1 else 1; Z = 28000; print(f'--- part {k} of {max(1, -(-len(t)//Z))} ({len(t)} characters)'); print(t[(k-1)*Z:k*Z])
    elif cmd == 'find':
        b, w, m = [int(x) for x in a[2:]] + [250, 300, 5][len(a) - 2:]; t = re.sub(r'\s+', ' ', re.sub(r'-\n(?=[a-z])', '', text(a[0]))); h = list(re.finditer(a[1], t, re.I)); print(len(h), 'hits')
        for x in h[:m]: print('  •', t[max(0, x.start()-b):x.end()+w], '\n')
    elif cmd == 'page':
        import pymupdf; d = T / 'papers' / a[0]; f = sorted(d.glob('*.pdf'), key=lambda f: (f.stem != d.name, f.name))
        if not f: sys.exit('no PDF, only XML: the text is exact')
        q = pymupdf.open(f[0]); q[int(a[1])-1].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(a[2]); print(a[2], 'of', len(q), 'pages')
    elif cmd == 'known':      # trials and papers already on record, to spot second reports of the same patients
        import csv; csv.field_size_limit(10**8); n = 0
        for f in glob.glob(str(H / 'data/*.json')):
            c = json.load(open(f)).get('core', {}); l = f"{c.get('trial_name')} | {c.get('condition')} | {c.get('population')} | n {c.get('n')} | {c.get('design')} | {json.load(open(f)).get('job')} | {pathlib.Path(f).stem}"
            if n <= 60 and re.search(a[0], l, re.I): print(l); n += 1
    elif cmd == 'save':
        (H / 'data').mkdir(exist_ok=True); known = {r['folder']: r for r in batch(a[0])}; P = json.load(sys.stdin if a[1] == '-' else open(a[1])); P = P if isinstance(P, list) else [P]; ok = 0
        for p in P:
            e, w = check(p, known); d = p.get('paper', '?')
            for x in w: print('  look again:', d, x)
            if e: print('NOT SAVED', d, *['\n    ' + x for x in e]); continue
            p['batch'] = a[0]; f = H / 'data' / (key(d) + '.json'); g = f.with_suffix('.tmp'); g.write_text(json.dumps(p, ensure_ascii=False, indent=1)); g.replace(f); ok += 1
        print(ok, 'of', len(P), 'saved.')
        if ok == len(P): nxt(a[0])
        else: print('Correct the papers above and save them again (only those).')
