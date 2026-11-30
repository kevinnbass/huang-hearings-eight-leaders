"""Check every vendored input in data/ against data/MANIFEST.tsv (sha256 and size). Last line: "verify_data: N files, FAIL k"."""
import csv, hashlib, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
bad = 0
rows = list(csv.DictReader(open(REPO / 'data' / 'MANIFEST.tsv', encoding='utf-8'), delimiter='\t'))
for r in rows:
    p = REPO / r['path']
    if not p.exists():
        print('missing', r['path']); bad += 1; continue
    b = p.read_bytes()
    if hashlib.sha256(b).hexdigest() != r['sha256'] or len(b) != int(r['bytes']):
        print('changed', r['path']); bad += 1
print(f'verify_data: {len(rows)} files, FAIL {bad}')
sys.exit(1 if bad else 0)
