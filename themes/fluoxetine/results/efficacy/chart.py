"""chart.py: forest chart of fluoxetine v placebo per condition -> chart.html. Run analyse.py and cipriani_fluoxetine.py first."""
import os, sys, html, json, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from pool import *
P = pd.read_csv(H + '/pooled.csv').set_index('condition')
d = pd.read_csv(H + '/cipriani_fluoxetine.csv').dropna(subset=['f_mean', 'p_mean'])
m = meta(*zip(*[smd(r.p_mean, r.p_sd, r.p_neff, r.f_mean, r.f_sd, r.f_neff) for r in d.itertuples()]))
row = lambda name, c: (name, int(P.trials[c]), int(P.patients[c]), P.g[c], *((P.lo[c], P.hi[c]) if P.trials[c] > 3 else (P.plain_lo[c], P.plain_hi[c])))
GROUPS = [('Beats placebo', [
    row('Premenstrual dysphoria', 'Premenstrual dysphoria'), row('Obsessive-compulsive disorder', 'OCD'), row('Bulimia', 'Bulimia'),
    ('Depression, adults', m['k'], int(d.f_neff.sum() + d.p_neff.sum()), m['est'], m['lo'], m['hi']),
    ('Depression, children and teenagers', 12, 2685, .196, .10, .29)]),  # printed by youth_fluoxetine.py (TADS from RIAT)
  ('Probably helps, evidence thin', [
    row('Childhood anxiety', 'Childhood anxiety'), row('Dysthymia, minor depression', 'Dysthymia, minor depression'),
    row('Panic disorder', 'Panic disorder'), row('Depression with physical illness', 'Depression in physical illness')]),
  ('Not shown to beat placebo', [
    row('Bipolar depression', 'Bipolar depression'), row('Schizophrenia, negative symptoms', 'Schizophrenia, negative symptoms (add-on)'), row('PTSD', 'PTSD'),
    row('Binge eating disorder', 'Binge eating disorder'), row('Social anxiety, adults', 'Social anxiety, adults'), row('Autism, repetitive behaviour', 'Autism, repetitive behaviour'),
    row('Alcohol, drinking', 'Alcohol, drinking'), row('Depression with addiction', 'Depression with addiction')])]
LO, HI = -.8, 1.5; x = lambda v: 100*(v-LO)/(HI-LO); s = lambda v: f'{v:+.2f}'.replace('-', '−')
body = ''
for title, rows in GROUPS:
    body += f'<div class="g" role="row"><span role="columnheader">{title}</span></div>'
    for name, k, n, g, lo, hi in rows:
        tip = f'{name}: {s(g)} ({s(lo)} to {s(hi)}). {k} trials, {n:,} people.' + (' Only 2 or 3 trials: the real uncertainty is larger than the line.' if k <= 3 else '')
        body += (f'<div class="r" role="row" tabindex="0" data-tip="{html.escape(tip)}"><span class="l" role="cell">{name}</span><span class="p" role="presentation"><i class="z" style="left:{x(0):.2f}%"></i>'
                 f'<i class="c{" few" if k <= 3 else ""}" style="left:{x(lo):.2f}%;width:{x(hi)-x(lo):.2f}%"></i><b class="{"few" if k <= 3 else ""}" style="left:{x(g):.2f}%"></b></span>'
                 f'<span class="v" role="cell">{s(g)}</span><span class="n" role="cell">{k} · {n:,}</span></div>')
ticks = ''.join(f'<em style="left:{x(v):.2f}%">{t}</em>' for v, t in ((-.5, '−0.5'), (0, '0'), (.5, '0.5'), (1, '1.0')))
open(H + '/chart.html', 'w').write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Fluoxetine against placebo</title><style>
:root{{--ink:var(--foreground,#1c1c1a);--soft:var(--muted-foreground,#6a6963);--line:var(--border,#dddcd6);--mark:var(--chart-1,#2a78d6);--bg:var(--background,#fff)}}
body{{margin:0;color:var(--ink);font:13px/1.35 var(--font-sans,system-ui,sans-serif)}}.w{{position:relative}}
.r,.h{{display:grid;grid-template-columns:225px minmax(0,1fr) 48px 84px;column-gap:12px;align-items:center;height:25px;border-radius:4px;outline:0}}
.r:hover,.r:focus-visible{{background:color-mix(in srgb,var(--ink) 6%,transparent)}}
.g{{font-weight:600;margin:12px 0 3px;padding-bottom:3px;border-bottom:1px solid var(--line)}}
.h{{color:var(--soft);font-size:12px;height:20px}}.v,.n{{text-align:right;font-variant-numeric:tabular-nums}}.n{{color:var(--soft)}}
.p{{position:relative;height:100%}}.p i,.p b{{position:absolute;display:block}}.z{{top:0;bottom:0;border-left:1px solid var(--soft)}}
.c{{top:calc(50% - 1px);height:2px;background:var(--mark)}}.c.few{{background:repeating-linear-gradient(90deg,var(--mark) 0 4px,transparent 4px 7px)}}
.p b{{top:50%;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;background:var(--mark);box-shadow:0 0 0 2px var(--bg)}}.p b.few{{box-sizing:border-box;background:var(--bg);border:2px solid var(--mark)}}
.a{{position:relative;height:18px}}.a em{{position:absolute;transform:translateX(-50%);font-style:normal;color:var(--soft);font-size:12px}}
.d{{display:flex;justify-content:space-between;color:var(--soft);font-size:12px}}.k{{color:var(--soft);font-size:12px;margin:10px 0 0}}
.k s{{display:inline-block;text-decoration:none;width:8px;height:8px;border-radius:50%;background:var(--mark);margin:0 5px 0 0}}.k s.o{{box-sizing:border-box;background:none;border:2px solid var(--mark);margin-left:12px}}
#t{{position:absolute;display:none;max-width:290px;padding:7px 10px;border-radius:6px;background:var(--popover,#fff);color:var(--popover-foreground,var(--ink));border:1px solid var(--line);font-size:12px;pointer-events:none;z-index:2;box-shadow:0 2px 8px #0002}}
@media(max-width:560px){{.r,.h{{grid-template-columns:minmax(0,1fr) 44px 70px;height:auto;padding:3px 0}}.p{{grid-column:1/-1;grid-row:2;height:16px}}.h .a,.h .d{{grid-column:1/-1;grid-row:2}}}}
</style></head><body><div class="w" role="table" aria-label="Effect of fluoxetine against placebo by condition">
<div class="h"><span></span><span class="d"><span>← placebo better</span><span>fluoxetine better →</span></span><span class="v">Effect</span><span class="n">Trials · people</span></div>
{body}
<div class="h"><span></span><span class="a">{ticks}</span></div>
<p class="k"><s></s>4 or more trials, 95% interval<s class="o"></s>2 or 3 trials, interval too narrow to trust. Effect is in standard deviations: 0.2 is small, 0.5 medium.</p><div id="t" role="status"></div></div>
<script>const t=document.getElementById('t'),w=document.querySelector('.w');document.querySelectorAll('.r').forEach(r=>{{const on=()=>{{t.textContent=r.dataset.tip;t.style.display='block';const top=r.offsetTop+r.offsetHeight+4;t.style.top=(top+t.offsetHeight>w.offsetHeight?r.offsetTop-t.offsetHeight-4:top)+'px';t.style.left=Math.max(0,Math.min(240,w.offsetWidth-t.offsetWidth))+'px'}},off=()=>t.style.display='none';r.onmouseenter=r.onfocus=on;r.onmouseleave=r.onblur=off}})</script></body></html>''')
print(json.dumps([(r[0], r[1], r[2], *(round(float(v), 2) for v in r[3:])) for _, q in GROUPS for r in q], indent=0))
