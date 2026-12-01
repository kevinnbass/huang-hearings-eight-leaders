#!/usr/bin/env python3
"""v3: tables/in_doubt.tsv and tables/candidates_v3.tsv (counts) from tables/recipient_side.tsv (v3), tables/gifts.tsv; the reverse check
(work/reverse3.tsv: every counted gift whose committee line agrees with the lobbyist's name only by initial or differently in the first name)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, os, re, collections, json
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv.field_size_limit(10**9)
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
RS, G = T('tables/recipient_side.tsv'), T('tables/gifts.tsv')
R = json.load(open(os.path.join(O, 'work/roster.json')))
SIDE = {g['registrant_id']: g['side'] for g in R.values()}
def W(name, rs, cols):
    with open(os.path.join(O, name), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rs)
# ---------------------------------------------------------------- one decision per (line, lobbyist): the rows read
seen, read = set(), []
for r in RS:
    if not r['lobbyist']: continue
    k = (r['fec'], r['lobbyist_id'], r['registrant_id'])
    if k in seen: continue
    seen.add(k); read.append(r)
def cat(r):
    d = r['decision']
    if d.startswith('in doubt'): return 'in doubt' if d == 'in doubt' else 'in doubt, outside registration'
    if d.startswith('tied'): return 'tied, outside registration'
    return d
C = collections.Counter((SIDE[int(r['registrant_id'])], cat(r)) for r in read)
cnt = []
for s in ('anthropic', 'nvidia'):
    for d in sorted({k[1] for k in C}):
        cnt.append(dict(company=s, decision=d, lines=C.get((s, d), 0)))
    cnt.append(dict(company=s, decision='ALL candidates read', lines=sum(v for k, v in C.items() if k[0] == s)))
W('tables/candidates_v3.tsv', cnt, ['company', 'decision', 'lines'])
# ---------------------------------------------------------------- in doubt (inside a registration on the line's date, and outside)
ID = [dict(r, company=SIDE[int(r['registrant_id'])]) for r in read if r['decision'].startswith('in doubt')]
ID.sort(key=lambda r: (r['decision'] != 'in doubt', r['member'], r['date']))
# context for each in-doubt line inside a registration: other lines of the same surname and first name, same state, in the lake's 2023-24 bulk file
# (any committee), with the employers they give and whether one names the line's firm. Context only: never a tie by itself.
import subprocess, io, sys
sys.path.insert(0, os.path.join(O, 'tools')); sys.dont_write_bytecode = True
import namematch3 as NM
FW = {72111: r'AVENUE SOL', 85071: r'NAVIGATORS', 320918: r'KOUNTOUPES', 400534596: r'THORN RUN', 401103500: r'FIERCE', 401104288: r'BALLARD', 401104982: r'AQUIA', 401105158: r'TOWER 19',
      401106285: r'CONTINENTAL', 5357: r'\bBGR\b', 7257: r'BROWNSTEIN|\bBHFS\b', 20744: r'TIBER CREEK', 293335: r'NICKLES', 401104734: r'VOGEL'}
for r in ID:
    r['context_other_lines'] = ''
    if r['decision'] != 'in doubt': continue
    lt, gt = NM.split_line(r['name_as_filed'])
    pre = (' '.join(lt) + ', ' + (gt[0] if gt else '')).lower().replace("'", "''")
    st = r['city_state'].split()[-1] if r['city_state'].split() else ''
    q = (f"select employer, city, count(*) from lake.fec_individual_contributions_2024 where lower(name_) >= '{pre}' and lower(name_) < '{pre}~' and state = '{st}' group by 1, 2 order by 3 desc limit 12")
    out = subprocess.run(['lake-psql', '-At', '-F', '\t', '-c', q], capture_output=True, text=True)
    if out.returncode: r['context_other_lines'] = 'lake query failed'; continue
    rows = [l.split('\t') for l in out.stdout.splitlines() if l]
    firm = [x for x in rows if re.search(FW.get(int(r['registrant_id']), '^$'), (x[0] or '').upper())]
    r['context_other_lines'] = (f"lake 2023-24 bulk, same name and state {st}: {sum(int(x[2]) for x in rows)} lines; " + ('; '.join(f"{x[0] or '-'} ({x[1]}) x{x[2]}" for x in rows[:6])) +
                                (f"; {sum(int(x[2]) for x in firm)} name the firm" if firm else '; none names the firm')) if rows else f'lake 2023-24 bulk: no line of this name in {st}'

W('tables/in_doubt.tsv', ID, ['member', 'committee_id', 'committee', 'date', 'amount', 'name_as_filed', 'employer_as_filed', 'occupation_as_filed', 'city_state', 'fec', 'firm', 'company', 'side',
                              'lobbyist', 'lobbyist_id', 'match_basis', 'decision', 'status', 'would_need', 'source_kind', 'context_other_lines'])
# ---------------------------------------------------------------- reverse: counted gifts whose name agreement a stricter reading would question
rev = [dict(member=g['member'], giver=g['giver'], side=g['client_side'], amount=g['amount'], gift_date=g['gift_date'], on_lobbyist_report=g['on_lobbyist_report'], fec=g['fec_filing_and_line'][:200], match_basis=g['match_basis'])
       for g in G if g['counted'] == 'yes' and 'stricter reading' in g['match_basis']]
W('work/reverse3.tsv', rev, ['member', 'giver', 'side', 'amount', 'gift_date', 'on_lobbyist_report', 'fec', 'match_basis'])
print('read', len(read), dict(C)); print('in doubt', len(ID), 'inside registration', sum(1 for r in ID if r['decision'] == 'in doubt')); print('reverse', len(rev))
for r in rev: print('  REV', r['member'], r['giver'], r['amount'], r['on_lobbyist_report'], r['match_basis'][-90:])
