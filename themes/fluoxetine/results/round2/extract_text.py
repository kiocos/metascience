"""extract_text.py: plain text of every newly added paper (missing/fetch_status.csv, file on disk) -> text/<folder>.txt with [[pN]] page marks, and index.csv.
XML first, then the PDF text layer, then OCR (tesseract) when the text layer is empty. Also checks that the file is the right article by its title. Resumable."""
import csv, html, os, pathlib, re, subprocess, sys, tempfile, unicodedata
from concurrent.futures import ProcessPoolExecutor
T = pathlib.Path(__file__).resolve().parents[2]; H = T / 'results/round2'
def words(s):
    s = unicodedata.normalize('NFKD', html.unescape(s or '')).lower(); s = ''.join(c for c in s if not unicodedata.combining(c))
    return [w for w in re.findall(r'[a-z0-9]{4,}', s) if w not in {'with', 'from', 'that', 'this', 'were', 'have', 'been', 'than', 'they', 'their', 'using', 'after'}]
def folder(r):
    c = ([r['DOI'].lower().replace('/', '--').replace(':', '~')] if r['DOI'] else []) + ['pmid-' + r['pmid']]
    if r['file']: c.insert(0, pathlib.Path(r['file']).parent.name)
    for d in c:
        if d and (T / 'papers' / d).is_dir(): return d
    return ''
def xml(f):
    s = f.read_text(errors='ignore'); s = re.sub(r'(?s)<(ref-list|back)\b.*?</\1>', ' ', s); s = re.sub(r'</(td|th)>', ' | ', s); s = re.sub(r'</(p|tr|title|sec|caption|abstract)>', '\n', s)
    return re.sub(r'[ \t]+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s)))
def one(r):
    import pymupdf; pymupdf.TOOLS.mupdf_display_errors(False)
    d = r['folder']; out = H / 'text' / (d[:180] + '.txt'); how = pages = ''
    if out.exists() and out.stat().st_size > 300: t = out.read_text(); m = re.match(r'\[\[how=(\S+) pages=(\d*)\]\]', t); how, pages = m.groups()
    else:
        t = ''; fs = sorted((T / 'papers' / d).iterdir())
        X = [f for f in fs if f.suffix == '.xml']; P = [f for f in fs if f.suffix == '.pdf']; P.sort(key=lambda f: (f.stem != d, f.name))
        if X: t = xml(X[0]); how = 'xml'
        if len(t) < 4000 and P:
            try:
                q = pymupdf.open(P[0]); pages = str(len(q)); u = '\n'.join(f'[[p{i+1}]] ' + p.get_text() for i, p in enumerate(q))
                good = len(re.findall(r'\b(the|and|of|with|der|und|de|la|en)\b', u.lower()))
                if len(u) > max(len(t), 600*min(len(q), 3)) and good > 15*min(len(q), 3): t, how = u, 'pdf'
                elif len(t) < 1500:
                    o = []
                    with tempfile.TemporaryDirectory() as td:
                        for i, p in enumerate(q):
                            if i >= 25: break
                            g = f'{td}/p.png'; p.get_pixmap(dpi=200, colorspace=pymupdf.csGRAY).save(g)
                            o.append(f'[[p{i+1}]] ' + subprocess.run(['tesseract', g, '-', '-l', 'eng', '--psm', '1'], capture_output=True, text=True, env=os.environ | {'OMP_THREAD_LIMIT': '1'}, timeout=240).stdout)
                    t, how = '\n'.join(o), 'ocr'
            except Exception as e: how = 'error:' + type(e).__name__
        t = re.sub(r'\n\s*\n+', '\n', t)
        if len(t) > 300: out.write_text(f'[[how={how} pages={pages}]]\n' + t)
    w = set(words(r['title'])); head = set(words(t[:9000])); hit = len(w & head)/max(1, len(w))
    return dict(folder=d, pmid=r['pmid'], doi=r['DOI'], title=r['title'], year=r['year'], journal=r['journal'], priority=r['priority'], type=r['type'], citations=r['citations'], result=r['result'], how=how, pages=pages, chars=len(t), title_match=round(hit, 2))
if __name__ == '__main__':
    R = list(csv.DictReader(open(T / 'missing/fetch_status.csv', encoding='utf-8-sig'))); todo = []; seen = set()
    for r in R:
        r['folder'] = folder(r)
        if r['folder'] and r['folder'] not in seen: seen.add(r['folder']); todo.append(r)
    print(len(R), 'rows,', len(todo), 'with a folder', flush=True); out = []
    with ProcessPoolExecutor(4) as ex:
        for i, x in enumerate(ex.map(one, todo, chunksize=4), 1):
            out.append(x)
            if i % 200 == 0: print(i, flush=True)
    with open(H / 'index.csv', 'w', newline='') as f: w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
    print('done')
