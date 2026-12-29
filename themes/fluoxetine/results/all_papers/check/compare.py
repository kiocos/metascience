"""compare.py: first extraction (harms.csv, life.csv) against the blind second reading (check/*_ans_*.csv) of a random sample"""
import glob, os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); n = lambda s: pd.to_numeric(s, errors='coerce'); pd.set_option('display.width', 230, 'display.max_colwidth', 170, 'display.max_rows', 200)
for kind, cols, key in (('harms', ['events_flx', 'n_flx', 'events_cmp', 'n_cmp'], 'term'), ('life', ['mean_flx', 'sd_flx', 'n_flx', 'mean_cmp', 'sd_cmp', 'n_cmp'], 'instrument')):
    a = pd.read_csv(f'{H}/../{kind}.csv', dtype=str, keep_default_na=False); b = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(f'{H}/{kind}_ans_?.csv'))]); b['row'] = b.row.astype(int); b = b.set_index('row'); a = a.loc[b.index]
    assert (a.paper == b.paper).all()
    A, B = a[cols].apply(n), b[cols].apply(n); d = (A - B).abs(); same = ((d <= (1e-9 if kind == 'harms' else .051)) | (A.isna() & B.isna())); main = ['events_flx', 'events_cmp'] if kind == 'harms' else ['mean_flx', 'mean_cmp']
    print(f'\n{kind}: {len(a)} rows; all numbers equal {same.all(axis=1).sum()}; main numbers equal {same[main].all(axis=1).sum()}; within 1 {(d[main].fillna(0) <= 1).all(axis=1).sum()}')
    bad = ~same.all(axis=1); print(pd.concat([a[['trial', key]].map(lambda s: s[:34]), A.apply(lambda c: c.map(lambda x: f'{x:g}')).agg('/'.join, axis=1).rename('first'), B.apply(lambda c: c.map(lambda x: f'{x:g}')).agg('/'.join, axis=1).rename('second'), b.note], axis=1)[bad].to_string())
