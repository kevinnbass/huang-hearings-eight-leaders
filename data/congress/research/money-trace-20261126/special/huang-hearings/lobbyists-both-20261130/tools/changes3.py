#!/usr/bin/env python3
"""v3: CHANGES_v3.tsv: one row per gift added, removed or changed from v2 (tables-v2/gifts.tsv) to v3 (tables/gifts.tsv), with the filing
pointer, and one row per by_member.tsv cell that changed. Rows pair on member, giver (letters only), amount, LD-203 filing or committee line, side."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, os, re, collections
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
v2, v3 = T('tables-v2/gifts.tsv'), T('tables/gifts.tsv')
def k(r): return (r['member'], re.sub(r'\W', '', r['giver'].upper())[:18], r['amount'], r['ld203_filing_uuid'] or re.sub(r'^((file \d+ line \d+)|(\S+ \(C\d+\) file \d+ \S+ \S+)).*', r'\1', r['fec_filing_and_line']), r['client_side'])
A, B = collections.defaultdict(list), collections.defaultdict(list)
for r in v2: A[k(r)].append(r)
for r in v3: B[k(r)].append(r)
out = []
def add(table, key, field, old, new, why, source): out.append(dict(table=table, key=key, field=field, old=old, new=new, why=why, source=source))
FIELDS = ['counted', 'reason', 'gift_date', 'committee_date', 'named_for_client_that_quarter', 'bucket', 'paid_back', 'fec_filing_and_line', 'committee_match']
for key in sorted(set(A) | set(B)):
    a, b = A.get(key, []), B.get(key, [])
    ks = ' | '.join(key)
    if not a:
        for r in b:
            add('gifts.tsv', ks, 'row', '(none)', f"{r['client_side']} {r['item_class']}; ${float(r['amount']):,.2f}; counted {r['counted']}; {r['bucket'] or r['shown_apart_as']}",
                'new in v3: ' + r['match_basis'] + ('; ' + r['reason'] if r['counted'] == 'no' else ''), r['fec_filing_and_line'][:250])
        continue
    if not b:
        for r in a: add('gifts.tsv', ks, 'row', f"{r['client_side']} counted {r['counted']}", '(none)', 'row not carried to v3', r['fec_filing_and_line'][:250])
        continue
    for f in FIELDS:
        if a[0].get(f, '') != b[0].get(f, ''):
            add('gifts.tsv', ks, f, a[0].get(f, '')[:200], b[0].get(f, '')[:200], b[0]['match_basis'][:200], b[0]['fec_filing_and_line'][:250])
b2 = {r['member']: r for r in T('tables-v2/by_member.tsv')}
b3 = {r['member']: r for r in T('tables/by_member.tsv')}
for m in b2:
    for c in b2[m]:
        if c in b3[m] and b2[m][c] != b3[m][c]:
            add('by_member.tsv', m, c, b2[m][c], b3[m][c], 'follows from the gifts.tsv rows changed for this member (above)' if 'in_doubt' not in c else 'v3: lines read as in doubt, not counted (in_doubt.tsv)', 'tables/gifts.tsv')
with open(os.path.join(O, 'CHANGES_v3.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['table', 'key', 'field', 'old', 'new', 'why', 'source'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out), collections.Counter((o['table'], o['field']) for o in out))
for o in out: print(o['table'], '|', o['key'][:70], '|', o['field'], '|', o['old'][:50], '=>', o['new'][:90])
