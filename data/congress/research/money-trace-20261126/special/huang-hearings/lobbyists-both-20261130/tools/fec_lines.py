#!/usr/bin/env python3
"""Schedule A lines of the eight's 22 committees, for the cross-check of lobbyists' gifts.
2025-2026: the committees' own e-filings on disk (M/filings/<id>/*.fec, read by the project's fec_dossier.load_committee; read-only).
2023-2024: the lake's FEC bulk files (lake.fec_individual_contributions_2024, lake.fec_committee_transfers_2024), by lake-psql.
Writes work/fec_lines.json."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, os, json, subprocess, csv, io
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, (_RC + '/scripts'))
sys.dont_write_bytecode = True
import fec_dossier as fd
CM = ['C00632257','C00583161','C00583153','C00430991','C00833319','C00377143','C00462374','C00927939','C00570770','C00434191','C00494112',
      'C00561530','C00938795','C00583526','C00503185','C00540302','C00776526','C00827519','C00495887','C00500843','C00916700','C00912543']
out = []
for c in CM:
    k = fd.load_committee(c)
    for a in k['A']:
        out.append(dict(src='efile', cid=c, committee=k['name'], file=a['file'], line_no=a['line_no'], line=a['line'], name=a['name'], entity=a['entity'], date=a['date'], amount=a['amount'],
                        memo=a['memo_code'], memo_text=a['memo_text'], employer=a['employer'], occupation=a['occupation'], donor_committee=a['donor_committee'], donor_committee_id=a['donor_committee_id'],
                        covers_to=a['covers_to'], state=a['state']))
ids = ','.join(f"'{c}'" for c in CM)
for tbl, nm in (('fec_individual_contributions_2024', 'name_'), ('fec_committee_transfers_2024', 'name_')):
    q = (f"copy (select cmte_id, {nm}, transaction_dt, transaction_amt, entity_tp, file_num, image_num, tran_id, memo_cd, memo_text, employer, occupation, other_id, sub_id from lake.{tbl} "
         f"where cmte_id in ({ids}) and transaction_dt is not null) to stdout with (format csv, header true)")
    r = subprocess.run(['lake-psql', '-c', q], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    for x in csv.DictReader(io.StringIO(r.stdout)):
        d = x['transaction_dt']; d = f'{d[4:8]}-{d[0:2]}-{d[2:4]}' if len(d) == 8 else d
        if d < '2023-01-01': continue
        out.append(dict(src='lake:' + tbl, cid=x['cmte_id'], committee='', file=x['file_num'], line_no='', image=x['image_num'], sub_id=x['sub_id'], line='', name=x[nm], entity=x['entity_tp'], date=d,
                        amount=float(x['transaction_amt'] or 0), memo=x['memo_cd'], memo_text=x['memo_text'], employer=x['employer'], occupation=x['occupation'], donor_committee='', donor_committee_id=x['other_id'], covers_to='', state=''))
json.dump(out, open(os.path.join(O, 'work/fec_lines.json'), 'w'))
print('lines', len(out), {s: sum(1 for o in out if o['src'] == s) for s in {o['src'] for o in out}})
