#!/usr/bin/env python3
"""v4 (round 4): where v2/v3 collapse lines, and an audit of every counted gift of v3 for other lines of the same person, member and date.
 (a) LD-203: gifts2's key (registrant, filer, member, payee, date, amount, contributor) drops a second identical item in the same current report.
 (b) committee lines: recipient2's key (committee, name, date, amount, line type, memo flag) drops a second line of the same name, day and amount
     (a primary/general split, for one), although every report read is the version in force.
 (c) every counted gift of tables-v3/gifts.tsv: every other line (reports, notices, lake bulk, conduit lines) of the same person (v2 or v3 name test)
     to any of the member's committees on the same date, read with its election code, memo and amount, and classified.
Writes work/dup4_ld203.tsv, work/dup4_lines.tsv, work/dup4_counted_audit.tsv (no street; city/state only)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import json, os, sys, csv, glob, collections, re, subprocess
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(O, 'tools')); sys.dont_write_bytecode = True
import namematch3 as NM, decide3
csv.field_size_limit(10**9)
src = open(os.path.join(O, 'tools/gifts2.py')).read()
CMTE = eval('dict(' + src.split('CMTE = dict(')[1].split('\nPAYEE = dict(')[0].rstrip().rstrip(')') + ')')
C2M = {c: m for m, v in CMTE.items() for c, _ in v}
PROJ = (_RC + '/research/money-trace-20261126/filings')
def W(name, rs, cols):
    with open(os.path.join(O, name), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rs)
# ---------------------------------------------------------------- (a) LD-203 items
GR = json.load(open(os.path.join(O, 'tables-v3/_gifts_raw.json')))['rows']
reps = {}
for fp in sorted(glob.glob(os.path.join(O, 'raw/ld203/*.json'))):
    for r in json.load(open(fp))['results']: reps[r['filing_uuid']] = r
uu = {x['ld203_uuid'] for x in GR}
la = []
for u in uu:
    r = reps.get(u)
    if not r: continue
    c = collections.Counter((it.get('payee_name'), it.get('honoree_name'), it.get('date'), it.get('amount'), it.get('contributor_name')) for it in r.get('contribution_items') or [] if it.get('contribution_type') == 'feca')
    for k, n in c.items():
        if n > 1 and any(x['ld203_uuid'] == u and x['ld203_date'] == k[2] and abs(float(x['amount']) - float(k[3])) < 0.005 for x in GR):
            la.append(dict(ld203_uuid=u, filer=' '.join(v for v in [(r.get('lobbyist') or {}).get('first_name'), (r.get('lobbyist') or {}).get('last_name')] if v) or r['registrant']['name'],
                           payee=k[0], honoree=k[1], date=k[2], amount=k[3], items_on_report=n, rows_in_v3=sum(1 for x in GR if x['ld203_uuid'] == u and x['ld203_date'] == k[2] and abs(float(x['amount']) - float(k[3])) < 0.005)))
W('work/dup4_ld203.tsv', la, ['ld203_uuid', 'filer', 'payee', 'honoree', 'date', 'amount', 'items_on_report', 'rows_in_v3'])
print('(a) LD-203 identical items within one current report, bound to the eight:', len(la))
for x in la: print('   ', x)
# ---------------------------------------------------------------- lines
A = [a for a in json.load(open(os.path.join(O, 'work/fec_lines2.json')))['A'] if a['cid'] in C2M]
CL = decide3.conduit_lines(O, C2M)
def ptr(a):
    if a['src'] == 'efile': return f"file {a['file']} line {a['line_no']}"
    if a['src'].startswith('conduit'): return decide3.conduit_fec(a)
    return f"FEC bulk file {a['file']} image {a.get('image')} sub_id {a.get('sub_id')}"
# (b) collapse groups under recipient2's key, among lines the v3 matcher ties to a roster name
P = json.load(open(os.path.join(O, 'work/people3.json')))
IX = NM.Index([(k, NM.person(p['first'], p['middle'], p['last'], p['nickname'])) for k, p in P.items()])
F = [a for a in A if a.get('kind') != 'notice' or (a.get('after_last_report') == 'yes' and not a.get('notice_repeat'))]
grp = collections.defaultdict(list)
for a in F:
    if a['amount'] <= 0: continue
    grp[(a['cid'], a['name'], a['date'], a['amount'], a['line'], a['memo'])].append(a)
lb = []
for k, v in grp.items():
    if len(v) < 2: continue
    hits = IX.find(v[0]['name'])
    if not hits: continue
    lb.append(dict(member=C2M[k[0]], committee_id=k[0], name_as_filed=k[1], date=k[2], amount=k[3], line=k[4], memo=k[5], lines=len(v), pointers=' ; '.join(ptr(a) for a in v),
                   employer=v[0]['employer'], city_state=f"{v[0].get('city', '')} {v[0].get('state', '')}", roster=' / '.join(f"{P[h[0]]['first']} {P[h[0]]['last']} ({P[h[0]]['registrant'][:20]})" for h in hits[:3])))
W('work/dup4_lines.tsv', lb, ['member', 'committee_id', 'name_as_filed', 'date', 'amount', 'line', 'memo', 'lines', 'pointers', 'employer', 'city_state', 'roster'])
print('(b) line groups collapsed by the v2/v3 key whose name matches a roster person:', len(lb), 'lines dropped:', sum(x['lines'] - 1 for x in lb))
# ---------------------------------------------------------------- election codes from the .fec files (e-filed lines), lake for bulk lines
_cache = {}
def efline(cid, fn, n):
    p = f'{PROJ}/{cid}/{fn}.fec'
    if not os.path.exists(p): p = os.path.join(O, 'fec/files', cid, f'{fn}.fec')
    if p not in _cache:
        raw = open(p, 'rb').read().decode('latin-1').replace('\r\n', '\n').replace('\r', '\n').split('\n'); _cache[p] = raw
    ln = _cache[p][int(n) - 1]
    x = ln.split('\x1c') if '\x1c' in ln else next(csv.reader([ln]))
    g = lambda i: x[i].strip().strip('"') if i < len(x) else ''
    return (g(17) + ' ' + g(18)).strip() if g(0).upper().startswith('SA') else (g(20) + ' ' + g(21)).strip()
def bulkpgi(sub_ids):
    if not sub_ids: return {}
    q = "select sub_id, transaction_pgi, memo_text from lake.fec_individual_contributions_2024 where sub_id in (" + ','.join("'" + str(int(s)) + "'" for s in sub_ids) + ")"
    r = subprocess.run(['lake-psql', '-At', '-F', '\t', '-c', q], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    return {l.split('\t')[0]: l.split('\t')[1:] for l in r.stdout.splitlines() if l}
# ---------------------------------------------------------------- (c) counted gifts of v3
G = [g for g in csv.DictReader(open(os.path.join(O, 'tables-v3/gifts.tsv')), delimiter='\t') if g['counted'] == 'yes']
PERS = decide3.persons_by_giver(O)
BYM = collections.defaultdict(list)
for a in A + CL: BYM[(C2M[a['cid']], a['date'])].append(a)
au, bulk = [], set()
for g in G:
    own = g['fec_filing_and_line']
    d = g['committee_date'] or g['gift_date']
    p = PERS.get(g['giver'])
    org = 'lobbyist' not in g['item_class']
    others = []
    for a in BYM[(g['member'], d)]:
        if org: ok = bool(re.search(r'BROWNSTEIN|BHFS|\bBGR\b|ANTHROP|TIBER|NICKLES|NAVIGATORS', (a['name'] or '').upper())) and 'lobbyist' not in g['item_class']
        else: ok = NM.old_same(a['name'], g['giver']) or bool(p and NM.wide(a['name'], p))
        if not ok: continue
        me = (a['src'] == 'efile' and f"file {a['file']} line {a['line_no']}" in own) or (a['src'] != 'efile' and not a['src'].startswith('conduit') and f"image {a.get('image')}" in own and abs(a['amount'] - float(g['amount'])) < 0.005)
        others.append((me, a))
        if a['src'].startswith('lake'): bulk.add(a.get('sub_id'))
    au.append((g, others))
PG = bulkpgi(sorted(x for x in bulk if x))
rows = []
for g, others in au:
    mine = [a for me, a in others if me]
    rest = [a for me, a in others if not me]
    if not rest:
        rows.append(dict(member=g['member'], giver=g['giver'], side=g['client_side'], counted_amount=g['amount'], gift_date=g['gift_date'], on_lobbyist_report=g['on_lobbyist_report'], counted_line=g['fec_filing_and_line'][:120],
                         other_line='', other_amount='', other_election='', other_memo='', other_kind='', classification='no other line of this person, member and date', v3_right='yes'))
        continue
    for a in rest:
        el = efline(a['cid'], a['file'], a['line_no']) if a['src'] == 'efile' else (PG.get(str(a.get('sub_id')), [''])[0] if a['src'].startswith('lake') else 'conduit')
        mel = efline(mine[0]['cid'], mine[0]['file'], mine[0]['line_no']) if mine and mine[0]['src'] == 'efile' else (PG.get(str(mine[0].get('sub_id')), [''])[0] if mine and mine[0]['src'].startswith('lake') else '')
        mt = (a.get('memo_text') or '').upper()
        if a['src'].startswith('conduit'): cl = 'conduit copy (the conduit\'s line of a gift the committee lists)'
        elif a.get('kind') == 'notice': cl = '48-hour notice line (the report line is the record)'
        elif a['amount'] < 0 or re.search(r'REFUND', mt + (a.get('purpose') or '').upper()): cl = 'refund'
        elif re.search(r'REDESIG|REATTRIB', mt): cl = 'redesignation or reattribution memo'
        elif a.get('memo') == 'X': cl = 'memo line (' + (a.get('memo_text') or '')[:60] + ')'
        elif el and mel and el[:1] != mel[:1]: cl = f'second gift, other election ({el} beside {mel})'
        else: cl = 'second gift line (same election or election not shown)'
        real = cl.startswith('second gift')
        rows.append(dict(member=g['member'], giver=g['giver'], side=g['client_side'], counted_amount=g['amount'], gift_date=g['gift_date'], on_lobbyist_report=g['on_lobbyist_report'], counted_line=g['fec_filing_and_line'][:120] + (f' [election {mel}]' if mel else ''),
                         other_line=ptr(a), other_amount='%.2f' % a['amount'], other_election=el, other_memo=(a.get('memo') or '') + ' ' + (a.get('memo_text') or '')[:60], other_kind=a.get('kind') or a['src'],
                         classification=cl, v3_right='NO: a second real gift line is not counted' if real else 'yes (not a second gift)'))
W('work/dup4_counted_audit.tsv', rows, ['member', 'giver', 'side', 'counted_amount', 'gift_date', 'on_lobbyist_report', 'counted_line', 'other_line', 'other_amount', 'other_election', 'other_memo', 'other_kind', 'classification', 'v3_right'])
print('(c) counted gifts', len(G), 'with another line of the same person, member and date:', len({(r['member'], r['giver'], r['gift_date'], r['counted_amount']) for r in rows if r['other_line']}))
print('   ', collections.Counter(r['classification'].split(' (')[0] for r in rows))
for r in rows:
    if r['other_line']: print('   ', r['member'], r['giver'], r['counted_amount'], r['gift_date'], '|', r['other_line'], r['other_amount'], r['other_election'], '|', r['classification'][:70], '|', r['v3_right'])
