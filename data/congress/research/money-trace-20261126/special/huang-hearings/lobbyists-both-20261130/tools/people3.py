#!/usr/bin/env python3
"""v3: the people the committees' lines are matched against: every lobbyist who filed an LD-203 under a roster registrant (raw/ld203,
all years on file, 2023-2026) and every lobbyist an LD-1/LD-2 of a roster registrant names for Anthropic or Nvidia (work/roster.json).
Writes work/people3.json: one row per (registrant, lobbyist id) with first, middle, last, nickname, suffix as filed, years, how listed."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import json, glob, os, collections
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(O, 'work/roster.json')))
RIDS = {g['registrant_id'] for g in R.values()}
P = {}
for fp in sorted(glob.glob(os.path.join(O, 'raw/ld203/reg*.json'))):
    for r in json.load(open(fp))['results']:
        if r['filer_type'] != 'lobbyist' or not r.get('lobbyist') or r['registrant']['id'] not in RIDS: continue
        l = r['lobbyist']; k = f"{r['registrant']['id']}|{l['id']}"
        p = P.setdefault(k, dict(registrant_id=r['registrant']['id'], registrant=r['registrant']['name'], lobbyist_id=l['id'], first=l.get('first_name') or '', middle=l.get('middle_name') or '',
                                 last=l.get('last_name') or '', nickname=l.get('nickname') or '', suffix=l.get('suffix') or '', ld203_years=[], ld2_quarters=[], listed='LD-203'))
        if int(r['filing_year']) not in p['ld203_years']: p['ld203_years'].append(int(r['filing_year']))
for g in R.values():
    for q, lobs in g['quarters'].items():
        for lid, (nm, s, e) in lobs.items():
            k = f"{g['registrant_id']}|{lid}"
            if k not in P:
                t = nm.split()
                P[k] = dict(registrant_id=g['registrant_id'], registrant=g['registrant'], lobbyist_id=int(lid), first=t[0], middle=' '.join(t[1:-1]), last=t[-1], nickname='', suffix='',
                            ld203_years=[], ld2_quarters=[], listed='LD-2 only (name as the LD-2 prints it)')
            if q not in P[k]['ld2_quarters']: P[k]['ld2_quarters'].append(q)
for p in P.values(): p['ld203_years'].sort(); p['ld2_quarters'].sort()
json.dump(P, open(os.path.join(O, 'work/people3.json'), 'w'), indent=0)
print('people', len(P), collections.Counter(p['listed'] for p in P.values()), 'registrants', len({p['registrant_id'] for p in P.values()}))
