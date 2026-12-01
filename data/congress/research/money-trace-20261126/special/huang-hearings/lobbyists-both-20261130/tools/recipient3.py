#!/usr/bin/env python3
"""v2 (round 2): as tools/recipient.py, on work/fec_lines2.json (reports, and 48-hour notice lines dated after the committee's last report).
Recipient side: every receipt line in the eight's committees (e-filings 2025-2026 on disk; FEC bulk 2023-2024 in the lake) from a
person whose filed employer names a roster firm, or whose name (surname + first initial) is that of a lobbyist who filed an LD-203
under a roster registrant, or from a roster firm's PAC. Each line is matched to the LD-203 items (tables/_gifts_raw.json) or
classified. Rule R14 of the project (rulings.tsv): a gift counts if either the lobbyist's LD-203 or the receiving committee's report
shows it, under the same registration and named-quarter tests. Writes tables/recipient_side.tsv and work/recipient_rows.json."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import json, glob, re, os, csv, collections, datetime
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); _sys.dont_write_bytecode = True
import namematch3 as NM3
WIDE = _os.environ.get('V3_MATCH') == 'new'
assert _os.environ.get('V3_MATCH') in ('old', 'new'), 'set V3_MATCH=old|new'
V3 = _os.environ['V3_OUT']
import decide3
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRMW = {72111: r'AVENUE SOL', 85071: r'NAVIGATORS', 320918: r'KOUNTOUPES', 400534596: r'THORN RUN', 401103500: r'\bFIERCE\b', 401104288: r'\bBALLARD PARTNERS|BALLARD PARTNER',
         401104982: r'\bAQUIA\b', 401105158: r'TOWER 19', 401106285: r'CONTINENTAL STRAT', 401108320: r'\bANTHROPIC\b', 5357: r'\bBGR\b', 7257: r'BROWNSTEIN|\bBHFS\b',
         20744: r'TIBER CREEK', 293335: r'NICKLES', 401104734: r'VOGEL GROUP|THE VOGEL', 401109419: r'\bNVIDIA\b'}
PACW = {85071: r'NAVIGATORS', 320918: r'KOUNTOUPES', 400534596: r'THORN RUN', 401103500: r'FIERCE', 401104288: r'BALLARD', 401104982: r'AQUIA', 401106285: r'CONTINENTAL',
        5357: r'\bBGR\b', 7257: r'BROWNSTEIN|BHFS', 20744: r'TIBER CREEK', 293335: r'NICKLES', 401104734: r'VOGEL', 72111: r'AVENUE SOL', 401108320: r'ANTHROP', 401109419: r'NVIDIA', 401105158: r'TOWER 19'}
R = json.load(open(os.path.join(O, 'work/roster.json')))
REG = collections.defaultdict(list)
for g in R.values(): REG[g['registrant_id']].append(g)
src = open(os.path.join(O, 'tools/gifts2.py')).read()
CMTE = eval('dict(' + src.split('CMTE = dict(')[1].split('\nPAYEE = dict(')[0].rstrip().rstrip(')') + ')')
C2M = {c: m for m, v in CMTE.items() for c, _ in v}
def nrm(x): return re.sub(r'[^A-Z0-9]+', ' ', (x or '').upper()).strip()
def quarter(d): return f'{d[:4]}Q{(int(d[5:7]) - 1) // 3 + 1}'
# lobbyists who filed an LD-203 under each roster registrant (the firm's lobbyists), with the years they filed
staff = collections.defaultdict(dict)
for fp in glob.glob(os.path.join(O, 'raw/ld203/reg*.json')):
    for r in json.load(open(fp))['results']:
        if r['filer_type'] != 'lobbyist' or not r.get('lobbyist'): continue
        l = r['lobbyist']; nm = ' '.join(x for x in [l.get('first_name'), l.get('middle_name'), l.get('last_name')] if x)
        nicks = {nrm(l.get('nickname'))} | set(re.findall(r'"([A-Za-z]+)"', l.get('middle_name') or '')) | set(re.findall(r'"([A-Za-z]+)"', l.get('first_name') or ''))
        d = staff[r['registrant']['id']].setdefault(l['id'], dict(name=nm, last=nrm(l.get('last_name')), first=nrm(l.get('first_name')), nick=' '.join(nrm(x) for x in nicks if x), years=set()))
        d.setdefault('p', NM3.person(l.get('first_name'), l.get('middle_name'), l.get('last_name'), l.get('nickname') or ''))
        d['years'].add(int(r['filing_year']))
for g in R.values():
    for q, lobs in g['quarters'].items():
        for lid, (nm, s, e) in lobs.items():
            if int(lid) not in staff[g['registrant_id']]:
                p = nrm(nm).split(); staff[g['registrant_id']][int(lid)] = dict(name=nm, last=p[-1], first=p[0], nick='', years=set(), p=NM3.person(p[0], ' '.join(p[1:-1]), p[-1]))
F = [a for a in json.load(open(os.path.join(O, 'work/fec_lines2.json')))['A'] if a.get('kind') != 'notice' or (a.get('after_last_report') == 'yes' and not a.get('notice_repeat'))]   # v2: notice lines only after the last report
G = json.load(open(os.path.join(V3, '_gifts_raw.json')))['rows']
if _os.environ.get('V3_PLANT'): F = F + decide3.planted()
if WIDE: F = F + decide3.conduit_lines(O, C2M, F, G)
RIX = {rid: NM3.Index([(lid, s3['p']) for lid, s3 in d3.items()]) for rid, d3 in list(staff.items())} if WIDE else {}
used = set()
for x in G:
    for part in (x.get('fec') or '').split(' + '):
        m = re.match(r'file (\d+) line (\d+)', part)
        if m: used.add((m.group(1), m.group(2)))
        m = re.match(r'FEC bulk file (\d+) image (\d+)', part)
        if m: used.add(('bulk', m.group(2)))
out = []
seen = set()
for a in F:
    if a['cid'] not in C2M or a['amount'] <= 0: continue
    t = nrm(a['employer']) + ' | ' + nrm(a['occupation'])
    n = (a['name'] or '').upper(); last = nrm(n.split(',')[0]); first = nrm(n.split(',')[1]) if ',' in n else ''
    hits = []
    for rid, w in FIRMW.items():
        emp = bool(re.search(w, t))
        org = a['entity'] in ('PAC', 'ORG', 'COM', 'PTY', 'CCM') or a['line'].startswith('SA11C') or a['line'].startswith('SA11B')
        if org:
            if re.search(PACW[rid], nrm(a['name']) + ' ' + nrm(a['donor_committee'])): hits.append((rid, None, 'firm PAC or firm (by name)'))
            continue
        who = [(lid, s) for lid, s in staff[rid].items() if s['last'] and set(s['last'].split()) <= set(last.split()) and first[:1] and (first[:1] == s['first'][:1] or any(first[:1] == k[:1] for k in s['nick'].split()))]
        if WIDE:
            _w = {lid for lid, s in who}
            who = [(lid, s, 'as v2 (surname parts and first initial)') for lid, s in who] + ([(lid, staff[rid][lid], b3) for lid, p3, b3 in RIX[rid].find(a['name']) if lid not in _w] if rid in RIX else [])
        if who and WIDE:
            for w3 in who: hits.append((rid, w3[:2], 'lobbyist of the firm by name' + (' and employer' if emp else ' only (employer as filed: ' + (a['employer'] or '-') + ')'), w3[2]))
        elif who: hits.append((rid, who[0], 'lobbyist of the firm by name' + (' and employer' if emp else ' only (employer as filed: ' + (a['employer'] or '-') + ')')))
        elif emp: hits.append((rid, None, 'employer names the firm; not a lobbyist who filed an LD-203 there'))
    if not hits: continue
    key = (a['cid'], a['name'], a['date'], a['amount'], a['line'], a['memo'])
    if key in seen: continue          # the same line on an amended report
    seen.add(key)
    for h3 in hits:
        rid, who, how = h3[:3]; basis3 = h3[3] if len(h3) > 3 else ''
        sides = [g for g in REG[rid] if g['eff'] <= a['date'] and (not g['term'] or a['date'] <= g['term'])]
        ref = (str(a['file']), str(a['line_no'])) if a['src'] == 'efile' else ('bulk', str(a.get('image')))
        status = ''
        if ref in used: status = 'matched to an LD-203 item (gifts.tsv)'
        elif rid in (401108320, 401109419) and who is None and not how.startswith('employer'): status = 'company PAC: shown apart (AnthroPAC/NVPAC are counted by the sets on their own line)'
        elif who is None and re.search(r'LLC - MEMBERS BELOW', (a['memo_text'] or '').upper()): status = 'not counted again: an LLC contribution attributed to its members on the memo lines below it (counted once, through the members\' LD-203 items)'
        elif not sides: status = 'not counted: firm not registered for ' + '/'.join(sorted({g['side'] for g in REG[rid]})) + ' on that day'
        elif who is None and how.startswith('employer'): status = 'not counted: not a registered lobbyist (no LD-203 filed by this name under the firm)'
        elif who is not None and 'name only' in how and 'and employer' not in how: status = 'not counted: name only (employer as filed does not name the firm)'
        else: status = 'candidate: on the committee\'s report, no LD-203 item matched'
        if WIDE: status, dec3 = decide3.decide(a, rid, who, how, basis3, status, sides, emp=('and employer' in how))
        named = ''
        if who is not None and sides:
            ent = sides[0]['quarters'].get(quarter(a['date']), {}).get(str(who[0]))
            named = 'yes' if ent and ent[1] <= a['date'] <= ent[2] else ('no LD-1/LD-2 yet for ' + quarter(a['date']) if quarter(a['date']) not in sides[0]['quarters'] else 'no')
        out.append(dict(member=C2M[a['cid']], committee_id=a['cid'], committee=a['committee'], date=a['date'], amount='%.2f' % a['amount'], name_as_filed=a['name'], employer_as_filed=a['employer'],
                        occupation_as_filed=a['occupation'], line=a['line'], memo='yes' if a['memo'] == 'X' else '', memo_text=(a['memo_text'] or '')[:80],
                        fec=(decide3.conduit_fec(a) if a['src'].startswith('conduit') else f"file {a['file']} line {a['line_no']}" if a['src'] == 'efile' else f"FEC bulk file {a['file']} image {a.get('image')}"),
                        firm=(REG[rid][0]['registrant'] if REG.get(rid) else rid), registrant_id=rid, side='/'.join(g['side'] for g in sides) or '-', lobbyist=(who[1]['name'] if who else ''),
                        lobbyist_id=(who[0] if who else ''), how=how, named_for_client_that_quarter=named, status=status, **(dict(match_basis=basis3 or ('firm or employer text' if who is None else ''), city_state=(a.get('city') or '') + ' ' + (a.get('state') or ''), decision=dec3['decision'], tie=dec3['tie'], reading=dec3['reading'], would_need=dec3['would_need'], source_kind=a.get('kind', '') if a['src'] == 'efile' else a['src'].split(':')[0]) if WIDE else {})))
noise = [r for r in out if not (r['status'].startswith(('matched', 'candidate')) or 'and employer' in r['how'] or r['how'].startswith(('employer', 'firm PAC')))]
out = [r for r in out if r not in noise] if not WIDE else out
print('name-only lines dropped as noise (employer as filed names no roster firm, no LD-203 item):', len(noise))
out.sort(key=lambda r: (r['member'], r['date'], r['name_as_filed']))
with open(os.path.join(V3, 'recipient_side.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
json.dump(out, open(os.path.join(V3, 'recipient_rows.json'), 'w'))
c = collections.Counter(r['status'].split(':')[0] for r in out); print(len(out), c)
for r in out:
    if not r['status'].startswith('matched') and r['firm'] not in ('ANTHROPIC', 'NVIDIA CORPORATION') or r['status'].startswith('candidate'):
        print(r['member'], r['date'], r['amount'], r['name_as_filed'][:24], '|', r['employer_as_filed'][:22], '|', r['firm'][:20], r['side'], '|', r['lobbyist'][:20], r['named_for_client_that_quarter'], '|', r['status'][:60], r['memo'], r['line'])
