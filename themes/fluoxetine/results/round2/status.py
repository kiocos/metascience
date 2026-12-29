"""status.py: how far the round 2 reading has got, by group. N1/N3/N4/N5 new papers, A abstracts only, O1-O3 second pass on round 1, L1/L2 case reports and other."""
import collections, json, pathlib
H = pathlib.Path(__file__).resolve().parent; g = collections.defaultdict(lambda: [0, 0, 0, 0])
for f in sorted((H/'work').glob('batch_*.txt')):
    k = f.stem[6:].split('_')[0]; d = [l.split('\t')[0] for l in open(f) if l.strip()]; s = sum((H/'data'/(x[:180] + '.json')).exists() for x in d); g[k][0] += s; g[k][1] += len(d); g[k][2] += s == len(d); g[k][3] += 1
for k, v in sorted(g.items()): print(f'{k}: {v[0]} of {v[1]} papers, {v[2]} of {v[3]} batches complete')
print('total:', sum(v[0] for v in g.values()), 'of', sum(v[1] for v in g.values()))
