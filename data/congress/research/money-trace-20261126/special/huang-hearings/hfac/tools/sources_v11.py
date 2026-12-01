"""v11 (round after reader round 6): copy the three bill status files the B1 rows rest on into pages/ and append pages/SOURCES.tsv rows (sha256) for them
and for the measurement files this round cites (B1 chip-bills-gap-20261130; B3 employer-conflicts-reverse-20261130 and rulings.tsv R201). Idempotent:
a row already present must carry the same sha256 (asserted). Run: python3 -I tools/sources_v11.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; PG = HERE / 'pages'; M = HERE.parents[2]
GAP = M / 'special' / 'chip-bills-gap-20261130'; EC = M / 'special' / 'employer-conflicts-reverse-20261130'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows = []
for code in ('hr6322', 'hr6058', 'hr8287'):
    src = GAP / 'pages' / f'BILLSTATUS-119{code}.xml'; dst = PG / src.name
    if not dst.exists(): shutil.copy2(src, dst)
    assert sha(dst) == sha(src)
    rows.append([dst.name, sha(dst), str(src), f'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/{src.name} (saved by chip-bills-gap-20261130)'])
for p, note in ((GAP / 'READ_SUMMARY.txt', 'B1: what a chip-export bill is; the eight leaders'), (GAP / 'bills.tsv', 'B1: the 22 chip-export measures, report counts by family'),
                (GAP / 'leaders.tsv', 'B1: roles of the eight leaders'), (GAP / 'contradictions.tsv', 'B1: corrected wording per set and card'),
                (EC / 'conflicts.tsv', 'B3: employer on two filings (Markov to Meeks, two $3,500 lines)'), (EC / 'card_sentences.tsv', 'B3: card sentence per line'),
                (M / 'rulings.tsv', 'B3: ruling R201')):
    rows.append([f'(not copied) {p.relative_to(M.parent.parent.parent) if False else p.relative_to(M / "special") if "special" in p.parts else p.name}', sha(p), str(p), note])
sp = PG / 'SOURCES.tsv'
have = {r['file']: r for r in csv.DictReader(open(sp, newline='', encoding='utf-8'), delimiter='\t')}
new = []
for r in rows:
    if r[0] in have:
        if r[0] == '(not copied) rulings.tsv': continue   # a growing shared log: the row keeps the sha256 read at first citation
        assert have[r[0]]['sha256'] == r[1], ('SOURCES sha256 changed', r[0])
    else: new.append(r)
with open(sp, 'a', newline='', encoding='utf-8') as f:
    csv.writer(f, delimiter='\t', lineterminator='\n').writerows(new)
print('SOURCES rows added', len(new))
