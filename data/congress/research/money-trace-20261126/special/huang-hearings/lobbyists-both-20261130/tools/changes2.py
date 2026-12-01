#!/usr/bin/env python3
"""CHANGES_v2.tsv: every row or cell that changed from v1 (tables-v1/) to v2 (tables/), old and new, why, source. Rows are paired by
member, giver, amount and LD-203 filing (or, for committee-only rows, the committee line). by_member.tsv cells are compared where the
column exists in both."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, os, re, collections
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
v1, v2 = T('tables-v1/gifts.tsv'), T('tables/gifts.tsv')
def k1(r): return (r['member'], re.sub(r'\W', '', r['giver'].upper())[:18], r['amount'], r['ld203_filing_uuid'] or re.sub(r'^(file \d+ line \d+).*', r'\1', r['fec_filing_and_line']), r['client_side'])
def k2(r): return (r['member'], re.sub(r'\W', '', r['giver'].upper())[:18], r['amount'], r['ld203_filing_uuid'] or re.sub(r'^(file \d+ line \d+).*', r'\1', r['fec_filing_and_line']), r['client_side'])
def date1(r): return r['committee_date'] or r['ld203_date']
out = []
def add(table, key, field, old, new, why, source): out.append(dict(table=table, key=key, field=field, old=old, new=new, why=why, source=source))
M1 = collections.defaultdict(list); M2 = collections.defaultdict(list)
for r in v1: M1[k1(r)].append(r)
for r in v2: M2[k2(r)].append(r)
# rows whose side changed (counted <-> before registration) pair on member/giver/amount/filing without side
def loose(k): return k[:4]
L1 = collections.defaultdict(list); L2 = collections.defaultdict(list)
for k, rs in M1.items(): L1[loose(k)] += rs
for k, rs in M2.items(): L2[loose(k)] += rs
for lk in sorted(set(L1) | set(L2)):
    a, b = L1.get(lk, []), L2.get(lk, [])
    key = ' | '.join(lk)
    if not a:
        for r in b:
            add('gifts.tsv', key, 'row', '(none)', f"{r['client_side']} {r['item_class']}; {r['amount']}; counted {r['counted']}", 'new row: ' + (r['reason'] if r['counted'] == 'no' else ('a 48-hour notice read in v2 (v1 read no notices)' if r['entered_with_v2_coverage'] == 'yes' else 'found in v2')) ,
                (r['pac_filing'] or r['fec_filing_and_line'])[:200])
        continue
    if not b:
        for r in a: add('gifts.tsv', key, 'row', f"{r['client_side']} {r['status']}", '(none)', 'row not carried to v2', r['fec_filing_and_line'][:200])
        continue
    r1, r2 = a[0], b[0]
    c1 = 'yes' if r1['status'] == 'counted' else 'no'
    if c1 != r2['counted']:
        add('gifts.tsv', key, 'counted', f"{c1} ({r1['status']}; {r1['counted_on_basis']})", f"{r2['counted']} ({r2['reason'][:160]})", r2['reason'][:400], (r2['paid_back_record'] or r2['pac_filing'] or r2['fec_filing_and_line'])[:250])
    if r1['client_side'] != r2['client_side']:
        add('gifts.tsv', key, 'client_side', r1['client_side'], r2['client_side'], 'registration test on the gift date of ruling R199 (' + r2['gift_date_basis'] + ')', r2['fec_filing_and_line'][:200])
    if date1(r1) != r2['gift_date']:
        add('gifts.tsv', key, 'gift date', date1(r1) + ' (v1: committee date, else LD-203 date)', r2['gift_date'] + ' (' + r2['gift_date_basis'] + ')',
            "ruling R199: a PAC's gift is dated by the PAC's own report" if 'PAC' in r2['gift_date_basis'] else ('committee line found in the LD-203 half-year' if 'half-year' in r2['committee_match'] else r2['committee_match']),
            (r2['pac_filing'] or r2['fec_filing_and_line'])[:250])
    if r1['committee_date'] != r2['committee_date']:
        add('gifts.tsv', key, 'committee_date', r1['committee_date'], r2['committee_date'], r2['committee_match'], r2['fec_filing_and_line'][:250])
    n1 = r1['named_for_client_that_quarter']; n2 = r2['named_for_client_that_quarter'].split(' ')[0]
    if r2['counted'] == 'yes' and c1 == 'yes' and n1 and n2 and n1 != n2:
        add('gifts.tsv', key, 'named', n1, n2, 'named test on the gift date of ruling R199', r2['fec_filing_and_line'][:200])
    if (r1['firm_pac'] == 'yes') and 'firm PAC' not in r2['item_class']:
        add('gifts.tsv', key, 'class', 'firm PAC', r2['item_class'], "an item the firm itself reports is its own class, never 'firm PAC'", r2['ld203_filing_uuid'])
    add('gifts.tsv', key, 'item_class (new column)', '', r2['item_class'], 'item 1: class of every item', (r2['pac_filing'] or r2['fec_filing_and_line'])[:120]) if r2['item_class'] != 'lobbyist contribution' and r2['counted'] == 'yes' else None
b1 = {r['member']: r for r in T('tables-v1/by_member.tsv')}
b2 = {r['member']: r for r in T('tables/by_member.tsv')}
for m in b1:
    for c in b1[m]:
        if c in b2[m] and b1[m][c] != b2[m][c]:
            add('by_member.tsv', m, c, b1[m][c], b2[m][c], 'follows from the gifts.tsv changes for this member', 'tables/gifts.tsv')
add('READ_SUMMARY.txt', 'Anthropic total, the eight', 'printed total', '$10,000', 'by script from tables/by_member.tsv', 'v1 typed a total that did not equal the rows ($9,500); v2 prints only numbers summed by tools/summary2.py', 'tables-v1/READ_SUMMARY_v1.txt')
for c in T('tables/coverage.tsv'):
    add('coverage.tsv', c['committee_id'] + ' ' + c['committee'], 'coverage end', 'v1: reports to Oct. 14, 2026 (House), Sept. 30 (Scott, Warren), Fight and Win Fund Dec. 31, 2025; no 48-hour notices', c['coverage_end'] + ' (' + c['coverage_basis'] + ')',
        'item 3: one window for all, every report and notice on file as of 2026-11-30', c['last_report'])
with open(os.path.join(O, 'CHANGES_v2.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['table', 'key', 'field', 'old', 'new', 'why', 'source'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out), collections.Counter((o['table'], o['field']) for o in out))
for o in out:
    if o['table'] == 'gifts.tsv' and not o['field'].startswith('item_class'): print(o['key'][:70], '|', o['field'], '|', o['old'][:60], '=>', o['new'][:70])
