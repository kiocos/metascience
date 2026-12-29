"""make_batches.py: topic batches for round 2 -> work/batch_<name>.txt and work/batches.json. N = new, O = second pass on round 1, A = abstracts only, L = low priority (case reports, letters, other)"""
import collections, json, pathlib, re, pandas as pd
H = pathlib.Path(__file__).resolve().parent; rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
TOP = [('stroke', 'stroke|cerebr|ischemi|ischaemi|motor recovery'), ('pmdd', 'premenstr|menstr|luteal'), ('eating', 'bulimi|anorex|binge|eating dis'), ('ocd', 'obsess|ocd|dysmorph|trichotil|tourette|skin pick'), ('anx', 'anxi|panic|phobi|ptsd|post-?traumatic|hypochond|trauma'), ('youth', 'child|adolesc|pediatric|paediatric|youth|juvenile|autis'),
       ('old', 'elder|geriatr|late-life|older|dementia|alzheimer'), ('preg', 'pregnan|postpart|lactat|breast|neonat|prenatal|fetal|infant|mother'), ('bip', 'bipolar|mania|manic|schizo|psychot|psychos'), ('addict', 'alcohol|cocaine|smok|nicotine|opio|heroin|cannabis|marijuana|substance'), ('weight', 'weight|obes|diabet|glyc|lipid|cholest|appetite'),
       ('sexual', 'sexual|ejacul|orgasm|erect'), ('suicide', 'suicid|self-harm|violen|aggress'), ('med', 'cancer|hiv|pain|fibromyal|migraine|headache|heart|cardi|dialys|parkinson|sclerosis|syncope|fatigue|epilep'), ('pharm', 'pharmacokin|plasma|interaction|metaboli|cyp|steady'), ('bio', 'sleep|eeg|imaging|receptor|cortisol|platelet|bdnf|genetic|polymorph|serum'),
       ('combo', 'augment|combin|adding|adjunct|resistant|refractory|olanzapine')]
top = lambda t: next((n for n, p in TOP if re.search(p, t.lower())), 'dep')
CUT = 90000; out = {}
def pack(d, pre, cap, most):
    d = d.assign(top=d.title.map(top), c=d.chars.astype(int).clip(upper=CUT)).sort_values(['top', 'year', 'folder']); cur, size, last, k = [], 0, None, collections.Counter()
    def flush():
        if not cur: return
        t = collections.Counter(r.top for r in cur).most_common(1)[0][0]; k[t] += 1; n = f'{pre}_{t}{k[t]}'; out[n] = len(cur)
        (H/'work'/f'batch_{n}.txt').write_text(''.join('\t'.join((r.folder, r.job, r.year, r.type, r.chars, r.title.replace('\t', ' '))) + '\n' for r in cur))
    for r in d.itertuples():
        if cur and (size + r.c > cap or len(cur) >= most): flush(); cur, size = [], 0
        cur.append(r); size += r.c
    flush()
for f in (H/'work').glob('batch_*.txt'): f.unlink()
N = rd(H/'index.csv'); N = N[N.chars.astype(int) > 300].assign(job='NEW'); print('no text:', rd(H/'index.csv').query('chars.astype("int") <= 300').folder.tolist())
O = rd(H/'index_old.csv'); O = O[O.chars.astype(int) > 300]; T = rd(H/'../efficacy/trials.csv'); A = rd(H/'../all_papers/all_papers.csv').set_index('paper'); low = {p.lower(): p for p in A.index}
O['kind'] = [A.kind.get(low.get(f.lower(), ''), '?') for f in O.folder]; done = set(T[T.eligible.eq('yes')].paper.str.lower()); O['job'] = ['OLD need=efficacy' if k.startswith('RCT') and f.lower() not in done else 'OLD' for f, k in zip(O.folder, O.kind)]; O['type'] = O.kind
P = N.priority; ty = N.type
pack(N[P.isin(['1'])], 'N1', 420000, 14); pack(N[P.isin(['3', '6']) & ty.str.contains('trial')], 'N3', 450000, 14); pack(N[P.isin(['2', '4']) | ty.str.startswith('review')], 'N4', 480000, 10); pack(N[P.eq('5')], 'N5', 450000, 15)
rev = O.kind.str.contains('meta|review'); pack(O[O.kind.str.startswith('RCT')], 'O1', 450000, 15); pack(O[rev], 'O2', 500000, 12); pack(O[~rev & ~O.kind.str.startswith('RCT')], 'O3', 500000, 18)
B = rd(H/'index_abs.csv'); B = B[(B.chars.astype(int) > 200) & (B.job.eq('NEW') | B.type.str.startswith('RCT'))]; B['job'] = B.job.replace('OLD', 'OLD need=efficacy'); pack(B, 'A', 10**9, 45)
Q = N[P.eq('7')]; c = Q.type.eq('case report') | Q.type.eq('letter'); pack(Q[c], 'L1', 420000, 30); pack(Q[~c], 'L2', 480000, 16)
json.dump(out, open(H/'work/batches.json', 'w'), indent=0); g = collections.defaultdict(lambda: [0, 0])
for n, k in out.items(): g[n.split('_')[0]][0] += 1; g[n.split('_')[0]][1] += k
print({k: tuple(v) for k, v in g.items()}, len(out), sum(out.values())); print(O.job.value_counts().to_dict(), O.kind.value_counts().to_dict())
