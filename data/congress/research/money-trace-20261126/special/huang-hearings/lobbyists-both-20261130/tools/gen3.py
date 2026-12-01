#!/usr/bin/env python3
"""v3: writes tools/gifts3.py, tools/recipient3.py, tools/combine3.py from the v2 scripts by exact, counted replacements (each must hit
once), so that the v3 tools differ from v2 only where listed here. Mode by environment: V3_MATCH=old reproduces v2 (the control),
V3_MATCH=new uses the wide matcher (namematch3) and the reading decision; V3_OUT names the folder the chain reads and writes."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import os, sys
T = os.path.dirname(os.path.abspath(__file__))
HEAD = ("import os as _os, sys as _sys\n_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); _sys.dont_write_bytecode = True\n"
        "import namematch3 as NM3\nWIDE = _os.environ.get('V3_MATCH') == 'new'\nassert _os.environ.get('V3_MATCH') in ('old', 'new'), 'set V3_MATCH=old|new'\n"
        "V3 = _os.environ['V3_OUT']\n")
def patch(src, reps):
    for a, b in reps:
        n = src.count(a)
        assert n == 1, (n, a[:80])
        src = src.replace(a, b)
    return src
# ---------------------------------------------------------------- gifts3
s = open(os.path.join(T, 'gifts2.py')).read()
s = patch(s, [
    ('import json, glob, csv, re, os, sys, collections, datetime\n', 'import json, glob, csv, re, os, sys, collections, datetime\n' + HEAD),
    ("OUT = os.path.join(O, 'work/plant' if PLANT else 'tables'); os.makedirs(OUT, exist_ok=True)", "OUT = V3; os.makedirs(OUT, exist_ok=True)"),
    ("# current version: latest posted per (registrant, filer, year, period)",
     "PERS = {}   # v3: giver string as built below -> the lobbyist's name parts as filed\nfor _r in reps.values():\n    _l = _r.get('lobbyist') or {}\n"
     "    if _r['filer_type'] == 'lobbyist' and _l: PERS[' '.join(x for x in [_l.get('first_name'), _l.get('middle_name'), _l.get('last_name')] if x)] = NM3.person(_l.get('first_name'), _l.get('middle_name'), _l.get('last_name'), _l.get('nickname') or '')\n"
     "# current version: latest posted per (registrant, filer, year, period)"),
    ("                if not (last and all(t in gt for t in last.split()) and first[:1] and any(t[0] == first[0] for t in gt if t not in last.split())): continue",
     "                if not ((last and all(t in gt for t in last.split()) and first[:1] and any(t[0] == first[0] for t in gt if t not in last.split())) or (WIDE and x['giver'] in PERS and NM3.wide(a['name'], PERS[x['giver']]))): continue"),
])
open(os.path.join(T, 'gifts3.py'), 'w').write(s)
# ---------------------------------------------------------------- recipient3
s = open(os.path.join(T, 'recipient2.py')).read()
s = patch(s, [
    ('import json, glob, re, os, csv, collections, datetime\n', 'import json, glob, re, os, csv, collections, datetime\n' + HEAD + 'import decide3\n'),
    ("        d = staff[r['registrant']['id']].setdefault(l['id'], dict(name=nm, last=nrm(l.get('last_name')), first=nrm(l.get('first_name')), nick=' '.join(nrm(x) for x in nicks if x), years=set()))",
     "        d = staff[r['registrant']['id']].setdefault(l['id'], dict(name=nm, last=nrm(l.get('last_name')), first=nrm(l.get('first_name')), nick=' '.join(nrm(x) for x in nicks if x), years=set()))\n"
     "        d.setdefault('p', NM3.person(l.get('first_name'), l.get('middle_name'), l.get('last_name'), l.get('nickname') or ''))"),
    ("                p = nrm(nm).split(); staff[g['registrant_id']][int(lid)] = dict(name=nm, last=p[-1], first=p[0], nick='', years=set())",
     "                p = nrm(nm).split(); staff[g['registrant_id']][int(lid)] = dict(name=nm, last=p[-1], first=p[0], nick='', years=set(), p=NM3.person(p[0], ' '.join(p[1:-1]), p[-1]))"),
    ("G = json.load(open(os.path.join(O, 'tables/_gifts_raw.json')))['rows']", "G = json.load(open(os.path.join(V3, '_gifts_raw.json')))['rows']\nif _os.environ.get('V3_PLANT'): F = F + decide3.planted()\nif WIDE: F = F + decide3.conduit_lines(O, C2M, F, G)\nRIX = {rid: NM3.Index([(lid, s3['p']) for lid, s3 in d3.items()]) for rid, d3 in list(staff.items())} if WIDE else {}"),
    ("fec=(f\"file {a['file']} line {a['line_no']}\" if a['src'] == 'efile' else f\"FEC bulk file {a['file']} image {a.get('image')}\"),", "fec=(decide3.conduit_fec(a) if a['src'].startswith('conduit') else f\"file {a['file']} line {a['line_no']}\" if a['src'] == 'efile' else f\"FEC bulk file {a['file']} image {a.get('image')}\"),"),
    ("        who = [(lid, s) for lid, s in staff[rid].items() if s['last'] and set(s['last'].split()) <= set(last.split()) and first[:1] and (first[:1] == s['first'][:1] or any(first[:1] == k[:1] for k in s['nick'].split()))]\n",
     "        who = [(lid, s) for lid, s in staff[rid].items() if s['last'] and set(s['last'].split()) <= set(last.split()) and first[:1] and (first[:1] == s['first'][:1] or any(first[:1] == k[:1] for k in s['nick'].split()))]\n"
     "        if WIDE:\n            _w = {lid for lid, s in who}\n            who = [(lid, s, 'as v2 (surname parts and first initial)') for lid, s in who] + ([(lid, staff[rid][lid], b3) for lid, p3, b3 in RIX[rid].find(a['name']) if lid not in _w] if rid in RIX else [])\n"),
    ("        if who: hits.append((rid, who[0], 'lobbyist of the firm by name' + (' and employer' if emp else ' only (employer as filed: ' + (a['employer'] or '-') + ')')))",
     "        if who and WIDE:\n            for w3 in who: hits.append((rid, w3[:2], 'lobbyist of the firm by name' + (' and employer' if emp else ' only (employer as filed: ' + (a['employer'] or '-') + ')'), w3[2]))\n"
     "        elif who: hits.append((rid, who[0], 'lobbyist of the firm by name' + (' and employer' if emp else ' only (employer as filed: ' + (a['employer'] or '-') + ')')))"),
    ("    for rid, who, how in hits:", "    for h3 in hits:\n        rid, who, how = h3[:3]; basis3 = h3[3] if len(h3) > 3 else ''"),
    ("        else: status = 'candidate: on the committee\\'s report, no LD-203 item matched'",
     "        else: status = 'candidate: on the committee\\'s report, no LD-203 item matched'\n"
     "        if WIDE: status, dec3 = decide3.decide(a, rid, who, how, basis3, status, sides, emp=('and employer' in how))"),
    ("                        lobbyist_id=(who[0] if who else ''), how=how, named_for_client_that_quarter=named, status=status))",
     "                        lobbyist_id=(who[0] if who else ''), how=how, named_for_client_that_quarter=named, status=status, **(dict(match_basis=basis3 or ('firm or employer text' if who is None else ''), city_state=(a.get('city') or '') + ' ' + (a.get('state') or ''), decision=dec3['decision'], tie=dec3['tie'], reading=dec3['reading'], would_need=dec3['would_need'], source_kind=a.get('kind', '') if a['src'] == 'efile' else a['src'].split(':')[0]) if WIDE else {})))"),
    ("out = [r for r in out if r not in noise]", "out = [r for r in out if r not in noise] if not WIDE else out"),
    ("with open(os.path.join(O, 'tables/recipient_side.tsv'), 'w', newline='') as fh:", "with open(os.path.join(V3, 'recipient_side.tsv'), 'w', newline='') as fh:"),
    ("json.dump(out, open(os.path.join(O, 'work/recipient_rows.json'), 'w'))", "json.dump(out, open(os.path.join(V3, 'recipient_rows.json'), 'w'))"),
])
open(os.path.join(T, 'recipient3.py'), 'w').write(s)
# ---------------------------------------------------------------- combine3
s = open(os.path.join(T, 'combine2.py')).read()
s = patch(s, [
    ('import csv, json, os, re, glob, collections, datetime\n', 'import csv, json, os, re, glob, collections, datetime\n' + HEAD + 'import decide3\n'),
    ("OUTD = os.path.join(O, 'work/plant2' if PLANT else 'tables'); os.makedirs(OUTD, exist_ok=True)", "OUTD = _os.environ.get('V3_PLANT_OUT') if PLANT else V3; os.makedirs(OUTD, exist_ok=True)"),
    ("COV = {c['committee_id']: c for c in T('tables/coverage.tsv')}", "COV = {c['committee_id']: c for c in T('tables-v2/coverage.tsv')}"),
    ("GR = json.load(open(os.path.join(O, 'tables/_gifts_raw.json')))['rows']", "GR = json.load(open(os.path.join(V3, '_gifts_raw.json')))['rows']"),
    ("RR = json.load(open(os.path.join(O, 'work/recipient_rows.json')))", "RR = json.load(open(os.path.join(V3, 'recipient_rows.json')))"),
    ("    return bool(last) and all(t in gt for t in last.split()) and bool(first[:1]) and any(t[0] == first[0] for t in gt if t not in last.split())\n",
     "    return (bool(last) and all(t in gt for t in last.split()) and bool(first[:1]) and any(t[0] == first[0] for t in gt if t not in last.split())) or bool(WIDE and giver in PERS and NM3.wide(line_name, PERS[giver]))\n"
     "PERS = decide3.persons_by_giver(O) if WIDE else {}\n"),
    ("            if c: out.append(c[0])\n    return out", "            if c: out.append(c[0])\n        if WIDE:\n            out += decide3.conduit_ref(part)\n    return out"),
    ("def fmt(a):\n", "def fmt(a):\n    if a.get('src', '').startswith('conduit'): return decide3.fmt_conduit(a)\n"),
    ("W('gifts.tsv', rows, cols)", "W('gifts.tsv', rows, cols + (['match_basis'] if WIDE else []))"),
    ("v1=[], source='committee'))", "v1=[], source='committee', rr=r))"),
    ("RR = json.load(open(os.path.join(V3, 'recipient_rows.json')))", "RR = json.load(open(os.path.join(V3, 'recipient_rows.json')))\nif WIDE: decide3.conduit_lines(O, C2M)"),
    ("                  context=ctx)", "                  context=ctx, **({'match_basis': decide3.basis_for(b, PERS, RR)} if WIDE else {}))"),
    ("        row[f'{s}_in_doubt_usd'] = '0.00'", "        row[f'{s}_in_doubt_usd'] = decide3.in_doubt_usd(RR, m, s) if WIDE else '0.00'"),
])
open(os.path.join(T, 'combine3.py'), 'w').write(s)
print('wrote gifts3.py recipient3.py combine3.py')
