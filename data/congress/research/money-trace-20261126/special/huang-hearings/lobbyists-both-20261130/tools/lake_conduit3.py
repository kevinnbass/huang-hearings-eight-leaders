#!/usr/bin/env python3
"""v3: 2023-2024 conduit lines (any committee other than the 22 that reports a gift earmarked for one of them: other_id = the
recipient) from lake.fec_individual_contributions_2024 (FEC bulk, the table v2 read), for every surname on work/people3.json.
Surnames are searched by index ranges on lower(name_) over several prefixes per surname (the whole surname with and without
punctuation, each part of a double surname), so 'CARLYODER', 'CARL YODER', 'YODER CARL' and truncations all fall in range;
the wide matcher (namematch3) then reads them. Writes work/lake_conduit3.json (no street: city and state only)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import json, os, subprocess, csv, io, re, sys
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(O, 'tools')); sys.dont_write_bytecode = True
import namematch3 as nm
P = json.load(open(os.path.join(O, 'work/people3.json')))
IDS = ['C00632257','C00583161','C00583153','C00430991','C00833319','C00377143','C00462374','C00927939','C00570770','C00434191','C00494112',
       'C00561530','C00938795','C00583526','C00503185','C00540302','C00776526','C00827519','C00495887','C00500843','C00916700','C00912543']
pre = set()
for p in P.values():
    raw = nm.deacc(p['last']).lower().strip()
    lt = [t.lower() for t in nm.toks(p['last']) if t not in nm.SUFFIX]
    for s in [raw, ''.join(lt)] + [t for t in lt if len(t) >= 3]:
        s = s[:4]
        if s: pre.add(s)
def nxt(s): return s[:-1] + chr(ord(s[-1]) + 1)
conds = ' or '.join(f"(lower(name_) >= '{s.replace(chr(39), chr(39)*2)}' and lower(name_) < '{nxt(s).replace(chr(39), chr(39)*2)}')" for s in sorted(pre))
ids = ','.join(f"'{c}'" for c in IDS)
q = (f"copy (select cmte_id, name_, transaction_dt, transaction_amt, entity_tp, file_num, image_num, tran_id, memo_cd, memo_text, employer, occupation, other_id, sub_id, city, state "
     f"from lake.fec_individual_contributions_2024 where ({conds}) and other_id in ({ids}) and cmte_id not in ({ids})) to stdout with (format csv, header true)")
open(os.path.join(O, 'work/lake_conduit3.sql'), 'w').write(q)
r = subprocess.run(['lake-psql', '-f', os.path.join(O, 'work/lake_conduit3.sql')], capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr)
out = []
for x in csv.DictReader(io.StringIO(r.stdout)):
    d = x['transaction_dt']; d = f'{d[4:8]}-{d[0:2]}-{d[2:4]}' if len(d) == 8 else d
    if d < '2023-01-01': continue
    out.append(dict(src='conduit-lake:fec_individual_contributions_2024', conduit=x['cmte_id'], file=x['file_num'], image=x['image_num'], sub_id=x['sub_id'], tran=x['tran_id'], entity=x['entity_tp'],
                    name=x['name_'], city=x['city'], state=x['state'], date=d, amount=float(x['transaction_amt'] or 0), employer=x['employer'], occupation=x['occupation'], memo=x['memo_cd'],
                    memo_text=x['memo_text'], cids=[x['other_id']]))
json.dump(out, open(os.path.join(O, 'work/lake_conduit3.json'), 'w'))
print('prefixes', len(pre), 'lines', len(out))
