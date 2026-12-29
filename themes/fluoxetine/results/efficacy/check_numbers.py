"""check_numbers.py: does every mean, SD and verbatim quote copied into work/out_*.csv occur in the text of the paper? Lists the ones that do not."""
import glob, os, re, subprocess, sys, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H + '/../..')
D = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(H + '/work/out_?.csv'))], ignore_index=True)
def text(p):
    t = ''
    for f in (f'papers/{p}/markdown/body.md', f'papers/{p}/{p}.xml'):
        if os.path.exists(f): t += re.sub(r'<[^>]+>', ' ', open(f, errors='ignore').read())
    for f in glob.glob(f'papers/{p}/tables/printed/*') + glob.glob(f'papers/{p}/tables/blocks/*'):
        if os.path.isfile(f) and f.endswith(('.md', '.txt', '.csv', '.json')): t += open(f, errors='ignore').read()
    if os.path.exists(f'papers/{p}/{p}.pdf'):
        import pymupdf; pymupdf.TOOLS.mupdf_display_errors(False); t += ' '.join(q.get_text() for q in pymupdf.open(f'papers/{p}/{p}.pdf'))
    return t.replace('·', '.').replace('∙', '.').replace('−', '-').replace('–', '-').replace(',', '')
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower()); tot = bad = 0; cache = {}; qn = qb = 0
for r in D[D.eligible.ne('no')].itertuples():
    t = cache.setdefault(r.paper, text(r.paper)); miss = []
    src = ('printed', '') if r.sd_source == 'printed' else ()
    for k in ('mean_flx', 'mean_pbo') + (('sd_flx', 'sd_pbo') if r.sd_source == 'printed' else ()):
        v = getattr(r, k).lstrip('-')
        if not v: continue
        tot += 1
        forms = {v, v.rstrip('0').rstrip('.') if '.' in v else v, v + '0', v + '.0', v.lstrip('0')}
        if not any(re.search(r'(?<![\d.])' + re.escape(x) + r'(?!\d)', t) for x in forms if x): bad += 1; miss.append(f'{k}={v}')
    seg = max(re.findall(r'"([^"]{25,})"', r.quote) or [''], key=len); parts = [x for x in re.split(r'\.\.\.|…|\[[^\]]*\]|\|', seg) if len(norm(x)) > 20]
    if parts:
        qn += 1; ok = any(norm(x)[:40] in norm(t) for x in parts)
        if not ok: qb += 1; miss.append('QUOTE: ' + parts[0][:80])
    if miss: print(r.trial[:45], '|', r.sd_source, '|', '; '.join(miss))
print(tot, 'numbers,', bad, 'not found;', qn, 'quotes,', qb, 'not found')
