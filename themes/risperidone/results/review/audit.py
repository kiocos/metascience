"""audit.py: check all saved records against their batch and the save rules (read-only)."""
import glob, json, os, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
if str(H) not in sys.path: sys.path.insert(0, str(H))
import ris
missing = []; wrong = []; errors = []; warns = []; n = 0
for b in sorted(glob.glob(str(H/'work/batch_*.txt'))):
    name = os.path.basename(b)[6:-4]; known = {r['folder']: r for r in ris.batch(name)}
    for d, r in known.items():
        f = H/'data'/(ris.key(d)+'.json')
        if not f.exists(): missing.append((name, d)); continue
        p = json.load(open(f)); n += 1
        if p.get('paper') != d: wrong.append((f.name, d, p.get('paper')))
        e, w = ris.check(p, known)
        if e: errors.append((d, e)); 
        if w: warns.append((d, w))
print('saved', n, 'missing', len(missing), 'wrong paper key', len(wrong), 'records with errors', len(errors), 'warnings', len(warns))
for x in missing[:20]: print('MISSING', x)
for x in wrong[:10]: print('WRONG', x)
for d, e in errors[:30]: print('ERROR', d, e)
for d, w in warns[:10]: print('WARN', d, w)
