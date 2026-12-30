"""Writes ../../EFFICACY.md from pooled.csv, pool_trials.csv and grade/grade.csv. Run after pools.py and grade/final.py."""
import pandas as pd

P = pd.read_csv('pooled.csv')
T = pd.read_csv('pool_trials.csv', keep_default_na=False)
FUND = {'maker': 'maker', 'rival maker': 'rival', 'mixed': 'mixed', 'public or charity': 'public', 'none': 'none', 'not stated': 'not stated'}


def num(x, d=2):
    return f'{float(x):.{d}f}'.replace('-', '−')


def ci(r):
    star = '*' if r.k in (2, 3) else ''
    return f'{num(r.est)} ({num(r.lo)} to {num(r.hi)}){star}'


def get(kind, pool, start):
    d = P[(P.kind == kind) & (P.pool == pool) & P.test.str.startswith(start)]
    return d.iloc[0] if len(d) else None


def link(r):
    name = r.trial.replace('|', ' ').split(' (US part')[0].split(' (Canadian part')[0]
    return f"[{name}](https://doi.org/{r.paper.replace('--', '/', 1)})" if r.paper else name


def table(kind, first):
    out = [f'| {first} | Effect | Trials (people) | A new trial | Without trials at high risk of bias | Not paid by the maker | Best trial out |', '|---|---|---|---|---|---|---|']
    for pool in P[(P.kind == kind) & (P.test == 'main')].pool:
        m = get(kind, pool, 'main')
        new = f'{num(m.pred_lo)} to {num(m.pred_hi)}' if m.k > 3 and pd.notna(m.pred_lo) else ''
        rest = []
        for s in ('without high risk', 'not paid by', 'without the most favourable'):
            r = get(kind, pool, s)
            rest.append(f"{ci(r)}, {r.k} trial{'s' if r.k > 1 else ''}" if r is not None else '')
        out.append(f'| {pool} | {ci(m)} | {m.k} ({m.n:,}) | {new} | ' + ' | '.join(rest) + ' |')
    return '\n'.join(out)


def trials(kind):
    out = []
    for pool, d in T[T.kind == kind].groupby('pool', sort=False):
        out += [f'\n**{pool}**\n']
        out += ['| Trial | Effect | People | Responders or relapses, risperidone v other | Risk of bias | Paid by | Note |', '|---|---|---|---|---|---|---|']
        for _, r in d.iterrows():
            state = {'main': '', 'extra': 'not in the average. ', 'silent': 'no usable numbers. '}[r.status]
            g = '' if r.status == 'silent' else num(r.g)
            out.append(f"| {link(r)} | {g} | {round(float(r.n))} | {r.counts} | {r.rob or 'not rated'} | {FUND.get(r.funding, r.funding)} | {state}{r.note.replace('|', '/')} |")
    return '\n'.join(out)


def relapse():
    d = P[(P.kind == 'relapse') & (P.test == 'main')]
    out = ['| Relapse | Risk ratio | Trials (people) | Risperidone v placebo, % |', '|---|---|---|---|']
    for r in d.itertuples():
        c = T[(T.kind == 'relapse') & (T.pool == r.pool) & (T.status == 'main')].counts.str.extract(r'(\d+)/(\d+) v (\d+)/(\d+)').astype(float).sum()
        out.append(f'| {r.pool} | {ci(r)} | {r.k} ({r.n:,}) | {100 * c[0] / c[1]:.0f} v {100 * c[2] / c[3]:.0f} |')
    return '\n'.join(out)


def responders():
    d = P[(P.kind == 'responders') & (P.test == 'main')]
    out = ['| Responders | Risk ratio | Trials (people) | Risperidone v placebo, % |', '|---|---|---|---|']
    out += [f'| {r.pool} | {ci(r)} | {r.k} ({r.n:,}) | {r.pct_ris:.0f} v {r.pct_pbo:.0f} |' for r in d.itertuples()]
    return '\n'.join(out)


text = f'''# Risperidone: the trials in detail

> 2026-12-30. Extraction, ratings and sums by Claude; no person has checked them. The full report, with side effects and quality of life, is `REPORT.md`.
> This file is written by `results/review/efficacy_md.py`. Every choice of trial is in `results/review/pools.py`.

"Effect" is in standard deviations, positive = risperidone better, with the 95% interval. 0.2 is small, 0.5 medium, 0.8 large. A star means 2 or 3 trials: the true range is wider than shown.
"A new trial" is where the result of the next trial could plausibly land. Certainty ratings are in `REPORT.md` and `results/review/grade/grade.csv`.

## Against placebo: symptoms

{table('placebo', 'Condition')}

The dementia line has 3 rows but 5 trials: one row is the maker's own pool of three. In scale points: acute schizophrenia {num(get('placebo', 'Schizophrenia, acute, adults', 'PANSS').est, 1)} on the PANSS, mania {num(get('placebo', 'Mania, adults', 'YMRS').est, 1)} on the YMRS, autism {num(get('placebo', 'Autism, irritability and behaviour', 'ABC').est, 1)} on the ABC irritability scale.

## Against placebo: people who responded

"Responded" is each trial's own definition.

{responders()}

## Staying on it against stopping: relapses

Below 1 favours staying on risperidone. Only people who had improved on it, or were stable on it, took part, and placebo often meant stopping quickly. That can make the gap look larger.

{relapse()}

## Against other drugs and treatments: symptoms

{table('other drug', 'Risperidone against')}

## Every trial: against placebo
{trials('placebo')}

## Every trial: relapses

For relapses the effect column is the logarithm of the risk ratio, so below 0 favours risperidone.
{trials('relapse')}

## Every trial: against other drugs and treatments
{trials('other drug')}
'''
open('../../EFFICACY.md', 'w').write(text)
print(len(text.split()), 'words')
