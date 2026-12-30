"""extract_text.py: plain text of every ticked paper in papers.csv -> text/<folder>.txt with [[pN]] page marks, and index.csv.
XML first, then the PDF text layer, then OCR (tesseract) when the text layer is empty. Also checks that the file is the right article by its title. Resumable."""
import csv, html, os, pathlib, re, subprocess, sys, tempfile, unicodedata
from concurrent.futures import ProcessPoolExecutor
T = pathlib.Path(__file__).resolve().parents[2]; H = T / 'results/review'
def words(s):
    s = unicodedata.normalize('NFKD', html.unescape(s or '')).lower(); s = ''.join(c for c in s if not unicodedata.combining(c))
    return [w for w in re.findall(r'[a-z0-9]{4,}', s) if w not in {'with', 'from', 'that', 'this', 'were', 'have', 'been', 'than', 'they', 'their', 'using', 'after'}]
def folder(r):
    n = re.sub(r'[^a-z0-9]', '', html.unescape(r['title']).lower())
    i = r['DOI'] or ('pmid-' + str(int(float(r['pmid']))) if r['pmid'].strip() else 'title-' + n[:50])
    return i.lower().replace('/', '--').replace(':', '~')
def xml(f):
    raw = f.read_text(errors='ignore'); strip = lambda s: re.sub(r'[ \t]+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'</(p|tr|title|sec|caption|abstract)>', '\n', re.sub(r'</(td|th)>', ' | ', s)))))
    body = re.sub(r'(?s)<(ref-list|back)\b.*?</\1>', ' ', raw); t = strip(body); more = []
    for w in re.findall(r'(?s)<table-wrap\b.*?</table-wrap>', raw):      # tables kept outside the body (author manuscripts, Cochrane)
        if w not in body: more.append(strip(w) if re.search(r'<td\b', w) else strip(w) + '\n[this table is only an image in the XML: use page if there is a PDF]')
    return t + ('\nAppendix: tables stored apart from the text\n' + '\n'.join(more) if more else '')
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
                            if i >= 30: break
                            g = f'{td}/p.png'; p.get_pixmap(dpi=200, colorspace=pymupdf.csGRAY).save(g)
                            o.append(f'[[p{i+1}]] ' + subprocess.run(['tesseract', g, '-', '-l', 'eng', '--psm', '1'], capture_output=True, text=True, env=os.environ | {'OMP_THREAD_LIMIT': '1'}, timeout=240).stdout)
                    t, how = '\n'.join(o), 'ocr'
            except Exception as e: how = 'error:' + type(e).__name__
        t = re.sub(r'\n\s*\n+', '\n', t)
        if len(t) > 300: out.write_text(f'[[how={how} pages={pages}]]\n' + t)
    w = set(words(r['title'])); head = set(words(t[:9000])); hit = len(w & head)/max(1, len(w))
    return dict(folder=d, pmid=r['pmid'], doi=r['DOI'], title=r['title'], year=r['year'], group=r['group'], priority=r['priority'], relevance=r['relevance'], type=r['type'], citations=r['citations'], hits=len(re.findall(r'clona[zs]e|rivotril|klonopin|rivatril|clonex|\bCZP\b|\bCNZ\b|\bCLZ\b|\bCLO\b|Ro ?5-4023', t, re.I)), hits_head=len(re.findall(r'clona[zs]e|rivotril|klonopin', t[:6000], re.I)), how=how, pages=pages, chars=len(t), title_match=round(hit, 2))
if __name__ == '__main__':
    R = [r for r in csv.DictReader(open(T / 'papers.csv', encoding='utf-8-sig')) if r['downloaded'] == '✓']; out = []
    for r in R: r['folder'] = folder(r)
    print(len(R), 'ticked; no folder:', [r['DOI'] or r['title'] for r in R if not (T / 'papers' / r['folder']).is_dir()], '; repeated:', len(R) - len({r['folder'] for r in R}), flush=True)
    R = [r for r in R if (T / 'papers' / r['folder']).is_dir()]
    with ProcessPoolExecutor(6) as ex:
        for i, x in enumerate(ex.map(one, R, chunksize=4), 1):
            out.append(x)
            if i % 200 == 0: print(i, flush=True)
    with open(H / 'index.csv', 'w', newline='') as f: w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
    print('done')
