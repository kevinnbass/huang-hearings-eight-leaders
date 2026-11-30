"""STAND-IN, not the project's scripts/member_db.py (which reads a 1.1 GB database that is not in this repository).
The hpsci set's tools/build_tables.py runs `member_db.py --member <key>` and saves its JSON as tables/member_<key>.json.
This stand-in prints the JSON the project's script printed for that key when the set was built, vendored at
data/congress/research/money-trace-20261126/member_db_member/<key>.json (data/MANIFEST.tsv gives its origin)."""
import sys
from pathlib import Path
k = sys.argv[sys.argv.index('--member') + 1]
sys.stdout.write((Path(__file__).resolve().parents[1] / 'research' / 'money-trace-20261126' / 'member_db_member' / f'{k}.json').read_text(encoding='utf-8'))
