#!/usr/bin/env python3
"""Final tables: tables/gifts.tsv and tables/by_member.tsv from the LD-203 items (tables/gifts_ld203.tsv, tools/gifts.py) and the
receiving committees' lines that no LD-203 item matches (work/recipient_rows.json, tools/recipient.py; project ruling R14: a gift
counts if either the lobbyist's LD-203 or the receiving committee's report shows it, under the same tests)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, json, os, collections, re
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMBERS = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
NAME = dict(mast='Brian Mast', meeks='Gregory Meeks', crawford='Rick Crawford', himes='Jim Himes', moolenaar='John Moolenaar', khanna='Ro Khanna', scott='Tim Scott', warren='Elizabeth Warren')
G = list(csv.DictReader(open(os.path.join(O, 'tables/gifts_ld203.tsv')), delimiter='\t'))
for g in G: g['source'] = 'LD-203' + (' and committee report' if g['fec_filing_and_line'].startswith(('file', 'FEC bulk')) else ' only')
# reading notes decided by reading the records (ROUNDS.md round 1)
NOTES = {('mast', 'MATTHEW B. KEELEN', '2025-12-31'): "DOUBT: Mast for Congress lists $1,000 from Matthew Keelen on Aug. 4, 2025 (file 1920222 line 1209, the day before The Vogel Group's Nvidia registration took effect) and $1,000 from Jennifer Keelen on Dec. 31, 2025 (file 1932456 line 1738); if this LD-203 item is the Aug. 4 gift misdated, it is not counted",
         ('mast', 'ADAM STEINMETZ', '2025-11-20'): 'under $200 and given through WinRed: not itemised by the committee (none required)',
         ('meeks', 'BGR GOVERNMENT AFFAIRS (organization report)', '2026-03-26'): "not on Friends for Gregory Meeks's reports through Sept. 30, 2026 (its BGR lines are the LLC's $1,000 of Mar. 31 attributed to Mantz and Seiden, counted through their items); counted on the firm's LD-203"}
for g in G:
    k = (g['member'], g['giver'], g['ld203_date'])
    if k in NOTES: g['note'] = NOTES[k] + ('; ' + g['note'] if g['note'] else '')
R = json.load(open(os.path.join(O, 'work/recipient_rows.json')))
add = []
for r in R:
    if not r['status'].startswith('candidate'): continue
    firm_pac = not r['lobbyist']
    named = r['named_for_client_that_quarter']
    if firm_pac: basis = 'firm PAC (outside firm registered for the client)'
    elif named == 'yes': basis = 'lobbyist named for the client that quarter'
    elif named.startswith('no LD-1/LD-2 yet'): basis = 'not decidable: ' + named
    else: basis = 'lobbyist at a firm registered for the client, not named that quarter'
    add.append(dict(member=r['member'], committee=r['committee'] or r['committee_id'], honoree_as_filed='', giver=r['lobbyist'] or r['name_as_filed'], contributor_as_filed=r['name_as_filed'],
                    firm=r['firm'], client_side=r['side'], named_for_client_that_quarter=('' if firm_pac else ('yes' if named == 'yes' else 'no')), firm_pac='yes' if firm_pac else 'no', company_pac='no',
                    ld203_date='', committee_date=r['date'], amount=r['amount'], ld203_filing_uuid='', ld203_report='', fec_filing_and_line=f"{r['fec']} ({r['line']}) {r['committee_id']} {r['name_as_filed']}",
                    status='counted' if not basis.startswith('not decidable') else 'not decidable', counted_on_basis=basis, repo_listed_rule='',
                    note=('LD-203 for July-Dec. 2026 due Jan. 30, 2027' if r['date'] >= '2026-07-01' else "the lobbyist's LD-203 for that half-year lists no such item") + f"; employer as filed: {r['employer_as_filed'] or '-'}",
                    source='committee report only'))
ALL = sorted(G + add, key=lambda x: (MEMBERS.index(x['member']), x['committee_date'] or x['ld203_date'], x['firm'], x['giver']))
cols = list(G[0].keys())
with open(os.path.join(O, 'tables/gifts.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(ALL)
B = []
K = (('named', 'lobbyist named for the client that quarter'), ('other', 'lobbyist at a firm registered for the client, not named that quarter'), ('firmpac', 'firm PAC (outside firm registered for the client)'))
for m in MEMBERS:
    row = dict(member=m, name=NAME[m])
    for s in ('anthropic', 'nvidia'):
        for k, lab in K:
            gs = [x for x in ALL if x['member'] == m and x['client_side'] == s and x['counted_on_basis'] == lab and x['status'] == 'counted']
            row[f'{s}_{k}_usd'] = '%.2f' % sum(float(x['amount']) for x in gs); row[f'{s}_{k}_gifts'] = len(gs)
        gs = [x for x in ALL if x['member'] == m and x['client_side'] == s and x['status'] == 'counted' and x['counted_on_basis'] in dict(K).values()]
        row[f'{s}_total_usd'] = '%.2f' % sum(float(x['amount']) for x in gs); row[f'{s}_total_gifts'] = len(gs)
        row[f'{s}_ld203_through_2026_06_30_usd'] = '%.2f' % sum(float(x['amount']) for x in gs if x['source'].startswith('LD-203'))
        row[f'{s}_committee_report_only_usd'] = '%.2f' % sum(float(x['amount']) for x in gs if x['source'] == 'committee report only')
        row[f'{s}_doubt_usd'] = '%.2f' % sum(float(x['amount']) for x in gs if x['note'].startswith('DOUBT'))
        cp = [x for x in ALL if x['member'] == m and x['client_side'] == s and x['company_pac'] == 'yes']
        row[f'{s}_company_pac_shown_apart_usd'] = '%.2f' % sum(float(x['amount']) for x in cp)
    B.append(row)
with open(os.path.join(O, 'tables/by_member.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(B[0]), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(B)
print('%-10s | %-48s | %-48s' % ('', 'ANTHROPIC named/other/firmPAC = total (cmte-only)', 'NVIDIA named/other/firmPAC = total (cmte-only)'))
for b in B:
    f = lambda s: f"{float(b[s+'_named_usd']):>7,.0f}/{float(b[s+'_other_usd']):>7,.0f}/{float(b[s+'_firmpac_usd']):>6,.0f} = {float(b[s+'_total_usd']):>7,.0f} ({b[s+'_total_gifts']}; {float(b[s+'_committee_report_only_usd']):,.0f})"
    print('%-10s | %-48s | %-48s' % (b['member'], f('anthropic'), f('nvidia')))
