"""Nvidia's side for the pair. Employees: the shared card builder's nvidia_facts (imported read-only, never edited), counted as the Anthropic
figure is. Lobbyists (v2, audit CH-A1-64): read directly from the source the builder uses, because the builder's lobbyist_rows no longer reads
the three-chairmen repo's changed table: for a chairman, /home/kevin/code/huang-three-chairmen-ties/research/lobbyist_gifts.csv (side nvidia,
2025 on, lobbyist_listed yes = named on the client's registration); for others, /home/kevin/nvidia/research/lobbyist_gifts_map.csv (measure
named). A member absent from the source read was NOT searched, and is written so (nv_lob_searched no). Anthropic's lobbyists: the project's
lobbyists/lob_named.tsv (counted) beside lob_not_counted.tsv and lob_recipient_side.tsv (read, not counted) -> tables/anthropic_lobbyist_rows.tsv.
Writes tables/nvidia.tsv. Run: python3 -I tools/nvidia_compare.py (on main)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[4]
M = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import alt_member_dossier_x as X
CHAIR = Path((_RCH + '/research/lobbyist_gifts.csv'))
MAP = Path((_RNV + '/research/lobbyist_gifts_map.csv'))
rows = []
for k, b in [('moolenaar', 'M001194'), ('khanna', 'K000389')]:
    f = X.nvidia_facts(b)
    if k in X.CHAIRMEN:
        src = list(csv.DictReader(open(CHAIR)))
        mine = [r for r in src if r['member'] == k]
        lob = [r for r in mine if r['side'] == 'nvidia' and r['date'] >= '2025-01-01' and r['lobbyist_listed'] == 'yes']
        srcp = CHAIR
    else:
        src = list(csv.DictReader(open(MAP)))
        mine = [r for r in src if r['member'] == X.MAP_KEY.get(k, k)]
        lob = [r for r in mine if r['side'] == 'nvidia' and r['date'] >= '2025-01-01' and r['measure'] == 'named' and not (r.get('repeat_of') or '').strip()]
        srcp = MAP
    rows.append({'key': k, 'bioguide': b, 'nv_emp_usd': f'{f["usd"]:.2f}', 'nv_emp_people': f['people'], 'nv_emp_gifts': f['gifts'],
                 'nv_emp_itemised_only': f['itemised_only'], 'nv_lob_searched': 'yes' if mine else 'no', 'nv_lob_source': str(srcp),
                 'nv_lob_usd': f'{sum(float(r["amount_usd"]) for r in lob):.2f}' if mine else '', 'nv_lob_items': len(lob) if mine else ''})
with open(HERE / 'tables/nvidia.tsv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
out = []
for name, status in [('lob_named.tsv', 'counted'), ('lob_not_counted.tsv', 'read, not counted'), ('lob_recipient_side.tsv', 'read, not counted')]:
    for r in csv.DictReader(open(M / 'lobbyists' / name, newline=''), delimiter='\t'):
        if r['member_key'] in ('moolenaar', 'khanna'):
            out.append({'member_key': r['member_key'], 'table': 'lobbyists/' + name, 'status': status, 'date': r['date'], 'amount_usd': r['amount_usd'],
                        'lobbyist': r['lobbyist'], 'registrant': r['registrant'], 'why': r.get('rule') or r.get('standing') or ''})
with open(HERE / 'tables/anthropic_lobbyist_rows.tsv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, ['member_key', 'table', 'status', 'date', 'amount_usd', 'lobbyist', 'registrant', 'why'], delimiter='\t'); w.writeheader(); w.writerows(out)
print(rows); print(len(out), 'anthropic lobbyist rows')
