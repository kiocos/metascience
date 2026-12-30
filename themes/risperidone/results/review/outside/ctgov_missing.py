"""ctgov_missing.py: completed randomised trials with risperidone in the name of an arm (ctgov.csv), and those without any result we could find -> ctgov_missing.csv"""
import pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
D = pd.read_csv(H/'ctgov.csv', keep_default_na=False)
name = lambda s: s.str.contains('risperid|risperdal|consta', case=False)
print(len(D), 'found,', (name(D.arms) | name(D.drugs)).sum(), 'name risperidone')
C = D[D.alloc.eq('RANDOMIZED') & D.status.eq('COMPLETED') & name(D.arms)]
m = C[~C.results.astype(str).eq('True') & C.result_pmid.eq('') & ~C.in_texts.astype(str).eq('True') & ~C.own_record.astype(str).eq('True')]
print(len(C), 'completed randomised trials with a risperidone arm;', len(m), 'without a result,', pd.to_numeric(m.n, errors='coerce').sum(), 'people'); m.to_csv(H/'ctgov_missing.csv', index=False)
