"""Shared by every medicine: number formats, small drawings and the page writer."""
import html, json, pathlib, re, subprocess, pandas as pd
from markdown_it import MarkdownIt
S = pathlib.Path(__file__).resolve().parent; ROOT = S.parent; OUT = ROOT/'docs'; URL = 'https://kiocos.github.io/metascience/'
rd = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False, encoding='utf-8-sig')
e = html.escape; f2 = lambda v: f'{float(v):.2f}'.replace('-', '−').replace('−0.00', '0.00'); num = lambda n: f'{int(round(float(n))):,}'
COL = ['gain', 'warn', 'mid', 'unknown', 'harm']; WORD = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
RATE = ['reliable', 'usable with limits', 'not reliable', 'not evidence on patients']
def link(doi, pmid): return f'https://doi.org/{doi}' if doi else f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/' if pmid else ''
TYPE = {'rct placebo': 'Placebo trial', 'rct active': 'Trial against another treatment', 'rct add-on': 'Add-on trial', 'rct relapse': 'Relapse trial', 'rct other': 'Other randomised trial', 'secondary report': 'Further report of a trial', 'open trial': 'Trial without a comparison group',
 'cohort': 'Observational study', 'case-control': 'Observational study', 'cross-sectional': 'Observational study', 'case report': 'Case report', 'case series': 'Case report', 'meta-analysis': 'Review with pooled results', 'network meta-analysis': 'Review with pooled results', 'systematic review': 'Systematic review',
 'narrative review': 'General review', 'pharmacology': 'Drug levels and pharmacology', 'laboratory': 'Laboratory study', 'letter or comment': 'Letter or comment', 'other': 'Other', '': 'Other',
 'RCT placebo': 'Placebo trial', 'RCT active comparator': 'Trial against another treatment', 'RCT add-on': 'Add-on trial', 'cohort or case-control': 'Observational study', 'case reports': 'Case report', 'laboratory or environment': 'Laboratory study'}

# ---------- small drawing helpers ----------
def track(lo, hi, x, l, u, size=10, d=0, zero=0.0):
    X = lambda v: (min(max(v, lo), hi) - lo)/(hi - lo)*100
    cut = ('<i class="cutl"></i>' if l < lo else '') + ('<i class="cutr"></i>' if u > hi else '')
    return f'<span class="trk" style="--z:{X(zero):.2f}%;--d:{d}ms"><i class="zero" style="left:{X(zero):.2f}%"></i><i class="bar" style="left:{X(l):.2f}%;width:{X(u)-X(l):.2f}%"></i><i class="pt" style="left:{X(x):.2f}%;--s:{size:.0f}px"></i>{cut}</span>'
def axis(lo, hi, marks): return '<span class="ax">' + ''.join(f'<span style="left:{(v-lo)/(hi-lo)*100:.2f}%">{t}<br>{f2(v) if v else 0}</span>' for v, t in marks) + '</span>'
def table(head, body, right=()):
    h = ''.join(f'<th{" class=n" if i in right else ""}>{t}</th>' for i, t in enumerate(head))
    return f'<table class="tbl"><thead><tr>{h}</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td{" class=n" if i in right else ""}{f" data-l={chr(34)}{e(re.sub("<[^>]+>", "", head[i]))}{chr(34)}" if i else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in body) + '</tbody></table>'
def stack(rows, cols):
    s = ''
    for name, sub, vals in rows:
        t = sum(vals); s += f'<div class="r"><span>{name}<small>{sub}</small></span><span class="bx" role="img" aria-label="{", ".join(f"{num(v)} {c[0].lower()}" for v, c in zip(vals, cols))}">' + ''.join(f'<i style="flex:{v};background:{c[1]}" title="{c[0]}: {num(v)}">{num(v) if v/t > .07 else ""}</i>' for v, c in zip(vals, cols) if v) + '</span></div>'
    return '<div class="lg top">' + ''.join(f'<span><i class="sw" style="background:{c[1]}"></i>{c[0]}</span>' for c in cols) + f'</div><div class="stk">{s}</div>'

def key(n=None): return '<div class="lg">' + ''.join(f'<span><i class="sw c{j}"></i>{t}{f" {num(n[j])}" if n else ""}</span>' for j, t in enumerate(['Reliable', 'Usable, with limits', 'Not reliable', 'Not evidence on patients'])) + '</div>'
def years(papers, small=False):
    """Core papers by year of publication, one dot each, coloured by rating (the style sheet turns the lines into dots). `papers`: (year, rating 0-3). The small ones share one time axis and one dot size, so they can stand side by side."""
    by = {}
    for y, r in papers: by.setdefault(y, []).append(r)
    a, b = (1973, 2027) if small else (min(by), max(by)); top = max(map(len, by.values())); w = 3 if small or top > 60 else 2; pitch = w + .7   # w dots side by side in each year
    H = -(-top//w); W = (b - a + 1)*pitch - .7; paths = ['']*4
    for y, rs in by.items():
        rs.sort()
        for c in range(w):   # each column of a year is one line per rating; its dashes are the dots. The small ones are too fine for dots and stay solid
            col = rs[c::w]
            for j in set(col): paths[j] += f'M{(y-a)*pitch + c + .5:.1f} {H - col.index(j) - (0 if small else .5):g}v-{col.count(j) - (0 if small else .99):g}'
    svg = f'<svg viewBox="0 0 {W:.1f} {H}"{'' if small else ' class="dots"'} role="img" aria-label="{num(len(papers))} papers by year of publication, {min(by)} to {max(by)}. The most in one year is {top}.">' + ''.join(f'<path d="{p}" stroke="var(--{k})"/>' for p, k in zip(paths, ('gain', 'warn', 'harm', 'other')) if p) + '</svg>'
    ticks = '<div class="yr" aria-hidden="true">' + ''.join(f'<span style="left:{((y-a)*pitch + w/2)/W*100:.2f}%">{y}</span>' for y in range(1980, b, 20 if small else 10)) + '</div>'
    if small: return f'<div class="years">{svg}{ticks}</div>'
    n = [sum(r == j for _, r in papers) for j in range(4)]
    return f'<figure class="years">{svg}{ticks}<figcaption><p>The papers by year. Each dot is one paper, coloured by <a href="evidence.html#ratings">how far its main conclusion can be trusted</a>.</p>{key(n)}</figcaption></figure>'

# ---------- the full report ----------
MD = MarkdownIt('commonmark', {'html': False}).enable('table'); GIT = 'https://github.com/kiocos/metascience/blob/main/'
def report(path, folders):
    """REPORT.md as a page, word for word. File names in it link to GitHub if the file is published; `folders` are where to look for them."""
    t = path.read_text(); own = str(path.relative_to(ROOT)); pub = set(subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\n'))
    def code(m):
        hit = next((p for p in [m[1], *(f'{f}/{m[1]}' for f in folders)] if p in pub), None); return f'<a href="{GIT}{hit}"><code>{m[1]}</code></a>' if hit else m[0]
    def tab(m):
        cells = lambda x, k: [c.strip() for c in re.findall(rf'<{k}(?: [^>]*)?>(.*?)</{k}>', x, re.S)]
        return table(cells(m[0], 'th'), [cells(r, 'td') for r in re.findall(r'<tr>(.*?)</tr>', m[0].split('</thead>')[1], re.S)])
    h = re.sub(r'<table>.*?</table>', tab, MD.render(t), flags=re.S); h = re.sub(r'<code>([^<]+)</code>', code, h)
    h = h.replace('<ul>', '<ul class="pts">').replace('<h3>', '<h3 class="sub">'); top, *parts = re.split(r'<h2>(.*?)</h2>', h, flags=re.S)
    title = re.search(r'<h1>(.*?)</h1>', top)[1]; note = re.search(r'<blockquote>(.*?)</blockquote>', top, re.S)[1]; secs = [(re.sub(r'[^a-z0-9]+', '-', html.unescape(a).lower()).strip('-'), a, b) for a, b in zip(parts[::2], parts[1::2])]
    assert len({s for s, _, _ in secs}) == len(secs) and '<h1>' not in ''.join(parts)
    body = f'<header class="ph wrap"><h1>{title}</h1><p class="lead">The full report behind this site, word for word. It goes into more detail than the other pages, and uses more technical terms.</p><nav class="toc" aria-label="On this page">' + ''.join(f'<a href="#{s}">{a}</a>' for s, a, _ in secs) + '</nav></header>'
    body += f'<section class="wrap"><div class="infobox doc">{note}</div></section>' + ''.join(f'<section class="wrap sec txt doc" id="{s}"><h2>{a}</h2>{b}</section>' for s, a, b in secs)
    return ('Full report', html.unescape(re.sub('<[^>]+>', '', title)) + '.', 'report.html', body + f'<section class="wrap"><p class="note"><a href="{GIT}{own}">This report as a text file on GitHub</a></p></section>')

# ---------- pages ----------
class Medicine:
    """One medicine: its folder, its pages and the words around them. `bodies` holds pages made by code: file -> (title, description, active menu entry, html)."""
    def __init__(self, slug, name, sub, bodies, values, rows, nav, warning, about, icon='cap'):
        self.slug, self.name, self.sub, self.values, self.rows, self.nav, self.warning, self.about, self.icon = slug, name, sub, values, rows, nav, warning, about, icon
        core = [(int(r[1]), r[5]) for r in rows if r[9] == 0]; values |= dict(years=years(core), years_small=years(core, small=True)); self.pages = {}
        for f in sorted((S/slug/'pages').glob('*.html')):
            t = f.read_text(); m = re.match(r'<!--\s*title: (.*?)\n\s*desc: (.*?)\s*-->\n', t, re.S); self.pages[f.name] = (m[1], m[2], f.name, t[m.end():])
        self.pages |= bodies; self.title = self.pages['index.html'][0]

LAYOUT = (S/'layout.html').read_text(); SCRIPT = {'papers.html': ('papers.js',)}
def picker(meds, now, file, top):
    """The medicine menu. Choosing another medicine opens the same page there, or its first page if it has no such page."""
    to = lambda m: f'{top}{m.slug}/{file if file in m.pages else "index.html"}'
    items = ''.join(f'<li><a href="{to(m)}"{" aria-current=true" if m is now else ""}><i class="{m.icon}"></i><span><b>{e(m.name)}</b>{e(m.sub)}</span></a></li>' for m in meds)
    return f'<details class="pick"><summary aria-label="{f"Medicine: {e(now.name)}. Change" if now else "Choose a medicine"}">{e(now.name) if now else "this medicine"}</summary><ul>{items}<li><a href="{top}index.html"{"" if now else " aria-current=true"}>All medicines</a></li></ul></details>'
def fill(s, values):
    for k, v in values.items(): s = s.replace('{{' + k + '}}', v)
    return s
def titled(s):
    """List items that open with a short bold phrase get it as a heading: "<b>Common:</b> anxiety" -> "Common" above "Anxiety"."""
    return re.sub(r'<li><b>([^<]*?)([:.?])</b> ((?:<[^>]+>)*)([a-z]?)', lambda m: f'<li class="t"><b>{m[1]}{"?" if m[2] == "?" else ""}</b> {m[3]}{m[4].upper()}', s)
def write(meds, med, file, page, values):
    """med is None for the front page of the whole site"""
    title, desc, active, body = page; path = f'{med.slug}/{file}' if med else file
    up = '../'*file.count('/'); top = '../'*path.count('/'); li = lambda L: ''.join(f'<li><a href="{u}">{n}</a></li>' for u, n in L)
    nav = [(up + u, n, u == active) for u, n in med.nav] if med else []; allm = [(f'{top}{m.slug}/index.html', f'{e(m.name)} ({e(m.sub)})') for m in meds]
    foot = (f'<div><b>{e(med.name)}</b><ul class="two">{li([x[:2] for x in nav])}</ul></div>' if med else '') + f'<div><b>Medicines</b><ul>{li(allm)}</ul></div>'
    body = fill(body, values); body = body if file == 'report.html' else titled(body)
    s = fill(LAYOUT, dict(body=body, slug=med.slug if med else 'home-page', title=e(title if not med or file == 'index.html' else f'{title} | {med.title}'), desc=e(desc, quote=True), url=URL + path.replace('index.html', ''),
        about=e(med.about if med else desc, quote=True), pick=picker(meds, med, file, top), icon=med.icon if med else 'cap', foot=foot, warning=e(med.warning if med else 'Nobody should start, change or stop a medicine because of this site. Talk to the prescriber first.'),
        menu=f'<button class="burger" aria-expanded="false" aria-controls="links">Menu</button><nav class="links" id="links" aria-label="Pages">' + ''.join(f'<a href="{u}"{" aria-current=page" if on else ""}>{n}</a>' for u, n, on in nav) + '</nav>' if med else '',
        extra=''.join(f'<script src="{top}{x}"></script>' for x in SCRIPT.get(file, ()) if med), top=top))
    assert '{{' not in s, (path, re.findall(r'\{\{.*?\}\}', s)); p = OUT/path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)
