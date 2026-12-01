"""v11 (brief r7 C): the shared joint committee One Team Senate Majority (C00897918), verified on its own filings, as context only.
Reads: the committee's own FEC reports on disk (research/money-trace-20261126/filings/C00897918/*.fec, 2025-26), its latest statement of organisation
(pages/fec-C00897918-2010870-F1A.fec, Form 1 amendment of Sept. 4, 2026), the lake's committee and candidate masters for the participants
(pages/lake-cm26-onet-participants.tsv, lake-cn26-onet-participants.tsv), Scott's committees' own reports on disk, tables/gifts.tsv (the nine).
Writes: tables/shared_jfc_context.tsv (one row per line naming Anthropic; no street addresses), tables/shared_jfc_participants.tsv,
tables/shared_jfc_transfers.tsv, tables/shared_jfc_scott_shares.tsv (every share memo on Scott's reports from it).
Rule (R38, the project's): a joint committee shared with other candidates counts for a member only by the share his own committee reports.
Run: python3 -I tools/shared_jfc.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
T, P = HERE / 'tables', HERE / 'pages'
FD = Path((_RC + '/research/money-trace-20261126/filings'))
JFC = 'C00897918'
SCOTT = {'C00540302': 'campaign', 'C00776526': 'Victory Fund', 'C00495887': 'leadership PAC', 'C00827519': 'leadership PAC'}
ANTH = re.compile(r'\bANTHROPIC\b', re.I)


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def wt(name, rows, cols):
    with open(T / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def recs(p):
    return [[x.strip('"').strip() for x in l.split('\x1c')] for l in p.read_text(encoding='latin-1').split('\n') if l.strip()]


def hdr(p):
    h = [r for r in recs(p) if r[0].startswith('F3')][0]
    return h[0], h[13], h[14]


iso = lambda d: f'{d[:4]}-{d[4:6]}-{d[6:]}'
# ---- the committee's own reports: every itemized line naming Anthropic (employer or occupation), and every transfer out
reps = sorted(FD.glob(f'{JFC}/*.fec'))
assert len(reps) == 8, reps
ctx, xfer, report_rows = [], [], []
nine = rd(T / 'gifts.tsv')
nine_key = {(g['surname'].upper().replace('-', ' ').split()[-1], g['first'].upper()): g for g in nine}
for p in reps:
    form, frm, to = hdr(p)
    rr = recs(p)
    report_rows.append((p.stem, form, iso(frm), iso(to)))
    for r in rr:
        if r[0].startswith('SA') and len(r) > 24 and r[5] == 'IND' and (ANTH.search(r[23]) or ANTH.search(r[24])):
            sur, first = r[7].upper(), r[8].upper()
            k = (sur.replace('-', ' ').split()[-1], first)
            g9 = [g for g in nine if (g['surname'].upper().replace('-', ' ').split()[-1], g['first'].upper()) == k]
            ctx.append({'committee_id': JFC, 'committee': 'ONE TEAM SENATE MAJORITY', 'report_file': p.stem, 'report_period': f'{iso(frm)} to {iso(to)}',
                        'tran_id': r[2], 'line': r[0], 'date': iso(r[19]), 'usd': f'{Decimal(r[20]):.2f}', 'aggregate_as_filed': r[21],
                        'name_as_filed': f'{r[7]}, {r[8]}' + (f' {r[9]}' if r[9] else ''), 'employer_as_filed': r[23], 'occupation_as_filed': r[24],
                        'earmark_memo': r[-2] if len(r) > 40 else '', 'among_the_nine': 'yes' if g9 else 'no',
                        'nine_victory_fund_dates': '; '.join(sorted(g['date'] for g in g9)),
                        'share_on_scotts_reports': '', 'counted_for_scott': 'no: shared joint committee; R38 counts only the share his own committee reports'})
        if r[0].startswith('SB22') or r[0].startswith('SB21') and False:
            pass
        if r[0][:4] == 'SB22':
            xfer.append({'report_file': p.stem, 'report_period': f'{iso(frm)} to {iso(to)}', 'date': iso(r[19]), 'usd': f'{Decimal(r[20]):.2f}',
                         'recipient': r[6], 'recipient_id': r[24] if len(r) > 24 else '', 'purpose': r[22] if len(r) > 22 else '',
                         'scott_committee': SCOTT.get(r[24] if len(r) > 24 else '', '')})
# ---- Scott's committees' own reports: every line from the shared committee, and its share memos (SA12 memo X under a JFC transfer)
shares = []
for cid in SCOTT:
    for p in sorted(FD.glob(f'{cid}/*.fec')):
        form, frm, to = hdr(p)
        rr = recs(p)
        parents = {r[2] for r in rr if r[0].startswith('SA') and len(r) > 6 and 'ONE TEAM SENATE MAJORITY' in r[6].upper()}
        for r in rr:
            if not r[0].startswith('SA'):
                continue
            if r[2] in parents:
                shares.append({'committee_id': cid, 'scott_committee': SCOTT[cid], 'report_file': p.stem, 'report_period': f'{iso(frm)} to {iso(to)}', 'kind': 'transfer',
                               'date': iso(r[19]), 'usd': r[20], 'name_as_filed': r[6], 'employer_as_filed': '', 'memo': r[22] if len(r) > 22 else ''})
            elif len(r) > 3 and r[3] in parents:
                shares.append({'committee_id': cid, 'scott_committee': SCOTT[cid], 'report_file': p.stem, 'report_period': f'{iso(frm)} to {iso(to)}', 'kind': 'share memo',
                               'date': iso(r[19]), 'usd': r[20], 'name_as_filed': f'{r[7]}, {r[8]}', 'employer_as_filed': r[23] if len(r) > 23 else '', 'memo': r[22] if len(r) > 22 else ''})
assert shares, 'control: the reading finds the shared committee on Scott’s reports'
names18 = {(c['name_as_filed'].split(',')[0].upper().replace('-', ' ').split()[-1], c['name_as_filed'].split(',')[1].split()[0].upper()) for c in ctx}
def nk(n):
    sur, _, first = n.partition(',')
    return ((sur.upper().replace('-', ' ').split() or [''])[-1], (first.split() or [''])[0].upper())
memo_hits = [s for s in shares if s['kind'] == 'share memo' and (nk(s['name_as_filed']) in names18 or ANTH.search(s['employer_as_filed']))]
assert nk('Lofgren, Peter') in names18   # control: the name key matches a giver of the shared committee
for c in ctx:
    c['share_on_scotts_reports'] = 'none through Sept. 30, 2026'
assert not memo_hits, memo_hits
wt('shared_jfc_context.tsv', ctx, list(ctx[0].keys()))
wt('shared_jfc_transfers.tsv', xfer, list(xfer[0].keys()))
wt('shared_jfc_scott_shares.tsv', shares, list(shares[0].keys()))
# ---- participants, from the statement of organisation (Form 1 F1S lines), named from the lake's masters
f1 = recs(P / 'fec-C00897918-2010870-F1A.fec')
assert f1[1][0] == 'F1A' and f1[1][1] == JFC and f1[1][14] == '20260904'
cm = {r['cmte_id']: r for r in rd(P / 'lake-cm26-onet-participants.tsv')}
cn = {r['cand_id']: r for r in rd(P / 'lake-cn26-onet-participants.tsv')}
parts = []
for r in f1:
    if r[0] == 'F1S':
        c = cm.get(r[3], {})
        cand = cn.get(c.get('cand_id', ''), {})
        parts.append({'participant_id': r[3], 'participant': r[2], 'designation': c.get('cmte_dsgn', ''), 'type': c.get('cmte_tp', ''),
                      'candidate': cand.get('cand_name', ''), 'office': cand.get('cand_office', ''), 'state': cand.get('cand_office_st', ''),
                      'scott_committee': SCOTT.get(r[3], '')})
wt('shared_jfc_participants.tsv', parts, list(parts[0].keys()))
# ---- summary for build_tables (facts) and the reply
people = {(c['name_as_filed'].split(',')[0].upper().replace('-', ' ').split()[-1], c['name_as_filed'].split(',')[1].split()[0].upper()) for c in ctx}
nine_in = sorted({c['name_as_filed'] for c in ctx if c['among_the_nine'] == 'yes'})
print('lines', len(ctx), 'usd', sum(Decimal(c['usd']) for c in ctx), 'people', len(people), 'first', min(c['date'] for c in ctx), 'last', max(c['date'] for c in ctx))
print('of the nine:', len({(n.split(',')[0].upper().replace('-', ' ').split()[-1]) for n in nine_in}), nine_in)
print('participants', len(parts), 'scott:', [p['participant'] for p in parts if p['scott_committee']])
print('reports', report_rows[-1], 'transfers', len(xfer), 'to scott', [(x['date'], x['usd'], x['recipient']) for x in xfer if x['scott_committee']])
print('share lines on scott reports', sum(1 for s in shares if s['kind'] == 'share memo'), 'transfers', sum(1 for s in shares if s['kind'] == 'transfer'), 'memo hits 0')
