"""Builds the website in docs/. Run: .venv/bin/python site/build.py
One folder per medicine (prozac/, clonazepam/, risperidone/), each with its words in pages/*.html and conditions.py and its numbers filled in by its build.py. common.py and layout.html are shared.
To add a medicine: copy the folder that is closest, point its build.py at the new results, and add it to MEDICINES below. The menu, the front page and the footer pick it up; write its card in home.html."""
import hashlib, json, re, shutil
from common import OUT, S, e, key, num, write
import prozac.build, clonazepam.build, risperidone.build
MEDICINES = [prozac.build.SITE, clonazepam.build.SITE, risperidone.build.SITE]

for p in OUT.iterdir():
    if p.name != '.nojekyll': shutil.rmtree(p) if p.is_dir() else p.unlink()
for m in MEDICINES:
    for file, page in m.pages.items(): write(MEDICINES, m, file, page, m.values)
    (OUT/m.slug/'data/analysis').mkdir(parents=True)
    for i, s in enumerate(m.analyses): (OUT/m.slug/f'data/analysis/{i}.json').write_text(json.dumps(s, ensure_ascii=False, separators=(',', ':')))
    (OUT/m.slug/'data/papers.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in m.rows) + '\n]\n')
t = (S/'home.html').read_text(); h = re.match(r'<!--\s*title: (.*?)\n\s*desc: (.*?)\s*-->\n', t, re.S)
write(MEDICINES, None, 'index.html', (h[1], h[2], '', t[h.end():]), {f'{m.slug}_{k}': v for m in MEDICINES for k, v in m.values.items()} | dict(years_key=key()))
for f in ('site.css', 'site.js', 'papers.js', 'paper.js', 'vercel.json'): shutil.copy(S/f, OUT/f)
# the address of each shared file changes with its content, so that a browser never shows a new page with an old chart script or style
ver = {f: hashlib.sha1((S/f).read_bytes()).hexdigest()[:8] for f in ('site.css', 'site.js', 'papers.js', 'paper.js')}
for p in OUT.rglob('*.html'): p.write_text(re.sub(r'((?:href|src)="(?:\.\./)*)(site\.css|site\.js|papers\.js|paper\.js)"', lambda m: f'{m[1]}{m[2]}?v={ver[m[2]]}"', p.read_text()))

# Until December 2026 the Prozac pages stood at the top of the site. The old addresses lead to the new ones.
for file in MEDICINES[0].pages:
    if file in ('index.html', 'report.html'): continue   # the report page came later
    to = '../'*file.count('/') + 'prozac/' + file; p = OUT/file; p.parent.mkdir(exist_ok=True)
    p.write_text(f'<!DOCTYPE html>\n<html lang="en"><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="https://metascience.vercel.app/prozac/{file}"><script>location.replace("{to}"+location.hash)</script><meta http-equiv="refresh" content="1;url={to}"><p>This page has moved: <a href="{to}">{to.lstrip("./")}</a></p></html>\n')
print({m.slug: len(m.pages) for m in MEDICINES}, 'pages')
