"""cost.py: tokens of the reader agents of this session, per batch and model, as rough dollars; about 66 of them were 1% of the week in the Prozac run."""
import glob, json, os, re, sys, collections
S = next((a for a in sys.argv[1:] if a != '-v'), 'bd9888af'); D = os.path.expanduser('~/.claude/projects/-Users-kio-metascience'); PR = {'opus': (5, 10, .5, 25), 'sonnet': (3, 6, .3, 15), 'haiku': (1, 2, .1, 5)}
tot = collections.Counter(); out = []; done = set()
for f in glob.glob(f'{D}/{S}*/**/*.jsonl', recursive=True) + glob.glob(f'{D}/{S}*.jsonl'):
    seen = {}; b = ''
    for l in open(f, errors='ignore'):
        if not b and (m := re.search(r'Your batch is (\w+)', l)): b = m[1]
        if '"usage"' in l:
            try: m = json.loads(l)['message']; assert m['id'] not in done; seen[m['id']] = (m['model'], m['usage'])
            except Exception: pass
    done |= set(seen); c = 0; t = [0]*4; mod = set()
    for mo, u in seen.values():
        p = next((v for k, v in PR.items() if k in mo), (0,)*4); x = [u.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')]; t = [i+j for i, j in zip(t, x)]; c += sum(i*j for i, j in zip(p, x))/1e6; mod.add(mo.replace('claude-', ''))
    main = '/subagents/' not in f; tot['main' if main else (b[:1] or 'other')] += c; out.append((b or ('main' if main else os.path.basename(f)[:14]), len(seen), [round(i/1e3) for i in t], round(c, 2), '+'.join(sorted(mod))))
for o in sorted(out, key=lambda o: str(o[0])) if '-v' in sys.argv or len(out) < 12 else []: print(*o)
print(dict((k, round(v, 1)) for k, v in tot.items()), 'sum', round(sum(tot.values())), '=', round(sum(tot.values())/66, 1), '% of the week')
