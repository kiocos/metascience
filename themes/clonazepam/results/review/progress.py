"""progress.py: saved counts per batch."""
import glob, os
done={os.path.basename(f)[:-5] for f in glob.glob('data/*.json')}
tot=done_tot=0; inc=[]
for b in sorted(glob.glob('work/batch_*.txt')):
    folders=[l.split('\t')[0] for l in open(b)]
    dd=sum(f in done for f in folders); tot+=len(folders); done_tot+=dd
    if dd<len(folders): inc.append((os.path.basename(b)[6:-4],dd,len(folders)))
print(f'{done_tot}/{tot} saved; incomplete batches:', ', '.join(f'{b} {d}/{n}' for b,d,n in inc) or 'none')
