#!/usr/bin/env python3
"""v2 final tables (round 2, 2026-11-30). Reads tables/_gifts_raw.json (tools/gifts2.py), work/recipient_rows.json (tools/recipient2.py),
work/fec_lines2.json (tools/fec_lines2.py), work/pac_lines2.json (tools/fec_pacfiles2.py), fec/api/schedb-from-*.json, work/roster.json,
raw/ld203/*.json, tables/coverage.tsv, tables-v1/gifts.tsv. Writes (to work/plant2/ with --plant) tables/gifts.tsv, tables/by_member.tsv, tables/aliases.tsv,
tables/payments_to_givers.tsv, tables/date_straddles.tsv, tables/nonfeca_items.tsv.

Rules (one for all eight, both companies):
 * Window: every report and notice on file as of the run, from 2023-01-01 (coverage.tsv gives each committee's last date).
 * Date (ruling R199): an individual's gift is dated by the receiving committee (its line under the giver's own name: the nearest within
   75 days of the LD-203 date, else the only line of that amount within the LD-203 report's half-year); a PAC's gift by the PAC's own
   report; with no such line, the LD-203 date. That date decides the registration test and the named-lobbyist quarter.
 * Counted: a money gift by a lobbyist (incl. the lobbyist's attributed share of a firm LLC's contribution, shown in its own column) or
   by a firm's registered PAC, inside the firm's registration for the company on the deciding date, not refunded, reimbursed or
   uncashed. Shown apart, never added: in-kind items (event costs), items paid back, items reported by the firm itself (not its PAC),
   the company's own PAC, items before/after a registration."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, json, os, re, glob, collections, datetime
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); _sys.dont_write_bytecode = True
import namematch3 as NM3
WIDE = _os.environ.get('V3_MATCH') == 'new'
assert _os.environ.get('V3_MATCH') in ('old', 'new'), 'set V3_MATCH=old|new'
V3 = _os.environ['V3_OUT']
import decide3
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
MEMBERS = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
NAME = dict(mast='Brian Mast', meeks='Gregory Meeks', crawford='Rick Crawford', himes='Jim Himes', moolenaar='John Moolenaar', khanna='Ro Khanna', scott='Tim Scott', warren='Elizabeth Warren')
src = open(os.path.join(O, 'tools/gifts2.py')).read()
CMTE = eval('dict(' + src.split('CMTE = dict(')[1].split('\nPAYEE = dict(')[0].rstrip().rstrip(')') + ')')
PAYEE = eval('dict(' + src.split('PAYEE = dict(')[1].split('\nHONOR = dict(')[0].split('  #', 1)[-1].split('\n', 1)[1].rstrip().rstrip(')') + ')')
HONOR = eval('dict(' + src.split('HONOR = dict(')[1].split('\nBROAD = dict(')[0].split('  #', 1)[-1].split('\n', 1)[1].rstrip().rstrip(')') + ')')
C2M = {c: m for m, v in CMTE.items() for c, _ in v}
R = json.load(open(os.path.join(O, 'work/roster.json')))
REG = collections.defaultdict(list)
for g in R.values(): REG[g['registrant_id']].append(g)
def U(x): return re.sub(r'\s+', ' ', (x or '').upper()).strip()
def nrm(x): return re.sub(r'[^A-Z0-9]+', ' ', U(x)).strip()
def quarter(d): return f'{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}'
def days(a, b): return abs((datetime.date.fromisoformat(a) - datetime.date.fromisoformat(b)).days)
def in_reg(g, d): return bool(d) and g['eff'] <= d and (not g['term'] or d <= g['term'])
def named_on(g, lid, d):
    ent = g['quarters'].get(quarter(d), {}).get(str(lid))
    if ent and ent[1] <= d <= ent[2]: return 'yes'
    return 'no' if quarter(d) in g['quarters'] else 'no (no LD-1/LD-2 yet for ' + quarter(d) + ')'
D = json.load(open(os.path.join(O, 'work/fec_lines2.json')))
A, B = D['A'], D['B']
import sys
PLANT = '--plant' in sys.argv      # controls: a planted refund to a counted lobbyist, a planted same-surname line beside an LD-203-only item; writes to work/plant2/
OUTD = _os.environ.get('V3_PLANT_OUT') if PLANT else V3; os.makedirs(OUTD, exist_ok=True)
if PLANT:
    B.append(dict(src='efile', cid='C00434191', file='PLANT', line_no=1, line='SB20A', tran='P1', back_ref='', entity='IND', payee='ROSENSTOCK, JASON', city='', state='', date='2026-05-01', amount=500.0,
                  purpose='CONTRIBUTION REFUND', category='', to_committee_id='', memo='', memo_text='', covers_to=''))
    A.append(dict(src='efile', kind='report', cid='C00632257', committee='', file='PLANT', line_no=2, line='SA11AI', tran='P2', back_ref='', entity='IND', name='STEINMETZ, PLANTED', city='', state='',
                  date='2025-11-20', amount=125.0, purpose='', employer='', occupation='', donor_committee_id='', donor_committee='', memo='', memo_text='', covers_from='', covers_to='', report_type='', addr_h=''))
AX = {(a['file'], str(a['line_no'])): a for a in A if a['src'] == 'efile'}
AT = {(a['file'], a['tran']): a for a in A if a['src'] == 'efile' and a['tran']}
AI = collections.defaultdict(list)          # an image (page) holds several lines
for a in A:
    if a['src'] != 'efile': AI[('bulk', str(a.get('image')))].append(a)
BYC = collections.defaultdict(list)
for a in A:
    if a.get('notice_repeat'): continue
    BYC[a['cid']].append(a)
V1F = {(str(a['file']), str(a['line_no'])) for a in json.load(open(os.path.join(O, 'work/fec_lines.json'))) if a['src'] == 'efile'}
COV = {c['committee_id']: c for c in T('tables-v2/coverage.tsv')}
PL = json.load(open(os.path.join(O, 'work/pac_lines2.json')))
PACID = {'C00359588': 5357, 'C00390583': 7257, 'C00946111': 401108320}      # PAC -> registrant (BGR, Brownstein, Anthropic)
def person_parts(n):
    n = U(n)
    if ',' in n: last, first = nrm(n.split(',')[0]), nrm(n.split(',')[1])
    else:
        p = nrm(n).split(); last, first = (p[-1] if p else ''), (p[0] if p else '')
    return last, first
def same_person(line_name, giver):
    last, first = person_parts(line_name); gt = [t for t in nrm(giver).split() if len(t) > 1]
    return (bool(last) and all(t in gt for t in last.split()) and bool(first[:1]) and any(t[0] == first[0] for t in gt if t not in last.split())) or bool(WIDE and giver in PERS and NM3.wide(line_name, PERS[giver]))
PERS = decide3.persons_by_giver(O) if WIDE else {}
def half(d):
    y = d[:4]; return (f'{y}-01-01', f'{y}-06-30') if d[5:7] <= '06' else (f'{y}-07-01', f'{y}-12-31')
def lines_of(fec, amount=None, date=''):
    out = []
    for part in (fec or '').split(' + '):
        m = re.match(r'file (\d+) line (\d+)', part)
        if m and (m.group(1), m.group(2)) in AX: out.append(AX[(m.group(1), m.group(2))])
        m = re.match(r'FEC bulk file (\d+) image (\d+)', part)
        if m and ('bulk', m.group(2)) in AI:
            c = [a for a in AI[('bulk', m.group(2))] if a['name'] and U(a['name']) in U(fec)]
            c = [a for a in c if amount is None or abs(a['amount'] - amount) < 0.005] or c
            c.sort(key=lambda a: (a['date'] != date, a['date']))
            if c: out.append(c[0])
        if WIDE:
            out += decide3.conduit_ref(part)
    return out
def fmt(a):
    if a.get('src', '').startswith('conduit'): return decide3.fmt_conduit(a)
    if a['src'] == 'efile': return f"file {a['file']} line {a['line_no']} ({a['line']}{', memo' if a['memo'] == 'X' else ''}{', 48-hour notice' if a['kind'] == 'notice' else ''}; ${a['amount']:,.2f}) {a['cid']} {a['name']}"
    return f"FEC bulk file {a['file']} image {a.get('image')} ({a['src'].split(':')[1]}; ${a['amount']:,.2f}) {a['cid']} {a['name']}"
# ------------------------------------------------------------------ base rows: one per LD-203 item, one per committee-only line
GR = json.load(open(os.path.join(V3, '_gifts_raw.json')))['rows']
items = {}
for x in GR:
    k = (x['ld203_uuid'], x['member'], x['giver'], x['ld203_date'], x['amount'], x['payee_as_filed'])
    items.setdefault(k, dict(x, sides_v1=[]))['sides_v1'].append((x['side'], x['status'], x['reason'], x.get('named_that_quarter', '')))
base = []
for k, x in items.items():
    org = x['filer_type'] != 'lobbyist'
    ih = x['registrant_id'] in (401108320, 401109419)
    cpac = 'PAC' in U(x['contributor_as_filed']) or 'POLITICAL ACTION' in U(x['contributor_as_filed'])
    kind = 'company PAC' if ih else ('firm PAC' if org and cpac else ('firm itself' if org else 'lobbyist'))
    ls = lines_of(x.get('fec'), float(x['amount']), x.get('committee_date') or '')
    base.append(dict(member=x['member'], giver=x['giver'], contributor_as_filed=x['contributor_as_filed'], firm=x['firm'], registrant_id=x['registrant_id'], lobbyist_id=x.get('lobbyist_id') or '',
                     kind=kind, amount=float(x['amount']), ld203_date=x['ld203_date'], ld203_uuid=x['ld203_uuid'], ld203_report=x['ld203_report'], lines=ls, committee_date=(ls[0]['date'] if ls else ''),
                     committee_match='nearest own-name line within 75 days (v1 rule)' if ls else '', v1=x['sides_v1'], source='LD-203'))
RR = json.load(open(os.path.join(V3, 'recipient_rows.json')))
if WIDE: decide3.conduit_lines(O, C2M)
for r in RR:
    if not r['status'].startswith(('candidate', 'company PAC')): continue
    a = lines_of(r['fec'], float(r['amount']), r['date'])
    kind = 'company PAC' if r['status'].startswith('company PAC') else ('firm PAC' if not r['lobbyist'] else 'lobbyist')
    if kind == 'company PAC' and not re.search(r'PAC|POLITICAL ACTION', U(r['name_as_filed'])): continue
    base.append(dict(member=r['member'], giver=r['lobbyist'] or r['name_as_filed'], contributor_as_filed=r['name_as_filed'], firm=r['firm'], registrant_id=r['registrant_id'], lobbyist_id=r['lobbyist_id'],
                     kind=kind, amount=float(r['amount']), ld203_date='', ld203_uuid='', ld203_report='', lines=a, committee_date=r['date'], committee_match='committee line (no LD-203 item)', v1=[], source='committee', rr=r))
# AnthroPAC LD-203 item and its committee line are one gift: drop the committee-only duplicate of a company PAC LD-203 item
ldcp = {(b['member'], b['lines'][0]['file'], str(b['lines'][0]['line_no'])) for b in base if b['source'] == 'LD-203' and b['lines']}
base = [b for b in base if not (b['source'] == 'committee' and b['lines'] and (b['member'], b['lines'][0]['file'], str(b['lines'][0]['line_no'])) in ldcp)]
# ------------------------------------------------------------------ individuals: the committee's line in the LD-203 half-year when none within 75 days
ext = []
for b in base:
    if b['kind'] != 'lobbyist' or b['lines'] or not b['ld203_date']: continue
    h0, h1 = half(b['ld203_date'])
    c = [a for cid, _ in CMTE[b['member']] for a in BYC.get(cid, []) if h0 <= a['date'] <= h1 and abs(a['amount'] - b['amount']) < 0.005 and same_person(a['name'], b['giver'])]
    if len(c) == 1:
        b['lines'] = c; b['committee_date'] = c[0]['date']
        b['committee_match'] = f"the only line under the lobbyist's own name of that amount in the LD-203 report's half-year ({h0} to {h1}); none within 75 days"
        ext.append(b)
# ------------------------------------------------------------------ PACs: the PAC's own report (R199)
usedp = set()
def pac_match(b):
    pac = {7257: 'C00390583', 5357: 'C00359588', 401108320: 'C00946111'}.get(int(b['registrant_id']))
    if not pac: return None
    cids = [c for c, _ in CMTE[b['member']]]
    ref = b['committee_date'] or b['ld203_date']
    c = [p for p in PL if p['pac'] == pac and p['to_committee_id'] in cids and abs(p['amount'] - b['amount']) < 0.005 and id(p) not in usedp and p['amount'] > 0]
    c.sort(key=lambda p: days(p['date'], ref))
    if c and days(c[0]['date'], ref) <= 120: usedp.add(id(c[0])); return [c[0]]
    # several same-day lines of the PAC summing to the item (in-kind parts)
    by = collections.defaultdict(list)
    for p in PL:
        if p['pac'] == pac and p['to_committee_id'] in cids and id(p) not in usedp: by[(p['date'], p['file'])].append(p)
    for (d, f), ps in by.items():
        if len(ps) > 1 and abs(sum(p['amount'] for p in ps) - b['amount']) < 0.005 and days(d, ref) <= 120:
            for p in ps: usedp.add(id(p))
            return ps
    return None
FW = {7257: r'BROWNSTEIN|\bBHFS\b', 5357: r'\bBGR\b', 401108320: r'ANTHROP', 401109419: r'NVIDIA'}
for b in base:
    b['pac'] = pac_match(b) if b['kind'] in ('firm PAC', 'company PAC', 'firm itself') else None
    # an organisation's item: its committee line is a line in the giver's (firm's or PAC's) name, same amount, nearest within 120 days
    # (v1's token match could take another organisation's line, or two lines summing to the amount)
    if b['kind'] != 'lobbyist' and b['source'] == 'LD-203':
        w = FW.get(int(b['registrant_id']), re.escape(U(b['firm']).split()[0]))
        ref = b['pac'][0]['date'] if b.get('pac') else b['ld203_date']
        c = sorted([a for cid, _ in CMTE[b['member']] for a in BYC.get(cid, []) if re.search(w, U(a['name'])) and abs(a['amount'] - b['amount']) < 0.005 and a['date'] and days(a['date'], ref) <= 120],
                   key=lambda a: (days(a['date'], ref), a.get('kind') == 'notice'))
        old = b['lines'][0]['date'] if b['lines'] else ''
        b['lines'] = c[:1]; b['committee_date'] = c[0]['date'] if c else ''
        if (c[0]['date'] if c else '') != old: b['committee_match'] = f"line in the giver's name, same amount, nearest within 120 days (v1 matched {old or 'none'})"
        else: b['committee_match'] = "line in the giver's name, same amount, nearest within 120 days" if c else ''
# PAC report lines matched to no row: their own rows (a PAC gift neither the firm's LD-203 nor the committee lists, or lists differently)
for p in PL:
    if id(p) in usedp or p['amount'] <= 0: continue
    rid = PACID[p['pac']]
    m = C2M.get(p['to_committee_id'])
    base.append(dict(member=m, giver=p['pac_name'], contributor_as_filed=p['pac_name'], firm=REG[rid][0]['registrant'] if REG.get(rid) else p['pac_name'], registrant_id=rid, lobbyist_id='',
                     kind='company PAC' if rid == 401108320 else 'firm PAC', amount=p['amount'], ld203_date='', ld203_uuid='', ld203_report='', lines=[], committee_date='', committee_match='',
                     v1=[], source='PAC report', pac=[p]))
    usedp.add(id(p))
# ------------------------------------------------------------------ payments by the committees to givers, firms and firm PACs (refunds, reimbursements)
FIRMRX = r'\bBGR\b|BROWNSTEIN|\bBHFS\b|THORN RUN|NAVIGATORS|TIBER CREEK|NICKLES|(?<!HOLTZMAN )\bVOGEL GROUP|THE VOGEL\b|KOUNTOUPES|FIERCE GOV|BALLARD PARTNERS|AQUIA|CONTINENTAL STRAT|AVENUE SOLUTIONS|TOWER 19'
PAY = []
for bl in B:
    if re.search(FIRMRX, U(bl['payee'])): PAY.append(dict(bl, hit='firm or firm PAC'))
SBF = []
for p in sorted(glob.glob(os.path.join(O, 'fec/api/schedb-from-*.json'))):
    for r in json.load(open(p))['results']:
        SBF.append(dict(src='FEC API schedule B', cid=r['committee_id'], file=str(r.get('file_number')), line_no=r.get('line_number'), line='SB' + str(r.get('line_number')), payee=r['recipient_name'],
                        date=(r['disbursement_date'] or '')[:10], amount=float(r['disbursement_amount']), purpose=r.get('disbursement_description') or '', memo=r.get('memo_code') or ''))
def paid_back(b):
    cids = [c for c, _ in CMTE[b['member']]]
    d0 = b['committee_date'] or b['ld203_date'] or (b['pac'][0]['date'] if b.get('pac') else '')
    hits = []
    if b['kind'] == 'lobbyist':
        for bl in B + SBF:
            if bl['cid'] in cids and bl['date'] >= d0 and same_person(bl['payee'], b['giver']): hits.append(bl)
    else:
        w = {7257: r'BROWNSTEIN|\bBHFS\b', 5357: r'\bBGR\b', 401108320: r'ANTHROP'}.get(int(b['registrant_id']), re.escape(U(b['firm'])[:12]))
        for bl in B:
            if bl['cid'] in cids and bl['date'] >= d0 and re.search(w, U(bl['payee'])): hits.append(bl)
    for p in PL:   # the PAC's own negative line (uncashed / voided): only for the gift whose date it names (e.g. 'Uncashed 9/2/25 Contribution')
        if not b.get('pac') or p['amount'] >= 0 or p['pac'] != b['pac'][0]['pac'] or p['to_committee_id'] not in cids: continue
        mm = re.search(r'(\d{1,2})/(\d{1,2})/(\d{2,4})', p['purpose'])
        if mm:
            y = mm.group(3); y = ('20' + y) if len(y) == 2 else y
            if f'{y}-{int(mm.group(1)):02d}-{int(mm.group(2)):02d}' != b['pac'][0]['date']: continue
        elif abs(p['amount'] + b['amount']) > 0.005: continue
        hits.append(dict(p, cid=p['pac'], payee=p['payee']))
    return hits
# ------------------------------------------------------------------ classify each base row
GD = collections.defaultdict(list)    # a refund answers only the giver's latest gift of that amount before it
for b in base:
    if b['kind'] == 'lobbyist': GD[(b['member'], nrm(b['giver']), round(b['amount'], 2))].append(b['committee_date'] or b['ld203_date'])
rows, straddle = [], []
for b in base:
    m = b['member']; rid = int(b['registrant_id'])
    pacd = b['pac'][0]['date'] if b.get('pac') else ''
    pacf = ' + '.join(f"{p['pac_name'][:12].strip()} {p['src']} file {p['file']} line {p['line_no']} ({p['report']}; {p['purpose']}; ${p['amount']:,.2f})" for p in b['pac']) if b.get('pac') else ''
    if b['kind'] == 'lobbyist': dd, basis = (b['committee_date'], "receiving committee's date (individual)") if b['committee_date'] else (b['ld203_date'], "LD-203 date (no committee line under the lobbyist's name)")
    elif pacd: dd, basis = pacd, "PAC's own report date (R199)"
    elif b['committee_date']: dd, basis = b['committee_date'], "receiving committee's date (no line on the PAC's own report found)"
    else: dd, basis = b['ld203_date'], 'LD-203 date (no PAC or committee line found)'
    inkind = bool(b.get('pac')) and all('IN-KIND' in U(p['purpose']) for p in b['pac'])
    llc = ''
    for a in b['lines']:
        if a['src'] == 'efile' and a['memo'] == 'X' and a.get('back_ref'):
            par = AT.get((a['file'], a['back_ref']))
            if par and 'LLC' in U(par['memo_text']) and par['entity'] in ('ORG', 'PTY', 'COM'):
                llc = f"attributed share of {par['name']}'s ${par['amount']:,.2f} of {par['date']} (file {par['file']} line {par['line_no']}: \"{par['memo_text'][:60]}\")"
    hits = paid_back(b)
    pb, pbtxt = '', ''
    for h in hits:
        pu = U(h['purpose'])
        if h['amount'] < 0 and 'UNCASHED' in pu: pb, pbtxt = 'uncashed', f"the PAC's own report voids it: {h['purpose']} (${h['amount']:,.2f}, {h['date']}, file {h['file']} line {h['line_no']})"
        elif re.search(r'REFUND|RETURN', pu) and abs(h['amount'] - b['amount']) < 1 and not any(d0b < d2 <= h['date'] for d2 in GD[(m, nrm(b['giver']), round(b['amount'], 2))] for d0b in [b['committee_date'] or b['ld203_date']]): pb, pbtxt = 'refunded', f"committee refund to the giver ${h['amount']:,.2f} on {h['date']} (file {h['file']} line {h['line_no']}, {h['purpose']})"
        elif inkind and abs(h['amount'] - b['amount']) < 1: pb, pbtxt = 'reimbursed', f"the committee paid {h['payee']} ${h['amount']:,.2f} on {h['date']} for \"{h['purpose']}\" (file {h['file']} line {h['line_no']})"
    ctx = '; '.join(f"committee paid {h['payee']} ${h['amount']:,.2f} on {h['date']} for \"{h['purpose']}\" (file {h['file']} line {h['line_no']})" for h in hits if pbtxt == '' or h['purpose'] not in pbtxt)
    if b['kind'] == 'lobbyist' and llc: cls = "lobbyist's attributed share of a firm LLC contribution"
    elif b['kind'] == 'lobbyist': cls = 'lobbyist contribution'
    elif b['kind'] == 'firm PAC': cls = 'firm PAC contribution' + (' (in-kind)' if inkind else '')
    elif b['kind'] == 'company PAC': cls = 'company PAC contribution'
    else: cls = "item on the firm's own LD-203 (the firm as giver, not its PAC)" + ('; on the PAC\'s own report as in-kind contributions (event costs)' if inkind else '')
    sides = REG.get(rid, [])
    # registration test on each available date
    dates = {k: v for k, v in (('LD-203', b['ld203_date']), ('committee', b['committee_date']), ('PAC report', pacd)) if v}
    for g in sides:
        res = {k: in_reg(g, v) for k, v in dates.items()}
        if len(set(res.values())) > 1:
            straddle.append(dict(member=m, giver=b['giver'], firm=b['firm'], side=g['side'], registration=f"{g['eff']} to {g['term'] or 'in force'}", amount='%.2f' % b['amount'],
                                 **{f'{k}_date': dates.get(k, '') for k in ('LD-203', 'committee', 'PAC report')}, inside_on=', '.join(k for k, v in res.items() if v), outside_on=', '.join(k for k, v in res.items() if not v),
                                 deciding_date=dd, deciding_basis=basis, rule_decides='inside: counted on this test' if in_reg(g, dd) else 'outside: not counted'))
    ins = [g for g in sides if in_reg(g, dd)]
    newcov = any(a['src'] == 'efile' and (a['file'], str(a['line_no'])) not in V1F for a in b['lines']) and b['source'] != 'LD-203'
    common = dict(member=m, committee=(b['lines'][0]['cid'] + ' ' + (COV.get(b['lines'][0]['cid'], {}).get('committee') or '')) if b['lines'] else (b['pac'][0]['to_committee_id'] + ' ' + COV.get(b['pac'][0]['to_committee_id'], {}).get('committee', '') if b.get('pac') else ''),
                  giver=b['giver'], contributor_as_filed=b['contributor_as_filed'], firm=b['firm'], item_class=cls, ld203_date=b['ld203_date'], committee_date=b['committee_date'], pac_report_date=pacd,
                  pac_filing=pacf, gift_date=dd, gift_date_basis=basis, amount='%.2f' % b['amount'], ld203_filing_uuid=b['ld203_uuid'], ld203_report=b['ld203_report'],
                  fec_filing_and_line=' + '.join(fmt(a) for a in b['lines']) or ("not on the receiving committee's reports on file" if b['source'] != 'PAC report' else "not on the receiving committee's reports on file"),
                  committee_match=b['committee_match'], on_lobbyist_report='yes' if b['ld203_uuid'] else 'no', on_committee_report='yes' if b['lines'] else 'no',
                  paid_back=pb or 'none found', paid_back_record=pbtxt, llc_attribution=llc, from_2024='yes' if dd >= '2024-01-01' else 'no', entered_with_v2_coverage='yes' if newcov else '',
                  v1_status='; '.join(f'{s or "-"}: {st} ({rs})' for s, st, rs, _ in b['v1']) if b['v1'] else ('counted (committee report only)' if b['source'] == 'committee' and not newcov and b['kind'] != 'company PAC' else ('shown apart' if b['kind'] == 'company PAC' and b['v1'] else 'not in v1')),
                  context=ctx, **({'match_basis': decide3.basis_for(b, PERS, RR)} if WIDE else {}))
    def reason_out(g=None):
        if b['kind'] == 'company PAC': return 'company PAC: shown apart, never added'
        if pb: return f'paid back ({pb}): ' + pbtxt
        if inkind or 'firm itself' in b['kind']: return ('in-kind (event costs), ' if inkind else '') + ("reported by the firm itself, not a money gift by a lobbyist or the firm's PAC" if b['kind'] == 'firm itself' else 'not a money gift')
        return ''
    if b['v1'] and all('superseded' in rs for _, _, rs, _ in b['v1']):
        rows.append(dict(common, client_side='-', named_for_client_that_quarter='', counted='no', reason='only on a superseded version of the LD-203 (the current version omits it); its committee line, if any, is read under its own row', shown_apart_as='superseded LD-203 version'))
        continue
    if not ins:
        why = 'outside the firm\'s registration on the gift\'s date (' + '; '.join(f"{g['side']} {g['eff']}" + (f" to {g['term']}" if g['term'] else '') for g in sides) + f'; date: {basis})' if sides else 'firm not on the roster'
        if b['source'] == 'committee' and b['kind'] != 'company PAC': continue
        ro = reason_out()
        rows.append(dict(common, client_side='-', named_for_client_that_quarter='', counted='no', reason=why + ('; also ' + ro if ro else ''), shown_apart_as='before or after registration'))
        continue
    for g in ins:
        nm = named_on(g, b['lobbyist_id'], dd) if b['kind'] == 'lobbyist' else ''
        ro = reason_out()
        sa = ''
        if b['kind'] == 'company PAC': sa = 'company PAC'
        elif pb == 'reimbursed' or inkind: sa = 'in-kind or reimbursed'
        elif pb: sa = pb
        elif b['kind'] == 'firm itself': sa = "firm's own item"
        bucket = '' if ro else ('firmpac' if b['kind'] == 'firm PAC' else ('named' if nm == 'yes' else 'other'))
        if bucket == 'other' and nm.startswith('no (no LD-1'): bucket = 'other'
        rows.append(dict(common, client_side=g['side'], named_for_client_that_quarter=nm, counted='no' if ro else 'yes',
                         reason=ro or {'firmpac': 'firm PAC money gift', 'named': 'lobbyist named for the client that quarter', 'other': 'lobbyist at a firm registered for the client, not named that quarter' + (' (the quarter\'s LD-2 is not yet filed)' if nm.startswith('no (no') else '')}[bucket],
                         shown_apart_as=sa, bucket=bucket))
# Keelen: the ruling's words for the one row decided by the half-year match
for r in rows:
    if r['giver'] == 'MATTHEW B. KEELEN' and r['member'] == 'mast':
        r['reason'] = ("not counted: dated before the firm's registration by the committee's date (Mast for Congress lists Matthew Keelen's $1,000 on 2025-08-04, file 1920222 line 1209; The Vogel Group's "
                       "Nvidia registration took effect 2025-08-05); the lobbyist's own report dates $1,000 Dec. 31, 2025 (every item on his LD-203s is dated on a quarter's last day); the committee lists "
                       "$1,000 on that date from Jennifer Keelen, employer as filed Keelen Comm, at the same filed address (file 1932456 line 1738)")
        r['shown_apart_as'] = 'before registration (date by the committee)'
rows.sort(key=lambda r: (MEMBERS.index(r['member']), r['gift_date'], r['firm'], r['giver']))
cols = ['member', 'committee', 'giver', 'contributor_as_filed', 'firm', 'client_side', 'item_class', 'named_for_client_that_quarter', 'ld203_date', 'committee_date', 'pac_report_date', 'pac_filing',
        'gift_date', 'gift_date_basis', 'amount', 'counted', 'reason', 'shown_apart_as', 'paid_back', 'paid_back_record', 'llc_attribution', 'on_lobbyist_report', 'on_committee_report', 'from_2024',
        'entered_with_v2_coverage', 'ld203_filing_uuid', 'ld203_report', 'fec_filing_and_line', 'committee_match', 'v1_status', 'context', 'bucket']
def W(name, rs, cl=None):
    cl = cl or (list(rs[0]) if rs else ['none'])
    with open(os.path.join(OUTD, name), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cl, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rs)
W('gifts.tsv', rows, cols + (['match_basis'] if WIDE else []))
W('date_straddles.tsv', straddle)
W('payments_to_givers.tsv', [dict(member=C2M[p['cid']], committee_id=p['cid'], date=p['date'], amount='%.2f' % p['amount'], payee=p['payee'], purpose=p['purpose'], line=p['line'], file=p['file'], line_no=p['line_no'], memo=p['memo']) for p in sorted(PAY, key=lambda p: (p['cid'], p['date']))])
# ------------------------------------------------------------------ item 2, general: other-name lines for LD-203 items with no own-name line on the date
al = []
OWN = collections.defaultdict(set)
for a in A:
    if a.get('addr_h'): OWN[person_parts(a['name'])].add(a['addr_h'])
for b in base:
    if b['kind'] != 'lobbyist' or not b['ld203_date']: continue
    own_same_day = any(a['date'] == b['ld203_date'] for a in b['lines'])
    if own_same_day: continue
    last, first = person_parts(b['giver'])
    myaddr = set().union(*[OWN[k] for k in OWN if k[0] == last and k[1][:1] == first[:1]] or [set()])
    for cid, _ in CMTE[b['member']]:
        for a in BYC.get(cid, []):
            if a['date'] != b['ld203_date'] or abs(a['amount'] - b['amount']) > 0.005 or same_person(a['name'], b['giver']): continue
            l2, _f = person_parts(a['name'])
            how = [w for w, ok in (('same surname', l2 == last), ('same filed address', bool(a.get('addr_h')) and a['addr_h'] in myaddr)) if ok]
            if how: al.append(dict(member=b['member'], lobbyist=b['giver'], firm=b['firm'], ld203_date=b['ld203_date'], amount='%.2f' % b['amount'], ld203_filing_uuid=b['ld203_uuid'],
                                   own_name_committee_line=(fmt(b['lines'][0]) + f" dated {b['lines'][0]['date']}") if b['lines'] else 'none', other_name_line=fmt(a), other_name_employer=a['employer'],
                                   match=' and '.join(how), status='context: not counted, not asserted to be the same gift'))
W('aliases.tsv', al, ['member', 'lobbyist', 'firm', 'ld203_date', 'amount', 'ld203_filing_uuid', 'own_name_committee_line', 'other_name_line', 'other_name_employer', 'match', 'status'])
# ------------------------------------------------------------------ non-FECA LD-203 items (honorary, meeting, inaugural ...) to the eight
nf = []
for fp in sorted(glob.glob(os.path.join(O, 'raw/ld203/*.json'))):
    for r in json.load(open(fp))['results']:
        for it in r.get('contribution_items') or []:
            if it.get('contribution_type') == 'feca': continue
            t = U(it.get('honoree_name')) + ' | ' + U(it.get('payee_name'))
            ms = [mm for mm in MEMBERS if re.search(PAYEE[mm], U(it.get('payee_name'))) or re.search(HONOR[mm], U(it.get('honoree_name')))]
            nf.append(dict(type=it.get('contribution_type'), type_display=it.get('contribution_type_display'), registrant=r['registrant']['name'], payee=it.get('payee_name'), honoree=it.get('honoree_name'),
                           date=it.get('date'), amount=it.get('amount'), member=','.join(ms) or 'none of the eight', ld203_uuid=r['filing_uuid']))
W('nonfeca_items.tsv', nf)
# ------------------------------------------------------------------ by member
covd = collections.defaultdict(list)
for c in COV.values(): covd[c['member']].append(f"{c['committee_id']} {c['coverage_end']}")
Bm = []
for m in MEMBERS:
    row = dict(member=m, name=NAME[m])
    for s in ('anthropic', 'nvidia'):
        rs = [r for r in rows if r['member'] == m and r['client_side'] == s]
        c = [r for r in rs if r['counted'] == 'yes']
        for k in ('named', 'other', 'firmpac'):
            row[f'{s}_{k}_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['bucket'] == k); row[f'{s}_{k}_gifts'] = sum(1 for r in c if r['bucket'] == k)
        row[f'{s}_total_usd'] = '%.2f' % sum(float(r['amount']) for r in c); row[f'{s}_total_gifts'] = len(c)
        row[f'{s}_of_which_llc_attributed_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['llc_attribution'])
        row[f'{s}_lobbyist_reports_basis_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['on_lobbyist_report'] == 'yes')
        row[f'{s}_lobbyist_reports_basis_named_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['on_lobbyist_report'] == 'yes' and r['bucket'] == 'named')
        row[f'{s}_with_committee_reports_usd'] = row[f'{s}_total_usd']
        row[f'{s}_committee_reports_only_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['on_lobbyist_report'] == 'no')
        row[f'{s}_from2024_total_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['from_2024'] == 'yes')
        row[f'{s}_from2024_named_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['from_2024'] == 'yes' and r['bucket'] == 'named')
        row[f'{s}_from2024_lobbyist_reports_basis_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['from_2024'] == 'yes' and r['on_lobbyist_report'] == 'yes')
        row[f'{s}_apart_inkind_or_reimbursed_usd'] = '%.2f' % sum(float(r['amount']) for r in rs if r['shown_apart_as'] == 'in-kind or reimbursed')
        row[f'{s}_apart_uncashed_or_refunded_usd'] = '%.2f' % sum(float(r['amount']) for r in rs if r['shown_apart_as'] in ('uncashed', 'refunded'))
        row[f'{s}_apart_firm_own_item_usd'] = '%.2f' % sum(float(r['amount']) for r in rs if r['shown_apart_as'] == "firm's own item")
        row[f'{s}_apart_company_pac_usd'] = '%.2f' % sum(float(r['amount']) for r in rs if r['shown_apart_as'] == 'company PAC')
        row[f'{s}_in_doubt_usd'] = decide3.in_doubt_usd(RR, m, s) if WIDE else '0.00'
        row[f'{s}_entered_with_v2_coverage_usd'] = '%.2f' % sum(float(r['amount']) for r in c if r['entered_with_v2_coverage'] == 'yes')
    row['before_registration_by_rule_usd'] = '%.2f' % sum(float(r['amount']) for r in rows if r['member'] == m and r['client_side'] == '-' and r['shown_apart_as'].startswith('before'))
    row['coverage_end_by_committee'] = '; '.join(sorted(covd[m]))
    Bm.append(row)
W('by_member.tsv', Bm)
print('rows', len(rows), collections.Counter((r['client_side'], r['counted']) for r in rows), 'straddles', len(straddle), 'aliases', len(al), 'half-year matches', len(ext), 'nonfeca', len(nf), 'to the eight', sum(1 for x in nf if x['member'] != 'none of the eight'))
for b in Bm: print(b['member'], 'A', b['anthropic_named_usd'], b['anthropic_other_usd'], b['anthropic_firmpac_usd'], '=', b['anthropic_total_usd'], 'ld', b['anthropic_lobbyist_reports_basis_usd'], '| N', b['nvidia_named_usd'], b['nvidia_other_usd'], b['nvidia_firmpac_usd'], '=', b['nvidia_total_usd'], 'ld', b['nvidia_lobbyist_reports_basis_usd'])
