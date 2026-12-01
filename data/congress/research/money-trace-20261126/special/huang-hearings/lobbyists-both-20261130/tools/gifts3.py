#!/usr/bin/env python3
"""v2 (2026-11-30, round 2): as tools/gifts.py, reading the v2 committee lines (work/fec_lines2.json: all reports and 48-hour notices on
file; a report line is preferred to a notice line of the same gift). Writes the same tables (tables/gifts_ld203.tsv ...).

Lobbyists' and lobbying firms' gifts to the eight Huang-hearing leaders, one rule for Anthropic and Nvidia.

  python3 -I tools/gifts2.py [--plant]     reads raw/ (lda.gov API pages), lake/ld203_lake.tsv, tables/roster.tsv, work/roster.json,
                                          the FEC lines in work/fec_lines.json (tools/fec_lines.py); writes tables/*.tsv
  --plant  adds one planted honoree line (control) and writes to work/plant/ instead of tables/

Rule. An LD-203 FECA item counts on a company's side when (1) the report's registrant had a registration in force for that
company as client on the item's date (the client's effective date on its LD-1/LD-2 to any termination date); (2) the item is
bound to one of the eight: its payee is one of the member's committees, or its honoree names the member (read item by item for
the common surnames Scott, Warren, Crawford, Meeks); (3) it is in the current version of the report (latest posted for the same
registrant, filer and period; the same gift on two versions once). Split: 'named' = a lobbyist's own report, and an LD-1/LD-2 of
that registrant for that client names the lobbyist for the quarter of the item's date (a registration from its effective date);
'other' = a lobbyist's own report, not so named; 'firm PAC' = the report of an outside firm itself (its PAC); 'company PAC' = the
in-house registrant's own report (Anthropic's or Nvidia's PAC: shown apart, not a lobbyist's gift)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import json, glob, csv, re, os, sys, collections, datetime
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); _sys.dont_write_bytecode = True
import namematch3 as NM3
WIDE = _os.environ.get('V3_MATCH') == 'new'
assert _os.environ.get('V3_MATCH') in ('old', 'new'), 'set V3_MATCH=old|new'
V3 = _os.environ['V3_OUT']
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv.field_size_limit(10**9)
PLANT = '--plant' in sys.argv
OUT = V3; os.makedirs(OUT, exist_ok=True)
MEMBERS = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
NAME = dict(mast='Brian Mast', meeks='Gregory Meeks', crawford='Rick Crawford', himes='Jim Himes', moolenaar='John Moolenaar', khanna='Ro Khanna', scott='Tim Scott', warren='Elizabeth Warren')
# committees (special/huang-hearings/nvidia-side-20261130/tables/committees_read.tsv; races.json) and the names their payees go by
CMTE = dict(
    mast=[('C00632257', 'MAST FOR CONGRESS'), ('C00583161', 'MAST VICTORY COMMITTEE'), ('C00583153', 'VALOR PAC')],
    meeks=[('C00430991', 'FRIENDS FOR GREGORY MEEKS'), ('C00833319', 'MEEKS VICTORY'), ('C00377143', 'BUILD AMERICA PAC')],
    crawford=[('C00462374', 'CRAWFORD FOR CONGRESS'), ('C00927939', 'CRAWFORD VICTORY COMMITTEE'), ('C00570770', 'RURAL AMERICA COUNTS PAC')],
    himes=[('C00434191', 'HIMES FOR CONGRESS'), ('C00494112', 'BEEPAC')],
    moolenaar=[('C00561530', 'MOOLENAAR FOR CONGRESS'), ('C00938795', 'MOOLENAAR VICTORY FUND'), ('C00583526', 'TULIP PAC')],
    khanna=[('C00503185', 'RO FOR CONGRESS')],
    scott=[('C00540302', 'TIM SCOTT FOR AMERICA'), ('C00776526', 'TIM SCOTT VICTORY FUND'), ('C00827519', 'TOMORROW IS MEANINGFUL PAC'), ('C00495887', 'TOMORROW IS MEANINGFUL PAC')],
    warren=[('C00500843', 'WARREN FOR SENATE'), ('C00916700', 'FIGHT AND WIN FUND'), ('C00912543', 'FIGHT PAC')])
PAYEE = dict(  # payee as filed -> member (committee names and their usual short forms)
    mast=r'\bMAST (FOR|4) CONGRESS|\bMAST VICTORY|\bVALOR PAC\b|BRIAN MAST',
    meeks=r'(?<!MILLER[- ])(?<!MILLER)\bMEEKS (FOR CONGRESS|VICTORY)|GREGORY MEEKS|GREG MEEKS|\bBUILD AMERICA PAC\b',
    crawford=r'\bCRAWFORD (FOR CONGRESS|VICTORY)|RICK CRAWFORD|RURAL AMERICA COUNTS|\bRAC PAC\b',
    himes=r'\bHIMES\b|\bBEE ?PAC\b|BUILDING ECONOMIC EMPOWERMENT',
    moolenaar=r'\bMOOLENAAR\b|\bTULIP PAC\b',
    khanna=r'\bRO FOR CONGRESS\b|\bRO KHANNA\b',
    scott=r'\bTIM(OTHY)? SCOTT\b|TOMORROW IS MEANINGFUL',
    warren=r'WARREN FOR (SENATE|PRESIDENT)|ELIZABETH WARREN|\bFIGHT PAC\b|FIGHT AND WIN')
HONOR = dict(  # honoree as filed -> member, when the payee does not already decide it
    mast=r'\bMAST\b', meeks=r'(?<!MILLER[- ])(?<!MILLER)(?<!MARIANNETTE )\bMEEKS\b', crawford=r'\bRICK\b.*\bCRAWFORD\b|^(REP\.?|CONGRESSMAN|REPRESENTATIVE)?\s*CRAWFORD$|ERIC.*CRAWFORD',
    himes=r'\bHIMES\b', moolenaar=r'\bMOOLENAAR\b', khanna=r'\bRO(HIT)?\b.*\bKHANNA\b|^(REP\.?|CONGRESSMAN|REPRESENTATIVE)\s+KHANNA$', scott=r'\bTIM(OTHY)?\b.*\bSCOTT\b', warren=r'\bELIZABETH\b.*\bWARREN\b|^(SEN\.?|SENATOR)\s*WARREN$')
BROAD = dict(mast=r'\bMAST\b', meeks=r'\bMEEKS\b', crawford=r'\bCRAWFORD\b', himes=r'\bHIMES\b', moolenaar=r'\bMOOL', khanna=r'\bKHANNA\b|\bRO FOR\b', scott=r'\bSCOTT\b', warren=r'\bWARREN\b')
def U(x): return re.sub(r'\s+', ' ', (x or '').upper()).strip()
def nrm(x): return re.sub(r'[^A-Z0-9]+', ' ', U(x)).strip()
def bind(hon, pay):
    """-> (member or '', basis, near-match surnames)"""
    h, p = U(hon), U(pay)
    for m in MEMBERS:
        if re.search(PAYEE[m], p): return m, 'payee is his/her committee', []
    for m in MEMBERS:
        if re.search(HONOR[m], h): return m, 'honoree names the member', []
    near = [m for m in MEMBERS if re.search(BROAD[m], h + ' | ' + p)]
    return '', '', near

# ---------------------------------------------------------------- roster
R = json.load(open(os.path.join(O, 'work/roster.json')))
REG = collections.defaultdict(list)            # registrant id -> [(side, eff, term, quarters)]
for k, g in R.items():
    REG[g['registrant_id']].append(g)
INHOUSE = {401108320, 401109419}
def quarter(d): return f'{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}'
def plus90(d): return (datetime.date.fromisoformat(d) + datetime.timedelta(days=90)).isoformat()
def repo_span(g, lid):
    """the repository's 'listed' window: from the first quarter (or effective date) to 90 days after the last quarter naming the lobbyist"""
    sp = None
    for q, lobs in g['quarters'].items():
        if str(lid) in lobs:
            s, e = lobs[str(lid)][1], plus90(lobs[str(lid)][2])
            sp = [s, e] if sp is None else [min(sp[0], s), max(sp[1], e)]
    return sp

# ---------------------------------------------------------------- LD-203 reports: API pages (primary), lake (second route)
reps = {}
src = collections.defaultdict(set)
for fp in sorted(glob.glob(os.path.join(O, 'raw/ld203/*.json'))):
    for r in json.load(open(fp))['results']:
        reps[r['filing_uuid']] = r; src[r['filing_uuid']].add('api:' + os.path.basename(fp).split('-p')[0].split('-')[0][:3])
lake_only = 0
for r in csv.DictReader(open(os.path.join(O, 'lake/ld203_lake.tsv')), delimiter='\t'):
    src[r['filing_uuid']].add('lake')
    if r['filing_uuid'] not in reps:
        lake_only += 1
        reps[r['filing_uuid']] = dict(filing_uuid=r['filing_uuid'], filing_type=r['filing_type'], filing_year=int(r['filing_year']), filing_period=r['filing_period'],
                                      filer_type=r['filer_type'], dt_posted=r['dt_posted'], registrant=json.loads(r['registrant']), lobbyist=json.loads(r['lobbyist']) if r['lobbyist'] else None,
                                      contribution_items=json.loads(r['contribution_items'] or '[]'), filing_document_url=r['url'])
if PLANT:
    reps['PLANTED-0000'] = dict(filing_uuid='PLANTED-0000', filing_type='MM', filing_year=2026, filing_period='mid_year', filer_type='lobbyist', dt_posted='2026-07-30T00:00:00',
                                registrant={'id': 20744, 'name': 'TIBER CREEK GROUP'}, lobbyist={'id': -1, 'first_name': 'PLANTED', 'last_name': 'CONTROL'},
                                contribution_items=[dict(contribution_type='feca', contributor_name='SELF', payee_name='HIMES FOR CONGRESS', honoree_name='Rep. Jim Himes', amount='777.00', date='2026-05-05')])
PERS = {}   # v3: giver string as built below -> the lobbyist's name parts as filed
for _r in reps.values():
    _l = _r.get('lobbyist') or {}
    if _r['filer_type'] == 'lobbyist' and _l: PERS[' '.join(x for x in [_l.get('first_name'), _l.get('middle_name'), _l.get('last_name')] if x)] = NM3.person(_l.get('first_name'), _l.get('middle_name'), _l.get('last_name'), _l.get('nickname') or '')
# current version: latest posted per (registrant, filer, year, period)
grp = collections.defaultdict(list)
for u, r in reps.items():
    who = (r.get('lobbyist') or {}).get('id') if r['filer_type'] == 'lobbyist' else 'org'
    grp[(r['registrant']['id'], who, int(r['filing_year']), r['filing_period'])].append(r)
current = {}
for k, v in grp.items():
    v.sort(key=lambda r: r['dt_posted'])
    for r in v: current[r['filing_uuid']] = (r is v[-1])

rows, near, seen, superseded_only = [], [], {}, []
for u, r in reps.items():
    rid = r['registrant']['id']
    lob = r.get('lobbyist') or {}
    lname = ' '.join(x for x in [lob.get('first_name'), lob.get('middle_name'), lob.get('last_name')] if x) if r['filer_type'] == 'lobbyist' else ''
    for it in r.get('contribution_items') or []:
        if it.get('contribution_type') != 'feca': continue
        m, basis, nm = bind(it.get('honoree_name'), it.get('payee_name'))
        d = it.get('date') or ''
        if not m:
            if nm:
                near.append(dict(surname_hit=','.join(nm), honoree_as_filed=it.get('honoree_name'), payee_as_filed=it.get('payee_name'), date=d, amount=it.get('amount'),
                                 registrant=r['registrant']['name'], registrant_id=rid, filer=lname or 'organization', ld203_uuid=u, roster_registrant='yes' if rid in REG else 'no'))
            continue
        if d < '2023-01-01': continue
        sides = [g for g in REG.get(rid, []) if g['eff'] <= d and (not g['term'] or d <= g['term'])]
        outside = [g for g in REG.get(rid, []) if g not in sides]
        key = (rid, lob.get('id') if r['filer_type'] == 'lobbyist' else 'org', m, nrm(it.get('payee_name')), d, it.get('amount'), nrm(it.get('contributor_name')))
        base = dict(member=m, payee_as_filed=it.get('payee_name'), honoree_as_filed=it.get('honoree_name'), giver=lname or r['registrant']['name'] + ' (organization report)',
                    contributor_as_filed=it.get('contributor_name'), firm=r['registrant']['name'], registrant_id=rid, filer_type=r['filer_type'], lobbyist_id=lob.get('id') if lname else '',
                    ld203_date=d, amount=float(it['amount']), ld203_uuid=u, ld203_report=f"{r['filing_year']} {r['filing_period']} {r['filing_type']}", ld203_posted=r['dt_posted'][:10],
                    current_version='yes' if current[u] else 'no', bound_by=basis, found_by='+'.join(sorted(src[u])))
        if not current[u]:
            superseded_only.append((key, base)); continue
        if key in seen: continue
        seen[key] = 1
        if not sides:
            why = ('firm not registered for ' + '/'.join(sorted({g['side'] for g in outside})) + ' on that day (registered ' + '; '.join(f"{g['side']} {g['eff']}" + (f" to {g['term']}" if g['term'] else '') for g in outside) + ')') if outside else 'firm not on the roster'
            rows.append(dict(base, side='', status='not counted', reason=why)); continue
        for g in sides:
            q = quarter(d)
            if r['filer_type'] == 'lobbyist':
                ent = g['quarters'].get(q, {}).get(str(lob.get('id')))
                named = 'yes' if ent and ent[1] <= d <= ent[2] else 'no'
                sp = repo_span(g, lob.get('id'))
                kind = 'named lobbyist' if named == 'yes' else 'other lobbyist at the firm'
                note = '' if named == 'yes' else ('named for the client only in ' + ','.join(sorted(q2 for q2, l in g['quarters'].items() if str(lob.get('id')) in l)) if any(str(lob.get('id')) in l for l in g['quarters'].values()) else 'never named for the client on the firm\'s filings')
                if named == 'no' and q not in g['quarters']: note += f'; no LD-1/LD-2 of the firm for the client covers {q}'
                rows.append(dict(base, side=g['side'], status='counted', reason=kind, named_that_quarter=named, firm_pac='no', company_pac='no',
                                 repo_listed='yes' if sp and sp[0] <= d <= sp[1] else 'no', note=note))
            else:
                ih = rid in INHOUSE
                rows.append(dict(base, side=g['side'], status='counted' if not ih else 'shown apart', reason='company PAC (in-house registrant\'s own report)' if ih else 'firm PAC (the firm\'s own report)',
                                 named_that_quarter='', firm_pac='no' if ih else 'yes', company_pac='yes' if ih else 'no', repo_listed='', note=''))
# items only on a superseded version (dropped by an amendment): listed, not counted
cur_keys = set(seen)
sup = [dict(b, side='', status='not counted', reason='only on a superseded version of the report') for k, b in superseded_only if k not in cur_keys]
rows += sup
# ---------------------------------------------------------------- FEC cross-check and the committee's date
FEC = [a for a in json.load(open(os.path.join(O, 'work/fec_lines2.json')))['A'] if not a.get('notice_repeat')]   # v2: every report and notice on file (tools/fec_lines2.py)
BYC = collections.defaultdict(list)
for a in FEC: BYC[a['cid']].append(a)
STOP = {'LLP', 'LLC', 'INC', 'PAC', 'THE', 'GROUP', 'FEDERAL', 'POLITICAL', 'ACTION', 'COMMITTEE', 'GOVERNMENT', 'AFFAIRS', 'AND', 'OF', 'FUND', 'SELF'}
def toks(x): return {t for t in nrm(x).split() if len(t) > 1 and t not in STOP}
def fec_match(x):
    """the receiving committee's line for an LD-203 item: same member's committees, amount equal (or two same-day lines of one giver
    summing to it), within 75 days; a person by surname plus first initial (MATT/MATTHEW), an organisation by a distinctive word"""
    m = x['member']; d0 = datetime.date.fromisoformat(x['ld203_date'])
    ind = x['filer_type'] == 'lobbyist' and nrm(x['contributor_as_filed']) in ('SELF', '', nrm(x['giver']))
    gt = [t for t in nrm(x['giver']).split() if len(t) > 1]
    want = toks(x['contributor_as_filed']) | toks(x['firm']) if not ind else None
    cand = []
    for cid, _ in CMTE[m]:
        for a in BYC.get(cid, []):
            try: dd = abs((datetime.date.fromisoformat(a['date']) - d0).days)
            except Exception: continue
            if dd > 75 or a['amount'] <= 0: continue
            n = U(a['name'])
            if ind:
                last = nrm(n.split(',')[0]); first = nrm(n.split(',')[1]) if ',' in n else ''
                if not ((last and all(t in gt for t in last.split()) and first[:1] and any(t[0] == first[0] for t in gt if t not in last.split())) or (WIDE and x['giver'] in PERS and NM3.wide(a['name'], PERS[x['giver']]))): continue
            else:
                if not (want & toks(a['name'])): continue
            cand.append((dd, a))
    one = sorted([(dd, a.get('kind') == 'notice', a['memo'] == 'X', -int(a['file'] or 0), a) for dd, a in cand if abs(a['amount'] - x['amount']) < 0.005], key=lambda z: z[:4])
    if one: return [one[0][4]]
    by = collections.defaultdict(list)
    for dd, a in cand: by[(a['cid'], a['date'], a['file'])].append(a)
    for k, v in sorted(by.items(), key=lambda kv: abs((datetime.date.fromisoformat(kv[0][1]) - d0).days)):
        if len(v) > 1 and abs(sum(a['amount'] for a in v) - x['amount']) < 0.005: return v
    return None
for x in rows:
    v = fec_match(x) if (x['status'] != 'not counted' or 'registered' in x.get('reason', '')) else None
    if v:
        a = v[0]
        x['committee_date'] = a['date']
        x['fec'] = ' + '.join((f"file {a['file']} line {a['line_no']} ({a['line']}{', memo' if a['memo'] == 'X' else ''}; ${a['amount']:,.2f})" if a['src'] == 'efile' else f"FEC bulk file {a['file']} image {a.get('image')} (lake.{a['src'].split(':')[1]})") for a in v) + f" {a['cid']} {a['name']}" + (f" [{a['memo_text'][:60]}]" if a.get('memo_text') else '')
        x['committee_quarter_differs'] = 'yes' if quarter(a['date']) != quarter(x['ld203_date']) else ''
    else:
        x['committee_date'] = ''; x['fec'] = "not found in the committees' reports on disk"; x['committee_quarter_differs'] = ''
    # the same tests on the committee's date (reading sensitivity)
    if x['status'] == 'counted' and x.get('committee_date'):
        d = x['committee_date']; rid = x['registrant_id']
        g = [g for g in REG[rid] if g['side'] == x['side']][0]
        reg_ok = g['eff'] <= d and (not g['term'] or d <= g['term'])
        alt = 'registered' if reg_ok else 'NOT registered'
        if x['reason'] == 'named lobbyist' or x['reason'] == 'other lobbyist at the firm':
            ent = g['quarters'].get(quarter(d), {}).get(str(x['lobbyist_id']))
            alt += '; named' if (ent and ent[1] <= d <= ent[2]) else '; not named'
        x['on_committee_date'] = alt
        x['reading_sensitive'] = 'yes' if (not reg_ok or (x['reason'] == 'named lobbyist') != ('; named' in alt and 'not named' not in alt)) else ''
json.dump(dict(rows=rows, near=near, lake_only=lake_only, n_reports=len(reps)), open(os.path.join(OUT, '_gifts_raw.json'), 'w'), indent=0, default=str)
print('reports', len(reps), 'lake-only', lake_only, 'bound items', len(rows), 'near', len(near))
for x in rows:
    print(x['member'], x['side'], x['status'], x['reason'][:40], x['ld203_date'], x['amount'], x['giver'], '|', x['firm'][:25], '|', x['payee_as_filed'], '|', x.get('named_that_quarter'), x.get('repo_listed'), x['found_by'])

# ---------------------------------------------------------------- tables
WHO = [(r'MILLER[- ]?MEEKS', 'Mariannette Miller-Meeks (R-Iowa), not Gregory Meeks'), (r'RICK|RICHARD LYNN|RICK L\.', 'Rick Scott (R-Fla.), not Tim Scott'),
       (r'AUSTIN SCOTT', 'Austin Scott (R-Ga.)'), (r'BOBBY SCOTT|SCOTT FOR CONGRESS', 'Bobby Scott (D-Va.)'), (r'DON SCOTT', 'Don Scott (Virginia candidate)'),
       (r'SCOTT PETERS|SHP PAC', 'Scott Peters (D-Calif.): first name Scott'), (r'FITZ?GERALD', 'Scott Fitzgerald (R-Wis.): first name Scott'), (r'FRANKLIN', 'Scott Franklin (R-Fla.): first name Scott'),
       (r'BAUGH', 'Scott Baugh (Calif. candidate): first name Scott'), (r'PARKINSON', 'Scott Parkinson (Va. candidate): first name Scott'), (r'COLOM', 'Scott Colom (Miss. candidate): first name Scott'),
       (r'PERRY', 'Scott Perry (R-Pa.): first name Scott'), (r'SINGER', 'Scott Singer (Fla. candidate): first name Scott'), (r'SCHNEIDER', 'Brad Schneider (D-Ill.): middle name Scott'),
       (r'SULLIVAN', 'Dan Sullivan (R-Alaska): middle name Scott'), (r'DAVIDSON', 'Warren Davidson (R-Ohio): first name Warren'), (r'PAXTON', 'Ken Paxton (Texas): first name Warren'),
       (r'VEDERNIKOVA|LISA FOR', 'Lisa Vedernikova Khanna (Virginia), not Ro Khanna'), (r'CRAWFORD', 'another Crawford')]
def why_not(x):
    t = U(x['honoree_as_filed']) + ' | ' + U(x['payee_as_filed'])
    for rx, w in WHO:
        if re.search(rx, t): return w
    return 'UNREAD'
if PLANT:
    pl = [x for x in rows if x['ld203_uuid'] == 'PLANTED-0000']
    print('PLANT', 'found' if pl and pl[0]['member'] == 'himes' and pl[0]['status'] == 'counted' else 'MISSED', pl[:1]); sys.exit(0 if pl else 1)
END = '2026-06-30'
def side_label(x): return x['side']
G = []
for x in sorted(rows, key=lambda x: (MEMBERS.index(x['member']), x['ld203_date'], x['firm'], x['giver'])):
    basis = {'named lobbyist': 'lobbyist named for the client that quarter', 'other lobbyist at the firm': 'lobbyist at a firm registered for the client, not named that quarter',
             'firm PAC (the firm\'s own report)': 'firm PAC (outside firm registered for the client)', 'company PAC (in-house registrant\'s own report)': 'company PAC (shown apart, not a lobbyist\'s gift)'}.get(x['reason'], x['reason'])
    G.append(dict(member=x['member'], committee=x['payee_as_filed'], honoree_as_filed=x['honoree_as_filed'], giver=x['giver'], contributor_as_filed=x['contributor_as_filed'], firm=x['firm'],
                  client_side=x['side'] or '-', named_for_client_that_quarter=x.get('named_that_quarter', ''), firm_pac=x.get('firm_pac', ''), company_pac=x.get('company_pac', ''),
                  ld203_date=x['ld203_date'], committee_date=x.get('committee_date', ''), amount='%.2f' % x['amount'], ld203_filing_uuid=x['ld203_uuid'], ld203_report=x['ld203_report'],
                  fec_filing_and_line=x.get('fec', ''), status=x['status'], counted_on_basis=basis, repo_listed_rule=x.get('repo_listed', ''),
                  note='; '.join(v for v in [x.get('note', ''), 'committee dates it in another quarter' if x.get('committee_quarter_differs') else '', ('on the committee\'s date: ' + x['on_committee_date'] + (' (READING-SENSITIVE)' if x.get('reading_sensitive') else '')) if x.get('on_committee_date') else '', 'found by ' + x['found_by']] if v)))
def W(name, rs, cols=None):
    cols = cols or list(rs[0])
    with open(os.path.join(OUT, name), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rs)
W('gifts_ld203.tsv', G)
B = []
for m in MEMBERS:
    row = dict(member=m, name=NAME[m])
    tot = 0
    for s in ('anthropic', 'nvidia'):
        for k, lab in (('named', 'named lobbyist'), ('other', 'other lobbyist at the firm'), ('firmpac', "firm PAC (the firm's own report)"), ('companypac', "company PAC (in-house registrant's own report)")):
            gs = [x for x in rows if x['member'] == m and x['side'] == s and x['reason'] == lab and x['status'] in ('counted', 'shown apart')]
            row[f'{s}_{k}_usd'] = '%.2f' % sum(x['amount'] for x in gs); row[f'{s}_{k}_gifts'] = len(gs)
        row[f'{s}_total_usd'] = '%.2f' % sum(float(row[f'{s}_{k}_usd']) for k in ('named', 'other', 'firmpac'))
        row[f'{s}_total_gifts'] = sum(row[f'{s}_{k}_gifts'] for k in ('named', 'other', 'firmpac'))
    row['both_total_usd'] = '%.2f' % (float(row['anthropic_total_usd']) + float(row['nvidia_total_usd']))
    B.append(row)
W('by_member_ld203.tsv', B)
NF = []
for x in near:
    NF.append(dict(x, read_as=why_not(x)))
NF.sort(key=lambda x: (x['surname_hit'], x['read_as'], x['date']))
W('not_found.tsv', NF, ['surname_hit', 'read_as', 'honoree_as_filed', 'payee_as_filed', 'date', 'amount', 'registrant', 'filer', 'ld203_uuid'])
print('unread near matches:', sum(1 for x in NF if x['read_as'] == 'UNREAD'))
for b in B: print(b['member'], 'A', b['anthropic_named_usd'], b['anthropic_other_usd'], b['anthropic_firmpac_usd'], '=', b['anthropic_total_usd'], '| N', b['nvidia_named_usd'], b['nvidia_other_usd'], b['nvidia_firmpac_usd'], '=', b['nvidia_total_usd'], '| coPAC A', b['anthropic_companypac_usd'], 'N', b['nvidia_companypac_usd'])
