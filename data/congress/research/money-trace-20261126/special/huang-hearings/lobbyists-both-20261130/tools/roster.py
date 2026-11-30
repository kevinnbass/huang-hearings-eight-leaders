#!/usr/bin/env python3
"""Roster: every registrant with an LD-1/LD-2 for client Anthropic or Nvidia, 2023 on, and each quarter's named lobbyists.
Reads raw/filings/*.json (lda.gov API, saved with sha256 in raw/MANIFEST.tsv). Writes tables/roster.tsv and work/roster.json."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import json, glob, re, collections, csv, os
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}
QS = {1: ('01-01', '03-31'), 2: ('04-01', '06-30'), 3: ('07-01', '09-30'), 4: ('10-01', '12-31')}
INHOUSE = {401108320, 401109419}
def side_of(client):
    c = client.upper()
    if re.search(r'\bANTHROPIC\b', c): return 'anthropic'
    if re.search(r'\bNVIDIA\b', c): return 'nvidia'
    return None
regs = {}
rows = []
seen = set()
for fp in sorted(glob.glob(os.path.join(O, 'raw/filings/*.json'))):
    for f in json.load(open(fp))['results']:
        if f['filing_uuid'] in seen: continue
        seen.add(f['filing_uuid'])
        s = side_of(f['client']['name'])
        if not s: continue
        rid = f['registrant']['id']
        k = (s, rid)
        g = regs.setdefault(k, dict(side=s, registrant_id=rid, registrant=f['registrant']['name'], clients=set(), eff='9999', term='', quarters=collections.defaultdict(dict), filings=[]))
        g['clients'].add(f['client']['name'])
        e = f['client'].get('effective_date')
        if e: g['eff'] = min(g['eff'], e[:10])
        if f.get('termination_date'): g['term'] = max(g['term'], f['termination_date'][:10])
        g['filings'].append(f['filing_uuid'])
        y, per = int(f['filing_year']), f['filing_period']
        if per not in Q: continue
        q = Q[per]
        start = f'{y}-{QS[q][0]}'
        if f['filing_type'].startswith('R') and e: start = max(start, e[:10])
        end = f'{y}-{QS[q][1]}'
        if f.get('termination_date'): end = min(end, f['termination_date'][:10])
        for a in f.get('lobbying_activities') or []:
            for l in a.get('lobbyists') or []:
                L = l['lobbyist']; lid = L['id']
                nm = ' '.join(x for x in [L.get('first_name'), L.get('middle_name'), L.get('last_name'), L.get('suffix')] if x)
                d = g['quarters'][(y, q)].setdefault(lid, dict(name=nm, start=start, end=end, filings=set(), types=set()))
                d['start'] = min(d['start'], start); d['end'] = max(d['end'], end)
                d['filings'].add(f['filing_uuid']); d['types'].add(f['filing_type'])
out = []
for (s, rid), g in sorted(regs.items(), key=lambda kv: (kv[0][0], kv[1]['registrant'])):
    kind = 'in-house' if rid in INHOUSE else ('subcontractor (for Aquia Group)' if 'ON BEHALF' in ' '.join(g['clients']).upper() else 'outside firm')
    for (y, q), lobs in sorted(g['quarters'].items()):
        for lid, d in sorted(lobs.items(), key=lambda kv: kv[1]['name']):
            out.append(dict(side=s, registrant_id=rid, registrant=g['registrant'], kind=kind, client_as_filed=' / '.join(sorted(g['clients'])), registered_from=g['eff'], registration_ended=g['term'],
                            year=y, quarter=q, lobbyist_id=lid, lobbyist=d['name'], covered_from=d['start'], covered_to=d['end'], filing_types=','.join(sorted(d['types'])), filing_uuids=','.join(sorted(d['filings']))))
os.makedirs(os.path.join(O, 'tables'), exist_ok=True)
with open(os.path.join(O, 'tables/roster.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
json.dump({f'{s}|{rid}': dict(side=s, registrant_id=rid, registrant=g['registrant'], clients=sorted(g['clients']), eff=g['eff'], term=g['term'], n_filings=len(g['filings']),
          quarters={f'{y}Q{q}': {str(l): [d['name'], d['start'], d['end']] for l, d in lobs.items()} for (y, q), lobs in g['quarters'].items()}) for (s, rid), g in regs.items()},
          open(os.path.join(O, 'work/roster.json'), 'w'), indent=1)
print('registrants', len(regs), 'rows', len(out), 'lobbyists', len({r['lobbyist_id'] for r in out}), 'filings', len(seen))
for s in ('anthropic', 'nvidia'):
    print(s, sorted({(r['registrant'], r['registered_from'], r['registration_ended']) for r in out if r['side'] == s}))
