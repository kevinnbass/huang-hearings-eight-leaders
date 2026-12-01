#!/usr/bin/env python3
"""v2: the firm and company PACs' own reports (ruling R199: a PAC's gift is dated the day the PAC reports sending it). Every current
(most_recent) F3X of BGR PAC (C00359588), BHFS-E PC PAC (C00390583) and AnthroPAC (C00946111) received 2025-01-01 onward, from
docquery.fec.gov into fec/files/<pac>/ (sha256 in fec/MANIFEST.tsv); listing pages fec/api/<pac>-filings-2025on-*.json.
Writes work/pac_lines2.json: every Schedule B line of those reports paid to one of the eight's 22 committees, plus the 2023-2024
lines from the API's schedule B pages (fec/api/schedb-pac-*-2024-*.json, tools/fec_schedb2.py)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, os, json, glob, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import fec_fetch2 as ff
O = ff.O
PACS = {'C00359588': 'BGR PAC', 'C00390583': 'BHFS-E PC PAC (Brownstein Hyatt Farber Schreck PAC)', 'C00946111': 'AnthroPAC'}
def lines(p):
    raw = open(p, 'rb').read().decode('latin-1')
    for n, ln in enumerate(raw.replace('\r\n', '\n').split('\n'), 1):
        if ln: yield n, [v.strip().strip('"') for v in ln.split('\x1c')]
def g(x, i): return x[i].strip() if i < len(x) else ''
def iso(d): return f'{d[:4]}-{d[4:6]}-{d[6:8]}' if len(d) == 8 and d.isdigit() else d
out = []
for pac, nm in PACS.items():
    fs = ff.pull(f'{pac}-filings-2025on', '/filings/', dict(committee_id=pac, min_receipt_date='2025-01-01', sort='receipt_date'))
    for f in fs:
        if not ((f['form_type'] or '').startswith('F3X') and f.get('most_recent') and f.get('file_number')): continue
        fn = int(f['file_number']); d = os.path.join(O, 'fec/files', pac); os.makedirs(d, exist_ok=True); fp = os.path.join(d, f'{fn}.fec')
        if not os.path.exists(fp):
            url = f'https://docquery.fec.gov/dcdev/posted/{fn}.fec'
            r = subprocess.run(['curl', '-sS', '-m', '600', '--retry', '3', '-A', ff.UA, '-o', fp + '.part', url])
            if r.returncode or os.path.getsize(fp + '.part') < 100: sys.exit(f'failed {url}')
            os.replace(fp + '.part', fp); ff.record(fp, url); time.sleep(0.5)
        for n, x in lines(fp):
            if x[0].upper().startswith('SB') and g(x, 24) in ff.CM:
                out.append(dict(src='pac report .fec', pac=pac, pac_name=nm, file=str(fn), line_no=n, line=x[0], report=f"{f.get('report_type')} {str(f['coverage_start_date'])[:10]} to {str(f['coverage_end_date'])[:10]}",
                                to_committee_id=g(x, 24), payee=g(x, 6), date=iso(g(x, 19)), amount=float(g(x, 20) or 0), purpose=g(x, 22), memo=g(x, 41), memo_text=g(x, 42)))
for p in sorted(glob.glob(os.path.join(O, 'fec/api/schedb-pac-*-2024-p*.json'))):
    for r in json.load(open(p))['results']:
        out.append(dict(src='FEC API schedule B', pac=r['committee_id'], pac_name=PACS.get(r['committee_id'], r['committee_id']), file=str(r.get('file_number')), line_no=r.get('line_number'), line='SB' + str(r.get('line_number')),
                        report=f"{r.get('report_type')} {r.get('report_year')}", to_committee_id=r['recipient_committee_id'], payee=r['recipient_name'], date=(r['disbursement_date'] or '')[:10],
                        amount=float(r['disbursement_amount']), purpose=r.get('disbursement_description') or '', memo=r.get('memo_code') or '', memo_text=r.get('memo_text') or ''))
json.dump(out, open(os.path.join(O, 'work/pac_lines2.json'), 'w'), indent=0)
for o in sorted(out, key=lambda o: o['date']): print(o['pac_name'][:12], o['to_committee_id'], o['date'], o['amount'], o['purpose'][:40], o['memo'], o['file'], o['line_no'], o['report'])
