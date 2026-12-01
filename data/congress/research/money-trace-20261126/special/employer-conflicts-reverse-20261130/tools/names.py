"""Write work/name_patterns.txt: '|SURNAME, FIRST' for every name form of the 124 counted givers (donor_gifts.tsv name_as_filed, person_as_builder;
donor_other_federal.tsv name_as_filed). Run: python3 -I tools/names.py"""
import csv, re
from pathlib import Path
O = Path(__file__).resolve().parents[1]; M = O.parents[1]
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
pats = set()
def add(n):
    n = (n or '').strip().strip('"').upper()
    if ',' not in n: return
    s, f = [x.strip() for x in n.split(',', 1)]
    f = re.sub(r'^(DR|MR|MS|MRS)\.?\s+', '', f).split()
    if s and f: pats.add(f'|{s}, {f[0]}')
for r in rd(M / 'donor_gifts.tsv'): add(r['name_as_filed']); add(r['person_as_builder']); add(r['person_key'].split('#')[0].replace(',', ', '))
for r in rd(M / 'donor_other_federal.tsv'): add(r['name_as_filed']); add(r['person_key'].split('#')[0].replace(',', ', '))
(O / 'work' / 'name_patterns.txt').write_text('\n'.join(sorted(pats)) + '\n')
print('patterns', len(pats))
