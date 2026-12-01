#!/usr/bin/env python3
"""v3 (round 3): the reading decision for a committee or conduit line whose giver's name matches a roster lobbyist, and the conduit
lines. Rule (brief of 2026-11-30): a line is counted only with a positive tie; a name match alone never counts.
  counted   - the employer or occupation as filed names the firm; or the occupation as filed is lobbying / government affairs, the employer
              is blank, requested or the firm, the first name agrees in full, and the lobbyist filed an LD-203 under the firm that year;
              (the registration test and the named-quarter test then apply in combine3, as in v2)
  matched   - the line is the committee's record of an item on the lobbyist's own LD-203 (gifts.tsv; v2 rule, unchanged)
  rejected  - the line itself says another thing: retired, not employed, homemaker, student; or an employer that names another organisation
  in doubt  - neither: employer blank, requested, self-employed, or an occupation that is not lobbying. Not counted; the row says what a tie would need.
Conduit lines (ActBlue, WinRed: 2025-26 from the e-filing archive, work/conduit3/; 2023-24 from the lake bulk file, work/lake_conduit3.json)
are a line in their own right only when the member's committee has no line for the same gift (same person, amount, within 31 days)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import json, os, re, glob, collections, datetime
import namematch3 as NM3
CONDUIT = {'C00694323': 'WINRED', 'C00401224': 'ACTBLUE'}
REG_ = {}
def nrm(x): return re.sub(r'[^A-Z0-9]+', ' ', (x or '').upper()).strip()
def conduit_lines(O, C2M, F=None, G=None):
    out = []
    files = {l.split()[1] for l in open(os.path.join(O, 'work/conduit3/files.txt')) if l.strip()}
    for fp in sorted(glob.glob(os.path.join(O, 'work/conduit3/*.jsonl'))):
        if os.path.basename(fp).split('.')[0] not in files: continue
        for l in open(fp):
            x = json.loads(l)
            out.append(x)
    out += json.load(open(os.path.join(O, 'work/lake_conduit3.json')))
    # only lines whose giver could be a roster person (v2 test or the wide matcher) or whose employer/occupation names a roster firm
    P = json.load(open(os.path.join(O, 'work/people3.json')))
    IX = NM3.Index([(k, NM3.person(p['first'], p['middle'], p['last'], p['nickname'])) for k, p in P.items()])
    OLD = [(nrm(p['last']), nrm(p['first']), nrm(p['nickname'])) for p in P.values()]
    FIRMS = r'AVENUE SOL|NAVIGATORS|KOUNTOUPES|THORN RUN|\bFIERCE\b|BALLARD PARTNER|\bAQUIA\b|TOWER 19|CONTINENTAL STRAT|\bANTHROPIC\b|\bBGR\b|BROWNSTEIN|\bBHFS\b|TIBER CREEK|NICKLES|VOGEL GROUP|THE VOGEL|\bNVIDIA\b'
    def could(x):
        if re.search(FIRMS, nrm(x.get('employer')) + ' | ' + nrm(x.get('occupation'))): return True
        if IX.find(x['name']): return True
        return any(NM3.old_staff_match(x['name'], l, f, n) for l, f, n in OLD if l and l.split()[0][:3] in (x['name'] or '').upper())
    out = [x for x in out if could(x)]
    keep = []
    for x in out:
        cid = next((c for c in x['cids'] if c in C2M), None)
        if not cid or not (x.get('line', 'SA11AI') or 'SA11AI').upper().startswith(('SA11A', 'SA17')) and x['src'].startswith('conduit-efile'): continue
        if (x.get('entity') or 'IND').upper() not in ('IND', '') or x['amount'] <= 0: continue
        ef = x['src'] == 'conduit-efile'
        keep.append(dict(src=x['src'], kind='conduit', cid=cid, committee='earmarked through ' + CONDUIT.get(x['conduit'], x['conduit']), conduit=x['conduit'], file=str(x['file']),
                         line_no='', image=('T' + x['tran']) if ef else ('S' + str(x['sub_id'])), tran=x.get('tran', ''), line=x.get('line') or 'SA11AI', entity='IND', name=x['name'],
                         city=x.get('city', ''), state=x.get('state', ''), date=x['date'], amount=x['amount'], employer=x.get('employer') or '', occupation=x.get('occupation') or '',
                         memo=x.get('memo') or '', memo_text=x.get('memo_text') or '', donor_committee='', purpose=''))
    # the same gift on the member's own committee line: the committee's line is the record
    if F is not None:
        by = collections.defaultdict(list)
        for a in F:
            if a['cid'] in C2M and a['amount'] > 0: by[(C2M[a['cid']], round(a['amount'], 2))].append(a)
        for c in keep:
            lt, gt = NM3.split_line(c['name'])
            for a in by.get((C2M[c['cid']], round(c['amount'], 2)), []):
                lt2, gt2 = NM3.split_line(a['name'])
                if NM3.compact(lt) != NM3.compact(lt2) or not gt or not gt2 or gt[0][:1] != gt2[0][:1]: continue
                try: dd = abs((datetime.date.fromisoformat(a['date']) - datetime.date.fromisoformat(c['date'])).days)
                except Exception: continue
                if dd <= 31:
                    c['same_as'] = (f"file {a['file']} line {a['line_no']}" if a['src'] == 'efile' else f"FEC bulk file {a['file']} image {a.get('image')}") + f" ({a['cid']}, {a['date']})"; break
    # the same gift as an item on the lobbyist's own LD-203 (same member, amount, name; within 75 days or the LD-203's half-year): matched, not a new gift
    if G is not None:
        for c in keep:
            if c.get('same_as'): continue
            lt, gt = NM3.split_line(c['name'])
            for x in G:
                if x['member'] != C2M[c['cid']] or x['filer_type'] != 'lobbyist' or abs(float(x['amount']) - c['amount']) > 0.005: continue
                p = x['giver'].split()
                if not p or NM3.compact(lt) != NM3.compact(NM3.toks(p[-1])) and not NM3.old_same(c['name'], x['giver']): continue
                if not gt or gt[0][:1] != p[0][:1]: continue
                d0, d1 = x['ld203_date'], c['date']
                half = d0[:4] == d1[:4] and (d0[5:7] <= '06') == (d1[5:7] <= '06')
                try: dd = abs((datetime.date.fromisoformat(d0) - datetime.date.fromisoformat(d1)).days)
                except Exception: continue
                if dd <= 75 or half:
                    c['ld203_same'] = f"{x['giver']}'s LD-203 item of {d0}, ${float(x['amount']):,.2f} ({x['ld203_uuid']})"; break
    REG_.update({('conduit', c['file'], c['image']): c for c in keep})
    return keep
def conduit_fec(a): return f"conduit {a['conduit']} file {a['file']} {'tran ' + a['tran'] if a['src'] == 'conduit-efile' else 'sub_id ' + a['image'][1:]}"
def conduit_ref(part):
    m = re.match(r'conduit (C\d+) file (\d+) (tran|sub_id) (\S+)', part or '')
    if not m: return []
    k = ('conduit', m.group(2), ('T' if m.group(3) == 'tran' else 'S') + m.group(4))
    return [REG_[k]] if k in REG_ else []
def fmt_conduit(a):
    return f"{CONDUIT.get(a['conduit'], a['conduit'])} ({a['conduit']}) file {a['file']} {'tran ' + a['tran'] if a['src'] == 'conduit-efile' else 'sub_id ' + a['image'][1:] + ' (lake bulk)'} ({a['line']}, earmarked for {a['cid']}; ${a['amount']:,.2f}) {a['cid']} {a['name']}"
REQ = r'INFORMATION REQUESTED|BEST EFFORT|^N ?A$|^NONE$|^$|REFUSED|UNKNOWN|NOT PROVIDED|REQUESTED'
NOTEMP = r'\bRETIRED\b|NOT EMPLOYED|UNEMPLOYED|HOMEMAKER|\bSTUDENT\b'
LOB = r'LOBBY|GOVERNMENT AFFAIRS|GOVERNMENT RELATIONS|GOVT AFFAIRS|GOVT RELATIONS|GOV T (AFFAIRS|RELATIONS)|PUBLIC POLICY|PUBLIC AFFAIRS'
OKOCC = r'CONSULT|ATTORNEY|LAWYER|COUNSEL|PARTNER|PRINCIPAL|ADVIS|EXECUTIVE|PRESIDENT|DIRECTOR|SELF|POLICY|STRATEG|ADVOCA|OWNER|MANAGING|FOUNDER|CEO|VICE|LEGAL|LAW'
STRONG = ('first name as filed', 'common short form', 'first name shortened', "roster's middle name or nickname", "roster first initial, middle name as filed")
def decide(a, rid, who, how, basis3, status, sides, emp=False):
    d = dict(decision='', tie='', reading='', would_need='')
    E, Oc = nrm(a.get('employer')), nrm(a.get('occupation'))
    d['reading'] = f"employer as filed: {a.get('employer') or '-'}; occupation as filed: {a.get('occupation') or '-'}; city/state: {a.get('city') or '-'} {a.get('state') or ''}".strip()
    if a.get('same_as'):
        return ("context: the same gift as the committee's own line " + a['same_as'] + ' (the committee line is the record)'), dict(d, decision='same gift as a committee line (context)')
    if a.get('ld203_same'):
        return 'matched to an LD-203 item (gifts.tsv): the conduit line is the same gift as ' + a['ld203_same'], dict(d, decision='matched to an LD-203 item', tie="the lobbyist's own LD-203 lists the gift")
    if status.startswith('matched'): return status, dict(d, decision='matched to an LD-203 item', tie="the lobbyist's own LD-203 lists the gift")
    if status.startswith(('company PAC', 'not counted again')): return status, dict(d, decision='not a lobbyist line')
    if who is None: return status, dict(d, decision='not a roster person' if how.startswith('employer') else 'organisation line')
    lid, s = who
    yr = int(a['date'][:4]) if a.get('date') else 0
    filed = yr in s.get('years', set())
    fb = basis3.split('; ')[-1] if basis3 else ''
    if emp:
        d.update(tie='employer or occupation as filed names the firm')
        return status, dict(d, decision='counted' if status.startswith('candidate') else 'tied, outside the firm\'s registration on the date')
    reg_ok = bool(sides)
    outside = "not counted: outside the firm's registration on that day; " if not reg_ok else ''
    sf = NM3.strict_first(a['name'], s['p']) if s.get('p') else ''
    if sf.startswith('first name differs'):
        return 'rejected: ' + sf + ' (the names agree only by the first initial)', dict(d, decision='rejected')
    if re.search(NOTEMP, E + ' | ' + Oc):
        return 'rejected: the line says ' + (a.get('occupation') or a.get('employer')) + ' (not a lobbyist at the firm on that date)', dict(d, decision='rejected', tie='')
    lob = re.search(LOB, E + ' | ' + Oc)
    eblank = bool(re.search(REQ, E)) or E in ('SELF', 'SELF EMPLOYED')
    if lob and (bool(re.search(REQ, E))) and (fb in STRONG or basis3.startswith('as v2')) and filed:
        d.update(tie='occupation as filed is lobbying or government affairs, employer blank or requested, and the lobbyist filed an LD-203 under the firm that year')
        if reg_ok: return "candidate: on the committee's report, no LD-203 item matched", dict(d, decision='counted')
        return outside + 'tied by occupation', dict(d, decision="tied, outside the firm's registration on the date")
    if Oc and not lob and not re.search(REQ, Oc) and not re.search(OKOCC, Oc):
        return 'rejected: occupation as filed (' + a['occupation'] + ') is not a lobbyist\'s and names no tie to the firm', dict(d, decision='rejected')
    if E and not eblank and not lob:
        return 'rejected: employer as filed names another organisation (' + a['employer'] + ')', dict(d, decision='rejected')
    need = (f"a positive tie: the lobbyist's own LD-203 listing ${a['amount']:,.2f} to this committee near {a['date']}; or an amended line or memo giving the firm as employer; "
            f"or a line of the same name and city/state ({a.get('city') or '-'} {a.get('state') or ''}) that names the firm, together with the LD-203")
    why = ('employer as filed ' + (a.get('employer') or 'blank') + (', occupation ' + a['occupation'] if a.get('occupation') else '') + ': names neither the firm nor another organisation' + (' (occupation lobbying, but ' + ('the first name agrees only by initial' if fb not in STRONG else 'no LD-203 under the firm that year' if not filed else 'employer self-employed') + ')' if lob else ''))
    return ('in doubt, not counted: ' + why + ('; ' + outside.rstrip('; ') if outside else '')), dict(d, decision='in doubt' if reg_ok else "in doubt, outside the firm's registration on the date", would_need=need)
def persons_by_giver(O):
    P = {}
    for fp in sorted(glob.glob(os.path.join(O, 'raw/ld203/*.json'))):
        for r in json.load(open(fp))['results']:
            l = r.get('lobbyist') or {}
            if r['filer_type'] == 'lobbyist' and l:
                P[' '.join(x for x in [l.get('first_name'), l.get('middle_name'), l.get('last_name')] if x)] = NM3.person(l.get('first_name'), l.get('middle_name'), l.get('last_name'), l.get('nickname') or '')
    return P
def basis_for(b, PERS, RR):
    if b['kind'] != 'lobbyist':
        return 'organisation: by name (v2 rule)' if b['lines'] else 'organisation: own report'
    p = PERS.get(b['giver'])
    ln = [a for a in b['lines']]
    if b['source'] == 'committee':
        r = b.get('rr') or {}
        t = f"committee line, name: {r.get('match_basis', '')}; tie: {r.get('tie', '')}"
    elif ln:
        a = ln[0]
        old = NM3.old_same(a['name'], b['giver'])
        w = NM3.wide(a['name'], p) if p else ''
        if not old and not w:
            return "LD-203 item; committee line found by v2's organisation-word rule (the item's contributor as filed is an organisation; the line is not the lobbyist's name): " + a['name']
        t = "LD-203 item; committee line by name " + ('as v2 (surname parts, first initial)' if old else 'by the v3 wide match: ' + w)
    else:
        return "LD-203 item (the lobbyist's own report); no committee line under the name"
    if p:
        sf = NM3.strict_first(ln[0]['name'], p) if ln else ''
        if sf: t += f' [stricter reading: {sf}]'
    return t
def in_doubt_usd(RR, m, s):
    seen, tot = set(), 0.0
    for r in RR:
        if r['member'] != m or r.get('decision') != 'in doubt' or s not in (r.get('side') or '').split('/'): continue
        if r['fec'] in seen: continue
        seen.add(r['fec']); tot += float(r['amount'])
    return '%.2f' % tot
def planted():
    """control lines (V3_PLANT=1): four forms of real roster names the v2 matcher cannot see; employer as filed names the firm, so a found
    line is counted. Never written to tables/ (the plant run writes to work/plant3-*)."""
    base = dict(src='efile', kind='report', cid='C00632257', committee='MAST FOR CONGRESS', file='PLANT3', line='SA11AI', tran='', back_ref='', entity='IND', city='WASHINGTON', state='DC',
                purpose='', occupation='LOBBYIST', donor_committee_id='', donor_committee='', memo='', memo_text='', covers_from='', covers_to='', report_type='', addr_h='')
    return [dict(base, line_no=1, name='CONBOYDEPASQUALE, ANNMARIE', date='2026-03-10', amount=111.0, employer='BROWNSTEIN', plant='hyphenless'),
            dict(base, line_no=2, name='STEIN METZ, ADAM', date='2026-03-11', amount=112.0, employer='BROWNSTEIN', plant='spaced'),
            dict(base, line_no=3, name='ROBILLIAR, ROBERT', date='2026-03-12', amount=113.0, employer='BROWNSTEIN', plant='truncated'),
            dict(base, line_no=4, name='MOSCHELLA, BILL', date='2026-03-13', amount=114.0, employer='BROWNSTEIN', plant='nickname')]
