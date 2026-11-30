"""Nvidia's side for the pair, computed by the shared card builder's own functions (imported read-only, never edited):
nvidia_facts (employees' gifts, as the Anthropic figure is counted) and lobbyist_rows(key, 'nvidia') measure 'named'. Writes tables/nvidia.tsv.
Run: python3 -I tools/nvidia_compare.py (from this folder; on main: the builder reads /home/kevin/nvidia/research)."""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
import alt_member_dossier_x as X
rows = []
for k, b in [('moolenaar', 'M001194'), ('khanna', 'K000389')]:
    f = X.nvidia_facts(b)
    lob = [g for g in X.lobbyist_rows(k, 'nvidia') if g['measure'] == 'named']
    alob = [g for g in X.lobbyist_rows(k, 'anthropic') if g['measure'] == 'named']
    rows.append({'key': k, 'bioguide': b, 'nv_emp_usd': f'{f["usd"]:.2f}', 'nv_emp_people': f['people'], 'nv_emp_gifts': f['gifts'],
                 'nv_emp_itemised_only': f['itemised_only'], 'nv_lob_usd': f'{sum(g["usd"] for g in lob):.2f}', 'nv_lob_items': len(lob),
                 'anth_lob_usd': f'{sum(g["usd"] for g in alob):.2f}'})
with open(HERE / 'tables/nvidia.tsv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
print(rows)
