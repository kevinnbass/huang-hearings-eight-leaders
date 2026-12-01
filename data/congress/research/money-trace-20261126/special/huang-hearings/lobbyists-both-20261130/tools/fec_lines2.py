#!/usr/bin/env python3
"""v2 committee lines for the eight's 22 committees, one window rule for all: every report and notice on file at the FEC as of the run
(listing fec/api/<cid>-filings-2023on-*.json, tools/fec_fetch2.py), from 2023-01-01.
 - 2025-2026: the current version (most_recent) of every periodic report (F3/F3X/F3P) whose coverage ends 2025-01-01 or later, read
   from the .fec file itself (project filings folder, read-only, else fec/files/); Schedule A (receipts) and Schedule B (payments).
 - every Form 6 (48-hour notice) on file, lines F65 (receipts); a notice line is a committee line in its own right where no report
   covers its date yet (after the committee's last report), else it is context (the report is the record).
 - 2023-2024: the lake's FEC bulk files (lake.fec_individual_contributions_2024, lake.fec_committee_transfers_2024), as in v1.
Lines carry addr_h, a one-way key (sha256, 12 hex) of street and zip, so two lines' addresses can be compared without writing them.
Writes work/fec_lines2.json (same keys as v1's work/fec_lines.json, plus kind/report_to/purpose; B lines in 'B') and tables/coverage.tsv.
No street address is written."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, os, json, glob, csv, io, subprocess, collections, hashlib, re
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import fec_fetch2 as ff
PROJ = ff.PROJ_FIL
NAMES = dict(C00632257=('mast', 'campaign'), C00583161=('mast', 'joint fundraising'), C00583153=('mast', 'leadership PAC'), C00430991=('meeks', 'campaign'), C00833319=('meeks', 'joint fundraising'),
             C00377143=('meeks', 'leadership PAC'), C00462374=('crawford', 'campaign'), C00927939=('crawford', 'joint fundraising'), C00570770=('crawford', 'leadership PAC'),
             C00434191=('himes', 'campaign'), C00494112=('himes', 'leadership PAC'), C00561530=('moolenaar', 'campaign'), C00938795=('moolenaar', 'joint fundraising'),
             C00583526=('moolenaar', 'leadership PAC'), C00503185=('khanna', 'campaign'), C00540302=('scott', 'campaign'), C00776526=('scott', 'joint fundraising'),
             C00827519=('scott', 'leadership PAC (federal)'), C00495887=('scott', 'leadership PAC'), C00500843=('warren', 'campaign'), C00916700=('warren', 'joint fundraising'), C00912543=('warren', 'leadership PAC'))
def iso(d): d = (d or '').strip(); return f'{d[:4]}-{d[4:6]}-{d[6:8]}' if len(d) == 8 and d.isdigit() else d
def num(x):
    try: return float(x)
    except Exception: return 0.0
def g(x, i): return x[i].strip() if i < len(x) else ''
def person(x, i):
    if g(x, i): return g(x, i)
    return ', '.join(v for v in (g(x, i + 1), ' '.join(v for v in (g(x, i + 2), g(x, i + 3)) if v)) if v)
def lines(p):
    raw = open(p, 'rb').read().decode('latin-1')
    sep = '\x1c' if '\x1c' in raw else ','
    out = []
    for n, ln in enumerate(raw.replace('\r\n', '\n').replace('\r', '\n').split('\n'), 1):  # not splitlines(): it splits on \x1c
        if not ln: continue
        if sep == ',': x = next(csv.reader([ln]))
        else: x = ln.split(sep)
        out.append((n, [v.strip('"') for v in x]))
    return out
SUF = {'DR', 'DRIVE', 'ST', 'STREET', 'AVE', 'AVENUE', 'RD', 'ROAD', 'CT', 'COURT', 'LN', 'LANE', 'BLVD', 'BOULEVARD', 'WAY', 'PL', 'PLACE', 'TER', 'TERRACE',
       'CIR', 'CIRCLE', 'HWY', 'PKWY', 'N', 'S', 'E', 'W', 'NE', 'NW', 'SE', 'SW', 'NORTH', 'SOUTH', 'EAST', 'WEST'}
def ah(street, zipc):
    """a one-way key of the filed street (house number and street words, suffix and direction words dropped) and 5-digit zip, to compare
    two lines' addresses without writing the address"""
    t = [w for w in re.sub(r'[^A-Z0-9 ]', ' ', (street or '').upper()).split() if w not in SUF]
    return hashlib.sha256((' '.join(t) + '|' + (zipc or '')[:5]).encode()).hexdigest()[:12] if t else ''
def path(c, fn):
    for p in (f'{PROJ}/{c}/{fn}.fec', os.path.join(O, 'fec/files', c, f'{fn}.fec')):
        if os.path.exists(p): return p
    return None
A, B, COV = [], [], []
for c, (m, role) in NAMES.items():
    fs = []
    for p in sorted(glob.glob(os.path.join(O, 'fec/api', f'{c}-filings-2023on-p*.json'))): fs += json.load(open(p))['results']
    reps = [f for f in fs if (f['form_type'] or '').startswith('F3') and f.get('most_recent') and f.get('file_number')]
    last = max(reps, key=lambda f: (str(f['coverage_end_date']), f['file_number']))
    last_to = str(last['coverage_end_date'])[:10]
    read_reps = [f for f in reps if str(f['coverage_end_date'])[:10] >= '2025-01-01']
    notices = [f for f in fs if (f['form_type'] or '').startswith('F6') and f.get('file_number')]
    missing = []
    nA = nB = nN = 0
    for f in read_reps:
        fn = int(f['file_number']); p = path(c, fn)
        if not p: missing.append(fn); continue
        frm, to = str(f['coverage_start_date'])[:10], str(f['coverage_end_date'])[:10]
        for n, x in lines(p):
            t = x[0].upper()
            if t.startswith('SA'):
                A.append(dict(src='efile', kind='report', cid=c, committee=f.get('committee_name') or '', file=str(fn), line_no=n, line=x[0], tran=g(x, 2), back_ref=g(x, 3), entity=g(x, 5), name=person(x, 6),
                              city=g(x, 14), state=g(x, 15), date=iso(g(x, 19)), amount=num(g(x, 20)), purpose=g(x, 22), employer=g(x, 23), occupation=g(x, 24), donor_committee_id=g(x, 25),
                              donor_committee=g(x, 26), memo=g(x, 42), memo_text=g(x, 43), covers_from=frm, covers_to=to, report_type=f.get('report_type') or '', addr_h=ah(g(x, 12), g(x, 16)))); nA += 1
            elif t.startswith('SB'):
                B.append(dict(src='efile', cid=c, file=str(fn), line_no=n, line=x[0], tran=g(x, 2), back_ref=g(x, 3), entity=g(x, 5), payee=person(x, 6), city=g(x, 14), state=g(x, 15),
                              date=iso(g(x, 19)), amount=num(g(x, 20)), purpose=g(x, 22), category=g(x, 23), to_committee_id=g(x, 24), memo=g(x, 41), memo_text=g(x, 42), covers_to=to)); nB += 1
    seenN = set()
    for f in notices:
        fn = int(f['file_number']); p = path(c, fn)
        if not p: missing.append(fn); continue
        for n, x in lines(p):
            if not x[0].upper().startswith('F65'): continue
            nm = g(x, 4) or ', '.join(v for v in (g(x, 5), ' '.join(v for v in (g(x, 6), g(x, 7)) if v)) if v)
            d = iso(g(x, 16)); k = (nm.upper(), d, g(x, 17))
            dup = k in seenN; seenN.add(k)
            A.append(dict(src='efile', kind='notice', cid=c, committee=f.get('committee_name') or '', file=str(fn), line_no=n, line='F65', tran=g(x, 2), back_ref='', entity=g(x, 3), name=nm,
                          city=g(x, 12), state=g(x, 13), date=d, amount=num(g(x, 17)), purpose='', employer=g(x, 18), occupation=g(x, 19), donor_committee_id=g(x, 15), donor_committee='',
                          memo='', memo_text='48-hour notice' + (' (repeat of an earlier notice line)' if dup else ''), covers_from='', covers_to='', report_type='48-hour notice',
                          after_last_report='yes' if d > last_to else 'no', notice_repeat='yes' if dup else '', addr_h=ah(g(x, 10), g(x, 14)))); nN += 1
    last_notice = max((str(f['receipt_date'])[:10] for f in notices), default='')
    nlast = max((a['date'] for a in A if a['cid'] == c and a['kind'] == 'notice'), default='')
    COV.append(dict(member=m, committee_id=c, committee=last.get('committee_name'), role=role, reports_on_file_2023on=len(reps), reports_read_from_efile=len(read_reps) - len([x for x in missing if x in {int(f['file_number']) for f in read_reps}]),
                    last_report=f"{last.get('form_type')} {last.get('report_type')} file {last['file_number']} ({str(last['coverage_start_date'])[:10]} to {last_to}, received {str(last['receipt_date'])[:10]})",
                    report_coverage_end=last_to, notices_on_file=len(notices), notices_read=len(notices) - len([x for x in missing if x in {int(f['file_number']) for f in notices}]),
                    last_notice_received=last_notice or '-', last_notice_line_date=nlast or '-', coverage_end=max(last_to, nlast) if nlast else last_to,
                    coverage_basis=('reports to ' + last_to + ('; 48-hour notices (contributions of $1,000+ in the last 20 days before the general election) to ' + nlast if nlast and nlast > last_to else '')),
                    files_missing=','.join(map(str, missing)) or '-', lines_A=nA, lines_B=nB, lines_notice=nN, years_2023_2024='lake FEC bulk files (2023-24 cycle, all reports)'))
ids = ','.join(f"'{c}'" for c in NAMES)
for tbl in ('fec_individual_contributions_2024', 'fec_committee_transfers_2024'):
    q = (f"copy (select cmte_id, name_, transaction_dt, transaction_amt, entity_tp, file_num, image_num, tran_id, memo_cd, memo_text, employer, occupation, other_id, sub_id, city, state from lake.{tbl} "
         f"where cmte_id in ({ids}) and transaction_dt is not null) to stdout with (format csv, header true)")
    r = subprocess.run(['lake-psql', '-c', q], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr)
    for x in csv.DictReader(io.StringIO(r.stdout)):
        d = x['transaction_dt']; d = f'{d[4:8]}-{d[0:2]}-{d[2:4]}' if len(d) == 8 else d
        if d < '2023-01-01': continue
        A.append(dict(src='lake:' + tbl, kind='report', cid=x['cmte_id'], committee='', file=x['file_num'], line_no='', image=x['image_num'], sub_id=x['sub_id'], line='', tran=x['tran_id'], back_ref='',
                      entity=x['entity_tp'], name=x['name_'], city=x['city'], state=x['state'], date=d, amount=float(x['transaction_amt'] or 0), purpose='', employer=x['employer'], occupation=x['occupation'],
                      donor_committee_id=x['other_id'], donor_committee='', memo=x['memo_cd'], memo_text=x['memo_text'], covers_from='', covers_to='', report_type=''))
json.dump(dict(A=A, B=B), open(os.path.join(O, 'work/fec_lines2.json'), 'w'))
with open(os.path.join(O, 'tables/coverage.tsv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(COV[0]), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(COV)
print('A', len(A), collections.Counter((a['src'], a['kind']) for a in A), 'B', len(B))
for r in COV: print(r['member'], r['committee_id'], r['role'], r['report_coverage_end'], r['last_notice_line_date'], r['coverage_end'], 'missing', r['files_missing'])
