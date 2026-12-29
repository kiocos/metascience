"""r2.py: helper for round 2 readers. See PROTOCOL.md.   todo <batch> | show <folder> [part] | find <folder> <regex> [before after max] | page <folder> <n> <out.png> | save <batch> <file.json> | known <regex>
Every paper is stored as data/<folder>.json; `save` checks vocabulary, arithmetic and completeness, and computes the overall quality rating."""
import glob, html, json, os, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; T = H.parents[1]; PART = 45000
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
COND = S('depression adults; depression elderly; depression medical illness; depression youth; depression with substance use; dysthymia and minor depression; seasonal depression; relapse prevention depression; bipolar depression; OCD; body dysmorphic; hair pulling and skin picking; panic; social anxiety; GAD; childhood anxiety; PTSD; bulimia; binge eating; anorexia; premenstrual dysphoria; autism; Tourette; aggression and personality; depersonalisation; hypochondriasis; schizophrenia; dementia; alcohol; cocaine; smoking; opioids; stroke; obesity and diabetes; pain and fibromyalgia; premature ejaculation; pregnancy; healthy volunteers; several')
DES = S('rct placebo; rct active; rct add-on; rct relapse; rct other; secondary report; open trial; cohort; case-control; cross-sectional; case report; case series; meta-analysis; network meta-analysis; systematic review; narrative review; pharmacology; laboratory; letter or comment; other')
PROB = S('too small; no control group; before-after only; completers only; multiple outcomes; subgroup or secondary; no primary named; primary failed; wrong statistics; numbers contradict; baseline imbalance; confounding; null read as equal; null read as no effect; harms not measured well; harms played down; benefit overstated; clinical size not discussed; enriched sample; generalises too far; duplicate data; comparator dose unfair; search not systematic; bias not assessed; publication bias ignored; poor trials pooled; double counting; outdated')
TERM = S('any side effect; serious side effect; left for any reason; left because of side effects; left because of no effect; nausea; vomiting; diarrhoea; constipation; dyspepsia; dry mouth; decreased appetite; increased appetite; weight loss; weight gain; insomnia; somnolence; fatigue; nervousness; anxiety; agitation; restlessness; headache; dizziness; tremor; sweating; rash; abnormal dreams; blurred vision; palpitations; sexual dysfunction; orgasm delay; low libido; suicidal thoughts; suicide attempt; suicidal event; suicide; self-harm; mania; seizure; fracture; fall; bleeding; hyponatraemia; death; withdrawal symptoms; malformation; heart malformation; miscarriage; preterm birth; newborn adaptation')
TOPIC = S("efficacy v placebo; efficacy v other drug; efficacy v psychotherapy; combination; who responds; severity; dose; time to effect; duration of treatment; relapse; side effect; serious harm; suicidality; sexual; weight and metabolism; sleep; cognition; bleeding; heart; bone; pregnancy; breastfeeding; children's development; elderly; withdrawal; interaction; pharmacology; overdose; physical condition; quality of life; adherence or cost; trial quality or bias; other")
YN = {'yes', 'no'}; YNN = YN | {'not stated'}
CORE = dict(source=S('full text; abstract only; wrong file; unreadable'), about_fluoxetine=S('yes; minor; no'), design=DES, funding=S('maker; rival maker; mixed; public or charity; none; not stated'))
CORENEW = dict(supported=S('yes; partly; no; not applicable'), validity=S('reliable; usable with limits; not reliable; not evidence on patients'))
TRIAL = dict(registered=S('before start; after start; yes, timing unclear; not stated'), primary_named=YN, primary_result=S('significant for fluoxetine; not significant; significant against fluoxetine; mixed; not reported; none named'), primary_switched=S('yes; no; cannot tell'),
             sequence=S('adequate; inadequate; not described'), concealment=S('adequate; inadequate; not described'), sample_calc=YN, missing_handling=S('LOCF; MMRM or mixed model; multiple imputation; completers; dropouts counted as failures; other; not stated'), missing_reasons_differ=S('yes; no; not reported'),
             blinding=S('double-blind; single-blind; open; not stated'), blinding_tested=YN, placebo_leadin=YNN, excluded_nonresponders=YNN, excluded_suicidal=YNN, excluded_comorbid_psychiatric=YNN, excluded_substance=YNN, excluded_medical=YNN, setting=S('outpatients; inpatients; primary care; community; mixed; not stated'),
             harms_method=S('checklist; spontaneous; both; not stated'), harms_threshold=YN | {'not stated', 'not applicable'})
TFREE = ['registry_id', 'primary', 'planned_n', 'randomised_n', 'calc_note', 'rand_flx', 'rand_cmp', 'done_flx', 'done_cmp', 'missing_note', 'blinding_result', 'age_range', 'min_severity', 'baseline_severity', 'percent_women', 'ethnicity', 'country', 'response_definition', 'clinical_importance']
R2 = ['randomisation', 'deviations', 'missing', 'measurement', 'selection']; RI = ['confounding', 'selection', 'classification', 'deviations', 'missing', 'measurement', 'reporting']
EFF = dict(better=S('lower; higher') | {''}, kind=S('endpoint; change') | {''}, analysis=S('ITT-LOCF; ITT-other; completers; unclear'), verdict=S('fluoxetine better; leans to fluoxetine; no clear difference; leans to comparator; comparator better; no usable numbers'))
RCT = {'rct placebo', 'rct active', 'rct add-on', 'rct relapse', 'rct other'}; REV = {'meta-analysis', 'network meta-analysis', 'systematic review'}; OBS = {'cohort', 'case-control', 'cross-sectional', 'open trial', 'case series'}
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
    job = known[d]['job']; p['job'] = job; new = job == 'NEW'
    def en(o, spec, where):
        for k, v in spec.items():
            if o.get(k) not in v: e.append(f'{where}.{k} = {o.get(k)!r}, allowed: ' + (' / '.join(sorted(v)) if len(v) < 25 else 'see PROTOCOL.md'))
    if c.get('source') not in CORE['source']: return [f'core.source = {c.get("source")!r}'], w
    if c['source'] in ('wrong file', 'unreadable'): return ([] if c.get('bottom_line') else ['say in core.bottom_line what the file is']), w
    if c.get('about_fluoxetine') == 'no': return ([] if c.get('design') in DES and c.get('bottom_line') else ['core.design and core.bottom_line are needed']), w
    en(c, CORE, 'core'); cond = c.get('condition', '')
    if cond not in COND and not str(cond).startswith('other:'): e.append(f'core.condition = {cond!r}')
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
        for a in ('flx', 'cmp'):
            r, o = num(t.get('rand_' + a)), num(t.get('done_' + a))
            if r is not None and o is not None and o > r: e.append(f'trial: more completed than randomised ({a})')
    if q.get('tool') == 'RoB2':
        en(q, {k: S('low; some; high') for k in R2}, 'quality'); y = q.get('why') or {}
        for k in R2:
            if q.get(k) in ('some', 'high') and not y.get(k): e.append(f'quality.why.{k} is missing')
        if q.get('randomisation') == 'low' and t and not (t.get('sequence') == t.get('concealment') == 'adequate'): e.append('randomisation "low" needs sequence and concealment both adequate')
        if q.get('selection') == 'low' and t.get('registered') not in ('before start',) and 'protocol' not in json.dumps(y).lower(): e.append('selection "low" needs registration before the start, or quality.why.selection naming the dated protocol')
        r = [num(t.get(k)) for k in ('rand_flx', 'rand_cmp', 'done_flx', 'done_cmp')]
        if None not in r and r[0] + r[1] and q.get('missing') == 'low' and 1 - (r[2] + r[3])/(r[0] + r[1]) > .2 and not y.get('missing'): e.append('over 20% lost and missing = "low": give the reason in quality.why.missing')
    if q.get('tool') == 'ROBINS-I':
        en(q, {k: S('low; moderate; serious; critical; no information') for k in RI} | dict(adjusted_for_illness=S('yes; no; partly; not applicable')), 'quality')
    if q.get('tool') == 'AMSTAR2':
        i = q.get('items') or {}
        if set(i) != {str(k) for k in range(1, 17)} or not set(i.values()) <= {'Y', 'PY', 'N', 'NA'}: e.append('quality.items needs "1" to "16" with Y / PY / N / NA')
    if q.get('tool') == 'case': en(q, dict(dechallenge=S('positive; negative; not done or not stated'), rechallenge=S('positive; negative; not done or not stated'), causality=S('probable; possible; unlikely')), 'quality')
    need = new or 'need=efficacy' in job
    if des in RCT - {'rct other'} and need and c['source'] == 'full text' and not p.get('efficacy') and not c.get('no_efficacy'): e.append('no efficacy rows: add them, or say why in core.no_efficacy')
    for j, x in enumerate(p.get('efficacy') or []):
        en(x, EFF, f'efficacy[{j}]')
        if not x.get('comparator'): e.append(f'efficacy[{j}].comparator is empty')
        for a in ('flx', 'cmp'):
            o, n = num(x.get('resp_' + a)), num(x.get('resp_n_' + a))
            if o is not None and n is not None and (o > n or o != int(o)): e.append(f'efficacy[{j}]: responders {a} {o:g}/{n:g}')
            s = num(x.get('sd_' + a))
            if s is not None and s <= 0: e.append(f'efficacy[{j}]: sd_{a} <= 0')
        a, b, s, u = num(x.get('mean_flx')), num(x.get('mean_cmp')), num(x.get('sd_flx')), num(x.get('sd_cmp'))
        if None not in (a, b, s, u) and abs(a - b)/((s*s + u*u)/2)**.5 > 1.5: w.append(f'efficacy[{j}]: effect above 1.5 SD. Is the printed SD a standard error?')
        if x.get('better') == '' and a is not None: e.append(f'efficacy[{j}].better is empty')
    for j, x in enumerate(p.get('harms') or []):
        if x.get('term') not in TERM and not str(x.get('term')).startswith('other:'): e.append(f'harms[{j}].term = {x.get("term")!r}')
        if x.get('population') not in S('adults; youth; elderly; pregnancy; physical illness'): e.append(f'harms[{j}].population = {x.get("population")!r}')
        v = [num(x.get(k)) for k in ('events_flx', 'n_flx', 'events_cmp', 'n_cmp')]
        if None in v: e.append(f'harms[{j}] ({x.get("term")}): all four counts are needed')
        elif v[0] > v[1] or v[2] > v[3]: e.append(f'harms[{j}] ({x.get("term")}): more events than people')
    for j, x in enumerate(p.get('facts') or []):
        en(x, dict(direction=S('for fluoxetine; against fluoxetine; neutral'), certainty=S('high; moderate; low; very low'), topic=TOPIC), f'facts[{j}]')
    for j, x in enumerate(p.get('life') or []):
        en(x, dict(result=S('fluoxetine better; no significant difference; comparator better; measured, not reported')), f'life[{j}]')
    if q.get('tool') in ('RoB2', 'ROBINS-I', 'AMSTAR2') and not e: q['overall'] = overall(q)
    if new and (q.get('tool'), q.get('overall')) != ('AMSTAR2', 'high') and q.get('overall') in ('high', 'critical', 'critically low') and c.get('validity') == 'reliable': e.append(f'validity "reliable" does not fit quality {q["overall"]}')
    return e, w
if __name__ == '__main__':
    cmd, *a = sys.argv[1:]
    if cmd in ('todo', 'show'):      # weekly usage brake, see usage.py
        try: import usage; u = usage.latest()
        except Exception: u = None
        if u and u[1] >= usage.READ and u[3] > __import__('time').time(): sys.exit(f'STOP: the weekly usage limit set by the owner is reached ({u[1]:.0%}). Save the papers you have already read, read no more, and return your summary now with the true number saved.')
    if cmd == 'todo':
        L = [r for r in batch(a[0]) if not (H / 'data' / (key(r['folder']) + '.json')).exists()]; print(len(L), 'of', len(batch(a[0])), 'left')
        for r in L: print(r['folder'], '|', r['job'], '|', r['year'], '|', r['type'], '|', r['chars'], 'chars |', r['title'])
    elif cmd == 'show':
        t = text(a[0]); k = int(a[1]) if len(a) > 1 else 1; n = max(1, -(-len(t)//PART)); print(f'--- part {k} of {n} ({len(t)} characters)'); print(t[(k-1)*PART:k*PART])
    elif cmd == 'find':
        b, w, m = [int(x) for x in a[2:]] + [250, 300, 5][len(a) - 2:]; t = re.sub(r'\s+', ' ', re.sub(r'-\n(?=[a-z])', '', text(a[0]))); h = list(re.finditer(a[1], t, re.I)); print(len(h), 'hits')
        for x in h[:m]: print('  •', t[max(0, x.start()-b):x.end()+w], '\n')
    elif cmd == 'page':
        import pymupdf; d = T / 'papers' / a[0]; f = sorted(d.glob('*.pdf'), key=lambda f: (f.stem != d.name, f.name))
        if not f: sys.exit('no PDF, only XML: the text is exact')
        q = pymupdf.open(f[0]); q[int(a[1])-1].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(a[2]); print(a[2], 'of', len(q), 'pages')
    elif cmd == 'known':      # trials and papers already on record, to spot second reports of the same patients
        import csv; csv.field_size_limit(10**8); n = 0
        for r in csv.DictReader(open(T / 'results/efficacy/trials.csv')):
            l = f"round 1 trial | {r['trial']} | {r['condition']} | {r['population'][:90]} | n {r['n_flx']} v {r['n_pbo']} | {r['dose_mg']} mg, {r['weeks']} wk | {r['paper']}"
            if re.search(a[0], l, re.I): print(l); n += 1
        for r in csv.DictReader(open(T / 'results/all_papers/all_papers.csv')):
            l = f"round 1 paper | {r['kind']} | {r['title'][:110]} | {r['year']} | {r['people'][:120]} | {r['paper']}"
            if r['kind'].startswith(('RCT', 'open', 'cohort')) and re.search(a[0], l, re.I): print(l); n += 1
            if n > 40: print('... more: narrow the pattern'); break
        for f in glob.glob(str(H / 'data/*.json')):
            c = json.load(open(f)).get('core', {}); l = f"round 2 | {c.get('trial_name')} | {c.get('condition')} | {c.get('population')} | n {c.get('n')} | {c.get('design')} | {pathlib.Path(f).stem}"
            if n <= 60 and re.search(a[0], l, re.I): print(l); n += 1
    elif cmd == 'save':
        (H / 'data').mkdir(exist_ok=True); known = {r['folder']: r for r in batch(a[0])}; P = json.load(open(a[1])); P = P if isinstance(P, list) else [P]; ok = 0
        for p in P:
            e, w = check(p, known); d = p.get('paper', '?')
            for x in w: print('  look again:', d, x)
            if e: print('NOT SAVED', d, *['\n    ' + x for x in e]); continue
            p['batch'] = a[0]; f = H / 'data' / (key(d) + '.json'); g = f.with_suffix('.tmp'); g.write_text(json.dumps(p, ensure_ascii=False, indent=1)); g.replace(f); ok += 1
        print(ok, 'of', len(P), 'saved;', sum(not (H / 'data' / (key(r)) ).with_name(key(r) + '.json').exists() for r in known), 'left in the batch')
