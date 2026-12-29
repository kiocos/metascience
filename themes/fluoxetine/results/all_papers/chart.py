"""chart.py: side effects (fluoxetine v placebo, % of people) and daily life (pooled effect) -> chart.html. Run harms.py and life.py first."""
import os, html, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = pd.read_csv(H + '/harms_pooled.csv'); L = pd.read_csv(H + '/life_pooled.csv'); D = D[D.who.eq('mental illness, all ages')].set_index('term')
NAMES = [('More common on fluoxetine', [('nausea', 'Nausea'), ('insomnia', 'Insomnia'), ('somnolence', 'Sleepiness'), ('fatigue', 'Tiredness, weakness'), ('decreased appetite', 'Poor appetite'), ('diarrhoea', 'Diarrhoea'), ('low libido', 'Low sexual desire'), ('sexual dysfunction', 'Any sexual problem'),
    ('orgasm delay', 'Trouble reaching orgasm'), ('dyspepsia', 'Indigestion'), ('anxiety', 'Anxiety'), ('tremor', 'Tremor'), ('sweating', 'Sweating'), ('left because of side effects', 'Stopped because of side effects')]),
  ('No clear difference', [('headache', 'Headache'), ('nervousness', 'Nervousness'), ('dry mouth', 'Dry mouth'), ('dizziness', 'Dizziness'), ('agitation', 'Agitation'), ('left for any reason', 'Left the trial for any reason')]),
  ('Less common on fluoxetine', [('left because of no effect', 'Stopped because it was not working')])]
for t, q in NAMES:                                                           # the heading must match the interval
    for k, _ in q: r = D.loc[k]; assert {'More': r.lo > 1, 'No c': r.lo <= 1 <= r.hi, 'Less': r.hi < 1}[t[:4]], k
MX = 36; x = lambda v: 100*v/MX; a = ''
for t, q in NAMES:
    a += f'<div class="g">{t}</div>'
    for k, n in (sorted(q, key=lambda z: -(D.pct_flx[z[0]] - D.pct_pbo[z[0]])) if t[0] == 'M' else q):
        r = D.loc[k]; f, p = r.pct_flx, r.pct_pbo; rr = f'{r.rr:.2f} ({r.lo:.2f}–{r.hi:.2f})'
        tip = f'{n}: {r.ev_flx:,.0f} of {r.n_flx:,.0f} people on fluoxetine ({f:.1f}%) v {r.ev_pbo:,.0f} of {r.n_pbo:,.0f} on placebo ({p:.1f}%). Risk ratio {rr}. {r.trials:.0f} trials.'
        a += (f'<div class="r s" tabindex="0" data-tip="{html.escape(tip)}"><span class="l">{n}</span><span class="p"><i class="c" style="left:{x(min(f, p)):.2f}%;width:{x(abs(f-p)):.2f}%"></i><b class="few" style="left:{x(p):.2f}%"></b><b style="left:{x(f):.2f}%"></b></span>'
              f'<span class="v">{f:.0f} v {p:.0f}</span><span class="n">{rr}</span></div>')
at = ''.join(f'<em style="left:{x(v):.2f}%">{v}%</em>' for v in (0, 10, 20, 30))
LO, HI = -.4, .85; y = lambda v: 100*(v-LO)/(HI-LO); s = lambda v: f'{v:+.2f}'.replace('-', '−'); b = ''
self_, clin = L[L.rated_by.eq('patients or parents')].set_index('who'), L[L.rated_by.str.startswith('clin')].set_index('who')
for t, T, q in (('Rated by the patients', self_, [('all, without selectively printed results', 'All conditions'), ('anxiety, OCD, PTSD', 'Anxiety, OCD, PTSD'), ('premenstrual dysphoria', 'Premenstrual dysphoria'), ('depression', 'Depression'), ('physical illness', 'Depression in HIV or cancer'), ('eating disorders', 'Eating disorders')]),
                ('Rated by clinicians', clin, [('all', 'All conditions'), ('depression', 'Depression')])):
    b += f'<div class="g">{t}</div>'
    for k, n in q:
        r = T.loc[k]; few = ' few' if r.trials <= 3 else ''; tip = f'{n}: {s(r.g)} ({s(r.lo)} to {s(r.hi)}). {r.trials} trials: {r.names}'
        b += (f'<div class="r" tabindex="0" data-tip="{html.escape(tip)}"><span class="l">{n}</span><span class="p"><i class="z" style="left:{y(0):.2f}%"></i><i class="c{few}" style="left:{y(r.lo):.2f}%;width:{y(r.hi)-y(r.lo):.2f}%"></i><b class="{few.strip()}" style="left:{y(r.g):.2f}%"></b></span>'
              f'<span class="v">{s(r.g)}</span><span class="n">{r.trials} trials</span></div>')
bt = ''.join(f'<em style="left:{y(v):.2f}%">{t}</em>' for v, t in ((-.2, '−0.2'), (0, '0'), (.2, '0.2'), (.5, '0.5'), (.8, '0.8')))
css = open(H + '/../efficacy/chart.html').read().split('<style>')[1].split('</style>')[0].replace('225px minmax(0,1fr) 48px 84px', '215px minmax(0,1fr) 62px 116px').replace('minmax(0,1fr) 44px 70px', 'minmax(0,1fr) 62px 112px')
js = open(H + '/../efficacy/chart.html').read().split('<script>')[1].split('</script>')[0]
open(H + '/chart.html', 'w').write(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Fluoxetine: side effects and daily life</title><style>{css}
h2{{font-size:14px;font-weight:600;margin:0 0 6px}}h2+.k{{margin:0 0 8px}}section+section{{margin-top:30px}}.s .c{{background:color-mix(in srgb,var(--mark) 45%,transparent)}}.s b.few{{border-color:var(--soft)}}.k s.o.q{{border-color:var(--soft)}}.a.e em:first-child{{transform:none}}</style></head><body><div class="w">
<section><h2>Side effects: people affected out of 100</h2><p class="k"><s></s>fluoxetine<s class="o q"></s>placebo</p><div class="h"><span></span><span class="p"></span><span class="v">%</span><span class="n">Risk ratio (95%)</span></div>{a}<div class="h"><span></span><span class="a e">{at}</span></div></section>
<section><h2>Quality of life and daily functioning: gain over placebo</h2><p class="k">In standard deviations: 0.2 is small, 0.5 medium.</p><div class="h"><span></span><span class="d"><span>← placebo better</span><span>fluoxetine better →</span></span><span class="v">Effect</span><span class="n"></span></div>{b}<div class="h"><span></span><span class="a">{bt}</span></div>
<p class="k"><s></s>4 or more trials, 95% interval<s class="o"></s>2 or 3 trials, interval too narrow to trust</p></section><div id="t" role="status"></div></div><script>{js}</script></body></html>''')
print('ok')
