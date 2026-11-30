"""Confirm the largest Nvidia-employer lines for Scott and Warren on the FEC e-filings themselves (archive zips), not on extracts.
Run: python3 -I tools/confirm_nvidia_lines.py   -> audit-nvside/confirm/confirmed_lines.tsv (no address columns kept)
Each target is (file number, transaction id); the whole .fec member is streamed from its daily zip and the line with that
transaction id is kept; control: an Anthropic-employer line of the Tim Scott Victory Fund report 2026545 is found the same way."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, sys, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
B = Path((_RC + '/research/money-trace-20261126/fec-efile-bulk'))
OUT = HERE / 'audit-nvside/confirm/confirmed_lines.tsv'
TARGETS = [('2038450', 'A291FBDE3A57F40B985E', 'scott'), ('2026143', 'A71C909327CA74D82903', 'scott'), ('2026143', 'A6F865F1A363F495F862', 'scott'),
           ('1909062', 'SA11AI_688765568', 'warren'), ('1909062', 'SA11AI_690354721', 'warren'), ('1953256', 'SA11AI_741370415', 'warren'),
           ('1994840', '15103795', 'warren'), ('2048590', '15128094', 'warren')]
idx = {r['file_number']: r for r in csv.DictReader(open(B / 'index.tsv', encoding='utf-8'), delimiter='\t')}
CTRL = ('2026545', None, 'control')   # the fund's report: find any line naming ANTHROPIC as employer
rows = []
for fn in sorted({t[0] for t in TARGETS} | {CTRL[0]}):
    want = {t[1]: t[2] for t in TARGETS if t[0] == fn}
    r = idx[fn]
    with zipfile.ZipFile(B / f"{r['day']}.zip") as z, z.open(r['member']) as f:
        for raw in f:
            q = raw.decode('latin-1').rstrip('\r\n').split('\x1c')
            if len(q) < 3:
                continue
            tid = q[2].strip('"')
            hit = want.get(tid)
            if fn == CTRL[0] and q[0].startswith('SA') and len(q) > 23 and 'ANTHROPIC' in q[23].upper():
                hit = 'control'
            if hit:
                rows.append({'who': hit, 'file': fn, 'filer_id': r['filer_id'], 'form': r['form_type'], 'line': q[0], 'tran_id': tid,
                             'surname': q[7], 'first': q[8], 'state': q[15], 'date': q[19], 'usd': q[20], 'employer': q[23], 'occupation': q[24],
                             'earmark_text': next((x for x in q[21:] if 'Earmarked' in x), q[21] if len(q) > 21 else '')})
    print(fn, 'done', flush=True)
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(rows)
found = {(x['file'], x['tran_id']) for x in rows}
miss = [t for t in TARGETS if (t[0], t[1]) not in found]
print('missing', miss, 'control lines', sum(1 for x in rows if x['who'] == 'control'))
sys.exit(1 if miss or not any(x['who'] == 'control' for x in rows) else 0)
